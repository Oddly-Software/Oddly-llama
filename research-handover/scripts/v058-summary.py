#!/usr/bin/env python3
"""Summarise a v0.5.8 server check run: per-conversation speed and recall, card and processor memory over
time (start, each quarter, end), speed drift (probe before/after, first against last conversation at
similar context), cut-off and repetitive answers."""
import json
import statistics
import sys
from datetime import datetime
from pathlib import Path


def jl(path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def main():
    d = Path(sys.argv[1])
    turns = jl(d / 'turns.jsonl')
    res = json.loads((d / 'results.json').read_text())
    gpu, cpu = jl(d / 'server-gpu.jsonl'), jl(d / 'server-cpu.jsonl')

    print(f"elapsed {res.get('elapsed_minutes')} min, server exit {res.get('server_exit')}, "
          f"card peak {res.get('vram_peak_mib')} MiB, processor RSS peak {res.get('rss_peak_mib')} MiB")
    for c in res['conversations']:
        rows = [t for t in turns if t['conv'] == c['conv'] and t['kind'] != 'probe']
        tg = [t['predicted_per_second'] for t in rows if t['kind'] == 'paste']
        pp = [t['prompt_per_second'] for t in rows if t['kind'] == 'paste']
        acc = sum(t['draft_n_accepted'] or 0 for t in rows) / max(1, sum(t['draft_n'] or 0 for t in rows))
        print(f"conv {c['conv']}: {c['turns']} turns, max context {c['max_context']}, recall "
              f"{'OK' if c['recall_ok'] else 'MISSED'}, paste-turn answer {statistics.mean(tg):.1f}/s "
              f"({min(tg):.1f}-{max(tg):.1f}), reading {statistics.mean(pp):.0f}/s, acceptance {acc:.3f}")

    real = [t for t in turns if t['kind'] != 'probe']
    print(f"answers cut off at the token limit: {sum(t['finish_reason'] == 'length' for t in real)}/{len(real)}; "
          f"repetitive: {sum(t['repetitive'] for t in real)}")
    for k in ('probe_before', 'probe_after'):
        p = res[k]
        print(f"{k}: {p['predicted_n']} tokens at {p['predicted_per_second']:.1f}/s")

    # speed at similar context: paste turns bucketed by context, first vs last conversation
    convs = [c['conv'] for c in res['conversations']]
    if len(convs) > 1:
        for lo in range(0, 60000, 15000):
            def at(cv):
                v = [t['predicted_per_second'] for t in real
                     if t['conv'] == cv and t['kind'] == 'paste' and lo <= t['context_tokens'] < lo + 15000]
                return f"{statistics.mean(v):.1f}" if v else '-'
            print(f"context {lo // 1000}-{(lo + 15000) // 1000}K answer speed: conv {convs[0]} {at(convs[0])}, "
                  f"conv {convs[-1]} {at(convs[-1])}")

    # memory over time
    def ts(r):
        return datetime.fromisoformat(r['timestamp_utc']).timestamp()
    g = [(ts(r), r['process_vram_resident_bytes'] / 2**20) for r in gpu if r.get('process_vram_resident_bytes')]
    c = [(ts(r), r['rss_bytes'] / 2**20) for r in cpu if r.get('rss_bytes')]
    t0 = g[0][0]
    span = g[-1][0] - t0
    print('memory over time (MiB): minute, card, processor RSS')
    for q in range(5):
        tq = t0 + span * q / 4
        gv = min(g, key=lambda x: abs(x[0] - tq))[1]
        cv = min(c, key=lambda x: abs(x[0] - tq))[1]
        print(f"  {(tq - t0) / 60:5.1f}  {gv:8.0f}  {cv:8.0f}")
    print(f"card min/max after load: {min(v for _, v in g[5:]):.0f} / {max(v for _, v in g):.0f}; "
          f"RSS min/max after load: {min(v for _, v in c[5:]):.0f} / {max(v for _, v in c):.0f}")


if __name__ == '__main__':
    main()
