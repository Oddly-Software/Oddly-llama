#!/usr/bin/env python3
"""Add the v0.4.5 open-items results (precisions, TG256, accuracy limits) to the research site data.json. Safe to rerun."""
import json
import statistics as st
import sys
from pathlib import Path

site, summary = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
p = site / 'data.json'
d = json.loads(p.read_text())
perf, kl = summary['perf'], summary['kl']
m = {k: round(st.mean(v), 2) for k, v in perf.items()}
labels = ['PP512', 'TG128', 'TG256']
entry = {
    'id': 'v0-4-5-open-items', 'date': '2026-12-03', 'version': 'v0.4.5',
    'title': 'Open items closed: every precision passes, TG256 is 26% faster',
    'status': 'Measured; awaiting owner acceptance',
    'summary': 'The last three open items before release are closed. TF32, BF16 and F16 were scored against the CPU-only reference, longer generation (TG256) was timed in eight alternating sessions, and the owner set accuracy limits that fit a GPU-versus-CPU comparison.',
    'problem': 'The release candidate had only been checked at F32 precision and TG128, and the accuracy limits had been set against GPU references, so even the old default path failed them when compared with the CPU.',
    'decision': 'Run each precision in batched and one-token decode mode against the CPU-only reference, then eight counterbalanced PP512/TG128/TG256 sessions with the attention change off and on. The owner chose limits of mean KL 0.005 batched and 0.010 decode, and RMS probability difference 3%.',
    'result': (f"Batched mean KL: TF32 {kl['TF32-b512']['mean_kl']:.4f}, BF16 {kl['BF16-b512']['mean_kl']:.4f}, F16 {kl['F16-b512']['mean_kl']:.4f}; "
               f"decode {kl['F16-ub1']['mean_kl']:.4f} for every precision. Top-token agreement 98.4-98.6%. "
               f"TG256 {m['tg256_bias1']} tokens/s on versus {m['tg256_bias0']} off; PP512 {m['pp512_bias1']} versus {m['pp512_bias0']}. All 14 runs clean, no reset."),
    'limitations': 'Decode accuracy does not depend on the precision switch, which only changes batched matrix work. The re-based limits are project research limits, not universal guarantees. The November driver incident remains unexplained.',
    'next': 'The owner accepts the v0.4.5 candidate or names what must change. Phase 2 (Gemma-4-12B-it-qat first) stays blocked until then.',
    'evidence': ['Testing/logs/v045-open-items-20261203/open-items-summary.json', 'Testing/logs/v045-open-items-20261203/kl-*-vs-cpu.log',
                 'Testing/logs/v045-open-items-20261203/perf-s*-bias*.log', 'research-handover/docs/RELEASE-CANDIDATE.md'],
    'diagram': ['Six accuracy runs: three precisions, batched and decode, against the CPU-only reference.',
                'Eight timing sessions alternating the attention change off and on.',
                'Owner re-based the accuracy limits; everything passes; candidate goes to the owner.'],
    'interactive': {'title': 'Speed with the attention change off and on', 'unit': 'tokens/s, mean of four sessions', 'kind': 'lookup',
                    'min': 0, 'max': 2, 'step': 1, 'default': 2, 'labels': labels, 'decimals': 2,
                    'series': [{'label': 'Old path (off)', 'value': [m['pp512_bias0'], m['tg128_bias0'], m['tg256_bias0']]},
                               {'label': 'Release profile (on)', 'value': [m['pp512_bias1'], m['tg128_bias1'], m['tg256_bias1']]}],
                    'note': 'llama-bench -p 512 -n 128,256 -r 2, empty context, order 0,1,1,0,1,0,0,1, 3 December 2026. Measured.'},
    'roadmap': [{'version': v, 'title': t, 'status': s} for v, t, s in [
        ('v0.4.4', 'Final numerical, performance and stability regression', 'Complete'),
        ('v0.4.5', 'Inkling release-candidate gate (owner review)', 'In progress'),
        ('v0.5.1', 'Gemma-4-12B-it-qat', 'Blocked'), ('v0.5.2', 'Gemma-4-12b-it-UD', 'Blocked'),
        ('v0.5.3', 'Gemma4-26B-A4B', 'Blocked'), ('v0.5.4', 'Qwen3.8-27B', 'Blocked')]],
    'roadmap_note': 'Dated 3 December 2026, evening AWST. v0.4.5 open items closed; the candidate awaits owner acceptance.',
}
if entry['id'] not in {e['id'] for e in d['devlog']}:
    d['devlog'].append(entry)
for ms in d['milestones']:
    if ms['version'] == 'v0.4.5':
        ms.update(text='Open items closed: all precisions pass the re-based CPU-reference accuracy limits; TG256 +25.6%. Awaiting owner acceptance; gate to Phase 2.',
                  status='Awaiting owner acceptance')
d['stage'] = ('Current milestone v0.4.5: the Inkling release candidate awaits owner acceptance with its open items closed. Release profile: attention on the GPU, '
              f"PP512 {m['pp512_bias1']:.0f}, TG128 {m['tg128_bias1']} and TG256 {m['tg256_bias1']} tokens/s at short context, 64k context fits, one-hour soak clean. "
              'Secondary models remain blocked until the owner accepts it.')
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
print('devlog', len(d['devlog']), 'milestones', len(d['milestones']))
