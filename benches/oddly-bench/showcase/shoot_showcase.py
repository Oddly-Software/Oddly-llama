#!/usr/bin/env python3
"""Screenshot every showcase page in a run folder with headless Brave (through shoot.mjs).

For each <id>.html writes <id>-2s.png and <id>-8s.png (time after the page opened) and
shots.json with the images and the console messages and errors each page printed. Pages run
with network access, because some prompts allow three.js from a CDN.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ERROR = re.compile(r'^(error|exception|log):', re.I)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('run', type=Path, help='run folder from run_showcase.py')
    p.add_argument('--size', default='1280x800')
    p.add_argument('--waits', default='2000,8000', help='milliseconds after opening, comma separated')
    a = p.parse_args()
    shots = {}
    for page in sorted(a.run.glob('*.html')):
        r = subprocess.run(['node', str(HERE / 'shoot.mjs'), str(page), str(a.run / page.stem), a.size, a.waits],
                           capture_output=True, text=True, timeout=180)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (IndexError, json.JSONDecodeError):
            res = {'images': [], 'console': [], 'error': f'no result: {r.stderr[-300:]}'}
        entry = {'images': [Path(i).name for i in res['images']], 'console': res['console'],
                 'errors': [m for m in res['console'] if ERROR.match(m)], 'shot_error': res['error']}
        shots[page.stem] = entry
        print(f"{page.stem}: {len(entry['images'])} images, {len(entry['errors'])} console errors"
              + (f", {entry['shot_error']}" if entry['shot_error'] else ''))
    (a.run / 'shots.json').write_text(json.dumps(shots, indent=2))


if __name__ == '__main__':
    main()
