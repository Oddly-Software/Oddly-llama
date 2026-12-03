# Oddly bench

Oddly Software's own model benchmark suite for Oddly Llama on the Intel Arc B580. The plan and the owner's decisions are in `research-handover/docs/PROJECT-HANDOVER.md` ("Model quality benchmark").

Built so far: the showcase. Still to build, in order: the quick set, the private agent tasks, an Aider Polyglot subset, instruction following, a long-memory check and the overnight full set.

## Layout

- `models.json` - each model: file, `llama-server` settings and extra request fields (for example Inkling's thinking effort).
- `showcase/` - one request per prompt, one web page per answer, judged by eye in the research site gallery.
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
