#!/usr/bin/env python3
"""Summarise the v0.5.4 Mellum long-context batch: KL runs, compare runs, depth sweep and alternating sessions."""
import json
import math
import re
import statistics
import sys
from pathlib import Path

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else 'Testing/logs/v054-mellum-long-20261204')
KL = {'mean_kl': r'Mean\s+KLD:\s+([\d.]+)', 'max_kl': r'Maximum KLD:\s+([\d.]+)', 'rms_dp': r'RMS .p\s*:\s+([\d.]+)',
      'top': r'Same top p:\s+([\d.]+)', 'ppl_ratio': r'Mean PPL\(Q\)/PPL\(base\)\s*:\s+([\d.]+)'}


def summary(prefix):
    p = OUT / f'{prefix}-summary.json'
    return json.loads(p.read_text()) if p.exists() else None


def kl_runs():
    print('## KL against CPU-only references')
    for log in sorted(OUT.glob('kl-*.log')):
        text = log.read_text(errors='replace')
        vals = {k: (m.group(1) if (m := re.search(rx, text)) else '-') for k, rx in KL.items()}
        s = summary(log.stem) or {}
        print(f"{log.stem:16} rc={s.get('exit_code')} " + ' '.join(f'{k}={v}' for k, v in vals.items())
              + f" vram_peak={s.get('vram_resident_peak_mib')}")


def tokens(run):
    return [(p['id'], p['top_logprobs']) for p in run['completion_probabilities']]


def compare():
    print('\n## Compare runs (greedy, 100 tokens)')
    d = OUT / 'compare'
    runs = {p.stem: json.loads(p.read_text()) for p in sorted(d.glob('*.json'))} if d.exists() else {}
    for name, r in runs.items():
        t = r['timings']
        s = json.loads((d / name / 'server-summary.json').read_text())
        print(f"{name:16} prompt={t['prompt_n']} read={t['prompt_per_second']:.1f} tok/s "
              f"write={t['predicted_per_second']:.1f} tok/s vram_peak={s.get('vram_resident_peak_mib')} MiB "
              f"rss_anon_peak={s.get('rss_anon_peak_mib')} MiB wall={r['wall_seconds']} s")
        print(f"   text: {r['content'][:160]!r}")
    for ref_name in [n for n in runs if n.startswith('cpu-')]:
        ref = tokens(runs[ref_name])
        size = ref_name.split('-')[1]
        for name in [n for n in runs if n.startswith(f'gpu-{size}-')]:
            got = tokens(runs[name])
            same = next((i for i, (a, b) in enumerate(zip(ref, got)) if a[0] != b[0]), min(len(ref), len(got)))
            dp = []
            for (_, rt), (_, gt) in zip(ref[:same], got[:same]):
                dp.append(abs(math.exp(rt[0]['logprob']) - math.exp(gt[0]['logprob'])))
            line = f"{name} vs {ref_name}: first {same} of {len(ref)} tokens identical"
            if dp:
                line += f", top-token probability difference mean {statistics.mean(dp):.4f} max {max(dp):.4f}"
            if same < len(ref):
                rt = ref[same][1]
                gap = math.exp(rt[0]['logprob']) - math.exp(rt[1]['logprob'])
                line += (f"; at token {same} the processor picked {rt[0]['token']!r} ({math.exp(rt[0]['logprob']):.3f})"
                         f" over {rt[1]['token']!r} ({math.exp(rt[1]['logprob']):.3f}), gap {gap:.3f};"
                         f" the card picked {got[same][1][0]['token']!r}")
            print(line)


def bench(prefix):
    rows = []
    log = OUT / f'{prefix}.log'
    for line in log.read_text(errors='replace').splitlines() if log.exists() else []:
        if line.startswith('{'):
            rows.append(json.loads(line))
    return rows


def depth():
    print('\n## Depth sweep (one session each)')
    for kv in ('f16', 'q8_0'):
        for d in (0, 16384, 32768, 65536, 130528):
            prefix = f'depth-{kv}-d{d}'
            s = summary(prefix)
            if not s:
                continue
            res = {('pp' if r['n_prompt'] else 'tg'): r['avg_ts'] for r in bench(prefix)}
            print(f"kv={kv:5} depth={d:6} rc={s['exit_code']} PP512={res.get('pp', '-')} TG32={res.get('tg', '-')} "
                  f"vram_peak={s.get('vram_resident_peak_mib')} MiB rss_anon_peak={s.get('rss_anon_peak_mib')} MiB")


def alternating():
    print('\n## 64K depth, alternating sessions')
    by = {}
    for s in range(1, 9):
        for kv in ('f16', 'q8_0'):
            for r in bench(f'alt64k-s{s}-{kv}'):
                key = (kv, 'pp512' if r['n_prompt'] else 'tg128')
                by.setdefault(key, []).append(r['avg_ts'])
                print(f"s{s} {kv:5} {key[1]} {r['avg_ts']:.2f}")
    for key, v in sorted(by.items()):
        sd = statistics.stdev(v) if len(v) > 1 else 0
        print(f"{key[0]:5} {key[1]}: {statistics.mean(v):.2f} +/- {sd:.2f} over {len(v)} sessions")


if __name__ == '__main__':
    kl_runs()
    compare()
    depth()
    alternating()
