#!/usr/bin/env python3
"""Summarise Testing/logs/overnight-20261208 (8 Dec 2026): per model speed (F32/F16, mean of sessions),
accuracy against the CPU-only reference, split sweep, context fit, failures and skips. Prints Markdown."""
import json
import re
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'Testing' / 'logs' / 'overnight-20261208'
KL = {'kld': r'^Mean    KLD:\s+(\S+)', 'max': r'^Maximum KLD:\s+(\S+)', 'rms': r'^RMS Δp\s+:\s+(\S+)',
      'top': r'^Same top p:\s+(\S+)', 'ppl': r'^Mean PPL\(Q\)/PPL\(base\)\s+:\s+(\S+)'}


def summary(p):
    try:
        return json.loads(p.read_text())
    except Exception:
        return None


def bench_rows(log):
    rows = []
    for line in log.read_text(errors='replace').splitlines():
        if line.startswith('{"build_commit'):
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return rows


def kl(log):
    out, text = {}, log.read_text(errors='replace')
    for k, rx in KL.items():
        m = re.search(rx, text, re.M)
        out[k] = m.group(1) if m else '-'
    return out


def status(prefix):
    s = summary(prefix.parent / f'{prefix.name}-summary.json')
    if s is None:
        return 'not run'
    resets = len(s.get('kernel_reset_lines') or [])
    return f"exit {s.get('exit_code')}" + (' RESET' if resets else '')


def last_error(log):
    lines = [l for l in log.read_text(errors='replace').splitlines()
             if re.search(r'error|failed|abort|out of memory|unknown model|exception', l, re.I)]
    return lines[-1][:160] if lines else ''


def model(d):
    print(f'\n### {d.name}\n')
    if (d / 'no-reference.txt').exists():
        print('- No accuracy check: ' + (d / 'no-reference.txt').read_text().strip())
    # speed
    perf = {}
    for log in sorted(d.glob('perf-s*-F*.log')):
        prec = log.stem.split('-')[-1]
        for r in bench_rows(log):
            key = (prec, f"PP{r['n_prompt']}" if r['n_prompt'] else f"TG{r['n_gen']}")
            perf.setdefault(key, []).append(r['avg_ts'])
    if perf:
        tests = sorted({k[1] for k in perf}, key=lambda t: (t[:2], int(t[2:])))
        for prec in ('F32', 'F16'):
            vals = [f"{t} {st.mean(perf[(prec, t)]):.1f}" for t in tests if (prec, t) in perf]
            if vals:
                print(f'- Speed {prec} (tokens/s, mean of sessions): ' + ', '.join(vals))
    # split sweep
    for log in sorted(d.glob('split-ncmoe*-F*.log'), key=lambda p: (p.stem.split('-')[-1], int(re.search(r'ncmoe(\d+)', p.stem).group(1)))):
        s = summary(d / f'{log.stem}-summary.json') or {}
        rows = bench_rows(log)
        vals = ', '.join(f"{'PP' + str(r['n_prompt']) if r['n_prompt'] else 'TG' + str(r['n_gen'])} {r['avg_ts']:.1f}" for r in rows)
        print(f"- Split {log.stem.replace('split-', '')}: {vals or 'no result'}; card peak {s.get('vram_resident_peak_mib', '-')} MiB; {status(d / log.stem)}"
              + ('' if rows else f'; {last_error(log)}'))
    # accuracy
    for log in sorted(d.glob('kl-*.log')):
        k = kl(log)
        print(f"- Accuracy {log.stem}: mean KL {k['kld']}, max {k['max']}, RMS {k['rms']}%, top {k['top']}%, PPL ratio {k['ppl']}; {status(d / log.stem)}")
    # fit
    fits = []
    for log in sorted(d.glob('fit-*.log'), key=lambda p: (p.stem.split('-')[1], int(p.stem.split('-d')[-1]))):
        s = summary(d / f'{log.stem}-summary.json') or {}
        rows = bench_rows(log)
        tg = next((r['avg_ts'] for r in rows if r['n_gen']), None)
        fits.append(f"{log.stem.replace('fit-', '')} {s.get('vram_resident_peak_mib', '-')} MiB"
                    + (f' TG {tg:.1f}' if tg else ' (no result)') + ('' if s.get('exit_code') == 0 else f' [{status(d / log.stem)}]'))
    if fits:
        print('- Fit: ' + '; '.join(fits))
    # dispatch
    for log in (d / 'dispatch-p512.log',):
        if log.exists():
            m = re.findall(r'splits = (\d+)', log.read_text(errors='replace'))
            print(f"- Graph splits (prompt): {m[-1] if m else '-'}; {status(d / 'dispatch-p512')}"
                  + ('' if m else f'; {last_error(log)}'))
    if (d / 'skipped.txt').exists():
        for l in sorted(set((d / 'skipped.txt').read_text().splitlines())):
            print(f'- Guard: {l}')
    # helper sessions
    for r in sorted(d.glob('*/results.json')):
        j = json.loads(r.read_text())
        res = j.get('results', [])
        if res:
            tps = st.mean(x['predicted_per_second'] or 0 for x in res)
            dn = sum(x['draft_n'] or 0 for x in res)
            da = sum(x['draft_n_accepted'] or 0 for x in res)
            print(f"- Helper {r.parent.name}: {tps:.1f} tokens/s mean over {len(res)} prompts, acceptance "
                  f"{(da / dn if dn else 0):.3f}, card peak {j.get('vram_peak_mib')} MiB, server exit {j.get('server_exit')}")


def main():
    print(f'# Overnight 8 December 2026 summary ({BASE})')
    for d in sorted(p for p in BASE.iterdir() if p.is_dir() and p.name not in ('reset-0102',)):
        model(d)


if __name__ == '__main__':
    main()
