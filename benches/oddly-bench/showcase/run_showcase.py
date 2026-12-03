#!/usr/bin/env python3
"""Oddly bench showcase: one request per prompt, one page per answer.

Starts llama-server for one model under the kernel monitor wrapper, sends each showcase
prompt once as a single chat request, and writes into the run folder:
  <id>.raw.md       the whole answer as returned
  <id>.reasoning.md the model's thinking, when the server returns it separately
  <id>.html         the page pulled out of the answer (missing when none was found)
  <id>.json         timing, token counts and what was extracted
  run.json          model, server settings and a summary of every prompt
Source research-handover/runtime-env.sh first so BIN and the SYCL profile are set.
"""
import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRAPPER = ROOT / 'research-handover' / 'scripts' / 'v04-monitored-run.py'

FENCE = re.compile(r'```([A-Za-z0-9_+-]*)[^\n]*\n(.*?)(?:\n```|\Z)', re.S)


def extract(text, deliver):
    """Return (content, how) for the page in an answer, or (None, reason)."""
    blocks = [(lang.lower(), body) for lang, body in FENCE.findall(text)]
    if deliver == 'svg':
        for lang, body in sorted(blocks, key=lambda b: -len(b[1])):
            m = re.search(r'<svg\b.*</svg>', body, re.S | re.I)
            if m:
                return wrap_svg(m.group(0)), 'svg-block'
        m = re.search(r'<svg\b.*</svg>', text, re.S | re.I)
        return (wrap_svg(m.group(0)), 'svg-bare') if m else (None, 'no-svg')
    # Prefer the longest fenced block that looks like a page; models often add small snippets too.
    pages = [body for lang, body in blocks if re.search(r'<html\b|<!doctype html', body, re.I)]
    if pages:
        return max(pages, key=len), 'html-block'
    m = re.search(r'(<!doctype html.*</html>|<html\b.*</html>)', text, re.S | re.I)
    if m:
        return m.group(0), 'html-bare'
    return None, 'no-html'


def wrap_svg(svg):
    return ('<!DOCTYPE html>\n<html><head><meta charset="utf-8"><title>SVG</title>'
            '<style>html,body{margin:0;height:100%;background:#fff}svg{width:100%;height:100%}</style>'
            '</head><body>\n' + svg + '\n</body></html>\n')


def request(port, path, body=None, timeout=30):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f'http://127.0.0.1:{port}{path}', data=data,
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def children(pid):
    found = []
    for stat in Path('/proc').glob('[0-9]*/stat'):
        try:
            fields = stat.read_text().rsplit(')', 1)[1].split()
        except OSError:
            continue
        if int(fields[1]) == pid:
            found.append(int(stat.parent.name))
    return found


def wait_ready(port, proc, timeout):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if proc.poll() is not None:
            return False
        try:
            if request(port, '/health', timeout=5).get('status') == 'ok':
                return True
        except Exception:
            pass
        time.sleep(2)
    return False


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--model', required=True, help='key in models.json')
    p.add_argument('--only', nargs='*', help='prompt ids to run (default: all)')
    p.add_argument('--out', type=Path, help='run folder (default: Testing/oddly-bench/showcase/<model>/<time>)')
    p.add_argument('--monitor-log', type=Path, required=True, help='live kernel monitor log (journalctl -kf | tee -a)')
    p.add_argument('--port', type=int, default=8091)
    p.add_argument('--max-tokens', type=int, default=28000)
    p.add_argument('--ctx', type=int, help='context size, replacing the -c in models.json')
    p.add_argument('--seed', type=int, default=1)
    p.add_argument('--timeout', type=int, default=3600, help='seconds allowed per prompt')
    a = p.parse_args()

    if not os.environ.get('BIN'):
        sys.exit('BIN is not set: source research-handover/runtime-env.sh first')
    model = json.loads((HERE.parent / 'models.json').read_text())[a.model]
    manifest = json.loads((HERE / 'showcase.json').read_text())
    prompts = [q for q in manifest['prompts'] if not a.only or q['id'] in a.only]
    if a.only and len(prompts) != len(a.only):
        sys.exit(f'unknown prompt id in {a.only}')

    args = list(model['server_args'])
    if a.ctx:
        args[args.index('-c') + 1] = str(a.ctx)
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    out = a.out or ROOT / 'Testing' / 'oddly-bench' / 'showcase' / a.model / stamp
    out.mkdir(parents=True, exist_ok=True)
    server = [str(Path(os.environ['BIN']) / 'llama-server'), '-m', model['path'], '--host', '127.0.0.1',
              '--port', str(a.port), '-np', '1', '--seed', str(a.seed)] + args
    cmd = [sys.executable, str(WRAPPER), '--prefix', str(out / 'server'), '--monitor-log', str(a.monitor_log),
           '--interval', '2', '--'] + server
    run = {'model': a.model, 'model_name': model['name'], 'model_path': model['path'], 'started': stamp,
           'server_cmd': server, 'request_extra': model['request'], 'max_tokens': a.max_tokens,
           'seed': a.seed, 'git_commit': subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--short', 'HEAD'],
                                                        capture_output=True, text=True).stdout.strip(),
           'results': []}
    harness = subprocess.Popen(cmd, start_new_session=True)
    try:
        if not wait_ready(a.port, harness, 900):
            run['error'] = 'server did not become ready (see server.log and server-summary.json)'
            return 1
        try:
            run['server_props'] = request(a.port, '/props')
        except Exception as e:
            run['server_props_error'] = str(e)
        for q in prompts:
            text = (HERE / 'prompts' / f"{q['id']}.txt").read_text(encoding='utf-8').rstrip('\n')
            body = {'messages': [{'role': 'user', 'content': text + manifest['suffix'][q['deliver']]}],
                    'max_tokens': a.max_tokens, 'seed': a.seed, 'stream': False, **model['request']}
            print(f"[{datetime.now():%H:%M:%S}] {q['id']} ...", flush=True)
            t0 = time.time()
            res = {'id': q['id']}
            try:
                r = request(a.port, '/v1/chat/completions', body, timeout=a.timeout)
            except Exception as e:
                res.update(error=str(e), wall_s=round(time.time() - t0, 1))
                print(f"  failed: {e}", flush=True)
                run['results'].append(res)
                if harness.poll() is not None:
                    run['error'] = 'server stopped during a request'
                    break
                continue
            msg = r['choices'][0]['message']
            content = msg.get('content') or ''
            reasoning = msg.get('reasoning_content') or ''
            (out / f"{q['id']}.raw.md").write_text(content, encoding='utf-8')
            if reasoning:
                (out / f"{q['id']}.reasoning.md").write_text(reasoning, encoding='utf-8')
            page, how = extract(content, q['deliver'])
            if page:
                (out / f"{q['id']}.html").write_text(page, encoding='utf-8')
            t = r.get('timings', {})
            res.update(wall_s=round(time.time() - t0, 1), finish_reason=r['choices'][0].get('finish_reason'),
                       usage=r.get('usage'), prompt_tps=t.get('prompt_per_second'),
                       gen_tps=t.get('predicted_per_second'), reasoning_chars=len(reasoning),
                       answer_chars=len(content), extracted=how, page_bytes=len(page.encode()) if page else 0)
            (out / f"{q['id']}.json").write_text(json.dumps(res, indent=2))
            run['results'].append(res)
            print(f"  {res['finish_reason']}, {res['wall_s']} s, {how}, "
                  f"{(r.get('usage') or {}).get('completion_tokens')} tokens", flush=True)
        return 0
    finally:
        # Stop only the server: the wrapper then writes its monitor summary and exits by itself.
        for pid in children(harness.pid):
            if Path(f'/proc/{pid}/comm').read_text().strip() == 'llama-server':
                os.kill(pid, signal.SIGINT)
        try:
            harness.wait(timeout=60)
        except subprocess.TimeoutExpired:
            os.killpg(harness.pid, signal.SIGKILL)
        run['finished'] = datetime.now().strftime('%Y%m%d-%H%M%S')
        summary = out / 'server-summary.json'
        if summary.is_file():
            run['server_summary'] = json.loads(summary.read_text())
        (out / 'run.json').write_text(json.dumps(run, indent=2))
        print(f'run folder: {out}')


if __name__ == '__main__':
    sys.exit(main())
