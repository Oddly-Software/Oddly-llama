#!/usr/bin/env python3
"""Caveling 2 Mini check (8 Dec 2026): one showcase session for Inkling or Caveling at a given reasoning effort.

Starts llama-server under the kernel monitor wrapper with Inkling's models.json settings (optionally another
GGUF), sends the nine showcase prompts greedy with the chosen reasoning_effort, and records for each answer
the thinking and answer token counts (counted with the server's own /tokenize), wall time to the finished
answer, writing speed and whether the answer was cut off. A finished session (results.json) is skipped on a
rerun; a half-written one is moved to interrupted-attempts/ first.
"""
import argparse
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'benches' / 'oddly-bench'))
import oddly_server  # noqa: E402

SHOWCASE = ROOT / 'benches' / 'oddly-bench' / 'showcase'


def ntok(port, text):
    if not text:
        return 0
    return len(oddly_server.request(port, '/tokenize', {'content': text}, timeout=120)['tokens'])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True, help='session directory')
    p.add_argument('--model', default='', help="GGUF to serve instead of Inkling's")
    p.add_argument('--effort', type=float, required=True, help='chat template reasoning_effort')
    p.add_argument('--max-tokens', type=int, default=8192)
    p.add_argument('--ctx', type=int, default=None, help="window instead of models.json's")
    p.add_argument('--reverse', action='store_true', help='send the prompts in reverse order (noise check)')
    p.add_argument('--port', type=int, default=8093)
    p.add_argument('--seed', type=int, default=20261208)
    p.add_argument('--monitor-log', type=Path, required=True)
    p.add_argument('--only', default='', help='comma-separated prompt ids to send (default all nine)')
    p.add_argument('--sampled', action='store_true', help="server's default sampling (as serve.sh) instead of greedy")
    a = p.parse_args()

    if (a.out / 'results.json').exists():
        print(f'skip {a.out.name}')
        return 0
    if a.out.exists():
        dest = a.out.parent / 'interrupted-attempts' / time.strftime('%Y%m%d-%H%M%S') / a.out.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(a.out), str(dest))
        print(f'moved partial {a.out.name} to {dest}')
    a.out.mkdir(parents=True)

    model = oddly_server.load_model('inkling-2-mini')
    if a.model:
        model['path'] = a.model
    server = oddly_server.server_cmd(model, a.port, a.seed, a.ctx)
    sampling = {'chat_template_kwargs': {'reasoning_effort': a.effort}}
    if not a.sampled:
        sampling['temperature'] = 0
    manifest = json.loads((SHOWCASE / 'showcase.json').read_text())
    reqs = [(q['id'], (SHOWCASE / 'prompts' / f"{q['id']}.txt").read_text() + manifest['suffix'][q['deliver']])
            for q in manifest['prompts'] if not a.only or q['id'] in a.only.split(',')]
    run = {'started': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'commit': oddly_server.git_commit(),
           'model': model['path'], 'server_cmd': server, 'sampling': sampling, 'reverse': a.reverse,
           'max_tokens': a.max_tokens, 'seed': a.seed, 'results': []}

    harness = oddly_server.start(server, a.out, a.monitor_log, model.get('env'))
    try:
        if not oddly_server.wait_ready(a.port, harness, 300):
            print('server did not start')
            return 2
        for rid, text in (reqs[::-1] if a.reverse else reqs):
            body = {'messages': [{'role': 'user', 'content': text}], 'max_tokens': a.max_tokens,
                    'seed': a.seed, 'stream': False, 'cache_prompt': False, **sampling}
            t0 = time.time()
            r = oddly_server.request(a.port, '/v1/chat/completions', body, timeout=1800)
            wall = round(time.time() - t0, 2)
            t = r.get('timings', {})
            msg = r['choices'][0]['message']
            row = {'id': rid, 'wall_s': wall, 'prompt_n': t.get('prompt_n'),
                   'prompt_per_second': t.get('prompt_per_second'), 'predicted_n': t.get('predicted_n'),
                   'predicted_per_second': t.get('predicted_per_second'),
                   'finish_reason': r['choices'][0].get('finish_reason'),
                   'text': msg.get('content') or '', 'reasoning': msg.get('reasoning_content') or ''}
            row['reasoning_tokens'] = ntok(a.port, row['reasoning'])
            row['answer_tokens'] = ntok(a.port, row['text'])
            run['results'].append(row)
            print(f"{rid}: {row['predicted_n']} tokens ({row['reasoning_tokens']} thinking) at "
                  f"{row['predicted_per_second']:.1f}/s, {wall} s, {row['finish_reason']}", flush=True)
    finally:
        oddly_server.stop(harness)
    if harness.returncode in (3, 4):
        print('STOP: kernel reset signature or monitor lost')
        return harness.returncode
    summary = a.out / 'server-summary.json'
    if summary.exists():
        s = json.loads(summary.read_text())
        run['server_exit'] = s.get('exit_code')
        run['vram_peak_mib'] = s.get('vram_resident_peak_mib')
    (a.out / 'results.json').write_text(json.dumps(run, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
