#!/usr/bin/env python3
"""Summarise a v0.4.2 sweep directory into JSON and a Markdown table."""
import json
import re
import sys
from pathlib import Path

d = Path(sys.argv[1])
rows = []
for s in sorted(d.glob('*-summary.json')):
    prefix = s.name[:-len('-summary.json')]
    m = re.match(r'kv-(\w+)-d(\d+)', prefix)
    if not m:
        continue
    summ = json.loads(s.read_text())
    log = (d / f'{prefix}.log').read_text(errors='replace')
    kv = sum(float(x) for x in re.findall(r'SYCL0 KV buffer size =\s+([\d.]+) MiB', log))
    rs = sum(float(x) for x in re.findall(r'SYCL0 RS buffer size =\s+([\d.]+) MiB', log))
    comp = [float(x) for x in re.findall(r'sched_reserve:\s+SYCL0 compute buffer size =\s+([\d.]+) MiB', log)]
    model = re.search(r'SYCL0 model buffer size =\s+([\d.]+) MiB', log)
    results = {}
    for line in log.splitlines():
        if line.startswith('{"build_commit"'):
            r = json.loads(line)
            key = 'pp' if r['n_gen'] == 0 else 'tg'
            results[key] = round(r['avg_ts'], 2)
    oom = bool(re.search(r'out of memory|failed to allocate|UR_RESULT_ERROR_OUT_OF', log, re.I))
    rows.append({'kv_type': m.group(1), 'depth': int(m.group(2)), 'exit_code': summ['exit_code'], 'oom_text': oom,
                 'model_mib': float(model.group(1)) if model else None,
                 'kv_mib_per_context': round(kv / max(1, log.count('KV buffer size') // 2 or 1), 2) if kv else None,
                 'kv_mib_max_context': None, 'rs_mib': rs or None,
                 'compute_mib_max': max(comp) if comp else None,
                 'vram_peak_mib': summ['vram_resident_peak_mib'], 'rss_peak_mib': summ['rss_peak_mib'], 'rss_anon_peak_mib': summ.get('rss_anon_peak_mib'),
                 'ccs_busy_median': (summ['ccs_busy_percent'] or {}).get('median'),
                 'pp512_ts': results.get('pp'), 'tg32_ts': results.get('tg'),
                 'kernel_reset_lines': len(summ['kernel_reset_lines'])})
    kvs = [float(x) for x in re.findall(r'SYCL0 KV buffer size =\s+([\d.]+) MiB', log)]
    if kvs:
        # each context allocates a full and a SWA cache; report the largest pair
        pairs = [kvs[i] + kvs[i + 1] for i in range(0, len(kvs) - 1, 2)]
        rows[-1]['kv_mib_max_context'] = max(pairs) if pairs else max(kvs)
    rows[-1].pop('kv_mib_per_context')
rows.sort(key=lambda r: (r['kv_type'], r['depth']))
(d / 'summary.json').write_text(json.dumps(rows, indent=1) + '\n')
cols = ['kv_type', 'depth', 'exit_code', 'kv_mib_max_context', 'compute_mib_max', 'vram_peak_mib', 'rss_anon_peak_mib',
        'ccs_busy_median', 'pp512_ts', 'tg32_ts', 'kernel_reset_lines']
print('| ' + ' | '.join(cols) + ' |')
print('|' + '---|' * len(cols))
for r in rows:
    print('| ' + ' | '.join(str(r[c]) for c in cols) + ' |')
