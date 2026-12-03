#!/usr/bin/env python3
"""Add the v0.4.4 soak and v0.4.5 candidate to the research site data.json. Safe to rerun."""
import json
import sys
from pathlib import Path

site, soak = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
p = site / 'data.json'
d = json.loads(p.read_text())
n = soak['passes']
entry = {
    'id': 'v0-4-4-soak', 'date': '2026-12-03', 'version': 'v0.4.4',
    'title': 'One hour of continuous load: no resets, no slowdown',
    'status': 'Measured; release candidate prepared',
    'summary': 'The release profile ran 36 back-to-back benchmark passes over 60 minutes under the kernel monitor. Every pass finished cleanly, the kernel log showed no GPU reset or hang, and speed held steady from the first pass to the last.',
    'problem': 'A graphics-driver crash in November was never explained, so the faster profile needed a sustained run with a readable kernel log before it could be offered as a release candidate.',
    'decision': 'Repeat prompt processing and generation at empty and 8,000-token context for one hour, each pass a separate monitored process that stops the soak on any reset line or lost monitor.',
    'result': f'{n} of {n} passes exited cleanly in 60.4 minutes. Generation averaged 16.33 tokens/s (SD 0.30) at empty context and 16.21 (SD 0.38) at 8k; prompt processing 139.50 and 138.43. Peak VRAM 10,499 MiB. The first pass was the slowest, from warm-up.',
    'limitations': 'One hour on one workload is evidence, not proof: the November incident remains unexplained. Only the F32 profile was soaked. TG256 and other precisions were not rerun.',
    'next': 'The owner reviews RELEASE-CANDIDATE.md and accepts the candidate or names what must change. Phase 2 (Gemma-4-12B-it-qat first) stays blocked until then.',
    'evidence': ['Testing/logs/v044-soak-20261203/soak-summary.json', 'Testing/logs/v044-soak-20261203/pass*-summary.json', 'Testing/logs/v04-kernel-monitor-20261203.log', 'research-handover/docs/RELEASE-CANDIDATE.md'],
    'diagram': ['36 passes, each a separate monitored process.', 'Each pass: PP512 and TG128 at 0 and 8k context, GPU and CPU telemetry, kernel log check.', 'All clean; speed steady; candidate prepared for owner review.'],
    'interactive': {'title': 'Generation speed through the one-hour soak', 'unit': 'tokens/s per pass', 'kind': 'lookup', 'min': 0, 'max': n - 1, 'step': 1, 'default': n - 1,
                    'labels': [f'Pass {i + 1}' for i in range(n)], 'decimals': 2,
                    'series': [{'label': 'TG128 at empty context', 'value': [round(v, 2) for v in soak['tg0']]},
                               {'label': 'TG128 at 8k context', 'value': [round(v, 2) for v in soak['tg8192']]}],
                    'note': 'Release profile, llama-bench -p 512 -n 128 -d 0,8192 -r 1, one process per pass, 14:05-15:06 AWST. Measured.'},
    'roadmap': [{'version': v, 'title': t, 'status': s} for v, t, s in [
        ('v0.4.1', 'Inkling CPU/GPU workload optimisation', 'Complete'),
        ('v0.4.2', 'Inkling VRAM/RAM/context optimisation', 'Complete'),
        ('v0.4.3', 'Review deferred fusion and ESIMD work', 'Complete'),
        ('v0.4.4', 'Final numerical, performance and stability regression', 'Complete'),
        ('v0.4.5', 'Inkling release-candidate gate (owner review)', 'In progress'),
        ('v0.5.1', 'Gemma-4-12B-it-qat', 'Blocked'), ('v0.5.2', 'Gemma-4-12b-it-UD', 'Blocked'),
        ('v0.5.3', 'Gemma4-26B-A4B', 'Blocked'), ('v0.5.4', 'Qwen3.8-27B', 'Blocked')]],
    'roadmap_note': 'Dated 3 December 2026, 15:10 AWST. v0.4.4 complete for the F32 release profile; v0.4.5 candidate awaits the owner. TG256 and other precisions remain open items in the acceptance checklist.',
}
if entry['id'] not in {e['id'] for e in d['devlog']}:
    d['devlog'].append(entry)
ms = {m['version']: m for m in d['milestones']}
for v, title, text, status in [
    ('v0.4.4', 'Final regression and stability', f'CPU-reference KL, eight-session timing and a 60-minute soak ({n}/{n} passes, no reset, no drift) on the F32 release profile.', 'Complete'),
    ('v0.4.5', 'Inkling release candidate', 'Candidate prepared with profile, evidence and seven open limitations. Awaiting owner review; gate to Phase 2.', 'Awaiting owner review'),
]:
    if v in ms:
        ms[v].update(title=title, text=text, status=status)
    else:
        d['milestones'].append({'version': v, 'title': title, 'text': text, 'status': status})
d['stage'] = ('Current milestone v0.4.5: the Inkling release candidate awaits owner review. Release profile: attention on the GPU, '
              'PP512 141 and TG128 16.2 tokens/s at short context, 64k context fits, one-hour soak clean. '
              'Secondary models remain blocked until the owner accepts it.')
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
print('devlog', len(d['devlog']), 'milestones', len(d['milestones']))
