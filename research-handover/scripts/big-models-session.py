#!/usr/bin/env python3
"""Start llama-server with the given options, time a few fixed requests, stop it.

Used for models bigger than the card, where llama-bench cannot take the expert
cache options. Writes <out>/session.json with prompt and answer speed per request.
Request 1 warms up and is left out of the means.
Usage: big-models-session.py --out DIR --port N -- <llama-server options>
"""
import argparse
import glob
import json
import threading
import statistics
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def call(port, path, body=None, timeout=1800):
    req = urllib.request.Request(f'http://127.0.0.1:{port}{path}',
                                 data=json.dumps(body).encode() if body else None,
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def card_mib(pid):
    """Card memory (MiB) held by one process, from the xe driver's per-file counters."""
    total = 0
    for f in glob.glob(f'/proc/{pid}/fdinfo/*'):
        try:
            for line in open(f):
                if line.startswith('drm-resident-vram0:'):
                    total += int(line.split()[1])   # KiB
        except OSError:
            pass
    return total / 1024


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--port', type=int, default=8094)
    p.add_argument('--corpus', type=Path, default=Path('Testing/validation/validation-v03b4/evaluation.txt'))
    p.add_argument('--requests', type=int, default=4)
    p.add_argument('--prompt-bytes', type=int, default=2200)   # about 512 tokens
    p.add_argument('--answer-tokens', type=int, default=128)
    p.add_argument('server', nargs=argparse.REMAINDER)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    cmd = [x for x in a.server if x != '--'] + ['--port', str(a.port), '--no-webui']
    text = a.corpus.read_text(errors='replace')
    log = (a.out / 'server.log').open('w')
    srv = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
    result = {'cmd': cmd, 'requests': [], 'error': None}
    peak = [0.0]

    def sample():
        while srv.poll() is None:
            peak[0] = max(peak[0], card_mib(srv.pid))
            time.sleep(0.5)
    threading.Thread(target=sample, daemon=True).start()
    t0 = time.time()
    try:
        while True:   # loading a split model can take minutes
            if srv.poll() is not None:
                raise RuntimeError(f'server exited {srv.returncode} while loading')
            try:
                if call(a.port, '/health', timeout=5).get('status') == 'ok':
                    break
            except Exception:
                pass
            if time.time() - t0 > 1200:
                raise RuntimeError('server not ready after 20 minutes')
            time.sleep(2)
        result['load_s'] = round(time.time() - t0, 1)
        for i in range(a.requests):
            start = (i * 2617) % (len(text) - a.prompt_bytes)   # a different slice each time
            r = call(a.port, '/completion', {'prompt': text[start:start + a.prompt_bytes],
                                             'n_predict': a.answer_tokens, 'temperature': 0,
                                             'cache_prompt': False, 'ignore_eos': True})
            t = r['timings']
            result['requests'].append({'prompt_n': t['prompt_n'], 'prompt_tps': t['prompt_per_second'],
                                       'answer_n': t['predicted_n'], 'answer_tps': t['predicted_per_second']})
            print(f"request {i + 1}: prompt {t['prompt_n']} at {t['prompt_per_second']:.1f}/s, "
                  f"answer {t['predicted_n']} at {t['predicted_per_second']:.2f}/s", flush=True)
        kept = result['requests'][1:] or result['requests']
        result['prompt_tps_mean'] = round(statistics.mean(x['prompt_tps'] for x in kept), 2)
        result['answer_tps_mean'] = round(statistics.mean(x['answer_tps'] for x in kept), 2)
    except Exception as e:
        result['error'] = str(e)
        print('error:', e, file=sys.stderr)
    finally:
        srv.terminate()
        try:
            srv.wait(60)
        except subprocess.TimeoutExpired:
            srv.kill()
        result['card_peak_mib'] = round(peak[0])
        (a.out / 'session.json').write_text(json.dumps(result, indent=1))
    sys.exit(1 if result['error'] else 0)


if __name__ == '__main__':
    main()
