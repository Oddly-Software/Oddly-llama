#!/usr/bin/env python3
"""Review item U5: size of the log-probability differences between repeats in u5-server-repeat.py sessions.
For each session and prompt: largest top-1 log-prob difference over the tokens before the answers part, and at token 0."""
import json
import sys
from pathlib import Path

for d in sys.argv[1:]:
    runs = json.loads((Path(d) / 'runs.json').read_text())
    for pid, rs in runs.items():
        out = []
        for r in rs[1:]:
            n = next((i for i, (x, y) in enumerate(zip(rs[0], r)) if x['id'] != y['id']), min(len(rs[0]), len(r)))
            diffs = [abs(x['top'][0][1] - y['top'][0][1]) for x, y in zip(rs[0][:n], r[:n])]
            out.append(f"same for {n} tok, token0 {diffs[0] if diffs else 0:.2e}, max {max(diffs) if diffs else 0:.2e}")
        print(Path(d).name, pid, ' | '.join(out))
