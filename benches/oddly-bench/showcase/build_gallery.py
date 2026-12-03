#!/usr/bin/env python3
"""Add showcase runs to the research site gallery.

Copies each run's pages and screenshots into <site>/gallery/<model>/<run>/ and rewrites
<site>/gallery-data.js. Runs already in the gallery are kept; adding a run again replaces it.
Run shoot_showcase.py on a run folder first so it has screenshots.
"""
import argparse
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[2] / 'research-handover' / 'oddly-llama-site-v3'
PREFIX = 'window.ODDLY_GALLERY = '


def load(site):
    path = site / 'gallery-data.js'
    if not path.is_file():
        return {'runs': []}
    return json.loads(path.read_text(encoding='utf-8').strip()[len(PREFIX):].rstrip(';'))


def run_entry(run_dir, site):
    run = json.loads((run_dir / 'run.json').read_text())
    shots = json.loads((run_dir / 'shots.json').read_text()) if (run_dir / 'shots.json').is_file() else {}
    rel = Path('gallery') / run['model'] / run_dir.name
    dest = site / rel
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    results = {}
    for r in run['results']:
        pid = r['id']
        shot = shots.get(pid, {})
        item = {'error': r.get('error'), 'finish': r.get('finish_reason'), 'wall_s': r.get('wall_s'),
                'tokens': (r.get('usage') or {}).get('completion_tokens'), 'gen_tps': r.get('gen_tps'),
                'extracted': r.get('extracted'), 'page': None, 'images': [], 'console_errors': len(shot.get('errors', []))}
        if (run_dir / f'{pid}.html').is_file():
            shutil.copy2(run_dir / f'{pid}.html', dest / f'{pid}.html')
            item['page'] = str(rel / f'{pid}.html')
        for img in shot.get('images', []):
            shutil.copy2(run_dir / img, dest / img)
            item['images'].append(str(rel / img))
        results[pid] = item
    started = datetime.strptime(run['started'], '%Y%m%d-%H%M%S')
    summary = run.get('server_summary', {})
    return {'model': run['model'], 'model_name': run['model_name'], 'run': run_dir.name,
            'date': started.strftime('%Y-%m-%d'), 'commit': run.get('git_commit'),
            'settings': run.get('request_extra', {}), 'max_tokens': run.get('max_tokens'),
            'context': next((run['server_cmd'][i + 1] for i, a in enumerate(run['server_cmd']) if a == '-c'), None),
            'vram_peak_mib': summary.get('vram_resident_peak_mib'),
            'gpu_reset_lines': len(summary.get('kernel_reset_lines') or []), 'results': results}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('runs', type=Path, nargs='+', help='run folders from run_showcase.py')
    p.add_argument('--site', type=Path, default=SITE)
    a = p.parse_args()
    data = load(a.site)
    manifest = json.loads((HERE / 'showcase.json').read_text())
    data['prompts'] = [{k: q[k] for k in ('id', 'title', 'credit', 'source')} for q in manifest['prompts']]
    for run_dir in a.runs:
        entry = run_entry(run_dir, a.site)
        data['runs'] = [r for r in data['runs'] if (r['model'], r['run']) != (entry['model'], entry['run'])] + [entry]
        print(f"added {entry['model']} / {entry['run']}: {sum(1 for r in entry['results'].values() if r['page'])} pages")
    data['runs'].sort(key=lambda r: (r['date'], r['model'], r['run']))
    text = json.dumps(data, indent=1, ensure_ascii=True)
    if re.search(r'[^\x00-\x7f]', text):
        raise SystemExit('non-ASCII in gallery data')
    (a.site / 'gallery-data.js').write_text(PREFIX + text + ';\n', encoding='utf-8')


if __name__ == '__main__':
    main()
