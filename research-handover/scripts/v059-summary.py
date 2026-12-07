#!/usr/bin/env python3
"""Summarise the v0.5.9 Inkling re-check: backend test totals, graph splits, KL against the CPU-only
reference, and the eight alternating timing sessions (release build 0 against current build 1)."""
import json
import re
import statistics
import sys
from pathlib import Path


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else 'Testing/logs/v059-inkling-recheck-20261207')
    for f in sorted(d.glob('A-ops-*.log')):
        m = re.findall(r'(\d+)/(\d+) tests passed', f.read_text())
        print(f"{f.stem}: {', '.join('/'.join(x) for x in m) or '?'}")
    for f in sorted(d.glob('B-dispatch-*.log')):
        splits = re.findall(r'splits = (\d+)', f.read_text())
        print(f"{f.stem}: graph splits {sorted(set(splits))}")
    for f in sorted(list(d.glob('C-kl-*.log')) + list(d.glob('E-kl-*.log'))):
        t = f.read_text()
        get = lambda pat: (re.search(pat, t) or [None, '?'])[1]
        print(f"{f.stem}: mean KL {get(r'Mean\s+KLD:\s+([-\d.]+)')}, max {get(r'Maximum KLD:\s+([-\d.]+)')}, "
              f"RMS dp {get(r'RMS .p\s*:\s+([-\d.]+)')}%, top {get(r'Same top p:\s+([-\d.]+)')}%, "
              f"PPL ratio {get(r'Mean PPL\(Q\)/PPL\(base\)\s*:\s+([-\d.]+)')}")
    runs = {}
    for f in sorted(d.glob('D-perf-s*-build*.log')):
        b = f.stem[-1]
        for line in f.read_text().splitlines():
            if line.startswith('{'):
                r = json.loads(line)
                key = f"PP{r['n_prompt']}" if r['n_prompt'] else f"TG{r['n_gen']}"
                runs.setdefault(key, {}).setdefault(b, []).append(r['avg_ts'])
    for key, sides in runs.items():
        line = []
        for b in ('0', '1'):
            v = sides.get(b, [])
            if v:
                line.append(f"build{b} {statistics.mean(v):.2f} +/- {statistics.stdev(v) if len(v) > 1 else 0:.2f} "
                            f"(n={len(v)}, {min(v):.1f}-{max(v):.1f})")
        if len(sides) == 2:
            line.append(f"change {100 * (statistics.mean(sides['1']) / statistics.mean(sides['0']) - 1):+.1f}%")
        print(f"{key}: " + '; '.join(line))
    for f in sorted(d.glob('*-summary.json')):
        s = json.loads(f.read_text())
        if s.get('exit_code') or s.get('kernel_reset_lines'):
            print(f"PROBLEM {f.name}: exit {s.get('exit_code')}, reset {s.get('kernel_reset_lines')}")


if __name__ == '__main__':
    main()
