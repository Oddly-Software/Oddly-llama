#!/usr/bin/env python3
"""Add the overnight model test, review items U1-U7 and Caveling 2 Mini (8-9 December 2026) to the research site data.json. Safe to rerun.
Figures come from research-handover/docs/PROJECT-HANDOVER.md, CODE-REVIEW-20261208.md ("U1 result" to "U7 result") and MODEL-CANDIDATES.md ("Result, 8-9 December 2026")."""
import json
import sys
from pathlib import Path

site = Path(sys.argv[1])
p = site / 'data.json'
d = json.loads(p.read_text())


def roadmap(review, review_status, caveling_status):
    rows = [
        ('v0.4.5', 'Inkling 2 Mini (optimised)', 'Complete'),
        ('Sync 1', 'First llama.cpp update', 'Complete'),
        ('Sync 2', 'Second llama.cpp update', 'Complete'),
        ('v0.5', 'Mellum 2.1 12B-A2.5B (optimised)', 'Complete'),
        ('Sync 3', 'Third llama.cpp update (merged and built, checks not yet run)', 'Deferred'),
        ('Strata', 'Comparison with the Strata engine: measured; reading its code set aside (owner, 8 December)', 'Complete'),
        ('Overnight', 'Every model that fits the card tested once, even if it fails', 'Complete'),
        ('Review', review, review_status),
    ]
    if caveling_status:
        rows.append(('Caveling', 'Caveling 2 Mini as the everyday Inkling file', caveling_status))
    rows += [
        ('Target 3', 'Gemma 4 12B (QAT and UD files): accuracy work first', 'Planned'),
        ('Target 4', 'Gemma 4 26B-A4B (card and main-memory split)', 'Planned'),
        ('Target 5', 'Qwen 3.8 27B', 'Planned'),
        ('v1.0', 'Production release covering every optimised target', 'Planned'),
        ('Oddly bench', 'Own model benchmark suite: showcase and quick set built, rest paused', 'Deferred'),
    ]
    return [{'version': v, 'title': t, 'status': s} for v, t, s in rows]


def lookup(title, labels, series, note, decimals=1):
    return {'title': title, 'unit': 'measure', 'kind': 'lookup', 'min': 0, 'max': len(labels) - 1, 'step': 1, 'default': 0,
            'labels': labels, 'decimals': decimals,
            'series': [{'label': l, 'value': v} for l, v in series], 'note': note}


ENTRIES = [
    {
        'id': 'overnight-all-models-2026-12-08', 'date': '2026-12-08', 'version': 'Overnight',
        'title': 'Every model that fits the card, tested in one night: fast, but seven of nine miss the accuracy limits',
        'status': 'Measured; each problem became a review item',
        'summary': 'Before working on the next targets one at a time, every model on disk that had not been worked on yet was run through the same speed, memory and accuracy checks overnight. Most run fast on the card, but their answers drift further from the processor-only reference than Inkling and Mellum do.',
        'problem': 'Gemma 4 12B, Gemma 4 26B-A4B, Qwen 3.8 27B and the rest had only been looked at one by one. A single unattended batch would show where each one stands and which problems are shared, before choosing what to fix first.',
        'decision': 'Owner decisions, 8 December 2026: test every model on disk that has not been worked on, even if it fails; no downloads; models too big for the card wait until a card fault seen on the way is understood. A code review against our paper archive was written first, and the night\'s findings re-ordered it into items U1 to U9.',
        'result': ('Writing speed, tokens/s: Gemma 4 12B 47.5, LFM2.5 24B 80, MiniCPM5 15B 74.9, Gemma 4 E4B 65.8, Qwen3-VL 8B 67.6, Ornith 9B 53.7, Qwen 3.8 27B 15.2, Ternary Bonsai 27B 10.4. '
                   'Accuracy is the main open problem: Gemma 4 12B badly (one word at a time KL 0.371 against a limit of 0.010), and LFM2.5, MiniCPM5, Ornith, Gemma 4 E4B and Qwen3-VL by smaller margins; Qwen 3.8 and Bonsai pass. '
                   'Inkling and Mellum still pass with the same build and method, so the method itself was sound. Qwen3-VL is a plain dense model, so the cause could not be only in the expert (MoE) code. '
                   'Three batched checks crashed with "out of resources" (Qwen 3.8, Bonsai, Gemma 4 12B UD). '
                   'The card\'s engine reset twice: once when chat memory for 262,144 tokens overfilled the card (the memory guard only counts the model, not the chat memory), and once while loading Gemma 4 26B-A4B split between card and main memory, a copy-engine fault that is not yet understood. After the second reset testing stopped for the night as planned, then restarted for the models that fit. '
                   'The driver deletes its crash reports after about five minutes, so the evidence for those resets was lost; a one-time setup now copies every report to disk.'),
        'limitations': 'One run per model, unattended. Files bigger than about 11 GB got no accuracy check, because their processor-only reference does not fit in main memory. The five models that must be split between card and main memory (Gemma 4 26B-A4B, Qwen 4 35B-A3B in two files, Qwen 3.6 35B-A3B, MiniCPM-V 4.7) were not run after the second reset.',
        'next': 'Owner decision, 8 December 2026 (about 07:40 AWST): work through the review items in order, U1 first (is the processor reference itself part of the gap?), with a handover after each.',
        'evidence': ['Testing/logs/overnight-20261208/summary.md', 'research-handover/scripts/overnight-20261208-all-models.sh',
                     'research-handover/scripts/install-devcoredump-capture.sh', 'research-handover/docs/CODE-REVIEW-20261208.md'],
        'diagram': ['Speed, longest chat that fits, and accuracy against the processor for every model that fits.',
                    'A guard skips memory sizes predicted to overfill the card after the first reset.',
                    'Each problem found becomes a numbered review item.'],
        'interactive': lookup('Overnight results by model',
                              ['Gemma 4 12B QAT', 'LFM2.5 24B-A2B', 'MiniCPM5 15B-A2.5B', 'Ornith 1.5 9B', 'Qwen3-VL 8B', 'Gemma 4 E4B', 'Qwen 3.8 27B', 'Ternary Bonsai 2.5 27B'],
                              [('Writing speed (tokens/s)', [47.5, 80.0, 74.9, 53.7, 67.6, 65.8, 15.2, 10.4]),
                               ('Drift from the processor, one word at a time (KL x 1000; limit 10)', [371.0, 12.1, 9.9, 7.2, 4.9, 4.1, 2.6, 0.2])],
                              'TG128 with the release profile; KL is the decode check against the processor-only reference, multiplied by 1000. Some models pass on KL but fail on top-word agreement (Ornith 97.6%, Qwen3-VL 97.3%, Gemma 4 E4B 97.6% against a 98% limit). 8 December 2026. Measured.'),
        'roadmap': roadmap('Code review items U1-U9: written, work starts with U1', 'In progress', None),
        'roadmap_note': 'Dated 8 December 2026, 06:20 AWST.',
    },
    {
        'id': 'u1-u2-reference-spread-2026-12-08', 'date': '2026-12-08', 'version': 'Review U1-U2',
        'title': 'Two correct processor builds disagree as much as the card does: most of the accuracy gap is the models, not the card',
        'status': 'Measured; accuracy rule changed by the owner',
        'summary': 'Every accuracy figure compares the card against one processor-only run. Building the processor version a second way, with a different compiler, showed that the processor does not agree with itself on the new models either. On most of them the card is inside that spread.',
        'problem': 'The processor reference was built with the compiler\'s fast maths, which reorders sums and approximates some functions. If the reference is itself off, the card could be blamed for differences that are not its fault.',
        'decision': 'U1: build two extra processor-only versions (gcc, and Intel\'s compiler with exact maths everywhere) and score them against each other. U2: compare the builds layer by layer on Gemma 4 12B to find where they part. No card work and no engine change.',
        'result': ('Exact maths is not the cause: the exact build still disagrees with gcc. Each build repeats itself exactly, yet two correct builds differ by as much as the card does: Qwen3-VL 0.0036, Gemma 4 E4B 0.0051, Ornith 0.0059, LFM2.5 0.0129, MiniCPM5 0.0130, Gemma 4 12B 0.198 (batched mean KL). '
                   'So Gemma 4 E4B, Qwen3-VL, LFM2.5 and MiniCPM5 show no card fault; Ornith is about twice its spread. '
                   'Gemma 4 E4B\'s "failed" perplexity was a measuring fault: the saved reference cuts off very unlikely words, so it reads 3.7% low; the real card figure is within 0.14%. '
                   'U2: no single wrong operation. In Gemma 4 12B a tiny difference first shows in layer 1 and grows layer by layer; the biggest jumps are where an attention result is projected down to a much smaller number (heavy cancellation) and a norm then scales it back up, so rounding becomes a large share of the answer. The standard Q5 file does the same (spread 0.152), so it is the model, not the QAT file. At the worst words one build confidently says a digit where the other says the right word, and neither build is always the wrong one.'),
        'limitations': 'Not shown: whether a higher-precision Gemma 4 12B file would remove the spread (not on disk; download skipped for now by the owner). Processor builds only for U2.',
        'next': 'Owner decision, 8 December 2026 (about 09:55 AWST): judge each model\'s card accuracy against its own processor-to-processor spread (rule added to VALIDATION.md). Next: U3, the out-of-resources crash.',
        'evidence': ['Testing/logs/u1-reference-precision-20261208/', 'Testing/logs/u2-first-divergence-20261208/',
                     'research-handover/scripts/u1-reference-precision.sh', 'research-handover/scripts/kld-per-token.py'],
        'diagram': ['Build the processor version three ways and score them against each other.',
                    'Compare that spread with the card\'s distance from the reference.',
                    'Gemma 4 12B: dump every layer and find where the builds part.'],
        'interactive': lookup('Card against processor, compared with processor against processor',
                              ['Qwen3-VL 8B', 'Gemma 4 E4B', 'Ornith 1.5 9B', 'LFM2.5 24B-A2B', 'MiniCPM5 15B-A2.5B', 'Gemma 4 12B QAT'],
                              [('Two processor builds (KL x 1000)', [3.6, 5.1, 5.9, 12.9, 13.0, 198.0]),
                               ('Card against the processor (KL x 1000)', [7.5, 4.4, 10.4, 15.0, 13.5, 101.0])],
                              'Batched mean KL over the test text, multiplied by 1000. Processor pair: gcc build against the reference build. Card: release profile against the same reference. 8 December 2026. Measured.'),
        'roadmap': roadmap('Code review: U1 and U2 answered; U3-U9 to go', 'In progress', None),
        'roadmap_note': 'Dated 8 December 2026, 09:50 AWST.',
    },
    {
        'id': 'u3-slice-conversion-2026-12-08', 'date': '2026-12-08', 'version': 'Review U3',
        'title': 'The out-of-resources crash is fixed: big output weights are now converted in slices',
        'status': 'Fixed; switch in the release profile',
        'summary': 'The batched accuracy check crashed on Qwen 3.8 27B, Ternary Bonsai 27B and Gemma 4 12B UD. Scoring a whole 512-token batch converted the vocabulary-sized output weight to full precision in one piece, 3.75 to 4.7 GB on top of the model.',
        'problem': 'Speed tests never hit this, because they only score the last word; the accuracy check scores every word. So the crash blocked the accuracy check on three models.',
        'decision': 'New switch GGML_SYCL_MUL_MAT_SLICE_MB converts and multiplies in row slices that fit a size cap. Weights stored in the card\'s rearranged (reordered) layout keep each part of a block as one long run for the whole matrix, so each slice copies its share out first. Owner decision, 8 December 2026: put it in the release profile at 256 MB.',
        'result': ('All three checks now run. Bonsai 0.00008 and Qwen 3.8 0.0028 batched mean KL, inside the limits; Gemma 4 12B UD 0.155 against its own processor spread of 0.152, within the error bars. Peak card memory 8.5, 10.2 and 9.9 GB. '
                   '16 new backend tests pass with the switch off and on; with the reordered handling deliberately broken, 11 of them fail, which shows the tests really exercise the rearranged weights. '
                   'Inkling and Mellum are unchanged with the switch; Qwen3-VL identical to the last digit, with peak memory down from 8.4 to 6.2 GB.'),
        'limitations': 'This build has the F16 library route compiled out, so its sliced code compiles but was not exercised.',
        'next': 'Merged and pushed. Next: U4, Gemma 4 12B\'s MTP helper.',
        'evidence': ['Testing/logs/u3-mul-mat-slices-20261208/', 'research-handover/scripts/u3-mul-mat-slices.sh'],
        'diagram': ['Find the line that runs out of card memory.',
                    'Convert the weight in slices that fit, reorder-aware.',
                    'Backend tests, a negative control, then the three accuracy checks.'],
        'interactive': lookup('Batched accuracy checks that used to crash',
                              ['Ternary Bonsai 2.5 27B', 'Qwen 3.8 27B', 'Gemma 4 12B UD'],
                              [('Card against the processor (KL x 1000)', [0.08, 2.8, 155.0]),
                               ('Limit, or the model\'s own processor spread (KL x 1000)', [5.0, 5.0, 152.0]),
                               ('Peak card memory (GB)', [8.5, 10.2, 9.9])],
                              'Batched mean KL, 256 MB slices, release profile. Before the fix all three crashed. 8 December 2026. Measured.', decimals=2),
        'roadmap': roadmap('Code review: U1-U3 done; U4-U9 to go', 'In progress', None),
        'roadmap_note': 'Dated 8 December 2026, 10:10 AWST.',
    },
    {
        'id': 'u4-gemma12-helper-2026-12-08', 'date': '2026-12-08', 'version': 'Review U4',
        'title': 'Gemma 4 12B with its small helper model writes 2.1 times faster',
        'status': 'Measured; adopted by the owner',
        'summary': 'Gemma 4 12B ships with a small MTP helper that guesses the next few words for the big model to check at once. Guessing three words ahead, Gemma writes at 94 tokens/s instead of 45.',
        'problem': 'The overnight run showed the helper was worth having, but each setting had only one session, and nobody had checked whether checking several guessed words at once changes accuracy.',
        'decision': 'Try 3, 4 and 5 guessed words, confirm the best in eight alternating sessions, try Gemma\'s own sampling settings, a live check through the launcher, and an accuracy check at the batch sizes the helper produces.',
        'result': ('Three words is the best: 94.3 +/- 0.7 against 44.6 tokens/s, every helper session faster than every plain one; 4 words 90.8, 5 words 84.8. With Gemma\'s own sampling 87.5 against 44.6. Live through the launcher 103-108 against 42.5, and the code in all three answers ran and passed its own tests. The helper costs 342 MiB of card memory. '
                   'Accuracy: checking several words at once is no further from the processor than checking one, so the helper does not lower accuracy. But on the card the one-word and several-word routes differ from each other about 13 times more than on the processor, which Gemma magnifies; this went to U5. '
                   'Found on the way: a "no helper" setting in the launcher did not turn the helper off, because the option adds to a list; a new HELPER=0 setting fixes that.'),
        'limitations': 'Not measured: helper speed with long inputs (Mellum\'s helper stopped helping past about 32K tokens), card memory at the full 64K window with the helper, the UD file with the helper.',
        'next': 'Owner decision, 8 December 2026 (about 12:20 AWST): Gemma 4 12B runs with the helper guessing 3 words. Next: U5, answers that do not repeat on the card.',
        'evidence': ['Testing/logs/u4-gemma12-helper-20261208/', 'research-handover/scripts/u4-gemma12-helper.sh'],
        'diagram': ['Screen 3, 4 and 5 guessed words.',
                    'Eight alternating sessions for the best one, plus a live launcher check.',
                    'Accuracy at the batch sizes the helper makes the model check.'],
        'interactive': lookup('Gemma 4 12B writing speed by number of guessed words',
                              ['No helper', '1 word', '2 words', '3 words', '4 words', '5 words'],
                              [('Writing speed (tokens/s)', [44.6, 70.3, 86.7, 94.3, 90.8, 84.8])],
                              'Greedy, nine showcase prompts. 1 and 2 words: overnight screen, one session each. 3 words and no helper: eight alternating sessions. 4 and 5: one session each. 8 December 2026. Measured.'),
        'roadmap': roadmap('Code review: U1-U4 done; U5-U9 to go', 'In progress', None),
        'roadmap_note': 'Dated 8 December 2026, 12:40 AWST.',
    },
    {
        'id': 'u5-repeatable-answers-2026-12-08', 'date': '2026-12-08', 'version': 'Review U5',
        'title': 'Answers on the card now repeat exactly, at no measurable speed cost',
        'status': 'Fixed; switch in the release profile',
        'summary': 'Asking the same question twice with the same settings could give different answers on the card. The cause was a maths library that adds numbers up in a different order each run; one switch makes it keep the same order.',
        'problem': 'If the same request gives different answers, small differences between two builds cannot be measured, and Gemma 4 12B turned a one-in-a-million difference into a different word within 10 to 80 words.',
        'decision': 'A new server test sends the same request three times and keeps every word with its top five probabilities. Switching one thing off at a time found the culprit: the oneDNN matrix multiply that reads prompts. New switch GGML_SYCL_DNN_DETERMINISTIC asks oneDNN for a fixed order. Owner decision, 8 December 2026: in the release profile.',
        'result': ('With the switch, Gemma 4 12B and Mellum repeat word for word and probability for probability, within one server and across fresh servers; Inkling\'s batched check repeats exactly (it was 0.002 apart). '
                   'Speed on Gemma 4 12B, three rotated rounds: prompt reading 427.7 against 427.3 tokens/s, writing 44.6 against 44.5, no measurable cost; Inkling and Mellum vary too much between rounds to resolve under about 5%. 2,725 of 2,725 matrix tests pass both ways. '
                   'The one-word against several-word route gap from U4 is rounding: on calmer models it is a fifth of their processor spread (Qwen3-VL 0.00076, Gemma 4 E4B 0.00095), so Gemma 4 12B\'s 0.24-0.29 is its own magnification. '
                   'Side finding: with the card\'s matrix engines (XMX) switched off, the batched check does not repeat; the release profile does not use that path.'),
        'limitations': 'Not measured: prompts longer than 2,048 tokens, other models\' chat repeatability, and repeatability with the helper on. Accuracy figures taken before this switch carry run-to-run noise. Making the card give the same result whatever the batch size (review item C1) stays open as a larger step.',
        'next': 'Merged and pushed. Next: U6, Ternary Bonsai writes slowly.',
        'evidence': ['Testing/logs/u5-repeatability-20261208/', 'research-handover/scripts/u5-repeatability.sh',
                     'research-handover/scripts/u5-server-repeat.py'],
        'diagram': ['Same request three times on one server, every probability kept.',
                    'Switch one thing off at a time until the answers match.',
                    'Fix behind a switch; repeat across fresh servers and time it.'],
        'interactive': lookup('Gemma 4 12B speed with and without the fixed adding order',
                              ['Prompt reading, 512 tokens (tokens/s)', 'Prompt reading, 2,048 tokens (tokens/s)', 'Writing (tokens/s)'],
                              [('Release profile before', [427.7, 425.0, 44.6]),
                               ('With GGML_SYCL_DNN_DETERMINISTIC', [427.3, 424.8, 44.5])],
                              'llama-bench, three rounds in rotated order, means. 8 December 2026. Measured.'),
        'roadmap': roadmap('Code review: U1-U5 done; U6-U9 to go', 'In progress', None),
        'roadmap_note': 'Dated 8 December 2026, 13:05 AWST.',
    },
    {
        'id': 'u6-bonsai-q2-reorder-2026-12-08', 'date': '2026-12-08', 'version': 'Review U6',
        'title': 'Ternary Bonsai writes 3.6 times faster after a layout fix for its 2-bit weights',
        'status': 'Fixed; switch in the release profile',
        'summary': 'Ternary Bonsai 27B wrote at 10 tokens/s from a 7.3 GB file, slower than Qwen 3.8 from a bigger one. Its 2-bit (Q2_0) weights were never put in the card\'s faster layout, so the card read them two bytes at a time.',
        'problem': 'Everything already ran on the card, so this was not a fallback to the processor: the plain-layout kernel reached about 75 GB/s where other formats reach 300-400.',
        'decision': 'New switch GGML_SYCL_Q2_0_REORDER rearranges dense Q2_0 weights like Q4_0 on first use and adds a matching one-word kernel; the conversion for bigger batches, the word lookup and U3\'s slices read the new layout. Expert weights (Inkling\'s) are never rearranged. Owner decision, 8 December 2026: in the release profile.',
        'result': ('Ternary Bonsai 2.5 27B writes 34.9 instead of 9.8 tokens/s (3.6x), Bonsai 2 9B 75.6 instead of 29.7 (2.5x); prompt reading unchanged. The output weight now reads at about 410 GB/s, near the card\'s limit. '
                   'Accuracy one word at a time KL 0.00024 (0.00018 before), batched identical; Inkling repeats exactly; 342 of 342 Q2_0 backend tests pass off, on, and on with 1 MiB slices. About 100 MiB more card memory at peak. '
                   'Found on the way: a first version made 16-128-word prompts about 30% slower because each work item wrote 16 values; rewritten to one store each before measuring. '
                   'New U9: prompts of 9 to about 256 words are slow on Q2_0 (16 words read at 28 tokens/s against 131 for 8), true before this change as well.'),
        'limitations': 'No Bonsai processor-to-processor spread measured (every figure is inside the fixed limits). Mellum and Gemma have no Q2_0 weights and were not rerun.',
        'next': 'Merged and pushed. Next: U7, the chat memory format per model.',
        'evidence': ['Testing/logs/u6-bonsai-decode-20261208/', 'research-handover/scripts/u6-bonsai-decode.sh'],
        'diagram': ['Time one weight at Bonsai\'s shapes against formats twice its size.',
                    'Rearrange Q2_0 like Q4_0 and add a matching kernel, behind a switch.',
                    'Backend tests, accuracy, four alternating sessions, a live check.'],
        'interactive': lookup('Ternary Bonsai before and after the layout switch',
                              ['Bonsai 2.5 27B writing (tokens/s)', 'Bonsai 2 9B writing (tokens/s)', 'Bonsai 2.5 27B prompt reading, 512 tokens (tokens/s)'],
                              [('Switch off', [9.80, 29.7, 216.7]),
                               ('Switch on', [34.9, 75.6, 216.7])],
                              'llama-bench, four alternating sessions each, means. 8 December 2026. Measured.'),
        'roadmap': roadmap('Code review: U1-U6 done; U7 to go, U8 in place, U9 noted', 'In progress', None),
        'roadmap_note': 'Dated 8 December 2026, 14:30 AWST.',
    },
    {
        'id': 'u7-q8-chat-memory-2026-12-08', 'date': '2026-12-08', 'version': 'Review U7',
        'title': 'Compressed chat memory is now faster than full-size on long chats, and is chosen per model',
        'status': 'Fixed; switch in the release profile',
        'summary': 'Storing chat memory in 8-bit form (Q8_0) halves its size, but on some models it made long chats slower. The card\'s attention kernel copied that memory through a small shared scratch area that became the bottleneck.',
        'problem': 'Overnight, Q8_0 chat memory was faster than full-size for Gemma, MiniCPM5 and LFM2.5 but slower for Qwen3-VL, so there was no single best setting.',
        'decision': 'New switch GGML_SYCL_FA_DPAS_Q8_DIRECT reads Q8_0 memory directly for heads of size 128, as the other sizes already did. Owner decisions, 8 December 2026: in the release profile; Mellum moves to Q8_0 memory after its 8K accuracy check passed; the models not yet optimised use Q8_0 in the launcher; Gemma 4 12B keeps full-size until its accuracy work is done; Inkling keeps full-size (its attention uses another kernel, no gain).',
        'result': ('Attention at a 32K history, Qwen3-VL layout: 561 microseconds before, 284 after (full-size 363). Writing speed with Q8_0 memory: Qwen3-VL 8B at 32K 40.7 tokens/s (full-size 36.0, before 29.2), MiniCPM5 at 64K 67.2 (38.2, 54.6), Mellum at 64K 77.4 (70.6, 72.2). Short chats and accuracy unchanged; 4,573 of 4,573 attention tests pass both ways; live Mellum chat 92.8 tokens/s. Q8_0 also needs 0.4-2.2 GB less card memory. '
                   'Found on the way: the slow copy path came with the upstream code and was probably tuned on another card.'),
        'limitations': 'Not done: Mellum\'s own settings with its helper at 64K in alternating sessions; Q4_0 chat memory. The Q8_0 window lengths in the launcher for the models not yet optimised are estimates until each model\'s turn.',
        'next': 'Merged and pushed. Next: Caveling 2 Mini (owner decision, 8 December 2026).',
        'evidence': ['Testing/logs/u7-kv-format-20261208/', 'research-handover/scripts/u7-kv-format.sh'],
        'diagram': ['Time the attention kernel per memory format at real model layouts.',
                    'Read Q8_0 rows directly instead of through the scratch area, behind a switch.',
                    'Attention tests, accuracy, alternating sessions, choose per model.'],
        'interactive': lookup('Writing speed on long chats by chat memory format',
                              ['Qwen3-VL 8B at 32K', 'MiniCPM5 15B at 64K', 'Mellum 2.1 at 64K'],
                              [('Full-size (F16)', [36.0, 38.2, 70.6]),
                               ('Q8_0, before the fix', [29.2, 54.6, 72.2]),
                               ('Q8_0, with the fix', [40.7, 67.2, 77.4])],
                              'Tokens/s, llama-bench, 64 written tokens, two alternating sessions, release profile (not Mellum\'s own settings). 8 December 2026. Measured.'),
        'roadmap': roadmap('Code review: U1-U7 done; U8 in place; U9 and the C items wait', 'Complete', 'Planned'),
        'roadmap_note': 'Dated 8 December 2026, 17:50 AWST.',
    },
    {
        'id': 'caveling-2-mini-2026-12-09', 'date': '2026-12-09', 'version': 'Caveling',
        'title': 'Caveling 2 Mini: Inkling retrained to think less is now the everyday Inkling file',
        'status': 'Measured; adopted by the owner',
        'summary': 'Caveling 2 Mini is Inkling 2 Mini with its attention retrained so it thinks less before answering. On the card it gives the same accuracy and speed as our Inkling file, thinks about a third less, answers about a quarter sooner and uses about 470 MiB less card memory.',
        'problem': 'Inkling often spends its whole answer allowance thinking. A version that reaches the answer sooner would be more useful, if it keeps accuracy and runs as well on the card.',
        'decision': 'Before any run, check the card supports the two weight formats Caveling uses for some expert layers (IQ4_NL and IQ1_M, where our Inkling file uses NVFP4); otherwise those layers would quietly run on the processor. Then accuracy against a processor-only run of the Caveling file, eight alternating speed sessions, and the nine showcase prompts through the server at the owner\'s Inkling setting (reasoning effort 0.1).',
        'result': ('Both formats are supported for expert layers (18 of 18 backend tests pass). Accuracy: batched KL 0.0030, same top word 98.5% (Inkling 0.0044, 98.5%). Speed equal: writing 17.2 against 17.4 tokens/s, prompt reading 137.0 against 137.9. '
                   'Thinking: 13,130 tokens against 18,934 over nine prompts (31% less; 63% less leaving out the lighthouse prompt); 6 of 9 pages finished against 5, and every finished page\'s code passes a syntax check. '
                   'In strict greedy mode Caveling looped while thinking on the lighthouse prompt; with the server\'s normal sampling it did not loop in three tries and answered each time, while Inkling thought to the limit all three times. '
                   'Greedy answers repeat exactly on this model (9 of 9, twice), so the differences are the models\', not noise.'),
        'limitations': 'The 470 MiB memory saving is not yet explained (the NVFP4 layers are the likely place to look). At a 64K window Caveling leaves under 1 GB for the desktop. A program the owner compiled at about 00:20-00:39 AWST slowed part of the Inkling repeat; those speed figures are left out.',
        'next': 'Owner decisions, 9 December 2026: Caveling is the everyday Inkling file (the launcher\'s "inkling" now runs it; "inkling-orig" runs the original). Also found that our code already has upstream\'s expert cache and disk reading for models bigger than the card, which the review had said we lacked; corrected, and tested after two more upstream changes are brought in. Next: the accuracy work on Gemma 4 12B.',
        'evidence': ['Testing/logs/cav-2-mini-20261208/', 'research-handover/scripts/cav-2-mini.sh',
                     'research-handover/docs/MODEL-CANDIDATES.md'],
        'diagram': ['Check the card supports the new expert-layer formats first.',
                    'Accuracy against the file\'s own processor run; eight alternating speed sessions.',
                    'Nine showcase prompts at the owner\'s setting; repeat check for noise.'],
        'interactive': lookup('Caveling 2 Mini against our Inkling file',
                              ['Thinking tokens, nine prompts (thousands)', 'Showcase pages finished (of 9)', 'Writing speed (tokens/s)', 'Peak card memory (GiB)', 'Drift from the processor (KL x 1000)'],
                              [('Caveling 2 Mini', [13.1, 6.0, 17.2, 9.08, 3.0]),
                               ('Inkling 2 Mini (our file)', [18.9, 5.0, 17.4, 9.55, 4.4])],
                              'Thinking and pages: greedy, 8,192-token limit, reasoning effort 0.1. Speed: eight alternating llama-bench sessions. Memory: llama-bench peak 9,303 against 9,777 MiB. KL: batched mean against each file\'s processor-only run. 8-9 December 2026. Measured.', decimals=2),
        'roadmap': roadmap('Code review: U1-U7 done; U8 in place; U9 and the C items wait', 'Complete', 'Complete'),
        'roadmap_note': 'Dated 9 December 2026, 06:00 AWST.',
    },
]

ids = {e['id'] for e in ENTRIES}
d['devlog'] = [e for e in d['devlog'] if e['id'] not in ids] + ENTRIES

MILESTONES = [
    ('Overnight', 'Every model that fits the card', 'One unattended night: most models run fast on the card, but seven of nine miss the accuracy limits; each problem became a review item.', 'Complete'),
    ('Review', 'Code review items U1-U7', 'The accuracy gap is mostly the models magnifying rounding; four new switches fix a crash, repeatability, Bonsai\'s writing speed (3.6x) and slow compressed chat memory.', 'Complete'),
    ('Caveling', 'Caveling 2 Mini', 'Inkling retrained to think less: same accuracy and speed, about a third less thinking, 470 MiB less card memory. Now the everyday Inkling file.', 'Complete'),
]
for v, t, x, s in MILESTONES:
    d['milestones'] = [m for m in d['milestones'] if m['version'] != v] + [{'version': v, 'title': t, 'text': x, 'status': s}]
for m in d['milestones']:
    if m['version'] == 'Strata':
        m['status'] = 'Complete'
        m['text'] = ('On the B580 with Inkling 2 Mini, ours writes answers 18% faster and is accurate; Strata\'s card prompt path gives wrong results on this file. '
                     'Reading its code for ideas was set aside by the owner on 8 December 2026.')

d['stage'] = ('Inkling 2 Mini (v0.4.5, now run as Caveling 2 Mini) and Mellum 2.1 12B-A2.5B (v0.5) are optimised. '
              'Every model that fits the card was tested; most of the accuracy gap on the new models turned out to be the models magnifying rounding, not the card. '
              'Four new switches fixed a crash, made answers repeat exactly, made Ternary Bonsai write 3.6 times faster and made compressed chat memory fast. '
              'Next: accuracy work on Gemma 4 12B. The third llama.cpp update waits on its branch.')
d['updated'] = '2026-12-09'
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
print('devlog', len(d['devlog']), 'milestones', len(d['milestones']))
