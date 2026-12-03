#!/usr/bin/env python3
"""Oddly bench quick set: about 20-30 minutes of coding problems to run after each tweak.

Starts llama-server for one model under the kernel monitor wrapper, sends each LiveCodeBench problem in quickset.json
once, stops the server, then marks every answer (after the server, so marking does not slow the timing) and compares
the run with the model's accepted baseline. Writes into the run folder:
  <id>.raw.md, <id>.reasoning.md, <id>.py   answer, thinking and the code taken from it
  summary.json                              verdicts, tokens, times and speed (what compare_quickset.py reads)
  comparison.txt                            the comparison with the accepted run
Source research-handover/runtime-env.sh first so BIN and the SYCL profile are set.
"""
import argparse
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from oddly_server import ROOT, git_commit, load_model, request, server_cmd, start, stop, wait_ready  # noqa: E402

import lcb  # noqa: E402
from compare_quickset import baseline_path, report  # noqa: E402
from grade import grade  # noqa: E402


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def summarise(model_key, model, problems, answers, verdicts, extra):
    gen_n = sum(a.get('predicted_n') or 0 for a in answers.values())
    gen_ms = sum(a.get('predicted_ms') or 0 for a in answers.values())
    pp_n = sum(a.get('prompt_n') or 0 for a in answers.values())
    pp_ms = sum(a.get('prompt_ms') or 0 for a in answers.values())
    rows = []
    for p in problems:
        a, v = answers.get(p['id'], {}), verdicts.get(p['id'], {'verdict': 'not run'})
        rows.append({'id': p['id'], 'difficulty': p['difficulty'], 'verdict': v['verdict'],
                     'tests_passed': v.get('passed', 0), 'tests': v.get('total', 0), 'detail': v.get('detail'),
                     'finish_reason': a.get('finish_reason'), 'tokens': a.get('predicted_n'),
                     'wall_s': a.get('wall_s'), 'error': a.get('error')})
    by_level = {}
    for r in rows:
        level = by_level.setdefault(r['difficulty'], [0, 0])
        level[0] += r['verdict'] == 'pass'
        level[1] += 1
    return {'model': model_key, 'model_name': model['name'], 'passed': sum(r['verdict'] == 'pass' for r in rows),
            'by_level': by_level, 'problems': rows,
            'speed': {'gen_tps': gen_n / gen_ms * 1000 if gen_ms else None,
                      'prompt_tps': pp_n / pp_ms * 1000 if pp_ms else None,
                      'gen_tokens': gen_n, 'prompt_tokens': pp_n},
            'generation_wall_s': round(sum(a.get('wall_s') or 0 for a in answers.values()), 1), **extra}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--model', required=True, help='key in models.json')
    p.add_argument('--monitor-log', type=Path, required=True, help='live kernel monitor log (journalctl -kf | tee -a)')
    p.add_argument('--only', nargs='*', help='problem ids to run (default: all)')
    p.add_argument('--out', type=Path, help='run folder (default: Testing/oddly-bench/quickset/<model>/<time>)')
    p.add_argument('--port', type=int, default=8092)
    p.add_argument('--timeout', type=int, default=1800, help='seconds allowed per problem')
    a = p.parse_args()

    manifest = json.loads((HERE / 'quickset.json').read_text())
    settings = manifest['settings']
    dataset = ROOT / manifest['dataset']['local_path']
    if not dataset.is_file():
        sys.exit(f"LiveCodeBench file missing: download {manifest['dataset']['source']} to {dataset}")
    if sha256(dataset) != manifest['dataset']['sha256']:
        sys.exit(f'{dataset} is not the file quickset.json names (sha256 differs)')
    problems = [q for q in manifest['problems'] if not a.only or q['id'] in a.only]
    if a.only and len(problems) != len(a.only):
        sys.exit(f'unknown problem id in {a.only}')
    rows = lcb.load_rows(dataset, {q['id'] for q in problems})

    model = load_model(a.model)
    server = server_cmd(model, a.port, settings['seed'])
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    out = a.out or ROOT / 'Testing' / 'oddly-bench' / 'quickset' / a.model / stamp
    out.mkdir(parents=True, exist_ok=True)
    extra = {'started': stamp, 'git_commit': git_commit(), 'bin': os.environ.get('BIN'), 'server_cmd': server,
             'request_extra': model['request'], 'env': model.get('env', {}), 'settings': settings, 'partial': bool(a.only)}
    answers = {}
    t_start = time.time()
    harness = start(server, out, a.monitor_log, model.get('env'))
    try:
        if not wait_ready(a.port, harness, 900):
            extra['error'] = 'server did not become ready (see server.log and server-summary.json)'
            return 1
        for q in problems:
            body = {'messages': [{'role': 'system', 'content': lcb.SYSTEM},
                                 {'role': 'user', 'content': lcb.prompt(rows[q['id']])}],
                    'max_tokens': settings['max_tokens'], 'seed': settings['seed'], 'stream': False,
                    **model['request']}
            print(f"[{datetime.now():%H:%M:%S}] {q['id']} ({q['difficulty']}) ...", flush=True)
            t0 = time.time()
            try:
                r = request(a.port, '/v1/chat/completions', body, timeout=a.timeout)
            except Exception as e:
                answers[q['id']] = {'error': str(e), 'wall_s': round(time.time() - t0, 1)}
                print(f'  failed: {e}', flush=True)
                if harness.poll() is not None:
                    extra['error'] = 'server stopped during a request'
                    break
                continue
            msg = r['choices'][0]['message']
            content, reasoning = msg.get('content') or '', msg.get('reasoning_content') or ''
            (out / f"{q['id']}.raw.md").write_text(content, encoding='utf-8')
            if reasoning:
                (out / f"{q['id']}.reasoning.md").write_text(reasoning, encoding='utf-8')
            (out / f"{q['id']}.py").write_text(lcb.extract_code(content), encoding='utf-8')
            t = r.get('timings', {})
            answers[q['id']] = {'wall_s': round(time.time() - t0, 1), 'finish_reason': r['choices'][0].get('finish_reason'),
                                **{k: t.get(k) for k in ('predicted_n', 'predicted_ms', 'prompt_n', 'prompt_ms')}}
            print(f"  {answers[q['id']]['finish_reason']}, {answers[q['id']]['wall_s']} s, "
                  f"{t.get('predicted_n')} tokens", flush=True)
    finally:
        stop(harness)
        summary = out / 'server-summary.json'
        if summary.is_file():
            extra['server_summary'] = json.loads(summary.read_text())

    print('marking ...', flush=True)
    todo = [q for q in problems if q['id'] in answers and 'error' not in answers[q['id']]]

    def mark(q):
        fn, cases = lcb.tests(rows[q['id']])
        return q['id'], grade((out / f"{q['id']}.py").read_text(encoding='utf-8'), fn, cases,
                              settings['test_timeout_s'])

    with ThreadPoolExecutor(max_workers=6) as pool:
        verdicts = dict(pool.map(mark, todo))
    extra['total_wall_s'] = round(time.time() - t_start, 1)
    result = summarise(a.model, model, problems, answers, verdicts, extra)
    (out / 'summary.json').write_text(json.dumps(result, indent=2) + '\n')
    path = baseline_path(a.model)
    text, _ = report(result, json.loads(path.read_text()) if path.is_file() else None)
    (out / 'comparison.txt').write_text(text + '\n')
    print(text)
    print(f'run folder: {out}')
    return 0 if 'error' not in extra else 1


if __name__ == '__main__':
    sys.exit(main())
