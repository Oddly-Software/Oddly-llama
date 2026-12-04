#!/usr/bin/env python3
"""v0.5.4 Mellum long-context compare: read the first N tokens of a fixed code corpus through llama-server and
write a greedy continuation with top-5 probabilities, so card and processor-only runs can be compared token by token.

Run after sourcing research-handover/runtime-env.sh with BIN pointing at a build that has the Mellum switches.
Exits 3 or 4 like the monitored-run wrapper when the kernel monitor reports a GPU reset or is not live.
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'benches' / 'oddly-bench'))
import oddly_server as osrv  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True, help='output folder; writes <label>.json and <label>-server*')
    ap.add_argument('--label', required=True)
    ap.add_argument('--corpus', required=True)
    ap.add_argument('--prompt-tokens', type=int, required=True)
    ap.add_argument('--ctx', type=int, required=True)
    ap.add_argument('--kv', default='f16')
    ap.add_argument('--cpu', action='store_true', help='processor-only reference (-dev none -ngl 0)')
    ap.add_argument('--n-predict', type=int, default=100)
    ap.add_argument('--port', type=int, default=8094)
    ap.add_argument('--monitor-log', required=True)
    ap.add_argument('--timeout', type=float, default=4 * 3600)
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    result = out / f'{a.label}.json'
    if result.exists():
        print(f'skip {a.label}')
        return 0

    model = osrv.load_model('mellum-2.1')
    cmd = osrv.server_cmd(model, a.port, 1, ctx=a.ctx)
    cmd = [x for x in cmd if x != '--jinja'] + ['-ctk', a.kv, '-ctv', a.kv, '--no-warmup']
    if a.cpu:
        cmd[cmd.index('-ngl') + 1] = '0'
        cmd += ['-dev', 'none']

    # Each run gets its own wrapper prefix, so server logs and samples are kept per label.
    run_dir = out / a.label
    run_dir.mkdir(exist_ok=True)
    harness = osrv.start(cmd, run_dir, Path(a.monitor_log), env=model.get('env'))
    try:
        if not osrv.wait_ready(a.port, harness, 900):
            print('server did not start', file=sys.stderr)
            return harness.poll() or 1
        tokens = osrv.request(a.port, '/tokenize', {'content': Path(a.corpus).read_text(), 'add_special': True},
                              timeout=600)['tokens']
        if len(tokens) < a.prompt_tokens:
            print(f'corpus has only {len(tokens)} tokens', file=sys.stderr)
            return 1
        body = {'prompt': tokens[:a.prompt_tokens], 'n_predict': a.n_predict, 'temperature': 0, 'n_probs': 5,
                'cache_prompt': False, 'seed': 1, 'return_tokens': True}
        t0 = time.time()
        resp = osrv.request(a.port, '/completion', body, timeout=a.timeout)
        resp['wall_seconds'] = round(time.time() - t0, 1)
        resp['corpus_tokens'] = len(tokens)
        resp['setup'] = {'cmd': cmd, 'env': model.get('env'), 'prompt_tokens': a.prompt_tokens, 'kv': a.kv,
                         'cpu': a.cpu, 'commit': osrv.git_commit()}
        result.write_text(json.dumps(resp, indent=1))
        print(f"{a.label}: {resp['wall_seconds']} s, {resp.get('timings', {}).get('prompt_per_second')} prompt tok/s")
    finally:
        osrv.stop(harness)
    summary = json.loads((run_dir / 'server-summary.json').read_text())
    if summary.get('kernel_reset_lines'):
        print('STOP: kernel reset signature', file=sys.stderr)
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main())
