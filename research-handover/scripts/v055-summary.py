#!/usr/bin/env python3
"""Summarise the v0.5.5 Mellum settings sweep: one row per run with speeds, card peak and exit code."""
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

out = Path(sys.argv[1] if len(sys.argv) > 1 else 'Testing/logs/v055-mellum-settings-20261207')


def rows(log):
    res = {}
    for line in log.read_text(errors='replace').splitlines():
        if not line.startswith('{'):
            continue
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        key = f"pp{d['n_prompt']}" if d['n_gen'] == 0 else f"tg{d['n_gen']}"
        res[key] = (d['avg_ts'], d['stddev_ts'])
    return res


alt = defaultdict(lambda: defaultdict(list))
print(f"{'run':28} {'rc':>3} {'peak MiB':>9}  speeds (tokens/s, +/- spread within the session)")
for summ in sorted(out.glob('*-summary.json')):
    prefix = summ.name[:-len('-summary.json')]
    s = json.loads(summ.read_text())
    speeds = rows(out / f'{prefix}.log')
    text = '  '.join(f'{k} {v[0]:.1f} +/- {v[1]:.1f}' for k, v in speeds.items())
    print(f"{prefix:28} {s.get('exit_code', '?'):>3} {s.get('vram_resident_peak_mib') or 0:>9.0f}  {text}")
    if prefix.startswith('alt'):
        group = prefix.split('-')[0] + '-' + prefix.split('-')[-1]
        for k, v in speeds.items():
            alt[group][k].append(v[0])

if alt:
    print('\nAlternating sessions (mean +/- standard deviation over sessions):')
    for group in sorted(alt):
        print(f'  {group:20}', '  '.join(
            f'{k} {statistics.fmean(v):.1f} +/- {statistics.stdev(v) if len(v) > 1 else 0:.1f} (n={len(v)})'
            for k, v in alt[group].items()))
