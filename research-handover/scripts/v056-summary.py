#!/usr/bin/env python3
"""Summarise the v0.5.6 Mellum file comparison (v056-mellum-files.sh): accuracy runs, speed sessions per file,
and the showcase sessions (answer speed, draft acceptance, card peak, answers cut off by the token limit, and
how many greedy answers match another session word for word)."""
import json
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

out = Path(sys.argv[1] if len(sys.argv) > 1 else 'Testing/logs/v056-mellum-files-20261207')
FILES = ('q4km', 'q5ks', 'q5km')
KL = {'mean KL': r'Mean +KLD:\s+([\d.]+)', 'max KL': r'Maximum KLD:\s+([\d.]+)', 'RMS dp %': r'RMS .p\s*:\s+([\d.]+)',
      'top %': r'Same top p:\s+([\d.]+)', 'PPL ratio': r'Mean PPL\(Q\)/PPL\(base\)\s*:\s+([\d.]+)',
      'PPL': r'Mean PPL\(Q\)\s*:\s+([\d.]+)'}


def summary(prefix):
    f = out / f'{prefix}-summary.json'
    return json.loads(f.read_text()) if f.exists() else None


def bench(prefix):
    res = {}
    for line in (out / f'{prefix}.log').read_text(errors='replace').splitlines():
        if line.startswith('{'):
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            res[f"pp{d['n_prompt']}" if d['n_gen'] == 0 else f"tg{d['n_gen']}"] = d['avg_ts']
    return res


print('Accuracy (c 512, all chunks):')
for prefix in sorted(p.name[:-len('-summary.json')] for p in out.glob('card-vs-*-summary.json')):
    s = summary(prefix)
    if not s:
        continue
    text = (out / f'{prefix}.log').read_text(errors='replace')
    vals = {k: (m.group(1) if (m := re.search(p, text)) else '-') for k, p in KL.items()}
    print(f"  {prefix:18} rc {s['exit_code']}  " + '  '.join(f'{k} {v}' for k, v in vals.items()))

print('\nSpeed, depth 0 (mean +/- sd over sessions, tokens/s) and 64K depth (one session):')
for f in FILES:
    per = defaultdict(list)
    peaks = []
    for p in sorted(out.glob(f'bench-s*-{f}-summary.json')):
        prefix = p.name[:-len('-summary.json')]
        for k, v in bench(prefix).items():
            per[k].append(v)
        peaks.append(summary(prefix).get('vram_resident_peak_mib') or 0)
    d0 = '  '.join(f'{k} {statistics.fmean(v):.1f} +/- {statistics.stdev(v) if len(v) > 1 else 0:.1f} (n={len(v)})'
                   for k, v in per.items())
    s64 = summary(f'd64k-{f}')
    d64 = ''
    if s64:
        d64 = '  64K: ' + '  '.join(f'{k} {v:.1f}' for k, v in bench(f'd64k-{f}').items()) + \
              f"  peak {s64.get('vram_resident_peak_mib') or 0:.0f} MiB rc {s64['exit_code']}"
    print(f'  {f}: {d0}  (peak {max(peaks, default=0):.0f} MiB){d64}')


alt = defaultdict(lambda: defaultdict(list))
for p in sorted(out.glob('q51alt-*-summary.json')):
    prefix = p.name[:-len('-summary.json')]
    _, _, f, sw = prefix.split('-')
    for k, v in bench(prefix).items():
        alt[f'{f} Q5_1 route {sw[2:]}'][k].append(v)
if alt:
    print('\nQ5_1 route off (0) and on (1), alternating sessions:')
    for g in sorted(alt):
        print(f'  {g:20}', '  '.join(f'{k} {statistics.fmean(v):.1f} +/- {statistics.stdev(v) if len(v) > 1 else 0:.1f} '
                                     f'(n={len(v)})' for k, v in alt[g].items()))


def speed(rows):
    n = sum(r['predicted_n'] for r in rows)
    ms = sum(r['predicted_n'] / r['predicted_per_second'] * 1000 for r in rows if r['predicted_per_second'])
    return n / ms * 1000 if ms else 0.0


print('\nShowcase sessions (greedy, 768 answer tokens):')
shows = {}
for d in sorted(out.glob('show-*')):
    r = d / 'results.json'
    if not r.exists():
        s = json.loads((d / 'server-summary.json').read_text()) if (d / 'server-summary.json').exists() else {}
        print(f"  {d.name:18} no results (server exit {s.get('exit_code', '?')}, peak "
              f"{s.get('vram_resident_peak_mib') or 0:.0f} MiB)")
        continue
    run = json.loads(r.read_text())
    rows = run['results']
    shows[d.name] = {x['id']: x['text'] for x in rows}
    dn = sum(x['draft_n'] or 0 for x in rows)
    acc = sum(x['draft_n_accepted'] or 0 for x in rows) / dn if dn else None
    cut = sum(x['finish_reason'] == 'length' for x in rows)
    print(f"  {d.name:18} {speed(rows):6.1f} tokens/s  peak {run.get('vram_peak_mib') or 0:.0f} MiB  "
          f"cut off {cut}/{len(rows)}" + (f'  acceptance {acc:.3f}' if acc is not None else ''))


def same(a, b):
    ids = shows[a].keys() & shows[b].keys()
    return sum(shows[a][i] == shows[b][i] for i in ids), len(ids)


pairs = [('show-q4km-off', 'show-q4km-off-rev')] + [(f'show-{f}-off', f'show-{f}-mtp') for f in FILES] + \
        [('show-q4km-off', f'show-{f}-off') for f in FILES[1:]]
print('\nIdentical greedy answers between sessions:')
for a, b in pairs:
    if a in shows and b in shows:
        n, t = same(a, b)
        print(f'  {a} / {b}: {n}/{t}')
