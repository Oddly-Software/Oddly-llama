#!/usr/bin/env python3
"""Review item U5 (8 Dec 2026): does llama-server repeat itself on the card?

Starts one server (under the kernel monitor wrapper), sends the same greedy requests several times with the
prompt cache off, and records every answer token with its top-5 log-probabilities. Then reports, for each prompt,
where the repeats first differ: the first token whose log-probabilities are not identical, and the first token
that is different. A finished session (results.json present) is skipped.
"""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'benches' / 'oddly-bench'))
import oddly_server  # noqa: E402

SHOWCASE = ROOT / 'benches' / 'oddly-bench' / 'showcase'


def prompts(ids):
    manifest = json.loads((SHOWCASE / 'showcase.json').read_text())
    out = []
    for q in manifest['prompts']:
        if ids and q['id'] not in ids:
            continue
        out.append((q['id'], (SHOWCASE / 'prompts' / f"{q['id']}.txt").read_text() + manifest['suffix'][q['deliver']]))
    return out


def first_difference(a, b):
    """(first token with different log-probs, first different token), None where none differ."""
    probs = token = None
    for i, (x, y) in enumerate(zip(a, b)):
        if probs is None and x['top'] != y['top']:
            probs = i
        if token is None and x['id'] != y['id']:
            token = i
            break
    if token is None and len(a) != len(b):
        token = min(len(a), len(b))
    return probs, token


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--model-key', default='gemma-4-12b')
    p.add_argument('--ctx', type=int, default=None)
    p.add_argument('--repeats', type=int, default=3)
    p.add_argument('--max-tokens', type=int, default=256)
    p.add_argument('--prompts', default='fireworks,glowing-tide,corvette')
    p.add_argument('--server-arg', action='append', default=[], help='extra llama-server option, repeatable')
    p.add_argument('--env', action='append', default=[], help='KEY=VALUE for the server, repeatable')
    p.add_argument('--port', type=int, default=8095)
    p.add_argument('--monitor-log', type=Path, required=True)
    a = p.parse_args()
    if (a.out / 'results.json').exists():
        print(f'{a.out} done')
        return 0
    a.out.mkdir(parents=True, exist_ok=True)

    model = oddly_server.load_model(a.model_key)
    args = model['server_args']
    if '-md' in args:  # no helper: this is about the model's own route
        i = args.index('-md')
        model['server_args'] = args[:i] + args[i + 8:]
    model['server_args'] = model['server_args'] + [x for s in a.server_arg for x in s.split()]
    env = dict(kv.split('=', 1) for kv in a.env)
    server = oddly_server.server_cmd(model, a.port, 20261207, a.ctx)
    meta = {'started': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'commit': oddly_server.git_commit(),
            'server_cmd': server, 'env': env, 'repeats': a.repeats, 'max_tokens': a.max_tokens}
    harness = oddly_server.start(server, a.out, a.monitor_log, env)
    runs = {}
    try:
        if not oddly_server.wait_ready(a.port, harness, 600):
            print('server did not start')
            return 2
        for pid, text in prompts(set(a.prompts.split(','))):
            prompt = oddly_server.request(a.port, '/apply-template',
                                          {'messages': [{'role': 'user', 'content': text}]})['prompt']
            runs[pid] = []
            for _ in range(a.repeats):
                r = oddly_server.request(a.port, '/completion', {
                    'prompt': prompt, 'n_predict': a.max_tokens, 'temperature': 0, 'n_probs': 5,
                    'cache_prompt': False, 'seed': 20261207}, timeout=900)
                toks = [{'id': t['id'], 'top': [[c['id'], c['logprob']] for c in t['top_logprobs']]}
                        for t in r['completion_probabilities']]
                runs[pid].append(toks)
    finally:
        oddly_server.stop(harness)

    report = {}
    for pid, rs in runs.items():
        report[pid] = [first_difference(rs[0], r) for r in rs[1:]]
        print(pid, 'tokens', len(rs[0]), 'first differing log-probs / token vs repeat 1:', report[pid])
    meta['first_difference'] = report
    (a.out / 'runs.json').write_text(json.dumps(runs))
    (a.out / 'results.json').write_text(json.dumps(meta, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
