#!/usr/bin/env python3
"""Summarise the v0.4.1 indexed bias campaign directory: dispatch, KL and timing."""
import json
import re
import statistics
import sys
from pathlib import Path

d = Path(sys.argv[1])
out = {'dispatch': {}, 'numerical': {}, 'timing': {}}

for g in (0, 1):
    p = d / f'dispatch-bias{g}.log'
    if p.exists():
        t = p.read_text(errors='replace')
        fa = re.findall(r'\(FLASH_ATTN\):\s+\S+ \(\s*[^)]*\) \[\s*(\S+)', t)
        splits = [int(x) for x in re.findall(r'## SPLIT #(\d+):', t)]
        out['dispatch'][f'bias{g}'] = {'fa_nodes': len(fa), 'fa_backends': {b: fa.count(b) for b in set(fa)},
                                       'max_split_index': max(splits) if splits else None}

pat = {'mean_kld': r'Mean +KLD:\s+([-\d.]+)', 'max_kld': r'Maximum KLD:\s+([-\d.]+)',
       'rms_dp_percent': r'RMS Δp\s+:\s+([-\d.]+)', 'same_top_percent': r'Same top p:\s+([-\d.]+)',
       'ppl_ratio': r'Mean PPL\(Q\)/PPL\(base\)\s+:\s+([-\d.]+)'}
for p in sorted(d.glob('kl-*.log')):
    t = p.read_text(errors='replace')
    out['numerical'][p.stem] = {k: (float(m.group(1)) if (m := re.search(v, t)) else None) for k, v in pat.items()}

rows = {}
for p in sorted(d.glob('perf-s*-bias*.log'), key=lambda x: int(re.search(r'perf-s(\d+)', x.name).group(1))):
    m = re.match(r'perf-s(\d+)-bias(\d)', p.stem)
    s, g = int(m.group(1)), int(m.group(2))
    for line in p.read_text(errors='replace').splitlines():
        if line.startswith('{"build_commit"'):
            r = json.loads(line)
            key = f"{'pp' if r['n_gen'] == 0 else 'tg'}{r['n_prompt'] or r['n_gen']}@d{r['n_depth']}"
            rows.setdefault(key, {}).setdefault(g, []).append((s, r['avg_ts']))
for key, by in rows.items():
    off = [v for _, v in by.get(0, [])]
    on = [v for _, v in by.get(1, [])]
    entry = {'off_sessions': [round(v, 3) for v in off], 'on_sessions': [round(v, 3) for v in on]}
    if off and on:
        entry['off_mean'] = round(statistics.fmean(off), 3)
        entry['on_mean'] = round(statistics.fmean(on), 3)
        entry['off_sd'] = round(statistics.stdev(off), 3) if len(off) > 1 else None
        entry['on_sd'] = round(statistics.stdev(on), 3) if len(on) > 1 else None
        entry['change_percent'] = round(100 * (entry['on_mean'] / entry['off_mean'] - 1), 2)
        entry['all_on_gt_all_off'] = min(on) > max(off)
    out['timing'][key] = entry

(d / 'summary.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps(out, indent=1))
