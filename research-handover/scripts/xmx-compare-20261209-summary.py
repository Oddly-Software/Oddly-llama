#!/usr/bin/env python3
"""Summarise the 9 December 2026 head-to-head (xmx-compare-20261209.sh): our fused-gemm routes against upstream's
XMX enablement 2/4 on Inkling 2 Mini. Prints backend test totals, expert route counts per trace, KL against the
CPU-only reference, and the alternating timing sessions per setting."""
import collections
import json
import re
import statistics
import sys
from pathlib import Path


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else 'Testing/logs/xmx-compare-20261209')
    for f in sorted(d.glob('A-ops-*.log')):
        m = re.findall(r'(\d+)/(\d+) tests passed', f.read_text())
        print(f"{f.stem}: {', '.join('/'.join(x) for x in m) or '?'}")
    for f in sorted(d.glob('B-trace-*.log')):
        c = collections.Counter()
        for path, typ, tokens in re.findall(r'\[mmid-path\] path=(\S+) type=(\S+) .*?tokens=(\d+)', f.read_text()):
            if int(tokens) > 1:
                c[f"{path}/{typ}"] += 1
        total = sum(c.values())
        grouped = sum(v for k, v in c.items() if k.startswith('grouped'))
        print(f"{f.stem}: prompt expert ops {total}, grouped {grouped}; " +
              ', '.join(f"{k} {v}" for k, v in sorted(c.items())))
    for f in sorted(d.glob('C-kl-*.log')):
        t = f.read_text()
        get = lambda pat: (re.search(pat, t) or [None, '?'])[1]
        print(f"{f.stem}: mean KL {get(r'Mean\s+KLD:\s+([-\d.]+)')}, max {get(r'Maximum KLD:\s+([-\d.]+)')}, "
              f"top {get(r'Same top p:\s+([-\d.]+)')}%, PPL ratio {get(r'Mean PPL\(Q\)/PPL\(base\)\s*:\s+([-\d.]+)')}")
    for step in ('D', 'E'):
        runs = {}
        for f in sorted(d.glob(f'{step}-perf-*.log')):
            b = f.stem.rsplit('-', 1)[1]
            for line in f.read_text().splitlines():
                if line.startswith('{'):
                    r = json.loads(line)
                    key = f"PP{r['n_prompt']}" if r['n_prompt'] else f"TG{r['n_gen']}"
                    runs.setdefault(key, {}).setdefault(b, []).append(r['avg_ts'])
        for key, sides in runs.items():
            parts = [f"{b} {statistics.mean(v):.2f} +/- {statistics.stdev(v) if len(v) > 1 else 0:.2f} (n={len(v)})"
                     for b, v in sorted(sides.items())]
            if 'ours' in sides and 'up' in sides:
                parts.append(f"upstream {100 * (statistics.mean(sides['up']) / statistics.mean(sides['ours']) - 1):+.1f}%")
            print(f"{step} {key}: " + '; '.join(parts))
    for f in sorted(d.glob('*-summary.json')):
        s = json.loads(f.read_text())
        if s.get('exit_code') or s.get('kernel_reset_lines'):
            print(f"PROBLEM {f.name}: exit {s.get('exit_code')}, reset {s.get('kernel_reset_lines')}")


if __name__ == '__main__':
    main()
