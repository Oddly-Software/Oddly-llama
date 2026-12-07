#!/usr/bin/env python3
"""Mellum 2.1 v0.5.8 real-use server check (7 Dec 2026).

Starts llama-server through `serve.sh mellum` (the owner's own launcher) under the kernel monitor wrapper,
then holds long coding conversations with prompt caching on, as a chat client would: each one pastes
code from the v0.5.4 corpus, asks questions about it, and grows towards the 64K window; near the end it
asks for a codename given in the first message (a recall check). New conversations start until the time
budget is spent. A short fixed greedy probe runs before and after, to compare answer speed.

Writes turns.jsonl (one row per request, written as it goes) and results.json; the wrapper writes the
2-second card and processor memory samples (server-gpu.jsonl, server-cpu.jsonl) and server-summary.json.
"""
import argparse
import json
import os
import random
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'benches' / 'oddly-bench'))
import oddly_server  # noqa: E402

CORPUS = ROOT / 'Testing' / 'validation' / 'v054-long' / 'corpus.txt'
SERVE = ROOT / 'research-handover' / 'scripts' / 'serve.sh'
PROBE = 'Write a Python function that returns the n-th Fibonacci number iteratively, with a short docstring.'
ASKS = [
    'Explain what the code above does, in a few short paragraphs.',
    'Find the three most likely bugs or risky spots in the code above and suggest a fix for each.',
    'Pick one function from the code above and write unit tests for it (any C++ test framework).',
    'Suggest how to make the slowest-looking part of the code above faster, with a code sketch.',
    'Rewrite one of the longer functions above to be easier to read, keeping its behaviour.',
]
FOLLOWUPS = [
    'Thanks. Now summarise in a short list what we have looked at so far in this conversation.',
    'Write a small Python script that counts the lines, functions and comments in a C++ file.',
    'Could you make your previous answer shorter and keep only the most important point?',
]


def repetitive(text):
    """True when the answer is mostly a repeating loop (few distinct 8-word runs)."""
    w = text.split()
    if len(w) < 200:
        return False
    runs = [' '.join(w[i:i + 8]) for i in range(len(w) - 7)]
    return len(set(runs)) / len(runs) < 0.5


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--monitor-log', type=Path, required=True)
    p.add_argument('--minutes', type=float, default=40)
    p.add_argument('--port', type=int, default=8093)
    p.add_argument('--chunk-bytes', type=int, default=16000, help='code pasted per turn (about 4-5K tokens)')
    p.add_argument('--fill-tokens', type=int, default=54000, help='start the recall turn above this prompt size')
    p.add_argument('--max-tokens', type=int, default=1536)
    p.add_argument('--seed', type=int, default=20261207)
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

    corpus = CORPUS.read_bytes().decode('utf-8', errors='ignore')
    rng = random.Random(a.seed)
    server = ['bash', str(SERVE), 'mellum', '--port', str(a.port)]
    run = {'started': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'commit': oddly_server.git_commit(),
           'server_cmd': server, 'minutes': a.minutes, 'max_tokens': a.max_tokens, 'conversations': []}
    log = (a.out / 'turns.jsonl').open('w')

    def send(messages, conv, turn, kind, extra=None):
        body = {'messages': messages, 'max_tokens': a.max_tokens, 'seed': a.seed, 'stream': False,
                **(extra or {})}
        t0 = time.time()
        r = oddly_server.request(a.port, '/v1/chat/completions', body, timeout=1200)
        t = r.get('timings', {})
        text = r['choices'][0]['message'].get('content') or ''
        row = {'conv': conv, 'turn': turn, 'kind': kind, 'at_s': round(t0 - start, 1),
               'wall_s': round(time.time() - t0, 2), 'cache_n': t.get('cache_n'), 'prompt_n': t.get('prompt_n'),
               'prompt_per_second': t.get('prompt_per_second'), 'predicted_n': t.get('predicted_n'),
               'predicted_per_second': t.get('predicted_per_second'), 'draft_n': t.get('draft_n'),
               'draft_n_accepted': t.get('draft_n_accepted'), 'finish_reason': r['choices'][0].get('finish_reason'),
               'context_tokens': (t.get('cache_n') or 0) + (t.get('prompt_n') or 0) + (t.get('predicted_n') or 0),
               'repetitive': repetitive(text), 'text': text}
        log.write(json.dumps(row) + '\n')
        log.flush()
        print(f"c{conv} t{turn} {kind}: ctx {row['context_tokens']}, read {row['prompt_n']} at "
              f"{row['prompt_per_second'] or 0:.0f}/s, {row['predicted_n']} out at "
              f"{row['predicted_per_second'] or 0:.1f}/s, draft {row['draft_n_accepted']}/{row['draft_n']}"
              f"{' REPETITIVE' if row['repetitive'] else ''}", flush=True)
        return row

    harness = oddly_server.start(server, a.out, a.monitor_log)
    start = time.time()
    try:
        if not oddly_server.wait_ready(a.port, harness, 300):
            print('server did not start')
            return 2
        # record the binary actually running: serve.sh takes BIN from runtime-env.sh
        for pid in oddly_server.children(harness.pid):
            if Path(f'/proc/{pid}/comm').read_text().strip() == 'llama-server':
                exe = os.readlink(f'/proc/{pid}/exe')
                run['server_exe'] = exe
                run['libggml_sycl'] = os.path.realpath(Path(exe).parent / 'libggml-sycl.so')
                print(f'server binary: {exe}', flush=True)
        greedy = {'temperature': 0, 'cache_prompt': False}
        run['probe_before'] = send([{'role': 'user', 'content': PROBE}], 0, 0, 'probe', greedy)
        start = time.time()
        pos, conv = 0, 0
        while time.time() - start < a.minutes * 60:
            conv += 1
            code = f'{rng.choice(["HERON", "WOMBAT", "QUOLL", "GALAH", "NUMBAT"])}-{rng.randint(10, 99)}'
            msgs, turn, ctx, rows = [], 0, 0, []
            while True:
                turn += 1
                over = time.time() - start >= a.minutes * 60
                if turn > 1 and (ctx > a.fill_tokens or over):
                    msgs.append({'role': 'user', 'content': 'Quick check: what is the project codename I gave you '
                                 'in my very first message of this conversation? Reply with just the codename.'})
                    row = send(msgs, conv, turn, 'recall')
                    row['recall_ok'] = code.lower() in row['text'].lower()
                    rows.append(row)
                    print(f'c{conv} recall {"OK" if row["recall_ok"] else "MISSED"} ({code})', flush=True)
                    break
                if turn % 3 == 0:
                    ask, kind = FOLLOWUPS[(turn // 3 - 1) % len(FOLLOWUPS)], 'followup'
                else:
                    if pos + a.chunk_bytes > len(corpus):
                        pos = 0
                    chunk, pos = corpus[pos:pos + a.chunk_bytes], pos + a.chunk_bytes
                    ask = f'Here is the next part of the code:\n\n```cpp\n{chunk}\n```\n\n{rng.choice(ASKS)}'
                    kind = 'paste'
                    if turn == 1:
                        ask = (f'I am working on a C++ project with the codename {code}. I will paste parts of '
                               f'its code and ask you about them.\n\n' + ask)
                msgs.append({'role': 'user', 'content': ask})
                row = send(msgs, conv, turn, kind)
                rows.append(row)
                msgs.append({'role': 'assistant', 'content': row['text']})
                ctx = row['context_tokens']
            run['conversations'].append({'conv': conv, 'codename': code, 'turns': len(rows),
                                         'max_context': max(r['context_tokens'] for r in rows),
                                         'recall_ok': rows[-1].get('recall_ok')})
        run['probe_after'] = send([{'role': 'user', 'content': PROBE}], 0, 0, 'probe', greedy)
    finally:
        log.close()
        oddly_server.stop(harness)
    run['elapsed_minutes'] = round((time.time() - start) / 60, 1)
    if harness.returncode in (3, 4):
        print('STOP: kernel reset signature or monitor lost')
        return harness.returncode
    summary = a.out / 'server-summary.json'
    if summary.exists():
        s = json.loads(summary.read_text())
        run['server_exit'] = s.get('exit_code')
        run['vram_peak_mib'] = s.get('vram_resident_peak_mib')
        run['rss_peak_mib'] = s.get('rss_peak_mib')
    (a.out / 'results.json').write_text(json.dumps(run, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
