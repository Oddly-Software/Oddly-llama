# Oddly bench

Oddly Software's own model benchmark suite for Oddly Llama on the Intel Arc B580. The plan and the owner's decisions are in `research-handover/docs/PROJECT-HANDOVER.md` ("Model quality benchmark").

Built so far: the showcase and the quick set. Paused by owner decision (4 December 2026), in order: the private agent tasks, an Aider Polyglot subset, instruction following, a long-memory check and the overnight full set.

## Layout

- `models.json` - each model: file, `llama-server` settings and extra request fields (for example Inkling's thinking effort).
- `oddly_server.py` - starts and stops `llama-server` under the kernel monitor wrapper; shared by the runners.
- `showcase/` - one request per prompt, one web page per answer, judged by eye in the research site gallery.
- `quickset/` - about 20-30 minutes of Python coding problems, marked automatically, to run after each tweak.
- Private tasks are kept on this computer only, outside the repository (owner decision, 3 December 2026). Nothing from them goes into this folder or the site except task names, scores and times.

## Showcase

Prompts are in `showcase/prompts/`, listed in `showcase/showcase.json` with their credit. Six are Unbiased Bob's showcase prompts (https://unbiasedbob.com/showcase/), kept word for word: fireworks (the text after the `---` line of his file, as given to models), falling sand by luke, the lighthouse cutaway (idea by @loktar00), the Navier-Stokes solver (idea by @aijoey), The Glowing Tide beach and the 1984 Corvette kiosk. The other three are the pelican on a bicycle SVG, balls in a spinning heptagon and Snake. Every prompt gets one fixed closing line asking for a single HTML file (or SVG), because some of Bob's prompts were written for an agent with a work folder.

Run it with the kernel monitor live (`sudo journalctl -kf -o short-iso | tee -a Testing/logs/<monitor>.log`):

```
source research-handover/runtime-env.sh
python3 benches/oddly-bench/showcase/run_showcase.py --model inkling-2-mini --monitor-log Testing/logs/<monitor>.log
python3 benches/oddly-bench/showcase/shoot_showcase.py Testing/oddly-bench/showcase/inkling-2-mini/<run>
python3 benches/oddly-bench/showcase/build_gallery.py Testing/oddly-bench/showcase/inkling-2-mini/<run>
```

- `run_showcase.py` starts `llama-server` under `research-handover/scripts/v04-monitored-run.py` (stops on a GPU reset), sends each prompt once with seed 1, and saves the answer, the thinking, the extracted page and timings in the run folder under `Testing/oddly-bench/` (local, not committed). `--only` runs some prompts.
- `shoot_showcase.py` screenshots each page at 2 and 8 seconds with headless Brave through `shoot.mjs` (the DevTools protocol; Brave's one-shot `--screenshot` flag hangs on this machine now and then) and records console errors.
- `build_gallery.py` copies pages and screenshots into the research site (`gallery/`, `gallery-data.js`) for `gallery.html`.
- Checks: `cd benches/oddly-bench/showcase && python3 -m unittest test_showcase`.

## Quick set

Eleven Python problems from LiveCodeBench (newest public part, AtCoder and LeetCode, January-April 2025): 4 easy, 4 medium, 3 hard, picked once with a fixed seed by `select_quickset.py` and listed in `quickset/quickset.json`. Owner decisions, 4 December 2026: coding problems only, from a public set for now (our own easy-to-hard set is to be workshopped with the owner later), one request per problem, each run compared with the model's last accepted run. The prompt wording and marking follow LiveCodeBench's own (`lcb_runner`, MIT licence) so scores mean the same as theirs: the last code block of the answer is the program, 6 seconds per test, LiveCodeBench's standard imports in front, numbers compared exactly, and a problem counts as solved only when every hidden test passes.

The problem file is not in the repository. Download it once (134 MB) to `Testing/oddly-bench/datasets/livecodebench/test6.jsonl` from the `source` in `quickset.json`; the runner refuses a file whose checksum differs.

```
source research-handover/runtime-env.sh
python3 benches/oddly-bench/quickset/run_quickset.py --model inkling-2-mini --monitor-log Testing/logs/<monitor>.log
python3 benches/oddly-bench/quickset/compare_quickset.py Testing/oddly-bench/quickset/inkling-2-mini/<run>            # compare again
python3 benches/oddly-bench/quickset/compare_quickset.py Testing/oddly-bench/quickset/inkling-2-mini/<run> --accept   # owner accepts it as the baseline
```

- The runner sends every problem, stops the server, then marks the answers (marking runs on the processor, so it waits until timing is over) and prints a table against `quickset/baselines/<model>.json`: problems that used to pass and now fail, and answer or reading speed down more than 3%, are flagged as worse.
- Model-written programs run in a separate Python process with no network (`unshare -rn`), a 4 GB memory cap and a throwaway folder. That is a safety margin, not a full sandbox.
- First Inkling run (4 December 2026): 6/11 solved in 39.5 minutes, over the 20-30 minute target because five answers hit the 6,144-token limit while still thinking. Not accepted as a baseline; settle the time fit before using it.
- One run per tweak with a fixed seed. A tweak that changes the maths slightly can change an answer by chance, so one problem flipping is a reason to re-run, not proof of harm.
- Checks: `cd benches/oddly-bench/quickset && python3 -m unittest test_quickset` (marking of good and bad programs, hand-written correct answers against the real hidden tests, a repeatable selection, the comparison).
