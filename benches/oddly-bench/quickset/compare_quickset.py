#!/usr/bin/env python3
"""Compare a quick-set run with the model's last accepted run, and optionally accept it as the new baseline.

  compare_quickset.py <run folder>            print the comparison
  compare_quickset.py <run folder> --accept   also store this run as the model's accepted baseline (owner decision)
"""
import argparse
import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETTINGS = json.loads((HERE / 'quickset.json').read_text())['settings']


def baseline_path(model):
    return HERE / 'baselines' / f'{model}.json'


def _pct(new, old):
    return (new - old) / old * 100 if old else 0.0


def compare(run, base, slower_percent=SETTINGS['slower_flag_percent']):
    """Return {'rows': [...], 'flags': [...], 'notes': [...]}; flags are things that got worse."""
    old = {p['id']: p for p in base['problems']}
    rows, flags, notes = [], [], []
    for p in run['problems']:
        before = old.get(p['id'], {}).get('verdict', '-')
        rows.append((p['id'], p['difficulty'], before, p['verdict']))
        if before == 'pass' and p['verdict'] != 'pass':
            flags.append(f"{p['id']} ({p['difficulty']}) now fails: {p['verdict']}")
        elif before not in ('pass', '-') and p['verdict'] == 'pass':
            notes.append(f"{p['id']} ({p['difficulty']}) now passes")
    for key, label in (('gen_tps', 'answers'), ('prompt_tps', 'reading')):
        new, was = run['speed'].get(key), base['speed'].get(key)
        if new and was:
            change = _pct(new, was)
            if change < -slower_percent:
                flags.append(f'{label} are {-change:.1f}% slower ({new:.2f} against {was:.2f} tokens/s)')
            elif change > slower_percent:
                notes.append(f'{label} are {change:.1f}% faster ({new:.2f} against {was:.2f} tokens/s)')
    return {'rows': rows, 'flags': flags, 'notes': notes}


def report(run, base):
    lines = [f"Quick set, {run['model']}: {run['passed']}/{len(run['problems'])} solved"
             + (f" (accepted run: {base['passed']}/{len(base['problems'])}, {base.get('accepted', '?')})" if base else '')]
    if not base:
        lines.append('No accepted run for this model yet, so nothing to compare with.')
        return '\n'.join(lines), {'flags': [], 'notes': []}
    c = compare(run, base)
    lines.append(f"{'problem':<10} {'level':<7} {'accepted':<15} this run")
    lines += [f'{q:<10} {d:<7} {b:<15} {n}' for q, d, b, n in c['rows']]
    lines.append(f"Answer speed {run['speed']['gen_tps']:.2f} tokens/s (accepted {base['speed']['gen_tps']:.2f}), "
                 f"reading {run['speed']['prompt_tps']:.1f} (accepted {base['speed']['prompt_tps']:.1f})")
    lines.append('WORSE: ' + '; '.join(c['flags']) if c['flags'] else 'Nothing got worse.')
    if c['notes']:
        lines.append('Better: ' + '; '.join(c['notes']))
    if c['flags'] and all('now fails' in f for f in c['flags']) and len(c['flags']) == 1:
        lines.append('One problem changing can be chance (a different answer path), so re-run before blaming the tweak.')
    return '\n'.join(lines), c


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('run', type=Path)
    p.add_argument('--baseline', type=Path, help='default: baselines/<model>.json')
    p.add_argument('--accept', action='store_true', help='store this run as the accepted baseline')
    a = p.parse_args()
    run = json.loads((a.run / 'summary.json').read_text())
    path = a.baseline or baseline_path(run['model'])
    base = json.loads(path.read_text()) if path.is_file() else None
    text, _ = report(run, base)
    print(text)
    if a.accept:
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps({**run, 'accepted': date.today().isoformat(), 'run_folder': str(a.run)}, indent=2) + '\n')
        print(f'accepted as the baseline: {path}')


if __name__ == '__main__':
    main()
