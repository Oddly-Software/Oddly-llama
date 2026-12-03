#!/usr/bin/env python3
"""Add the 3 December 2026 v0.3e-v0.4.2 results to the research site data.json. Safe to rerun."""
import json
import sys
from pathlib import Path

site = Path(sys.argv[1])
p = site / 'data.json'
d = json.loads(p.read_text())

ROADMAP_NOW = [
    ('v0.3e', 'Battlemage XMX optimisation', 'Complete'),
    ('v0.3f', 'SYCL Graph compatibility', 'Complete'),
    ('v0.4', 'DSpark speculative decoding feasibility', 'Complete'),
    ('v0.4.1', 'Inkling CPU/GPU workload optimisation', 'Complete'),
    ('v0.4.2', 'Inkling VRAM/RAM/context optimisation', 'Complete'),
    ('v0.4.3', 'Review deferred fusion and ESIMD work', 'Complete'),
    ('v0.4.4', 'Final numerical, performance and stability regression', 'In progress'),
    ('v0.4.5', 'Inkling release-candidate gate', 'Planned'),
    ('v0.5.1', 'Gemma-4-12B-it-qat', 'Blocked'),
    ('v0.5.2', 'Gemma-4-12b-it-UD', 'Blocked'),
    ('v0.5.3', 'Gemma4-26B-A4B', 'Blocked'),
    ('v0.5.4', 'Qwen3.8-27B', 'Blocked'),
]


def roadmap(overrides=None):
    o = overrides or {}
    return [{'version': v, 'title': t, 'status': o.get(v, s)} for v, t, s in ROADMAP_NOW]


entries = [
    {
        'id': 'v0-3e-whole-model-tiles', 'date': '2026-12-03', 'version': 'v0.3e',
        'title': 'On the whole model, the larger XMX tile makes no difference',
        'status': 'Measured; shipped default unchanged; v0.3e closed',
        'summary': 'The 1 percent tile advantage seen in isolation did not show up when the real Inkling model ran. Eight counterbalanced sessions put the two F16 tiles within noise of each other for prompt processing and generation, so the shipped tile stays.',
        'problem': 'The isolated test favoured the larger 16x16x16 tile by 0.74% to 1.70%. A change that small could vanish, or reverse, once the rest of the model runs around it.',
        'decision': 'Run both tiles through the real model benchmark in eight independent sessions in the order 1,2,2,1,2,1,1,2, after checking support, correctness and dispatch for each.',
        'result': 'Both tiles passed 8/8 support and correctness checks and traced as intended. Session means (tokens/s), smaller tile then larger: PP128 82.97 and 82.44, PP512 88.44 and 87.40, TG128 11.21 and 10.92, TG256 11.03 and 10.72. All session ranges overlap and the paired spreads are larger than the differences.',
        'limitations': 'F16 dynamic precision only, grouped gates off. The small TG drop for the larger tile is inside the noise and is not treated as a regression.',
        'next': 'Close v0.3e and move to SYCL Graph compatibility.',
        'evidence': ['Testing/logs/v03e-wholemodel-f16-tile-summary-20261203.json', 'Testing/logs/v03e-wholemodel-f16-mask{1,2}-session{1..8}-20261203.log'],
        'diagram': ['Isolated: larger tile about 1% faster on IQ prefill shapes.', 'Whole model: eight sessions, all ranges overlap.', 'Decision: keep the 8x16x16 default and close v0.3e.'],
        'interactive': {'title': 'Whole-model speed by XMX tile', 'unit': 'tokens/s, session mean', 'kind': 'lookup', 'min': 0, 'max': 3, 'step': 1, 'default': 2,
                        'labels': ['PP128', 'PP512', 'TG128', 'TG256'], 'decimals': 2,
                        'series': [{'label': '8x16x16 (shipped)', 'value': [82.97, 88.44, 11.21, 11.03]},
                                   {'label': '16x16x16', 'value': [82.44, 87.40, 10.92, 10.72]}],
                        'note': 'Four sessions per tile, three repetitions each, F16 dynamic precision, b/ub 512, F16 KV, flash attention on. Measured.'},
        'roadmap': roadmap({'v0.3f': 'In progress', 'v0.4': 'In progress', 'v0.4.1': 'Planned', 'v0.4.2': 'Planned', 'v0.4.3': 'Planned', 'v0.4.4': 'Planned'}),
        'roadmap_note': 'Dated 3 December 2026, morning. v0.3e closed; later milestones were still plans at this point.',
    },
    {
        'id': 'v0-3f-sycl-graph-negative', 'date': '2026-12-03', 'version': 'v0.3f',
        'title': 'SYCL command graphs cannot capture the Inkling model yet',
        'status': 'Negative; graphs stay off',
        'summary': 'Replaying a recorded GPU command graph can cut launch overhead, but the SYCL backend turns graphs off for Inkling every time: once for a host wait in the expert routing and once for the external weight scales.',
        'problem': 'Graph replay was compiled in but never seen working on Inkling, and the reason was unknown.',
        'decision': 'Run the model with graphs enabled under the kernel monitor, with and without the grouped expert paths, and read the backend log for why graphs were disabled.',
        'result': 'With grouped paths off the log says graphs are disabled because of a host wait in MUL_MAT_ID. With them on, graphs are rejected because the expert tensors carry weight scales. No capture or replay was observed in prefill or generation.',
        'limitations': 'Removing either blocker means changing how expert weights and scales are captured, which is correctness-sensitive and was not attempted.',
        'next': 'Keep GGML_SYCL_ENABLE_GRAPH=0 and move to DSpark.',
        'evidence': ['Testing/logs/v03f-sycl-graph-summary-20261203.md', 'Testing/logs/v03f-graph-*-20261203.log'],
        'diagram': ['Graph capture requested.', 'Blocked by the MUL_MAT_ID host wait (gates off) or the weight-scale veto (gates on).', 'Ordinary dispatch; graphs stay off.'],
        'interactive': {'title': 'Graph capture outcome by configuration', 'unit': 'graphs replayed', 'kind': 'lookup', 'min': 0, 'max': 2, 'step': 1, 'default': 0,
                        'labels': ['F32/TF32, grouped off', 'TF32, grouped on', 'Generation, grouped on'], 'decimals': 0,
                        'series': [{'label': 'Replays observed', 'value': [0, 0, 0]}],
                        'note': 'Measured as zero in every probe. The cause differs: a host wait with grouped paths off, the weight-scale veto with them on.'},
        'roadmap': roadmap({'v0.4': 'In progress', 'v0.4.1': 'Planned', 'v0.4.2': 'Planned', 'v0.4.3': 'Planned', 'v0.4.4': 'Planned'}),
        'roadmap_note': 'Dated 3 December 2026, morning. v0.3f closed as negative; DSpark next.',
    },
    {
        'id': 'v0-4-dspark', 'date': '2026-12-03', 'version': 'v0.4',
        'title': 'DSpark speculative decoding works, but is slower on this card',
        'status': 'Feasible; not in the release profile',
        'summary': 'Inkling ships a small drafting model that guesses several tokens ahead. Converted and run alongside Inkling, it guessed 43% of tokens correctly with 3-token drafts, but checking the guesses cost more than it saved: decoding was 11% slower on average, and faster only on code.',
        'problem': 'The code supported DSpark, but there was no draft model on the machine to test it.',
        'decision': 'With the owner\'s approval, download the official checkpoint, convert only the drafter, and compare greedy output and speed against Inkling alone on six prompts.',
        'result': 'Target alone: 15.53 tokens/s. DSpark with 3-token drafts: 13.78 tokens/s, 427 of 992 drafted tokens accepted. With 7-token drafts: 11.93 tokens/s, 23% accepted. Four of six outputs (3-token) were identical to the target; the other two differ at near-ties such as "number." versus "number iteratively.". The two code prompts ran about 16% faster. The draft adds about 1.6 GB of VRAM.',
        'limitations': 'One session per setting with six prompts, so these are exploratory numbers. The slowdown comes from verifying several tokens at once, which costs much more than a single token on this backend.',
        'next': 'Leave DSpark out of the release profile and record it as optional for code-heavy use. Revisit if multi-token verification gets faster.',
        'evidence': ['Testing/logs/v04-dspark-20261203/comparison.json', 'Testing/logs/v04-dspark-convert-20261203.log', 'Testing/logs/v04-dspark-draft-sha256-20261203.txt'],
        'diagram': ['Draft guesses 3 or 7 tokens.', 'Inkling checks them in one batch and keeps the matching prefix.', 'Prose: few guesses kept, net slower. Code: many kept, net faster.'],
        'interactive': {'title': 'Decode speed with and without DSpark', 'unit': 'tokens/s, mean of six prompts', 'kind': 'lookup', 'min': 0, 'max': 2, 'step': 1, 'default': 1,
                        'labels': ['Inkling alone', 'DSpark, 3-token drafts', 'DSpark, 7-token drafts'], 'decimals': 2,
                        'series': [{'label': 'Generation speed', 'value': [15.53, 13.78, 11.93]}, {'label': 'Draft acceptance %', 'value': [0, 43.0, 22.9]}],
                        'note': 'Release profile, llama-server, greedy, 128 tokens per prompt, one session per setting. Measured.'},
        'roadmap': roadmap({'v0.4.1': 'In progress', 'v0.4.2': 'Planned', 'v0.4.3': 'Planned', 'v0.4.4': 'Planned'}),
        'roadmap_note': 'Dated 3 December 2026. DSpark closed as feasible but not beneficial on the B580.',
    },
    {
        'id': 'v0-4-1-attention-on-gpu', 'date': '2026-12-03', 'version': 'v0.4.1',
        'title': 'Attention was running on the CPU: moving it to the GPU',
        'status': 'Measured; enabled in the release profile',
        'summary': 'New GPU monitoring showed generation slowing sharply as context grew. The cause: the Intel GPU code could not run Inkling\'s attention with its position bias, so every attention layer ran on the CPU. Porting that support to the GPU made prompt processing 36% faster and generation 25% faster at short context, and 2.2 to 2.6 times faster at 4,000 tokens.',
        'problem': 'At 8,000 tokens of context, generation dropped from 10.8 to 4.0 tokens/s, and the model could not reach 32,000 tokens at all. The scheduler debug log showed all 336 attention operations per run on the CPU, with the whole conversation memory copied off the GPU for every layer.',
        'decision': 'Port the existing NVIDIA (CUDA) support for this kind of attention bias into the Intel kernels, behind a new opt-in switch, and keep the old path as the default until it is proven. Fix a second, smaller leak where a scaling step in the expert router also went to the CPU.',
        'result': 'All 4,424 attention backend tests pass with the switch on (4,390 with it off). With it on, all 336 attention operations run on the GPU and each graph has 2 CPU/GPU hand-offs instead of 289. Eight independent sessions, every on-session faster than every off-session: PP512 103.97 to 141.32 tokens/s (+35.9%), TG128 12.97 to 16.23 (+25.1%); at 4,096 tokens of context PP512 63.13 to 140.69 (+122.9%) and TG128 6.39 to 16.31 (+155.3%). The router fix alone lifted the default path from 85.3 to 104.0 PP. Against an independent CPU-only reference, the new path is as accurate as the old one (batched mean KL 0.00424 versus 0.00468).',
        'limitations': 'Measured with the conservative F32 profile and grouped expert paths off. Decode against the CPU-only reference has mean KL 0.0074 (old path 0.0070), above the provisional 0.005 limit for both. Four separate crash bugs were found and fixed on the way; two also crash the older 30 November build.',
        'next': 'Re-measure memory and context limits with attention on the GPU, then run the stability soak.',
        'evidence': ['Testing/logs/v041-indexed-bias-20261203-r2/summary.json', 'Testing/logs/v041-cpu-reference-20261203/', 'Testing/logs/v041-fa-regression-bias{0,1}-20261203.log', 'Testing/logs/v041-sched-debug-fa-placement-20261203.log', 'ggml/src/ggml-sycl/fattn-tile.hpp', 'ggml/src/ggml-sycl/fattn-vec.hpp'],
        'diagram': ['Before: each layer does experts on the GPU, copies memory to the CPU, does attention on the CPU, copies back.', 'After: the position bias is looked up inside the GPU attention kernel; no dense bias mask, no copies.', 'Result: 289 hand-offs per graph down to 2; speed no longer falls with context.'],
        'interactive': {'title': 'Speed before and after moving attention to the GPU', 'unit': 'tokens/s, mean of four sessions', 'kind': 'lookup', 'min': 0, 'max': 3, 'step': 1, 'default': 3,
                        'labels': ['PP512 at 0 context', 'TG128 at 0 context', 'PP512 at 4,096 context', 'TG128 at 4,096 context'], 'decimals': 2,
                        'series': [{'label': 'Attention on CPU (switch off)', 'value': [103.97, 12.97, 63.13, 6.39]},
                                   {'label': 'Attention on GPU (switch on)', 'value': [141.32, 16.23, 140.69, 16.31]}],
                        'note': 'Build 70eb4b5, F32 profile, grouped gates off, b/ub 512, F16 KV, flash attention on, two repetitions per session, order 0,1,1,0,1,0,0,1. Measured.'},
        'roadmap': roadmap({'v0.4.2': 'In progress', 'v0.4.3': 'Planned', 'v0.4.4': 'Planned'}),
        'roadmap_note': 'Dated 3 December 2026. v0.4.1 complete; the switch is on in the release profile, compiled default off.',
    },
    {
        'id': 'v0-4-2-context', 'date': '2026-12-03', 'version': 'v0.4.2',
        'title': 'From 8,000 to 64,000 tokens of context',
        'status': 'Measured',
        'summary': 'With attention on the GPU, the large temporary bias table is gone. Inkling now runs at 64,000 tokens of context with full-precision KV cache at about 15 tokens/s generation, where this morning it crashed at 16,000 and could not allocate memory at 32,000.',
        'problem': 'At 16,000 tokens a GPU gather overflowed its launch size and crashed; at 32,000 and 64,000 the temporary bias table needed 3.4 GB and 6.6 GB of extra VRAM.',
        'decision': 'Fix the gather overflow, then re-run the memory sweep with the release profile, sampling actual per-process VRAM from the driver four times a second.',
        'result': 'F16 KV: peak VRAM 9,776 MiB at 0 context, 10,962 MiB at 32,768 and 11,984 MiB at 65,536, with the scratch buffer flat at about 790 MiB. Generation 15.75, 14.48 and 15.28 tokens/s at those depths. Q8_0 KV at 65,536 used 10,910 MiB but decoded at 13.59 tokens/s; at 131,072 it was refused cleanly for lack of 1 GB of VRAM.',
        'limitations': 'One run per point, so speeds are indicative. Peak VRAM is a sampled maximum and can miss very short spikes. Host memory not mapped to the model file grows by about 40 MiB per 1,000 tokens of context, which was not investigated.',
        'next': 'Keep F16 KV as the default with 64k as the practical ceiling, and run the v0.4.4 stability soak.',
        'evidence': ['Testing/logs/v042-sweep-20261203/', 'Testing/logs/v042-sweep-20261203-r2/summary.json', 'Testing/scripts/xe-gpu-sampler.py'],
        'diagram': ['VRAM = model 8,469 MiB + KV cache + about 790 MiB scratch + desktop.', 'KV cache grows about 1 GiB per 32,000 tokens with F16.', '64k fits with about 230 MiB to spare; 128k needs Q8_0 and still does not fit.'],
        'interactive': {'title': 'VRAM and speed by context depth (F16 KV)', 'unit': 'GiB and tokens/s', 'kind': 'lookup', 'min': 0, 'max': 4, 'step': 1, 'default': 4,
                        'labels': ['0', '8,192', '16,384', '32,768', '65,536'], 'decimals': 1,
                        'series': [{'label': 'Peak VRAM (GiB, card total 11.93)', 'value': [9.55, 9.96, 10.20, 10.71, 11.70]},
                                   {'label': 'Generation (tokens/s)', 'value': [15.75, 16.05, 15.88, 14.48, 15.28]}],
                        'note': 'Release profile, llama-bench -p 512 -n 32 -d <depth>, one process per point, xe fdinfo VRAM sampled every 0.25 s (GiB = MiB / 1024). Prompt processing at the same depths: 132.8, 136.7, 136.0, 129.5 and 108.5 tokens/s. Measured.'},
        'roadmap': roadmap(),
        'roadmap_note': 'Dated 3 December 2026. v0.4 to v0.4.3 complete; v0.4.4 regression and stability in progress; secondary models stay blocked until the owner accepts v0.4.5.',
    },
]

ids = {e['id'] for e in d['devlog']}
for e in entries:
    if e['id'] not in ids:
        d['devlog'].append(e)

ms = {m['version']: m for m in d['milestones']}
upd = {
    'v0.3e': ('Battlemage XMX optimisation', 'The F16 tile difference is under 2% in isolation and not visible on the whole model; the shipped tile stays.', 'Complete'),
    'v0.3f': ('SYCL Graph compatibility', 'Graphs are disabled for Inkling by the expert routing host wait and the weight-scale veto; no replay. Default stays off.', 'Complete (negative)'),
    'v0.4': ('DSpark speculative decoding feasibility', 'Works with a converted draft: 43% acceptance at 3-token drafts but 11% slower decoding overall, faster only on code. Not in the release profile.', 'Complete'),
    'v0.4.1': ('Inkling CPU/GPU workload optimisation', 'Attention ran on the CPU for every layer. SYCL indexed bias moves it to the GPU: PP512 +35.9% and TG128 +25.1% at short context, 2.2 to 2.6 times faster at 4k. Enabled in the release profile.', 'Complete'),
    'v0.4.2': ('Inkling VRAM/RAM/context optimisation', 'Context ceiling raised from 8k to 64k with F16 KV (11,984 MiB peak); 16k crash fixed; scratch memory no longer grows with context.', 'Complete'),
    'v0.4.3': ('Deferred fusion and ESIMD review', 'Q2_0 fusion, IQ fusion and NVFP4 ESIMD stay deferred: no whole-model hotspot evidence once attention moved to the GPU.', 'Complete'),
}
for v, (title, text, status) in upd.items():
    if v in ms:
        ms[v].update(title=title, text=text, status=status)
    else:
        d['milestones'].append({'version': v, 'title': title, 'text': text, 'status': status})

model = next(m for m in d['models'] if m['name'].startswith('Inkling'))
names = {r['name'] for r in model['runs']}
for r in [
    {'name': 'v0.4.1 F32 attention on CPU', 'pp': 103.969, 'tg': 12.973, 'note': 'Build 70eb4b5, GGML_SYCL_FA_INDEXED_BIAS=0, grouped gates off; PP512/TG128 at depth 0; 4 independent sessions x 2 repetitions; b/ub 512, F16 KV, flash attention on.'},
    {'name': 'v0.4.1 F32 attention on GPU (release profile)', 'pp': 141.316, 'tg': 16.227, 'note': 'Build 70eb4b5, GGML_SYCL_FA_INDEXED_BIAS=1, grouped gates off; PP512/TG128 at depth 0; 4 independent sessions x 2 repetitions; b/ub 512, F16 KV, flash attention on.'},
]:
    if r['name'] not in names:
        model['runs'].append(r)

d['stage'] = ('Current milestone v0.4.4: final regression and stability for the Inkling release candidate. '
              'Attention now runs on the GPU in the release profile (PP512 141 and TG128 16.2 tokens/s at short context, '
              '64k context fits), DSpark works but is slower on this card, and SYCL Graph stays off. '
              'Secondary models remain blocked until the owner accepts v0.4.5.')
d['updated'] = '2026-12-03'
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
print('devlog', len(d['devlog']), 'milestones', len(d['milestones']), 'inkling runs', len(model['runs']))
