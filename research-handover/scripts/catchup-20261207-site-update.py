#!/usr/bin/env python3
"""Research site catch-up, 7 December 2026: the second llama.cpp update, Mellum v0.5.5 settings, the MTP draft
test, v0.5.8 server check and v0.5.9 Inkling re-check (with the launcher build mix-up). Figures come from
research-handover/docs/PROJECT-HANDOVER.md. Safe to rerun."""
import json
import sys
from pathlib import Path

site = Path(sys.argv[1])
p = site / 'data.json'
d = json.loads(p.read_text())


def roadmap(v05_title, v05_status, sync3_status=None):
    rows = [
        ('v0.4.5', 'Inkling 2 Mini (optimised)', 'Complete'),
        ('Sync 1', 'First llama.cpp update', 'Complete'),
        ('Sync 2', 'Second llama.cpp update', 'Complete'),
        ('v0.5', v05_title, v05_status),
    ]
    if sync3_status:
        rows.append(('Sync 3', 'Third llama.cpp update', sync3_status))
    rows += [
        ('Strata', 'Comparison with the Strata engine on the B580', 'Planned'),
        ('Target 3', 'Gemma 4 12B (QAT and UD files)', 'Planned'),
        ('Target 4', 'Gemma 4 26B-A4B', 'Planned'),
        ('Target 5', 'Qwen 3.8 27B', 'Planned'),
        ('v1.0', 'Production release covering every optimised target', 'Planned'),
        ('Oddly bench', 'Own model benchmark suite: showcase and quick set built, rest paused', 'Deferred'),
    ]
    return [{'version': v, 'title': t, 'status': s} for v, t, s in rows]


EARLY_V05 = roadmap('Mellum 2.1 12B-A2.5B: baseline, expert speed-up and long conversations done; settings, MTP draft and file comparison next', 'In progress')
LATE_V05 = roadmap('Mellum 2.1 12B-A2.5B (optimised; owner coding test to follow)', 'Complete', 'Planned')

sync2 = {
    'id': 'upstream-sync-2026-12-06', 'date': '2026-12-06', 'version': 'Upstream sync 2',
    'title': 'Second llama.cpp update: no change in speed or accuracy for either model',
    'status': 'Measured; accepted by the owner',
    'summary': 'The fork took in the next batch of llama.cpp changes after Mellum\'s long-conversation step. Both optimised models, Inkling 2 Mini and Mellum 2.1, were checked on the merged build overnight and nothing moved.',
    'problem': 'Each update can quietly change speed or accuracy on the card. Mellum was now a second model whose results had to hold, and a new model (Ternary Bonsai) needed a Q2_0 token lookup the card did not have.',
    'decision': 'Merge on a branch, add the Q2_0 token lookup (GET_ROWS) for Ternary Bonsai, build fresh, then check both models against the previous build: backend tests, dispatch, accuracy against the processor-only reference, eight alternating timing sessions each, and a soak on Mellum.',
    'result': ('Backend tests on SYCL0 all pass: FLASH_ATTN_EXT with the indexed bias off and on, MUL_MAT, MUL_MAT_ID, GET_ROWS, SCALE, OUT_PROD. Both models keep 2 graph splits. '
               'Accuracy within every limit and matching earlier values: Inkling batched mean KL 0.0042, top agreement 98.90%, decode 0.0074; Mellum batched 0.0033, top 98.13%, decode 0.0033. '
               'Eight alternating sessions, old / new build: Inkling PP512 136.0 / 135.0, TG128 16.8 / 17.4, TG256 17.1 / 17.1; Mellum PP512 2,426 / 2,464, TG128 83.2 / 82.7, TG256 84.3 / 84.1 tokens/s. '
               'Mellum soak: 52 passes, no failure, card memory flat at 8,579-8,581 MiB.'),
    'limitations': 'One machine, one night. Session-to-session spread on Mellum\'s prompt reading (about 100 tokens/s on the old build) is larger than any difference between the builds.',
    'next': 'Owner decision, 7 December 2026 (morning): accepted, merged into main and pushed. Next: Mellum\'s settings sweep (v0.5.5).',
    'evidence': ['Testing/logs/sync-20261206/', 'Testing/scripts/sync-20261206-checks.sh', 'research-handover/docs/UPSTREAM-SYNC.md'],
    'diagram': ['Merge the upstream changes on a branch and add the Q2_0 token lookup.',
                'Fresh build; tests, dispatch and accuracy for both models.',
                'Eight alternating timing sessions per model and a Mellum soak; owner accepts.'],
    'interactive': {'title': 'Speed: previous build versus merged build', 'unit': 'measure', 'kind': 'lookup',
                    'min': 0, 'max': 3, 'step': 1, 'default': 0,
                    'labels': ['Inkling PP512 (tokens/s)', 'Inkling TG128 (tokens/s)', 'Mellum PP512 (tokens/s)', 'Mellum TG128 (tokens/s)'],
                    'decimals': 1,
                    'series': [{'label': 'Previous build', 'value': [136.0, 16.8, 2425.7, 83.2]},
                               {'label': 'After the second update', 'value': [135.0, 17.4, 2463.6, 82.7]}],
                    'note': 'llama-bench, eight alternating sessions per model (order 0,1,1,0,1,0,0,1), release profile for Inkling, recommended setting for Mellum, night of 6-7 December 2026. Measured.'},
    'roadmap': EARLY_V05,
    'roadmap_note': 'Dated 7 December 2026, morning AWST. Mellum 2.1 (v0.5) in progress.',
}

v055 = {
    'id': 'v0-5-5-mellum-settings', 'date': '2026-12-07', 'version': 'v0.5.5',
    'title': 'Mellum 2.1 settings sweep: larger work chunks read prompts 5-7% faster',
    'status': 'Measured; owner chose 1,024-token micro-batches',
    'summary': 'Of the everyday settings, only the size of the chunks the card works on at once (the micro-batch) made a difference. Doubling it from 512 to 1,024 tokens reads prompts 5-7% faster up to about 16,000 tokens of conversation, at no cost to accuracy or answer speed.',
    'problem': 'Mellum ran on llama.cpp\'s default settings. Batch size, micro-batch size and processor threads can all change speed, and a bigger micro-batch also takes more card memory, which matters at a 64K window.',
    'decision': 'Screen batch sizes, micro-batch sizes 256-2,048 and 1-12 processor threads, at an empty conversation and at 64K; confirm the best one against the default in alternating sessions at four conversation lengths; check its accuracy against the processor-only reference.',
    'result': ('Batch size and threads make no difference; the card does all the work. Micro-batch 1,024 against the default 512, alternating sessions, reading 4,096 tokens: '
               'at the start 2,567 against 2,437 tokens/s (+5.4%), after 16K 2,247 / 2,098 (+7.1%), after 32K 1,836 / 1,841 (-0.3%), after 64K 1,458 / 1,478 (-1.3%). '
               'Answer speed unchanged (TG128 about 82-85). 2,048 is slower at 64K (-12%) and takes 660 MiB more card memory. '
               'Accuracy at 8K with 1,024: mean KL 0.00232, top agreement 99.27%, the same as before and within the limits. Card peak at 64K: 9,559 MiB against 9,340.'),
    'limitations': 'The gain fades in long conversations, where it is within the noise. The very first session after a restart was slower than every later one and was treated as a cold start. Screens were one session per setting.',
    'next': 'Owner decision, 7 December 2026: Mellum uses -ub 1024 (in models.json and serve.sh). Next: the MTP draft test.',
    'evidence': ['Testing/logs/v055-mellum-settings-20261207/', 'research-handover/scripts/v055-mellum-settings.sh', 'research-handover/scripts/v055-summary.py'],
    'diagram': ['Screen batch, micro-batch and thread settings at an empty and a 64K conversation.',
                'Confirm micro-batch 1,024 against the default in alternating sessions at 0, 16K, 32K and 64K.',
                'Check accuracy against the processor-only reference; owner chooses.'],
    'interactive': {'title': 'Prompt reading after a given conversation length', 'unit': 'conversation length', 'kind': 'lookup',
                    'min': 0, 'max': 3, 'step': 1, 'default': 0,
                    'labels': ['Empty', 'After 16K tokens', 'After 32K tokens', 'After 64K tokens'], 'decimals': 1,
                    'series': [{'label': 'Default (micro-batch 512)', 'value': [2436.8, 2098.1, 1841.1, 1477.5]},
                               {'label': 'Micro-batch 1,024 (chosen)', 'value': [2567.4, 2246.6, 1835.8, 1457.6]}],
                    'note': 'llama-bench PP4096 in tokens/s at the given depth, alternating sessions (4 per side at 0, 2 at 16K and 64K), recommended setting, build build-b580-sync-20261206, 7 December 2026. Measured.'},
    'roadmap': EARLY_V05,
    'roadmap_note': 'Dated 7 December 2026, AWST. Mellum 2.1 (v0.5) in progress; MTP draft test next.',
}

mtp = {
    'id': 'v0-5-5-mellum-mtp', 'date': '2026-12-07', 'version': 'v0.5.5 MTP',
    'title': 'A small helper file makes Mellum answer about 35% faster on short tasks',
    'status': 'Measured; owner made the Q8_0 helper Mellum\'s default',
    'summary': 'JetBrains publishes a small extra file (an MTP draft) that guesses Mellum\'s next words ahead; the main model then checks the guesses in one go. A Q8_0 copy of it, guessing two words ahead, raised answer speed from about 79 to 107 tokens/s on the showcase prompts without changing accuracy.',
    'problem': 'JetBrains ships the draft at full 16-bit size, which turned out slow on this card. Guessing too far ahead wastes work when guesses fail, and checking several words at once uses a different card path whose accuracy had to be confirmed.',
    'decision': 'Screen the 16-bit draft and a local Q8_0 copy at one, two and three words ahead; confirm the best against no draft in eight alternating sessions, on short tasks and one long code review; check accuracy at 1-4 words per step against the processor-only reference.',
    'result': ('Screen, answer tokens/s (acceptance): no draft 79-82; 16-bit draft two ahead 89.0 (0.78); Q8_0 one ahead 100.3 (0.95), two ahead 108.3 (0.78), three ahead 105.0 (0.61). '
               'Confirmation, Q8_0 two ahead: showcase 106.7 against 79.3 tokens/s (+35%, every draft session faster than every plain one); with Mellum\'s normal sampling 106.7 against 79.8. '
               'One long code review (about 32K tokens in): 73.3 against 74.4, no gain (acceptance about 0.56). '
               'Accuracy at 2-4 words per step: mean KL 0.0035-0.0036, top agreement 98.4-98.5%, within the decode limits. Card peak at 64K: 10,368 MiB with the Q8_0 draft, 11,086 with the 16-bit one.'),
    'limitations': 'The gain depends on the kind of reply: +35% on the showcase (mostly web pages), +20% on a Python reply, none on a long code review. Speed at other conversation lengths and long chats with the draft were left to the server check (v0.5.8).',
    'next': 'Owner decision, 7 December 2026: Mellum runs with the Q8_0 draft, two words ahead, by default. Next: the higher-quality file comparison (v0.5.6).',
    'evidence': ['Testing/logs/v055-mellum-mtp-20261207/', 'research-handover/scripts/v055-mellum-mtp.sh',
                 'research-handover/scripts/v055-mtp-session.py', 'research-handover/scripts/v055-mtp-summary.py'],
    'diagram': ['The draft guesses the next two words.',
                'Mellum checks both guesses in one step on the card and keeps the ones it agrees with.',
                'Every kept guess is a word Mellum did not have to produce on its own.'],
    'interactive': {'title': 'Answer speed by kind of task', 'unit': 'task', 'kind': 'lookup',
                    'min': 0, 'max': 1, 'step': 1, 'default': 0,
                    'labels': ['Showcase prompts', 'Long code review (about 32K tokens in)'], 'decimals': 1,
                    'series': [{'label': 'No draft', 'value': [79.3, 74.4]},
                               {'label': 'Q8_0 draft, two words ahead', 'value': [106.7, 73.3]}],
                    'note': 'llama-server, greedy, tokens/s, eight alternating sessions, 64K window, Q4_K_M file at the time, build build-b580-sync-20261206, 7 December 2026. Measured.'},
    'roadmap': EARLY_V05,
    'roadmap_note': 'Dated 7 December 2026, AWST. Mellum 2.1 (v0.5) in progress; higher-quality file comparison next.',
}

v058 = {
    'id': 'v0-5-8-mellum-server', 'date': '2026-12-07', 'version': 'v0.5.8',
    'title': 'Forty minutes of long code chats: Mellum stays steady and remembers what it was told',
    'status': 'Measured; Mellum accepted as optimised by the owner',
    'summary': 'A script used Mellum the way a coding chat would for 40 minutes: 16 conversations, each pasting code until it held about 55,000 tokens, then asking for a codename given at the start. No errors, card memory flat, no slowdown over time, and all 16 codenames recalled.',
    'problem': 'Short benchmarks do not show what long real use does: memory creeping up, speed falling as conversations grow, or the model losing track of early details.',
    'decision': 'Run Mellum through the owner\'s own launcher (serve.sh) with the chosen file, draft and 64K window; paste about 16 KB of C++ per turn with a question, every third turn a follow-up without code; probe speed before and after; record the program the server actually runs.',
    'result': ('40.2 minutes, 205 requests, server exit 0, no card reset. Card memory flat at 11,187 MiB. Probe 94.9 tokens/s before, 94.7 after. '
               'Answer speed about 69 tokens/s on average; by conversation length, first against last conversation: 0-15K 75.1 / 71.4, 15-30K 74.7 / 74.4, 30-45K 66.2 / 70.9, 45-60K 54.5 / 66.4. '
               'Prompt reading 1,440-1,590 tokens/s; draft acceptance 0.65-0.74. No looping answers. Codename recall 16 of 16.'),
    'limitations': ('The first run used the 3 December build by mistake (see v0.5.9): it was about 18% slower and recalled 12 of 14; its figures are kept apart. '
                    'llama-server\'s prompt store took the server to about 9 GB of main memory; the owner kept the 8 GB default. One run; the owner\'s own coding test (v0.5.7) follows.'),
    'next': 'Owner decision, 7 December 2026: Mellum 2.1 is accepted as optimised (Q5_K_S, Q5_1 route, Q8_0 draft, 64K). The owner runs the real coding test (v0.5.7) through OpenCode or pi.',
    'evidence': ['Testing/logs/v058-mellum-server-20261207/main/', 'research-handover/scripts/v058-mellum-server.py', 'research-handover/scripts/v058-summary.py'],
    'diagram': ['Start Mellum with the owner\'s launcher under the kernel monitor.',
                'Conversations grow to about 55,000 tokens of pasted code, then ask for a codename from the start.',
                'Measure speed, card memory and recall for 40 minutes.'],
    'interactive': {'title': 'Answer speed as a conversation grows', 'unit': 'conversation length', 'kind': 'lookup',
                    'min': 0, 'max': 3, 'step': 1, 'default': 0,
                    'labels': ['0-15K tokens', '15-30K tokens', '30-45K tokens', '45-60K tokens'], 'decimals': 1,
                    'series': [{'label': 'First conversation', 'value': [75.1, 74.7, 66.2, 54.5]},
                               {'label': 'Last conversation (after about 38 minutes)', 'value': [71.4, 74.4, 70.9, 66.4]}],
                    'note': 'llama-server through serve.sh mellum, answer tokens/s on code-paste turns, Q5_K_S with the Q8_0 draft, 64K, build build-b580-sync-20261206, 7 December 2026. Measured.'},
    'roadmap': LATE_V05,
    'roadmap_note': 'Dated 7 December 2026, afternoon AWST. Mellum 2.1 accepted; Inkling re-check and the third llama.cpp update next.',
}

v059 = {
    'id': 'v0-5-9-inkling-recheck', 'date': '2026-12-07', 'version': 'v0.5.9',
    'title': 'Inkling re-checked after Mellum\'s changes: unchanged; and a launcher mix-up found and fixed',
    'status': 'Measured; owner made the current build the everyday default',
    'summary': 'Mellum\'s work changed card code that Inkling also uses. Inkling\'s accuracy and speed are the same on the new build as on its release build. While switching the everyday build over, we found the launcher had been running the older 3 December build all along.',
    'problem': 'Shared expert code (the Q5_0 and Q5_1 routes, the Q2_0 lookup and the second update) could have changed Inkling\'s results. Separately, the launcher took its build from a settings file that always named the 3 December build, so its own choice of the newer build never applied.',
    'decision': 'Compare Inkling\'s release build with the current build: backend tests, dispatch, accuracy against the processor-only reference, eight alternating timing sessions, and repeated accuracy runs to measure run-to-run noise. Then make the current build the default, make the launcher rely on the settings file, and record the program each server check actually runs.',
    'result': ('Backend tests: FLASH_ATTN_EXT 4465/4465, MUL_MAT 2720/2720, MUL_MAT_ID 1422/1422, GET_ROWS 236/236; 2 graph splits on both builds. '
               'Accuracy, current build: batched mean KL 0.0044, top 98.51%; decode 0.0074, top 98.63%, identical to the 6 December check; repeats on both builds vary by the same amount (0.0042-0.0045). '
               'Speed, release / current: PP512 139.8 / 140.6, TG128 17.8 / 17.9, TG256 17.7 / 17.6 tokens/s, no real change. '
               'The launcher mix-up affected the live checks through serve.sh in v0.5.5, the MTP test and v0.5.6, the owner\'s everyday use and the first v0.5.8 run; measurements by the step scripts named their build directly and were not affected. v0.5.8 was rerun on the right build.'),
    'limitations': 'Inkling has no Q5_1 weights, so the new Q5_1 route itself is not exercised by Inkling; the check shows it does no harm when unused.',
    'next': 'Owner decision, 7 December 2026: the current build is the everyday default. Next: the third llama.cpp update, then the Strata comparison.',
    'evidence': ['Testing/logs/v059-inkling-recheck-20261207/', 'research-handover/scripts/v059-inkling-recheck.sh', 'research-handover/scripts/v059-summary.py',
                 'research-handover/runtime-env.sh', 'research-handover/scripts/serve.sh'],
    'diagram': ['Inkling\'s release build and the current build, same settings.',
                'Backend tests, dispatch and accuracy against the processor-only reference.',
                'Eight alternating timing sessions; the current build becomes the default.'],
    'interactive': {'title': 'Inkling 2 Mini: release build versus current build', 'unit': 'measure', 'kind': 'lookup',
                    'min': 0, 'max': 2, 'step': 1, 'default': 1,
                    'labels': ['PP512', 'TG128', 'TG256'], 'decimals': 2,
                    'series': [{'label': 'Release build (3 December)', 'value': [139.80, 17.83, 17.74]},
                               {'label': 'Current build (6 December, with Mellum\'s routes)', 'value': [140.57, 17.93, 17.58]}],
                    'note': 'llama-bench tokens/s, mean of four sessions each, order 0,1,1,0,1,0,0,1, release profile with every Mellum switch off, 7 December 2026. Measured.'},
    'roadmap': LATE_V05,
    'roadmap_note': 'Dated 7 December 2026, afternoon AWST. Mellum 2.1 accepted; third llama.cpp update next, then the Strata comparison.',
}

new_ids = {e['id'] for e in (sync2, v055, mtp, v058, v059)}
log = [e for e in d['devlog'] if e['id'] not in new_ids]
i = next(n for n, e in enumerate(log) if e['id'] == 'v0-5-6-mellum-files')
d['devlog'] = log[:i] + [sync2, v055, mtp] + [log[i]] + [v058, v059] + log[i + 1:]

milestones = [
    ('v0.5.5', 'Mellum 2.1 settings and MTP draft', '1,024-token micro-batches read prompts 5-7% faster; a Q8_0 MTP draft, two words ahead, answers about 35% faster on short tasks. Both are Mellum\'s defaults.'),
    ('v0.5.8', 'Mellum 2.1 server check', '40 minutes of long code chats through the owner\'s launcher: no errors, flat card memory, about 69 tokens/s, codename recall 16 of 16. Mellum accepted as optimised.'),
    ('v0.5.9', 'Inkling re-check', 'Inkling\'s accuracy and speed are unchanged on the build with Mellum\'s routes; that build is now the everyday default.'),
]
ms = [m for m in d['milestones'] if m['version'] not in {v for v, _, _ in milestones}]
new = {v: {'version': v, 'title': t, 'text': text, 'status': 'Complete'} for v, t, text in milestones}
i = next(n for n, m in enumerate(ms) if m['version'] == 'v0.5.6')
d['milestones'] = ms[:i] + [new['v0.5.5'], ms[i], new['v0.5.8'], new['v0.5.9']] + ms[i + 1:]

d['stage'] = ('Inkling 2 Mini (v0.4.5) and Mellum 2.1 12B-A2.5B (v0.5) are optimised. Mellum runs a 5-bit file with its MTP draft and a 64K window: '
              'about 69 tokens/s in long code chats and 90-107 on short tasks, in 11.2 GB of card memory. Next: the third llama.cpp update, then a comparison with the Strata engine. '
              'Oddly bench has its showcase and quick set; the rest is paused.')
d['updated'] = '2026-12-07'
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
print('devlog', len(d['devlog']), 'milestones', len(d['milestones']))
