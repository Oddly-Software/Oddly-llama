#!/usr/bin/env python3
"""Add the Mellum 2.1 v0.5.3 expert speed-up results (4 December 2026) to the research site data.json. Safe to rerun."""
import json
import sys
from pathlib import Path

site = Path(sys.argv[1])
p = site / 'data.json'
d = json.loads(p.read_text())
ROADMAP = [{'version': v, 'title': t, 'status': s} for v, t, s in [
    ('v0.4.5', 'Inkling 2 Mini (optimised)', 'Complete'),
    ('Sync 1', 'First llama.cpp update', 'Complete'),
    ('v0.5', 'Mellum 2.1 12B-A2.5B: baseline and expert speed-up measured', 'In progress'),
    ('Target 3', 'Gemma 4 12B (QAT and UD files)', 'Planned'),
    ('Target 4', 'Gemma 4 26B-A4B', 'Planned'),
    ('Target 5', 'Qwen 3.8 27B', 'Planned'),
    ('v1.0', 'Production release covering every optimised target', 'Planned'),
    ('Oddly bench', 'Own model benchmark suite: showcase and quick set built, rest paused', 'Deferred')]]
entry = {
    'id': 'v0-5-3-mellum-experts', 'date': '2026-12-04', 'version': 'v0.5.3',
    'title': 'Mellum 2.1 reads prompts 70% faster at F16; a Q5_0 switch adds 8% but misses one limit',
    'status': 'Measured; owner accepted F16 and the Q5_0 switch for Mellum',
    'summary': 'The grouped expert route that Inkling uses already handled Mellum\'s Q4_K and Q8_0 experts, but the release profile\'s F32 precision kept it switched off. A new opt-in switch adds the remaining Q5_0 experts.',
    'problem': 'In the baseline every expert of every layer was multiplied one at a time while reading a prompt.',
    'decision': 'Screen the lighter precisions, confirm the best one in eight alternating sessions, then add Q5_0 to the grouped route behind its own switch, off by default, with Mellum-shaped backend tests.',
    'result': ('F16 with the unbounded expert schedule: PP512 1,360 -> 2,309 tokens/s (+70%), PP4096 +68%, every F16 session faster than every F32 session; answer speed unchanged; '
               'accuracy within the limits (mean KL 0.0033, top agreement 98.2-98.3%). TF32 was slower (1,156). '
               'Q5_0 switch on top: +8% more (PP512 2,423), backend tests 1,406/1,406, but top agreement 97.996-98.21% over six runs, so three runs fall just under the 98% limit.'),
    'limitations': 'The first Q5_0 build gave invalid numbers (an unsigned wrap), caught by the new tests before any model run and fixed. TF32 and BF16 were screened in one session only. The unbounded schedule was not isolated with alternating sessions. Inkling was only spot-checked on the new build.',
    'next': 'Owner decisions, 4 December 2026: F16 with the unbounded schedule becomes Mellum\'s recommended setting, and the Q5_0 switch is accepted for Mellum although some runs sit just under the 98% top-agreement limit. Next: long conversations (v0.5.4).',
    'evidence': ['Testing/logs/v053a-mellum-precision-20261204/', 'Testing/logs/v053b-mellum-f16-20261204/', 'Testing/logs/v053c-mellum-q5_0-20261204/',
                 'research-handover/scripts/v053c-mellum-q5_0-grouped.sh'],
    'diagram': ['Find why the experts run one at a time: the precision gate, and no Q5_0 support.',
                'F16 opens the grouped route for Q4_K and Q8_0; a new switch adds Q5_0.',
                'Measure speed in alternating sessions and accuracy against the CPU reference.'],
    'interactive': {'title': 'Mellum 2.1 prompt reading by setting', 'unit': 'tokens/s, PP512, mean of four sessions', 'kind': 'lookup',
                    'min': 0, 'max': 2, 'step': 1, 'default': 1,
                    'labels': ['F32 (release profile)', 'F16', 'F16 + Q5_0 switch'], 'decimals': 0,
                    'series': [{'label': 'PP512', 'value': [1359.5, 2308.7, 2422.9]}],
                    'note': 'llama-bench -p 512 -b 512 -ub 512 -fa 1, F16 KV, -r 3; F32 and F16 from one eight-session run, the Q5_0 switch from a second (off 2,238 in that run). 4 December 2026. Measured.'},
    'roadmap': ROADMAP,
    'roadmap_note': 'Dated 4 December 2026, morning AWST. Mellum 2.1 (v0.5) in progress; setting choice with the owner.',
}
d['devlog'] = [e for e in d['devlog'] if e['id'] != entry['id']] + [entry]
if not any(m['version'] == 'v0.5.3' for m in d['milestones']):
    d['milestones'].append({'version': 'v0.5.3', 'title': 'Mellum 2.1 expert speed-up',
                            'text': 'F16 opens the grouped expert route: PP512 2,309 tokens/s (+70%) within the accuracy limits; the Q5_0 switch adds 8% and was accepted by the owner although top agreement dips just under 98% in some runs.',
                            'status': 'Complete'})
for m in d['models']:
    if m['name'].startswith('Mellum') and not any(r['name'] == 'v0.5.3 F16' for r in m['runs']):
        m['runs'].append({'name': 'v0.5.3 F16', 'pp': 2308.7, 'tg': 85.9, 'note': 'PP512/TG128; 4 session(s); F16 dynamic precision, unbounded expert schedule; 4 December 2026'})
d['stage'] = ('Inkling 2 Mini is optimised (v0.4.5). Now on Mellum 2.1 12B-A2.5B (v0.5): at F16 its experts take the grouped route and prompt reading '
              'rises from 1,360 to 2,309 tokens/s (2,423 with the accepted Q5_0 switch); long conversations are next. Oddly bench has its showcase and quick set; the rest is paused.')
d['updated'] = '2026-12-04'
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
print('devlog', len(d['devlog']), 'milestones', len(d['milestones']))
