#!/usr/bin/env python3
"""One Mellum 2.1 MTP draft test session (7 Dec 2026): start llama-server under the kernel monitor wrapper,
with or without the MTP draft, send the nine showcase prompts (and optionally one long-context request),
record speed, draft acceptance and the answers, stop the server.

A finished session (results.json present) is skipped on a rerun; a half-written one is moved to
interrupted-attempts/ first, because the monitored-run wrapper refuses to overwrite its log.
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
CORPUS = ROOT / 'Testing' / 'validation' / 'v054-long' / 'corpus.txt'


def requests_for(long_bytes):
    manifest = json.loads((SHOWCASE / 'showcase.json').read_text())
    out = []
    for q in manifest['prompts']:
        text = (SHOWCASE / 'prompts' / f"{q['id']}.txt").read_text()
        out.append((q['id'], text + manifest['suffix'][q['deliver']]))
    if long_bytes:
        code = CORPUS.read_bytes()[:long_bytes].decode('utf-8', errors='ignore')
        out.append(('long-review', code + '\n\nWrite a short code review of the C++ code above: list its five '
                    'most important problems, each with a suggested fix.'))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True, help='session directory')
    p.add_argument('--draft', default='', help='MTP draft GGUF; empty = no draft')
    p.add_argument('--n-max', type=int, default=1)
    p.add_argument('--p-min', type=float, default=None)
    p.add_argument('--sampled', action='store_true', help="Mellum's recommended sampling instead of greedy")
    p.add_argument('--long-bytes', type=int, default=0, help='add a long-context request of this many corpus bytes')
    p.add_argument('--max-tokens', type=int, default=768)
    p.add_argument('--port', type=int, default=8092)
    p.add_argument('--seed', type=int, default=20261207)
    p.add_argument('--monitor-log', type=Path, required=True)
    p.add_argument('--ctx', type=int, default=None, help="window instead of models.json's")
    p.add_argument('--reverse', action='store_true', help='send the prompts in reverse order (noise check)')
    p.add_argument('--model-key', default='mellum-2.1', help='models.json entry (default Mellum 2.1)')
    p.add_argument('--model', default='', help="GGUF to serve instead of models.json's (v0.5.6 file comparison)")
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

    model = oddly_server.load_model(a.model_key)
    if a.model:
        model['path'] = a.model
    # models.json carries the accepted draft since 7 Dec 2026; this test sets its own (or none)
    args = model['server_args']
    if '-md' in args:
        i = args.index('-md')
        model['server_args'] = args[:i] + args[i + 8:]
    server = oddly_server.server_cmd(model, a.port, a.seed, a.ctx)
    if a.draft:
        server += ['-md', a.draft, '-ngld', '99', '--spec-type', 'draft-mtp', '--spec-draft-n-max', str(a.n_max)]
        if a.p_min is not None:
            server += ['--spec-draft-p-min', str(a.p_min)]
    sampling = model['request'] if a.sampled else {'temperature': 0}
    run = {'started': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'commit': oddly_server.git_commit(),
           'server_cmd': server, 'env': model.get('env', {}), 'sampling': sampling, 'draft': a.draft,
           'n_max': a.n_max, 'reverse': a.reverse, 'p_min': a.p_min, 'max_tokens': a.max_tokens, 'results': []}

    harness = oddly_server.start(server, a.out, a.monitor_log, model.get('env'))
    try:
        if not oddly_server.wait_ready(a.port, harness, 300):
            print('server did not start')
            return 2
        reqs = requests_for(a.long_bytes)
        for rid, text in (reqs[::-1] if a.reverse else reqs):
            body = {'messages': [{'role': 'user', 'content': text}], 'max_tokens': a.max_tokens,
                    'seed': a.seed, 'stream': False, 'cache_prompt': False, **sampling}
            t0 = time.time()
            r = oddly_server.request(a.port, '/v1/chat/completions', body, timeout=900)
            t = r.get('timings', {})
            row = {'id': rid, 'wall_s': round(time.time() - t0, 2), 'prompt_n': t.get('prompt_n'),
                   'prompt_per_second': t.get('prompt_per_second'), 'predicted_n': t.get('predicted_n'),
                   'predicted_per_second': t.get('predicted_per_second'), 'draft_n': t.get('draft_n'),
                   'draft_n_accepted': t.get('draft_n_accepted'),
                   'finish_reason': r['choices'][0].get('finish_reason'),
                   'text': r['choices'][0]['message'].get('content', ''),
                   'reasoning': r['choices'][0]['message'].get('reasoning_content', '')}
            run['results'].append(row)
            print(f"{rid}: {row['predicted_n']} tokens at {row['predicted_per_second']:.1f}/s, "
                  f"draft {row['draft_n']}/{row['draft_n_accepted']}", flush=True)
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
