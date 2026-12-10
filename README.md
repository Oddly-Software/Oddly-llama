<p align="center">
  <img src="media/oddly/oddly_horizontal_dark.svg" alt="Oddly Software" width="360">
</p>

# Oddly Llama

**Local AI models on an Intel Arc B580, built on [llama.cpp](https://github.com/ggml-org/llama.cpp).**

Oddly Llama is Oddly Software's research copy of llama.cpp. We tune its Intel graphics path (SYCL) so that models which only just fit a 12 GB consumer card run fully on that card, as fast as it allows, without losing accuracy. Every change is measured, and every result, good or bad, is kept in the record.

| | |
|---|---|
| **Status** | Inkling 2 Mini optimised (v0.4.5, accepted 3 December 2026); Mellum 2.1 12B-A2.5B optimised (v0.5, accepted 7 December 2026). Everyday chat runs Caveling 2 Mini, a retrained Inkling that thinks less (since 9 December 2026) |
| **Now** | Paused: comparing llama.cpp's new rewrite of the card's fast maths (XMX) with our own routes, on Inkling |
| **Based on** | llama.cpp commit [`4e79b86`](https://github.com/ggml-org/llama.cpp/commit/4e79b86168a054ee3ad936cb805eda25bd72cb5b) (8 December 2026), our fourth update. See [Staying current with llama.cpp](#staying-current-with-llamacpp) |

## Why this exists

Most llama.cpp performance work targets NVIDIA cards. The Intel Arc B580 is an affordable 12 GB card with its own matrix units (XMX), but on it some model features quietly fall back to the processor, and larger models sit right at the edge of the card's memory. Our goal is simple: run the models we use every day on one ordinary home computer, fully on the graphics card, and prove with measurements that they are fast, accurate and stable.

## The test machine

| Part | Model |
|---|---|
| Graphics card | Intel Arc B580, 12 GB (also drives the desktop) |
| Processor | AMD Ryzen 5 2600 |
| Memory | 16 GB DDR4 |
| System | Debian 13, Linux kernel 7.3, Intel oneAPI 2026.2 (SYCL with Level Zero) |

Results on other Arc cards or other systems have not been tested.

## Results: every model tested on the B580

Speeds are tokens per second (a token is about three quarters of a word): **reading** is a 512-token prompt (PP512), **writing** is a 128-token answer (TG128). **Longest tested** is the longest conversation measured fully on the card, with its peak graphics memory (the card has 12 GiB). **Accuracy** is how often the card picks the same next word as a processor-only run of the same file (our limit: at least 98%, with the other limits in [VALIDATION.md](research-handover/docs/VALIDATION.md)).

| Model | File (size) | Status | Reading | Writing | Longest tested | Accuracy | Notes |
|---|---|---|---:|---:|---|---:|---|
| Inkling 2 Mini | UD-Q2_K_XL (9.1 GB) | **Optimised** (v0.4.5) | 140.5 | 16.2 | 64K (11.7 GiB) | 98.6% | Up from 105.5 / 13.2 and 8K before our work. One-hour stability test passed |
| Caveling 2 Mini | GSQ-RCO IQ2_S (9.3 GB) | **Everyday chat** | 137.0 | 17.2 | 32K (9.8 GiB) | 98.2% | Inkling with retrained attention: same code and speed, thinks about a third less |
| Mellum 2.1 12B-A2.5B | bartowski Q5_K_S (9.0 GB) | **Optimised** (v0.5) | about 2,400 | about 90 | 64K (10.8 GiB) | 99.2-99.4% | Coding model. Up from 1,370 / 86. Its draft model makes coding answers 20-35% faster |
| Gemma 4 12B | QAT Q4_0 (6.7 GB) | First look | 451 | 47.5 | 128K (10.1 GiB) | 85.3% | Outside the accuracy limits (review item U2, open). About 95 writing with its draft model |
| Gemma 4 12B | UD-Q5_K_XL (8.6 GB) | First look | 511 | 39.7 | 64K (10.7 GiB) | 92.2% | Outside the accuracy limits, as above |
| Gemma 4 E4B | UD-Q4_K_XL | First look | 2,198 | 65.8 | 128K (6.4 GiB) | 97.6% | |
| LFM2.5 24B-A2B | UD-Q2_K_XL | First look | 964 | 80.1 | 130K (10.8 GiB) | 96.7% | |
| MiniCPM5 15B-A2.5B | Q4_K_M | First look | 871 | 74.9 | 64K (10.1 GiB, Q8_0 memory) | 96.7% | |
| Ornith 1.5 9B | Q6_K (7.6 GB) | First look | 790 | 53.7 | 128K (9.6 GiB, Q8_0 memory) | 97.6% | |
| Qwen3-VL 8B | UD-Q4_K_XL | First look | 817 | 67.6 | 64K (10.3 GiB, Q8_0 memory) | 97.3% | |
| Qwen 3.8 27B | UD-Q2_K_XL (10.0 GB) | First look | 204 | 15.2 | 32K (11.2 GiB, Q8_0 memory) | 98.0% | |
| Ternary Bonsai 2.5 27B | Q2_0 | First look | 230 | 35.0 | 64K (10.5 GiB, Q8_0 memory) | 99.8% | Writing was 10.4 until our Q2_0 fix (review item U6) |
| Ling 3.0 tiny | bartowski Q6_K (6.8 GB) | Tried, not adopted | 1,365 | 67 | 128K (8.1 GiB) | 98.3% | Reads 3,200 at F16 precision. Fast, but finished only 3 of 9 showcase pages |
| Gemma 4 26B-A4B | UD-Q3_K_XL (12.9 GB) | **Runs, bigger than the card** | 358 | 32.1 | 64K (10.5 GiB, Q8_0 memory) | - | Shares the card with main memory through the expert cache (10 December fix). Figures at 32K |
| Qwen 4 35B-A3B | UD-IQ1_M | **Runs, bigger than the card** | 330 | 34.2 | 64K (10.5 GiB, Q8_0 memory) | - | 10.3 writing without the expert cache. Figures at 32K |
| Qwen 4 35B-A3B | UD-IQ2_M (26.6 GB) | **Runs, bigger than the card** | 201 | 30.5 | 64K (10.4 GiB, Q8_0 memory) | - | Figures at 32K |
| Qwen 3.6 35B-A3B | UD-IQ3_S (13.7 GB) | **Runs, bigger than the card** | 238 | 38.5 | 64K (10.2 GiB, Q8_0 memory) | - | 30-minute stability test passed. Figures at 32K |
| MiniCPM-V 4.7 35B-A3B | IQ3_M (15.4 GB) | **Runs, bigger than the card** | 223 | 33.6 | 64K (10.4 GiB, Q8_0 memory) | - | 27.0 writing with the image reader loaded (smaller cache). Figures at 32K |

"First look" figures come from the overnight test of 8-9 December 2026, before the code review fixes, so they are starting points rather than finished results. The five models larger than the card (Gemma 4 26B-A4B, Qwen 4 35B-A3B in two files, Qwen 3.6 35B-A3B, MiniCPM-V 4.7 35B-A3B) run since the 10 December fix for copying weights from main memory, with upstream's expert cache keeping the most-used experts on the card. Their accuracy column is blank because they have no processor-only reference yet; the cache itself changes nothing measurable (mean KL 0.000000 against no cache). Details: [SPLIT-MODEL-FIX-20261210.md](research-handover/docs/SPLIT-MODEL-FIX-20261210.md). Full figures: [RELEASE-CANDIDATE.md](research-handover/docs/RELEASE-CANDIDATE.md) (Inkling), [MODEL-SUPPORT-MATRIX.md](research-handover/docs/MODEL-SUPPORT-MATRIX.md) (Mellum and the targets) and [MODEL-CANDIDATES.md](research-handover/docs/MODEL-CANDIDATES.md) (Caveling, Ling and other candidates).

## Since the releases

- **Code review fixes (8 December 2026), now in the release profile:** the same question now gives the same answer every time (oneDNN set to add in a fixed order); a memory spike when scoring long texts is gone (big matrices are handled in slices); Ternary Bonsai writes 3.6 times faster (its 2-bit weights are rearranged for the card); and with Q8_0 chat memory the card's attention step runs about twice as fast, so the smaller memory format no longer costs speed. Details: [CODE-REVIEW-20261208.md](research-handover/docs/CODE-REVIEW-20261208.md).
- **Every other model on hand was tried** (overnight, 8-9 December 2026), including ones larger than the card, so each has a measured starting point and settings in `serve.sh`.
- **New models checked:** Caveling 2 Mini (adopted for everyday use) and Ling 3.0 tiny (fast, but its answers were too weak). See [MODEL-CANDIDATES.md](research-handover/docs/MODEL-CANDIDATES.md).
- **Four llama.cpp updates brought in**, each re-checked on the optimised models.

### What made the difference for Inkling

- **Attention moved to the graphics card.** Inkling uses a position bias that the SYCL backend did not support, so all 336 attention steps in each run fell back to the processor, copying memory back and forth for every layer. We added that support to SYCL flash attention, for both reading and writing.
- **The expert router stays on the card.** A small scaling step that forced data back to the processor now runs on the card. This also speeds up the default path, with the new attention switch off.
- **Four crash fixes.** A crash at 16k context, two flash attention crashes and a crash in speculative decoding, each confirmed to exist before our changes.
- **Ideas we tested and kept switched off**, with the evidence: grouped matrix kernels for NVFP4, Q2_0 and MXFP4 weights, a larger XMX tile size, SYCL graphs, and DSpark speculative decoding (faster on code, 11% slower on average).

Every experimental feature is switched off by default. The release profile switches on only what was measured and accepted.

## Try it

You need Linux, an Intel Arc B580 and the [Intel oneAPI Base Toolkit](https://www.intel.com/content/www/us/en/developer/tools/oneapi/base-toolkit.html) 2026.2.

Build:

```sh
source /opt/intel/oneapi/setvars.sh
cmake -B build -DGGML_SYCL=ON -DGGML_SYCL_TARGET=INTEL \
  -DCMAKE_C_COMPILER=icx -DCMAKE_CXX_COMPILER=icpx -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release -j
```

Start a model with its tested settings, then open http://127.0.0.1:8080 in a browser:

```sh
export BIN=$PWD/build/bin                  # your build folder
export MODELS_DIR=/path/to/your/models     # laid out as <maker>/<model>/, see serve.sh for the file names
bash research-handover/scripts/serve.sh mellum
```

[serve.sh](research-handover/scripts/serve.sh) knows every model we have tested: `inkling` (starts Caveling 2 Mini), `inkling-orig`, `mellum`, `gemma12`, `gemma-e4b`, `gemma26`, `lfm`, `ornith`, `bonsai`, `minicpm5`, `minicpm-v`, `qwen3-vl`, `qwen36` and `qwen38`. Each line in it says whether its settings were measured or are still an estimate. It loads [runtime-env.sh](research-handover/runtime-env.sh), the release profile with every accepted switch; source that file yourself to run any other llama.cpp tool with the same settings. The server also answers apps through an OpenAI-compatible API at http://127.0.0.1:8080/v1.

## Model targets

Each differently shaped model is its own goal: full, fast and accurate support on the B580. A model is marked optimised only when its work is finished, measured and accepted. Until then it is labelled "Not yet optimised", even though it may already run with ordinary llama.cpp speed. Targets are worked on in the order below and take the next version number when work starts.

| Order | Model | Shape | Files | Status |
|---:|---|---|---|---|
| 1 | Inkling 2 Mini | Mixture of experts, 128 experts with 8 used per token | Q2_K_XL mix, 9.1 GB; everyday use: Caveling 2 Mini IQ2_S, 9.3 GB | Optimised (v0.1 to v0.4.5) |
| 2 | Mellum 2.1 12B-A2.5B (JetBrains coding model) | Mixture of experts, 64 experts with 8 used, 128k context | bartowski Q5_K_S, 9.0 GB, with its MTP draft | Optimised (v0.5) |
| 3 | Gemma 4 12B | Standard model: every part used for every token. Image add-on and a speed-up drafter | QAT Q4_0, 6.7 GB; UD Q5_K_XL, 8.6 GB | Not yet optimised |
| 4 | Gemma 4 26B-A4B | Mixture of experts, 128 experts with 8 used. The current file is larger than the card | UD Q3_K_XL, 12.9 GB; a smaller file that fits fully on the card will be compared | Not yet optimised |
| 5 | Qwen 3.8 27B | Standard model mixing ordinary attention with state-space layers, built-in drafter | UD Q2_K_XL, 10.0 GB | Not yet optimised |

Other models we have tried, and why they were or were not taken further, are in [MODEL-CANDIDATES.md](research-handover/docs/MODEL-CANDIDATES.md). Details for each target, and the evidence a target needs before it counts as optimised, are in [MODEL-SUPPORT-MATRIX.md](research-handover/docs/MODEL-SUPPORT-MATRIX.md).

## Roadmap

Alongside the model targets:

- **After every target:** bring in the latest llama.cpp changes and re-check every optimised model, so earlier gains are not lost.
- **Across all models:** share the processor and card workload well, use memory and context efficiently, and test reliability over long sessions.
- **v1.0:** a production release covering every optimised target.

The full history, with every finished and closed experiment, is in [MASTER-ROADMAP.md](research-handover/docs/MASTER-ROADMAP.md).

## How we work

- **Correct first, then fast.** A change must pass the backend tests and be shown to actually run on the card before it is timed.
- **Accuracy against an independent reference.** Model output is compared with a processor-only run: average divergence at most 0.005 when reading and 0.010 when writing, probability difference at most 3%, same top word at least 98% of the time, and perplexity within 1%.
- **Fair timing.** On and off runs alternate across eight separate sessions, and all of them are reported, including slow ones.
- **Real answers, not just numbers.** Our own test set, [oddly-bench](benches/oddly-bench/README.md), asks each model we test the same nine showcase prompts (web pages and drawings, checked by eye) and a quick set of coding problems marked automatically.
- **Watched hardware.** The kernel log, card memory and temperatures are monitored during every run; a graphics driver reset stops the test.
- **Nothing on by default until accepted.** Each experiment has its own switch, and the processor and other fallback paths are kept working.
- **Failures stay in the record.** Closed experiments and their reasons are kept, so no one repeats them.

## Staying current with llama.cpp

Oddly Llama follows the original [llama.cpp](https://github.com/ggml-org/llama.cpp) project. After each milestone is accepted, we bring in the fixes and improvements made there since our last update, check that our Arc results still hold, and record which llama.cpp version we are on. The steps and the update log are in [UPSTREAM-SYNC.md](research-handover/docs/UPSTREAM-SYNC.md).

Problems with llama.cpp in general belong with the original project. Problems with our SYCL changes belong in this repository's issues.

## Where things are

| Path | Contents |
|---|---|
| [research-handover/](research-handover/README.md) | Everything Oddly: records, run profile, test scripts, research site and history |
| [research-handover/docs/](research-handover/docs/) | Roadmap, handover, validation method, release record, model list, upstream updates |
| [research-handover/oddly-llama-site-v3/](research-handover/oddly-llama-site-v3/README.md) | The research site: benchmarks, devlog and showcase. Open `index.html` in a browser; it works offline |
| [benches/oddly-bench/](benches/oddly-bench/README.md) | Our answer-quality tests: the showcase prompts and the quick coding set, plus the list of models and their settings |
| [ggml/src/ggml-sycl/](ggml/src/ggml-sycl/) | The Intel graphics backend, where most of our code changes are |
| Everything else | llama.cpp as published, plus small fixes. Its general guides are in [docs/](docs/) |

The repository lives at [git.oddsoul.net](https://git.oddsoul.net/Oddly_Software/Oddly-llama) and is copied to [GitHub](https://github.com/Oddly-Software/Oddly-llama). Raw test logs are kept on the test machine, not in the repository; the records name each log they rely on.

## Credits and licence

Oddly Llama is built on [llama.cpp](https://github.com/ggml-org/llama.cpp) and [ggml](https://github.com/ggml-org/ggml) by Georgi Gerganov and the llama.cpp contributors. It is not affiliated with or endorsed by the llama.cpp project. Both the original work and our changes are released under the [MIT licence](LICENSE).

Made by [Oddly Software](https://oddly.oddsoul.net).
