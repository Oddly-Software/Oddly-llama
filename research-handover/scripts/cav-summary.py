#!/usr/bin/env python3
"""Summarise the Caveling 2 Mini check (cav-2-mini.sh): accuracy, llama-bench timing and the showcase sessions."""
import glob
import json
import re
import statistics as st
import sys
from pathlib import Path

out = Path(sys.argv[1] if len(sys.argv) > 1 else 'Testing/logs/cav-2-mini-20261208')

print('A. accuracy, card against the processor-only Caveling reference')
for mode in ('b512', 'ub1'):
    p = out / f'A-kl-{mode}.log'
    if p.exists():
        t = p.read_text()
        kl = re.search(r'Mean\s+KLD:\s+([0-9.]+)', t)
        top = re.search(r'Same top p:\s+([0-9.]+)', t)
        ppl = re.search(r'Mean PPL\(Q\)\s*:\s*([0-9.]+)', t)
        print(f'  {mode}: mean KL {kl and kl[1]}, same top {top and top[1]}%, PPL {ppl and ppl[1]}')

print('B/C. llama-bench, tokens/s (mean of sessions)')
rows = {}
for p in sorted(glob.glob(str(out / 'C-perf-s*.log'))):
    m = 'Inkling' if p.endswith('-i.log') else 'Caveling'
    for line in open(p):
        if line.startswith('{') and '"avg_ts"' in line:
            j = json.loads(line)
            key = f"pp{j['n_prompt']}" if j['n_prompt'] else f"tg{j['n_gen']}"
            rows.setdefault((m, key), []).append(j['avg_ts'])
for (m, k), v in sorted(rows.items()):
    print(f'  {m:8} {k:6} {st.mean(v):8.1f}  sessions {", ".join(f"{x:.1f}" for x in v)}')

print('D/E. showcase sessions')
for d in sorted(out.glob('[DE]-*')):
    f = d / 'results.json'
    if not f.exists():
        continue
    r = json.loads(f.read_text())
    res = r['results']
    think = sum(x['reasoning_tokens'] for x in res)
    total = sum(x['predicted_n'] or 0 for x in res)
    wall = sum(x['wall_s'] for x in res)
    cut = sum(x['finish_reason'] == 'length' for x in res)
    noans = sum(not x['text'].strip() for x in res)
    tps = st.mean(x['predicted_per_second'] for x in res)
    print(f'  {d.name:16} thinking {think:6} tokens, written {total:6}, wall {wall:7.1f} s, '
          f'speed {tps:5.1f}/s, cut off {cut}/9, empty answer {noans}/9, peak {r.get("vram_peak_mib")} MiB')
    for x in res:
        print(f'      {x["id"]:15} think {x["reasoning_tokens"]:5} answer {x["answer_tokens"]:5} '
              f'{x["wall_s"]:6.1f} s {x["finish_reason"]}')
