#!/usr/bin/env python3
"""Add the Mellum 2.1 v0.5.6 file comparison (7 December 2026) to the research site data.json. Safe to rerun."""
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
    ('v0.5', 'Mellum 2.1 12B-A2.5B: baseline to higher-quality file done; coding test, server check and Inkling re-check left', 'In progress'),
    ('Strata', 'Comparison with the Strata engine on the B580', 'Planned'),
    ('Target 3', 'Gemma 4 12B (QAT and UD files)', 'Planned'),
    ('Target 4', 'Gemma 4 26B-A4B', 'Planned'),
    ('Target 5', 'Qwen 3.8 27B', 'Planned'),
    ('v1.0', 'Production release covering every optimised target', 'Planned'),
    ('Oddly bench', 'Own model benchmark suite: showcase and quick set built, rest paused', 'Deferred')]]
entry = {
    'id': 'v0-5-6-mellum-files', 'date': '2026-12-07', 'version': 'v0.5.6',
    'title': 'A 5-bit Mellum file gets much closer to full quality; a new card route keeps its speed-up helper working',
    'status': 'Measured; owner chose the Q5_K_S file with the new route and the MTP draft',
    'summary': 'Against a near-full-quality reference, the 4-bit file we used picked a different most-likely next word 6.1% of the time; bartowski\'s 5-bit Q5_K_S file 2.7% and Q5_K_M 2.3%. The 5-bit files at first broke the MTP draft\'s speed-up, because one of their weight formats (Q5_1) had no grouped route on the card. A new opt-in route fixed that.',
    'problem': 'Our accuracy checks compare the card with the processor on the same file, so they never showed what the 4-bit file itself loses. JetBrains\' own figures suggested the loss is large. Bigger files leave less room on the 12 GB card, which also holds the desktop and the MTP draft.',
    'decision': 'Download bartowski\'s Q5_K_S (9.0 GB) and Q5_K_M (10.0 GB) and JetBrains\' Q8_0 (12.9 GB) as the near-full-quality reference, run processor-only once. Measure each file against it, check the new files card against processor, time them in rotating sessions, and run the nine showcase prompts with and without the draft, plus a run-to-run noise check (owner choices). After the route trace showed the Q5_1 gap: add a grouped Q5_1 route behind its own switch, then re-measure.',
    'result': ('Loss against Q8_0 on the card (mean KL / top agreement): Q4_K_M 0.039 / 93.9%, Q5_K_S 0.0096 / 97.3%, Q5_K_M 0.0067 / 97.7%. '
               'Card against processor for the new files: KL 0.0023-0.0026, top 99.0%, within the limits with the new route off and on; backend tests MUL_MAT_ID 1422/1422 off and on, MUL_MAT 2720/2720. '
               'Prompt reading (PP512 / PP4096): Q4_K_M 2,438 / 2,555, Q5_K_S about 2,100 / 2,200, Q5_K_M about 2,400 / 2,550 tokens/s; the new route changes these by about 3% either way. '
               'Showcase answers with the MTP draft: Q4_K_M 107, Q5_K_S 75.6 before and 90.5 after the route, Q5_K_M 88.8 before and 100.3 after. '
               'Card peak at 64K with the draft: Q4_K_M 10.4, Q5_K_S 11.1, Q5_K_M 12.0 GB; llama.cpp\'s own fit check rejects Q5_K_M with the draft even at 32K, and 4- and 5-bit copies of the draft save only about 0.1 GB.'),
    'limitations': 'The reference is JetBrains\' Q8_0, not the full BF16 model. Speed figures are from rotating or alternating sessions on one machine; the 48K and 32K Q5_K_M checks are one session each. 8 of 9 showcase answers hit the 768-token limit in every session, and the same file in reverse prompt order gave only 3 of 9 identical answers, so the showcase is a breakage check, not a quality judge. Prompt reading with Q5_K_S stays about 14% slower than Q4_K_M (its Q5_K expert weights), not investigated.',
    'next': 'Owner decision, 7 December 2026: Mellum now runs bartowski\'s Q5_K_S file with the Q5_1 route and the Q8_0 MTP draft at 64K. Next: the real coding test (v0.5.7), the 30-45 minute server check (v0.5.8) and the Inkling re-check (v0.5.9).',
    'evidence': ['Testing/logs/v056-mellum-files-20261207/', 'research-handover/scripts/v056-mellum-files.sh',
                 'research-handover/scripts/v056-summary.py', 'research-handover/scripts/v055-mtp-session.py'],
    'diagram': ['JetBrains\' Q8_0 runs processor-only once: the near-full-quality reference.',
                'Each file on the card is compared with it word by word; new files also against the processor.',
                'Speed, card memory and showcase answers per file, then again with the new Q5_1 route.'],
    'interactive': {'title': 'Mellum 2.1 files compared, one measure at a time', 'unit': 'measure', 'kind': 'lookup',
                    'min': 0, 'max': 3, 'step': 1, 'default': 0,
                    'labels': ['Same top word as Q8_0 (%)', 'Answers with MTP draft, new route (tokens/s)',
                               'Answers without draft (tokens/s)', 'Card peak at 64K with draft (GB)'], 'decimals': 1,
                    'series': [{'label': 'Q4_K_M (8.1 GB, JetBrains)', 'value': [93.9, 107.1, 79.9, 10.4]},
                               {'label': 'Q5_K_S (9.0 GB, bartowski, chosen)', 'value': [97.3, 90.5, 83.0, 11.1]},
                               {'label': 'Q5_K_M (10.0 GB, bartowski)', 'value': [97.7, 100.3, 82.8, 12.0]}],
                    'note': 'Accuracy: llama-perplexity c 512 on the card against JetBrains\' Q8_0 run processor-only. Speed: llama-server, nine showcase prompts, 768 answer tokens, greedy, one session each. Q5_K_M with the draft fails llama.cpp\'s fit check. Build build-b580-sync-20261206, 7 December 2026. Measured.'},
    'roadmap': ROADMAP,
    'roadmap_note': 'Dated 7 December 2026, AWST. Mellum 2.1 (v0.5) in progress; v0.5.7 real coding test next. v0.5.5 settings, the MTP draft test and the second llama.cpp update have no devlog entries yet.',
}
d['devlog'] = [e for e in d['devlog'] if e['id'] != entry['id']] + [entry]
if not any(m['version'] == 'v0.5.6' for m in d['milestones']):
    d['milestones'].append({'version': 'v0.5.6', 'title': 'Mellum 2.1 higher-quality file',
                            'text': 'bartowski\'s Q5_K_S picks the same top word as a near-full-quality reference 97.3% of the time against 93.9% for the 4-bit file; a new Q5_1 card route keeps the MTP draft\'s speed-up (90.5 tokens/s). The owner chose it.',
                            'status': 'Complete'})
for m in d['models']:
    if m['name'].startswith('Mellum 2.1') and not any(r['name'] == 'v0.5.6 Q5_K_S' for r in m['runs']):
        m['runs'].append({'name': 'v0.5.6 Q5_K_S', 'pp': 2104.4, 'tg': 87.0,
                          'note': 'PP512/TG128; 4 session(s); bartowski Q5_K_S, F16, Q5_0 and Q5_1 routes, ub 1024; 7 December 2026'})
d['stage'] = ('Inkling 2 Mini is optimised (v0.4.5). Now on Mellum 2.1 12B-A2.5B (v0.5): it runs a 5-bit file much closer to full quality, '
              'with its MTP draft (about 90 tokens/s on the showcase) and a 64K window in 11.1 GB of card memory; the real coding test is next. '
              'Oddly bench has its showcase and quick set; the rest is paused.')
d['updated'] = '2026-12-07'
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
print('devlog', len(d['devlog']), 'milestones', len(d['milestones']))
