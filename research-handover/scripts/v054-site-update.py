#!/usr/bin/env python3
"""Add the Mellum 2.1 v0.5.4 long-conversation results (4 December 2026) to the research site data.json. Safe to rerun."""
import json
import sys
from pathlib import Path

site = Path(sys.argv[1])
p = site / 'data.json'
d = json.loads(p.read_text())
ROADMAP = [{'version': v, 'title': t, 'status': s} for v, t, s in [
    ('v0.4.5', 'Inkling 2 Mini (optimised)', 'Complete'),
    ('Sync 1', 'First llama.cpp update', 'Complete'),
    ('v0.5', 'Mellum 2.1 12B-A2.5B: baseline, expert speed-up and long conversations measured', 'In progress'),
    ('Target 3', 'Gemma 4 12B (QAT and UD files)', 'Planned'),
    ('Target 4', 'Gemma 4 26B-A4B', 'Planned'),
    ('Target 5', 'Qwen 3.8 27B', 'Planned'),
    ('v1.0', 'Production release covering every optimised target', 'Planned'),
    ('Oddly bench', 'Own model benchmark suite: showcase and quick set built, rest paused', 'Deferred')]]
entry = {
    'id': 'v0-5-4-mellum-long', 'date': '2026-12-04', 'version': 'v0.5.4',
    'title': 'Mellum 2.1 holds 64K and 128K conversations on the card, accurately, with full-size memory',
    'status': 'Measured; owner chose 64K with F16 conversation memory',
    'summary': 'On its recommended setting Mellum fits a full 128K-token conversation in 10.2 GB of card memory with F16 conversation memory, because only some of its layers keep the whole conversation. 8-bit memory passes every accuracy limit too but saves under 1 GB.',
    'problem': 'The agreed everyday target is 64K tokens, with 128K measured. Our usual accuracy test only covers short text, and its tool cannot run at 64K on this machine (it would hold about 25 GB of predictions in main memory).',
    'decision': 'Keep the usual short tests for 8-bit memory, add an 8K test with the normal limits on a long code file, and at 64K let the card and a processor-only run read the same 65,000 tokens of code and write 100 tokens each for a token-by-token comparison (owner choice). Fit and speed at 0 to 128K, then eight alternating sessions at 64K for the memory type.',
    'result': ('Fit: peak card memory 8.2 / 8.6 / 8.9 / 9.3 / 10.2 GB at 0 / 16K / 32K / 64K / 128K with F16 memory, 9.4 GB at 128K with 8-bit. '
               'Speed at 64K, four sessions each: F16 PP512 1,559 and TG128 67.2 tokens/s, 8-bit 1,525 (-2.2%, every session lower) and 67.9 (overlapping). At 128K PP512 about 1,175 and TG32 about 50. '
               'Accuracy, all within the limits: 8K mean KL 0.0023 (F16) / 0.0024 (8-bit), top agreement 99.3%; short batched 8-bit 0.0033, top 98.21%; decode over nine chunks 0.0044 / 0.0046, PPL change +0.24% / +0.58%. '
               '64K compare: the card matched the processor for the first 21 (F16) and 31 (8-bit) tokens, then picked the other of two near-equal names in a list of similar code lines; top-token probabilities differed by 1.4-1.8% on average before that.'),
    'limitations': 'Speed at 0-128K depth is one session per point; only 64K was timed with alternating sessions. No processor-only compare at 128K. The first two-chunk decode check put 8-bit memory at +1.36% PPL (limit 1%), inside its own uncertainty; the nine-chunk rerun gave +0.58%. Host memory of llama-bench grows with depth (2.1 GB at 128K F16), as seen with Inkling, not investigated.',
    'next': 'Owner decisions, 4 December 2026: Mellum\'s recommended setting uses F16 conversation memory and a 64K window; 128K is documented as possible. Next: the settings sweep (v0.5.5) and the MTP draft test.',
    'evidence': ['Testing/logs/v054-mellum-long-20261204/', 'Testing/validation/v054-long/corpus.sha256',
                 'research-handover/scripts/v054-mellum-long.sh', 'research-handover/scripts/v054-long-compare.py', 'research-handover/scripts/v054-summary.py'],
    'diagram': ['Short and 8K accuracy against the processor-only reference, F16 and 8-bit memory.',
                'Card and processor each read 65,000 tokens of code and write 100; compare token by token.',
                'Fit and speed from 0 to 128K, then alternating sessions at 64K.'],
    'interactive': {'title': 'Mellum 2.1 speed by conversation length', 'unit': 'tokens/s', 'kind': 'lookup',
                    'min': 0, 'max': 4, 'step': 1, 'default': 3,
                    'labels': ['Empty', '16K', '32K', '64K', '128K'], 'decimals': 0,
                    'series': [{'label': 'Reading, F16 memory (PP512)', 'value': [2458, 1819, 1866, 1550, 1175]},
                               {'label': 'Reading, 8-bit memory (PP512)', 'value': [2212, 1803, 1842, 1524, 1131]},
                               {'label': 'Answers, F16 memory (TG32)', 'value': [78.8, 75.5, 73.0, 65.3, 49.8]},
                               {'label': 'Answers, 8-bit memory (TG32)', 'value': [73.5, 69.7, 69.9, 64.4, 52.5]}],
                    'note': 'llama-bench -p 512 -n 32 -d <depth> -b 512 -ub 512 -fa 1, one session per point (128K = depth 130,528), Mellum recommended setting, build-b580-v053. 4 December 2026. Measured.'},
    'roadmap': ROADMAP,
    'roadmap_note': 'Dated 4 December 2026, AWST. Mellum 2.1 (v0.5) in progress; v0.5.5 settings sweep next.',
}
d['devlog'] = [e for e in d['devlog'] if e['id'] != entry['id']] + [entry]
if not any(m['version'] == 'v0.5.4' for m in d['milestones']):
    d['milestones'].append({'version': 'v0.5.4', 'title': 'Mellum 2.1 long conversations',
                            'text': '64K and 128K fit on the card with F16 conversation memory (9.3 / 10.2 GB) and pass the accuracy limits; the owner chose a 64K window with F16 memory.',
                            'status': 'Complete'})
d['stage'] = ('Inkling 2 Mini is optimised (v0.4.5). Now on Mellum 2.1 12B-A2.5B (v0.5): prompt reading about 2,400 tokens/s at its recommended setting, '
              'and 64K conversations (128K possible) fit on the card within the accuracy limits; the settings sweep is next. Oddly bench has its showcase and quick set; the rest is paused.')
d['updated'] = '2026-12-04'
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
print('devlog', len(d['devlog']), 'milestones', len(d['milestones']))
