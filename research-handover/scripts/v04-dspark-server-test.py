#!/usr/bin/env python3
"""v0.4 DSpark check: greedy output identity and acceptance, target-only versus target + DSpark draft.

Starts llama-server under v04-monitored-run.py for each configuration, sends fixed greedy
/completion requests, and writes <out>/<config>-results.json plus <out>/comparison.json.
"""
import argparse
import json
import os
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROMPTS = [
    "Explain in three short paragraphs why the sky looks blue during the day and red at sunset.",
    "Write a Python function that returns the n-th Fibonacci number iteratively, with a docstring.",
    "List five practical tips for keeping a sourdough starter healthy.",
    "Summarise the main causes of the First World War for a high school student.",
    "Translate to French: The library opens at nine and closes at five on weekdays.",
    "def quicksort(arr):\n",
]


def post(port, path, body, timeout=600):
    req = urllib.request.Request(f'http://127.0.0.1:{port}{path}', data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def wait_ready(port, proc, timeout=600):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if proc.poll() is not None:
            return False
        try:
            with urllib.request.urlopen(f'http://127.0.0.1:{port}/health', timeout=5) as r:
                if r.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(2)
    return False


def run_config(name, server_args, a):
    prefix = a.out / name
    port = a.port
    cmd = [sys.executable, str(HERE / 'v04-monitored-run.py'), '--prefix', str(prefix), '--monitor-log', str(a.monitor_log),
           '--interval', '0.5', '--', str(a.bin / 'llama-server'), '-m', a.model, '--port', str(port), '--host', '127.0.0.1',
           '-c', str(a.ctx), '-ngl', '99', '-fa', 'on', '-np', '1', '--no-cache-prompt', '--seed', '1'] + server_args
    harness = subprocess.Popen(cmd)
    results = {'config': name, 'server_args': server_args, 'requests': []}
    try:
        if not wait_ready(port, harness):
            results['error'] = 'server did not become ready'
            return results
        for i, prompt in enumerate(PROMPTS):
            body = {'prompt': prompt, 'n_predict': a.n_predict, 'temperature': 0.0, 'top_k': 1, 'seed': 1,
                    'cache_prompt': False, 'return_tokens': True, 'n_probs': 0}
            t0 = time.time()
            r = post(port, '/completion', body)
            results['requests'].append({'i': i, 'wall_s': round(time.time() - t0, 3), 'tokens': r.get('tokens'),
                                        'content': r.get('content'), 'timings': r.get('timings'),
                                        'stop_type': r.get('stop_type')})
            print(name, i, json.dumps({k: r.get('timings', {}).get(k) for k in
                                       ('predicted_per_second', 'draft_n', 'draft_n_accepted')}), flush=True)
    finally:
        # stop the server; the harness then writes its summary
        for p in subprocess.run(['pgrep', '-P', str(harness.pid)], capture_output=True, text=True).stdout.split():
            try:
                os.kill(int(p), signal.SIGTERM)
            except ProcessLookupError:
                pass
        try:
            harness.wait(timeout=60)
        except subprocess.TimeoutExpired:
            harness.kill()
        results['harness_exit'] = harness.returncode
    (a.out / f'{name}-results.json').write_text(json.dumps(results, indent=1) + '\n')
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bin', type=Path, required=True)
    p.add_argument('--model', required=True)
    p.add_argument('--draft', required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--monitor-log', type=Path, required=True)
    p.add_argument('--port', type=int, default=18080)
    p.add_argument('--ctx', type=int, default=4096)
    p.add_argument('--n-predict', type=int, default=128)
    p.add_argument('--draft-n-max', default='3')
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    configs = [('target-only', [])]
    for n in a.draft_n_max.split(','):
        configs.append((f'dspark-n{n}', ['-md', a.draft, '-ngld', '99', '--spec-type', 'draft-dspark',
                                         '--spec-draft-n-max', n]))
    runs = {}
    for name, args in configs:
        runs[name] = run_config(name, args, a)
        if runs[name].get('harness_exit') in (3, 4):
            print('STOP: kernel reset signature or monitor lost', flush=True)
            break
        time.sleep(10)
    base = runs.get('target-only', {}).get('requests', [])
    comp = {}
    for name, r in runs.items():
        reqs = r.get('requests', [])
        same = [b.get('tokens') == q.get('tokens') for b, q in zip(base, reqs)]
        tps = [q['timings']['predicted_per_second'] for q in reqs if q.get('timings')]
        dn = sum(q['timings'].get('draft_n', 0) or 0 for q in reqs if q.get('timings'))
        da = sum(q['timings'].get('draft_n_accepted', 0) or 0 for q in reqs if q.get('timings'))
        comp[name] = {'n_requests': len(reqs), 'identical_to_target': sum(same), 'error': r.get('error'),
                      'harness_exit': r.get('harness_exit'),
                      'mean_predicted_tps': round(sum(tps) / len(tps), 3) if tps else None,
                      'draft_n': dn, 'draft_accepted': da,
                      'acceptance': round(da / dn, 4) if dn else None}
    (a.out / 'comparison.json').write_text(json.dumps(comp, indent=1) + '\n')
    print(json.dumps(comp, indent=1))


if __name__ == '__main__':
    main()
