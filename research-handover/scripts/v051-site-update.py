#!/usr/bin/env python3
"""Add the Oddly bench quick set and the Mellum 2.1 v0.5.1 baseline (4 December 2026) to the research site data.json. Safe to rerun."""
import json
import sys
from pathlib import Path

site = Path(sys.argv[1])
p = site / 'data.json'
d = json.loads(p.read_text())

ROADMAP = [{'version': v, 'title': t, 'status': s} for v, t, s in [
    ('v0.4.5', 'Inkling 2 Mini (optimised)', 'Complete'),
    ('Sync 1', 'First llama.cpp update', 'Complete'),
    ('v0.5', 'Mellum 2.1 12B-A2.5B: baseline done, expert tuning next', 'In progress'),
    ('Target 3', 'Gemma 4 12B (QAT and UD files)', 'Planned'),
    ('Target 4', 'Gemma 4 26B-A4B', 'Planned'),
    ('Target 5', 'Qwen 3.8 27B', 'Planned'),
    ('v1.0', 'Production release covering every optimised target', 'Planned'),
    ('Oddly bench', 'Own model benchmark suite: showcase and quick set built, rest paused', 'Deferred')]]
NOTE = ('Dated 4 December 2026, morning AWST. The owner paused the rest of Oddly bench and resumed Mellum 2.1 (v0.5) '
        'with the original accuracy and timing method.')

quick = {
    'id': 'oddly-bench-quickset-2026-12-04', 'date': '2026-12-04', 'version': 'Oddly bench 2',
    'title': 'Quick set built: 11 LiveCodeBench problems, Inkling solves 6 but runs 40 minutes',
    'status': 'Measured; not accepted as a baseline; suite paused',
    'summary': 'A short coding check to run after each tweak: eleven Python problems from the newest public part of LiveCodeBench (AtCoder and LeetCode, January to April 2025), marked automatically with LiveCodeBench\'s own rules and compared with the model\'s last accepted run.',
    'problem': 'Each change needs a check of real answers that fits in 20-30 minutes, not only accuracy figures.',
    'decision': 'Owner decisions: coding problems only, from a well-known public set for now, one request per problem, compared with the last accepted run. Four easy, four medium and three hard problems picked once with a fixed seed.',
    'result': 'Inkling 2 Mini (thinking effort 0.1, 6,144-token limit): 6 of 11 solved (easy 4/4, medium 2/4, hard 0/3) in 39.5 minutes, 17.4 tokens/s, no GPU reset. Five answers hit the token limit while still thinking.',
    'limitations': 'Over the 20-30 minute target, so not accepted as a baseline. Public problems may have been seen in training. One run with a fixed seed; a single problem changing can be chance.',
    'next': 'Paused by the owner. Settle the time fit before using it; the owner also wants to workshop our own easy-to-hard set later.',
    'evidence': ['benches/oddly-bench/quickset/quickset.json', 'Testing/oddly-bench/quickset/inkling-2-mini/20261204-first/summary.json'],
    'diagram': ['Eleven problems, one request each, to the model server.',
                'Server stops; each answer\'s code is run against the hidden tests without network.',
                'Score and speed compared with the last accepted run; worse results flagged.'],
    'interactive': {'title': 'Quick set by level (Inkling 2 Mini, first run)', 'unit': 'problems', 'kind': 'lookup',
                    'min': 0, 'max': 2, 'step': 1, 'default': 0, 'labels': ['Easy', 'Medium', 'Hard'], 'decimals': 0,
                    'series': [{'label': 'Solved', 'value': [4, 2, 0]}, {'label': 'Set', 'value': [4, 4, 3]}],
                    'note': 'One request each, seed 1, max 6,144 tokens, 4 December 2026. Measured.'},
    'roadmap': ROADMAP, 'roadmap_note': NOTE,
}

base = {
    'id': 'v0-5-1-mellum-baseline', 'date': '2026-12-04', 'version': 'v0.5.1',
    'title': 'Mellum 2.1 baseline: everything on the card, accurate, PP512 1,370 and TG128 86 tokens/s',
    'status': 'Measured',
    'summary': 'First full look at Mellum 2.1 12B-A2.5B (Q4_K_M, 64 experts with 8 used) on the current build and release profile, before any Mellum-specific change.',
    'problem': 'A new model shape: Q4_K experts and sliding-window attention. Upstream reported invalid numbers on another GPU from one step overflowing half precision.',
    'decision': 'Trace where every operation runs, trace the expert route, time four identical sessions, and score the card against new CPU-only references with the agreed limits.',
    'result': ('1,379 of 1,381 graph operations on SYCL0 (only the two token look-ups on the CPU), 2 splits, all 28 attention layers on the card including sliding-window ones. '
               'No invalid numbers. Accuracy against the CPU: batched mean KL 0.0031 and 0.0033 (two runs), decode 0.0033; top-token agreement 98.1-98.2%; RMS probability difference 1.2-1.9%; perplexity within 0.6%. '
               'Speed, four sessions: PP512 1,370, PP1024 1,387, TG128 86.0, TG256 85.9 tokens/s. VRAM peak 9.2 GB. No GPU reset.'),
    'limitations': 'Prompt reading sends the experts one at a time (per-expert prefill) rather than a grouped route. Top-token agreement is close to its 98% limit. Short context only; 64K and 128K come in v0.5.4.',
    'next': 'v0.5.2 needs no fixes. v0.5.3: a grouped Q4_K expert route for prompt reading, checked against Inkling.',
    'evidence': ['research-handover/scripts/v051-mellum-baseline.sh', 'Testing/logs/v051-mellum-baseline-20261204/'],
    'diagram': ['Load and trace: every operation but the token look-up runs on the card.',
                'Time four sessions; build CPU-only references.',
                'Score the card against the CPU: all limits met; expert prompt route is the next target.'],
    'interactive': {'title': 'Mellum 2.1 speed by length', 'unit': 'tokens/s, mean of four sessions', 'kind': 'lookup',
                    'min': 0, 'max': 5, 'step': 1, 'default': 2,
                    'labels': ['PP128', 'PP256', 'PP512', 'PP1024', 'TG128', 'TG256'], 'decimals': 1,
                    'series': [{'label': 'Baseline', 'value': [638.7, 981.9, 1369.9, 1387.2, 86.0, 85.9]}],
                    'note': 'llama-bench -p 128,256,512,1024 -n 128,256 -b 512 -ub 512 -fa 1, F16 KV, -r 3, four sessions, 4 December 2026. Measured.'},
    'roadmap': ROADMAP, 'roadmap_note': NOTE,
}

have = {e['id'] for e in d['devlog']}
for e in (quick, base):
    if e['id'] not in have:
        d['devlog'].append(e)
if not any(m['version'] == 'v0.5.1' for m in d['milestones']):
    d['milestones'].append({'version': 'v0.5.1', 'title': 'Mellum 2.1 baseline',
                            'text': 'Everything but the token look-up on the card, accuracy within the CPU-reference limits, PP512 1,370 and TG128 86 tokens/s. Expert tuning next.',
                            'status': 'Complete'})
if not any(m['name'].startswith('Mellum') for m in d['models']):
    d['models'].append({'name': 'Mellum 2.1 12B-A2.5B', 'runs': [
        {'name': 'v0.5.1 baseline', 'pp': 1369.93, 'tg': 85.99, 'note': 'PP512/TG128; 4 session(s); b/ub 512/512; Q4_K_M; 4 December 2026'}]})
d['stage'] = ('Inkling 2 Mini is optimised (v0.4.5, accepted 3 December 2026). Now on Mellum 2.1 12B-A2.5B (v0.5): the baseline runs fully on the card '
              'within the accuracy limits at PP512 1,370 and TG128 86 tokens/s; expert tuning is next. Oddly bench has its showcase and quick set; the rest is paused.')
d['updated'] = '2026-12-04'
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
print('devlog', len(d['devlog']), 'milestones', len(d['milestones']), 'models', len(d['models']))
