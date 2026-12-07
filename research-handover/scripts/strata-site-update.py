#!/usr/bin/env python3
"""Add the Strata comparison (7-8 December 2026) to the research site data.json. Safe to rerun.
Figures come from research-handover/docs/PROJECT-HANDOVER.md ("Strata first run" onwards)."""
import json
import sys
from pathlib import Path

site = Path(sys.argv[1])
p = site / 'data.json'
d = json.loads(p.read_text())
ROADMAP = [{'version': v, 'title': t, 'status': s} for v, t, s in [
    ('v0.4.5', 'Inkling 2 Mini (optimised)', 'Complete'),
    ('Sync 1', 'First llama.cpp update', 'Complete'),
    ('Sync 2', 'Second llama.cpp update', 'Complete'),
    ('v0.5', 'Mellum 2.1 12B-A2.5B (optimised; owner coding test to follow)', 'Complete'),
    ('Sync 3', 'Third llama.cpp update (merged and built, checks not yet run)', 'Deferred'),
    ('Strata', 'Comparison with the Strata engine on the B580: measured; reading its code for ideas next', 'In progress'),
    ('Target 3', 'Gemma 4 12B (QAT and UD files)', 'Planned'),
    ('Target 4', 'Gemma 4 26B-A4B', 'Planned'),
    ('Target 5', 'Qwen 3.8 27B', 'Planned'),
    ('v1.0', 'Production release covering every optimised target', 'Planned'),
    ('Oddly bench', 'Own model benchmark suite: showcase and quick set built, rest paused', 'Deferred')]]
entry = {
    'id': 'strata-comparison-2026-12-08', 'date': '2026-12-08', 'version': 'Strata',
    'title': 'Strata against Oddly Llama on the B580: ours writes answers 18% faster, and Strata misreads prompts',
    'status': 'Measured; reading Strata\'s code for ideas next',
    'summary': 'Strata is another engine for Intel Arc cards that reports much higher speeds than llama.cpp. On our 12 GB B580 with the same Inkling 2 Mini file, it writes answers at 15.0 tokens/s against our 17.7, and when it reads a prompt on the card its results are wrong.',
    'problem': 'Strata\'s published Intel figures come from a 32 GB card and other models. Of the models it runs on Intel, only Inkling 2 Mini fits this machine, and its Inkling program is documented only for Windows.',
    'decision': 'Build Strata in its own folder with the installed oneAPI (no Docker, no system changes), run it on our exact file, judge its accuracy against our processor-only reference through a converter for its --kld-eval check, and time it against ours in eight alternating sessions (owner choices, 7-8 December 2026). A second build tried Intel\'s maths library (oneMKL).',
    'result': ('Accuracy, same reference: ours on the card 98.5% same top word, KL 0.0044; Strata on the card reading prompts 3.0%, KL 10.3 (gibberish, every chunk); Strata on the processor 97.3%, KL 0.0042; Strata on the card word by word 97.6%, KL 0.015. '
               'The fault is in Strata\'s card prompt path (anything between 17 and 128 tokens per step); its own switches do not fix it. '
               'Speed, eight alternating sessions: answer writing ours 17.68 +/- 0.19, Strata 15.03 +/- 0.11 tokens/s (every one of ours faster); our prompt reading 139.3, Strata\'s not valid. '
               'Strata fits 2,232 of 3,072 experts on the card at an 11.7 GB peak; the rest run on the processor. oneMKL made no real difference.'),
    'limitations': 'One card, one model, one file. Strata\'s faster opt-in settings and its own draft were not tried (it cannot read our draft, and a fair test keeps exact answers). Processor-only and per-step-size accuracy used one chunk. Getting it to run needed Strata\'s Windows build route on Linux and Intel\'s older Level Zero driver mode.',
    'next': 'Owner decision, 8 December 2026: read Strata\'s code for ideas worth trying in ours; anything taken is rewritten, credited and kept behind a switch until tested and reviewed.',
    'evidence': ['Testing/logs/strata-inkling-20261207/', 'research-handover/scripts/strata-ref-from-kld.py',
                 'research-handover/scripts/strata-inkling-kld.sh', 'research-handover/scripts/strata-inkling-timing.sh'],
    'diagram': ['Same Inkling file in both engines on the same card.',
                'Both judged against our processor-only reference, chunk by chunk.',
                'Eight alternating timing sessions; prompt speed counts only where answers are right.'],
    'interactive': {'title': 'Inkling 2 Mini on the B580: Oddly Llama versus Strata', 'unit': 'measure', 'kind': 'lookup',
                    'min': 0, 'max': 1, 'step': 1, 'default': 0,
                    'labels': ['Answer writing (tokens/s)', 'Same top word as the reference, reading a prompt (%)'], 'decimals': 1,
                    'series': [{'label': 'Oddly Llama', 'value': [17.68, 98.5]},
                               {'label': 'Strata 0.1.74', 'value': [15.03, 3.0]}],
                    'note': 'Speed: mean of four alternating sessions each, 512-token prompt, 128 answer tokens. Accuracy: 10 chunks of 512 tokens against the processor-only reference. Inkling-2-Mini-UD-Q2_K_XL, 8 December 2026. Measured.'},
    'roadmap': ROADMAP,
    'roadmap_note': 'Dated 8 December 2026, AWST. The third llama.cpp update is merged and built on its branch; its checks were stopped by the owner and wait.',
}
d['devlog'] = [e for e in d['devlog'] if e['id'] != entry['id']] + [entry]
if not any(m['version'] == 'Strata' for m in d['milestones']):
    d['milestones'].append({'version': 'Strata', 'title': 'Comparison with the Strata engine',
                            'text': 'On the B580 with Inkling 2 Mini, ours writes answers 18% faster and is accurate; Strata\'s card prompt path gives wrong results on this file.',
                            'status': 'In progress'})
d['stage'] = ('Inkling 2 Mini (v0.4.5) and Mellum 2.1 12B-A2.5B (v0.5) are optimised. Against the Strata engine on the same card and file, '
              'ours writes Inkling answers 18% faster and accurately, while Strata misreads prompts; its code is being read for ideas next. '
              'The third llama.cpp update waits on its branch. Oddly bench has its showcase and quick set; the rest is paused.')
d['updated'] = '2026-12-08'
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
print('devlog', len(d['devlog']), 'milestones', len(d['milestones']))
