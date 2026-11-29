#!/usr/bin/env python3
"""Check the existing offline Oddly Llama site and optionally rebuild data.js."""
import argparse
import datetime
import json
import math
import re
import subprocess
import sys
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', type=Path)
    parser.add_argument('--rebuild', action='store_true', help='Run trusted local build.py before checking data.js')
    args = parser.parse_args()
    root = args.site.resolve()
    data = json.loads((root / 'data.json').read_text(encoding='utf-8'))
    datetime.date.fromisoformat(data['updated'])
    require(bool(data['stage'].strip()), 'Missing current stage')
    require(bool(data['models']), 'No models')
    for model in data['models']:
        require(bool(model['name'].strip()) and bool(model['runs']), 'Empty model or runs')
        for run in model['runs']:
            require(bool(run['name'].strip()) and bool(run['note'].strip()), 'Missing run name or note')
            require(all(finite(run[k]) and run[k] > 0 for k in ('pp', 'tg')), 'Invalid benchmark value')
    for key in ('before', 'after'):
        require(finite(data['memory'][key]) and 0 <= data['memory'][key] <= 100, 'Invalid weight residency')
    for key in ('host_before', 'host_after'):
        require(finite(data['memory'][key]) and data['memory'][key] >= 0, 'Invalid host weights')
    require(bool(data['milestones']), 'No milestones')
    for milestone in data['milestones']:
        require(all(isinstance(milestone[k], str) and milestone[k].strip() for k in ('version', 'title', 'text', 'status')), 'Incomplete milestone')
    entries = data['devlog']
    require(isinstance(entries, list) and bool(entries), 'Missing journal entries')
    ids = set()
    previous = ''
    for entry in entries:
        for key in ('id','date','version','title','status','summary','problem','decision','result','limitations','next'):
            require(isinstance(entry[key], str) and bool(entry[key].strip()), f'Missing devlog {key}')
        require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', entry['id']) and entry['id'] not in ids, 'Invalid or duplicate devlog ID')
        ids.add(entry['id'])
        datetime.date.fromisoformat(entry['date'])
        require(previous <= entry['date'] <= data['updated'], 'Journal dates out of order or later than snapshot')
        previous = entry['date']
        for key, minimum in [('evidence', 1), ('diagram', 2)]:
            require(isinstance(entry[key], list) and len(entry[key]) >= minimum and all(isinstance(v,str) and v.strip() for v in entry[key]), f'Invalid journal {key}')
        c = entry['interactive']
        require(c['kind'] in ('time','lookup','coverage','multiply'), 'Invalid interactive kind')
        require(all(finite(c[k]) for k in ('min','max','step','default')) and c['step'] > 0 and c['min'] <= c['default'] <= c['max'] and c['max'] > c['min'], 'Invalid slider bounds')
        require(all(c[k].strip() for k in ('title','unit','note')) and bool(c['series']), 'Incomplete interactive visual')
        for series in c['series']:
            v = series['value']
            require(bool(series['label'].strip()), 'Missing series label')
            require((isinstance(v,list) and len(v)==c['max']-c['min']+1 and c['step']==1 and all(finite(x) for x in v)) if c['kind']=='lookup' else finite(v) and v>0, 'Invalid interactive value')
        require(bool(entry['roadmap_note'].strip()) and bool(entry['roadmap']), 'Missing roadmap')
        require(len({r['version'] for r in entry['roadmap']}) == len(entry['roadmap']), 'Duplicate roadmap version')
        require(all(r['version'].strip() and r['title'].strip() and r['status'] in ('Complete','In progress','Planned','Blocked','Deferred') for r in entry['roadmap']), 'Invalid roadmap')
    if args.rebuild:
        subprocess.run([sys.executable, str(root / 'build.py')], cwd=root, check=True)
    generated = (root / 'data.js').read_text(encoding='utf-8').strip()
    match = re.fullmatch(r'window\.ODDLY_DATA\s*=\s*(.*);', generated, re.S)
    require(match and json.loads(match.group(1)) == data, 'Generated data.js is stale or invalid')
    for name in ('index.html', 'benchmarks.html', 'showcase.html', 'report.html', 'devlog.html'):
        page = (root / name).read_text(encoding='utf-8')
        for asset in ('data.js', 'site.js', 'style.css'):
            require(asset in page and (root / asset).is_file(), f'{name}: missing {asset}')
        for link in ('index.html','benchmarks.html','showcase.html','report.html','devlog.html'):
            require(f'href="{link}"' in page and (root/link).is_file(), f'{name}: missing navigation to {link}')
        print(f'PASS {name}: shared assets and navigation present')
    journal = (root/'devlog.html').read_text(encoding='utf-8')
    for control in ('devlog-search','devlog-status','devlog-index','devlog-entries','devlog-count'):
        require(f'id="{control}"' in journal, f'Missing journal control {control}')
    print(f'PASS {len(entries)} journal entries: unique IDs, dates, evidence and diagram schema')
    print('PASS data schema and generated snapshot consistency. Browser rendering, provenance and numerical correctness require separate review.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        sys.exit(f'FAIL: {exc}')
