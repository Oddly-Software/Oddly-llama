#!/usr/bin/env python3
"""Summarise the Mellum MTP draft test sessions (v055-mellum-mtp.sh).
Usage: v055-mtp-summary.py <log dir> [reference session, default screen-off]
Per session: answer speed (all answer tokens over all answer time; the long request separately), draft
acceptance, card peak, and for greedy sessions how many answers match the reference word for word and the
mean share of each answer that matches before the first difference.
"""
import json
import statistics
import sys
from pathlib import Path


def load(d):
    f = d / 'results.json'
    return json.loads(f.read_text()) if f.exists() else None


def speed(rows):
    n = sum(r['predicted_n'] for r in rows)
    ms = sum(r['predicted_n'] / r['predicted_per_second'] * 1000 for r in rows if r['predicted_per_second'])
    return n / ms * 1000 if ms else 0.0


def full(r):
    # thinking models (Gemma 4) can spend every answer token on the reasoning text, leaving text empty
    return (r.get('reasoning') or '') + r['text']


def prefix_share(a, b):
    n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return 1.0 if a == b else n / max(len(a), len(b), 1)


def main():
    root = Path(sys.argv[1])
    ref = load(root / (sys.argv[2] if len(sys.argv) > 2 else 'screen-off'))
    reftext = {r['id']: full(r) for r in ref['results']} if ref else {}
    groups = {}
    print(f"{'session':22} {'tok/s':>7} {'long':>7} {'accept':>7} {'card MiB':>9} {'same':>5} {'prefix':>7}")
    for d in sorted(p for p in root.iterdir() if p.is_dir() and p.name != 'interrupted-attempts'):
        run = load(d)
        if not run:
            print(f'{d.name:22} (not finished)')
            continue
        short = [r for r in run['results'] if r['id'] != 'long-review']
        long_ = [r for r in run['results'] if r['id'] == 'long-review']
        dn = sum(r['draft_n'] or 0 for r in run['results'])
        da = sum(r['draft_n_accepted'] or 0 for r in run['results'])
        same, shares = '', ''
        if reftext and run['sampling'].get('temperature') == 0:
            pairs = [(full(r), reftext[r['id']]) for r in short if r['id'] in reftext]
            same = f"{sum(a == b for a, b in pairs)}/{len(pairs)}"
            shares = f"{statistics.mean(prefix_share(a, b) for a, b in pairs):.2f}"
        s = speed(short)
        ls = f"{speed(long_):.1f}" if long_ else ''
        acc = f"{da / dn:.3f}" if dn else ''
        print(f"{d.name:22} {s:7.1f} {ls:>7} {acc:>7} {run.get('vram_peak_mib') or '':>9} {same:>5} {shares:>7}")
        kind = d.name.rsplit('-', 1)[-1] if d.name.startswith(('alt-', 'sampled-')) else None
        if kind:
            key = (d.name.split('-')[0], kind)
            groups.setdefault(key, {'short': [], 'long': []})
            groups[key]['short'].append(s)
            if long_:
                groups[key]['long'].append(speed(long_))
    for (phase, kind), g in sorted(groups.items()):
        for k, v in g.items():
            if v:
                sd = statistics.stdev(v) if len(v) > 1 else 0.0
                print(f"{phase} {kind} {k}: {statistics.mean(v):.1f} +/- {sd:.1f} tokens/s (n={len(v)})")


if __name__ == '__main__':
    main()
