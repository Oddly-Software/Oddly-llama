# Model candidates for the Arc B580

Desk research, 3 December 2026. Nothing here was downloaded, loaded or run on the B580. Every speed below comes from NVIDIA cards and every quality score is the maker's own unless it says otherwise. This list is for choosing what to try; the order of work stays in `MODEL-SUPPORT-MATRIX.md`.

It checks an earlier AI-written shortlist of 14 models against the model cards and the guides it cited, corrects it, and adds recommended settings.

## Reading the numbers

- **GB and GiB.** File sizes in GB are 10^9 bytes; GiB is 2^30 (1 GiB is about 1.07 GB). The B580 holds 12 GiB, and the desktop takes some of it, so plan on roughly 10.5 to 11 GiB for a model, its memory of the conversation (the "KV cache") and working space.
- **Speeds do not transfer.** The B580 reads its memory at about 456 GB/s, against 912 GB/s on an RTX 3080 Ti and 360 GB/s on an RTX 3060, and llama.cpp's SYCL path is a different code path again. Treat NVIDIA figures only as a ranking hint.
- **8-bit conversation memory** (`-ctk q8_0 -ctv q8_0`) roughly halves the KV cache. Our release profile uses F16; 8-bit KV on SYCL has not been checked in this project.

## Corrections to the earlier shortlist

| Model | Earlier claim | What the sources say |
|---|---|---|
| Mellum 2.1 | Always "thinks out loud" before answering | Only the separate Thinking release does. Our file is the Instruct release, which answers directly. |
| Qwen3-14B | "Short memory (around 8k)" | The model handles 32K natively and 131K with YaRN. 8K is how much fits on a 12 GB card at F16 cache, not a model limit. |
| Gemma 4 26B-A4B | "A smaller file (about 15 GB at 4-bit)" | The 4-bit file (UD-Q4_K_XL, 14.2 GB) is bigger than ours. The smaller option is UD-Q2_K_XL, 10.55 GB. Our 12.91 GB file can also run with a few experts in main memory. |
| GPT-OSS 20B | Single-digit speeds with partial offload | Several 12 GB recipes keep only 2 to 3 expert layers in main memory (`--n-cpu-moe 2` or `3`) and report about 56 to 64 tokens/s on an RTX 3060 at 16K to 32K. The single-digit figure is for a much larger offload. |
| Bonsai 2 27B | Needs Prism's own software | Only the PTQ1_0 and PQ2_0 files do. The Q2_0 file (7.10 GiB) loads in standard llama.cpp from b11556 (11 October 2026); our base (`786da85`, 28 November) is newer, and our SYCL code already has Q2_0 kernels from the Inkling work. |
| Devstral Small 2 | 3-bit file of about 10 to 11 GB | Q3_K_M is 11.47 GB and does not fit with the desktop. The largest realistic file is IQ3_XXS at 9.28 GB, and even that leaves little room for conversation. |
| Trimmed Qwen3-Coder 19B | "A very new kind of file" | It is an ordinary `qwen3moe` GGUF. The smallest published file is Q4_K_M at about 12 GB, so some experts would sit in main memory. |

## Updated table

| # | Model | File to use (size) | Fits the B580? | Best for | Verdict |
|---:|---|---|---|---|---|
| 1 | Gemma 4 12B | On disk: QAT Q4_0, 6.72 GB (also UD-Q5_K_XL, 8.61 GB) | Yes, with plenty of room. Used 7.6 GiB at 16K and 8.4 GiB at 64K on a 3080 Ti | Chat, writing, coding help, images | Try first. Passed both coding tests in the Atomic Chat review. Already target 3. |
| 2 | Mellum 2.1 12B-A2.5B Instruct | On disk: Q4_K_M, 8.07 GB | Yes. Sliding-window attention keeps the cache small (about 9.3 GiB estimated at full 128K) | Coding | Try. Already target 2. Scores are JetBrains' own (SWE-bench Verified 47%, below Qwen3.5-9B's 50% in JetBrains' own table). No independent speed figures. |
| 3 | Qwen 3.8 27B | On disk: UD-Q2_K_XL, 9.95 GB. Better-scoring option: GSQ-RCO IQ3_XXS (ISTA-DASLab), 9.40 GiB | Tight. About 1 GiB left for conversation: 16K at F16 cache, 32K with 8-bit cache (estimates) | Hardest reasoning and coding that fits | Try after the smaller ones. The strongest model that fits, but our 2-bit file's quality is unmeasured. The IQ3_XXS authors report LiveCodeBench 84.6 against 85.7 for the full model and 72.0 for Unsloth's UD-IQ2_S (their own runs). Already target 5. |
| 4 | Gemma 4 26B-A4B | On disk: UD-Q3_K_XL, 12.91 GB. Smaller option: UD-Q2_K_XL, 10.55 GB | On-disk file: no, needs a few experts in main memory (`--n-cpu-moe`). Smaller file: yes | Chat and coding with more knowledge | Try the on-disk file with `--n-cpu-moe` first, as already decided. It only uses about 4B parameters per word, so moving a few experts out should cost less than for a dense model. Already target 4. |
| 5 | Qwen3.5-9B | Q6_K, 6.95 GiB (or Q8_0, 8.87 GiB) | Yes. 7.1 GiB at 16K, 8.7 GiB at 64K on a 3080 Ti | All-round chat, tools, 201 languages, images | Best new download for everyday use. Thinking is off by default on this size. |
| 6 | Ornith 1.5 9B | Q6_K, 7.56 GB | Yes. 7.0 GiB at 16K, 8.6 GiB at 64K on a 3080 Ti | Coding agents | Good new download for agent coding. MIT licence. Maker reports SWE-bench Verified 70.6 (5-run average, OpenHands, 256K context). Failed the Snake test in the one review that tried it. Always thinks first. |
| 7 | MiMo-V2.6-Distill-Qwen-9B | Q6_K, 7.79 GB | Yes. 7.4 GiB at 16K, 9.0 GiB at 64K on a 3080 Ti | Multi-step tool use | Lower priority. Xiaomi calls it a research starting point, not a product. Its chat template needs a patch. SWE-bench is flat against Qwen3.5-9B (61.1 against 60.0); its gains are in longer agent tasks. |
| 8 | GPT-OSS 20B | MXFP4 (ggml-org), 11.28 GiB | Not fully. Needs 2 to 3 expert layers in main memory at 16K to 32K | Reasoning and tool use, text only | Worth a try, upgraded from the earlier list. Our SYCL code has MXFP4 support. With the desktop on the card we may need one or two more layers in main memory than NVIDIA users do. |
| 9 | Bonsai 2 27B (Prism) | Q2_0 (the "Q2_g64" file), 7.10 GiB. Not PTQ1_0 or PQ2_0 | Yes. About 10.2 GiB estimated at 32K with F16 cache; 64K needs 8-bit cache | Chat and coding at 27B quality in a small file | Promising for us specifically: it uses the same Q2_0 weight format we optimised for Inkling. Quality figures are Prism's own (84.78 against 86.32 for full precision). Check that the file is the current Q2_g64 one, because older Q2_0 files are reported to load and then print garbage. Bonsai 2.5 27B came out on 24 November 2026 and is worth checking before downloading. |
| 10 | Granite 4.2 8B (IBM) | Q6_K, 6.72 GiB | Yes up to 16K (9.3 GiB on a 3080 Ti). Ran out of memory at 32K with F16 cache | Reasoning, business tasks | Low priority. A plain transformer with a large cache per word. Failed both coding tests. IBM's LiveCodeBench 73.2 is its own figure. |
| 11 | Gemma 4 E4B | Q8_0, 7.48 GiB | Yes. 5.4 GiB of card memory at 16K, because part of it (per-layer embeddings) lives in main memory | Fast light chat | Low priority. Passed both coding tests and was the fastest real model reviewed, but is the weakest at serious work. |
| 12 | Qwen3-14B | Q4_K_M, about 9.0 GB | Yes at 8K (about 11.5 GB used); 16K needs 8-bit cache | Reasoning, code review | Skip. Released April 2025 and fills the card; Qwen3.5-9B and Gemma 4 12B cover the same ground with more room. |
| 13 | Devstral Small 2 24B | IQ3_XXS, 9.28 GB | Barely. A dense model with a large cache; realistically 8K, below Unsloth's recommended minimum of 16K | Multi-file agent coding | Skip. The 3-bit squeeze hurts most on a dense model, and bartowski reports chained tool calls breaking in llama.cpp. |
| 14 | Qwen3-Coder-30B-A3B trimmed to 19B (continuum-ai) | Q4_K_M, about 12 GB | Not fully. Needs some experts in main memory | Python coding | Skip for now. Only Python HumanEval was measured (88.4 against 92.1 for the original), self-reported, nothing above 32K tested, and the original model is from mid-2025. |

### Caveling 2 Mini (caveman-so), looked at 8 December 2026

Owner decision, 8 December 2026: test Caveling 2 Mini after review items U6 and U7; download of the 9.28 GB `Caveling-2-Mini-GSQ-RCO-IQ2_S.gguf` approved for then.

Owner decision, 9 December 2026 (after the loop check): **Caveling replaces Inkling for everyday use.** `serve.sh inkling` now starts Caveling with the same 32K window and reasoning effort 0.1; `serve.sh inkling-orig` starts the original Inkling file; `benches/oddly-bench/models.json` has a `caveling-2-mini` entry. Inkling's file stays on disk and stays the reference for the existing re-check scripts (`runtime-env.sh` `MODEL`). Live check after the switch: loaded the Caveling file, answered a short question correctly, 16.9 tokens/s.

- What it is: Inkling 2 Mini with only its 168 attention projection tensors retrained (2.4% of the weights) to cut redundant thinking; experts, router, loop gates and the DSpark helper are byte-identical to Inkling. Same `inkling2_loop` architecture, Apache-2.0. Publisher's figures (vLLM, native NVFP4 on an RTX PRO 6000, mostly single runs, not measured by us): 42.6% fewer thinking tokens at effort 0.99 and 25.6% at 0.2, scores about level with Inkling, Terminal-Bench 2.1 52.8% against 48.7%.
- Files that could fit the card (`caveman-so/caveling-2-mini-GSQ-RCO-GGUF`, ISTA-DASLab GSQ-RCO experts grafted with Caveling attention at Q8_0): IQ2_S 9.28 GB (about our Inkling UD-Q2_K_XL, 9.14 GB, which fits 64K), Q2_K_XL 10.07 GB, IQ3_XXS 10.87 GB, IQ3_S 11.64 GB (does not fit with the desktop). The 4-bit files (17.6-18.4 GB) do not fit. Publisher's accuracy against their NVFP4 file: IQ2_S KL 0.125, top-1 85.3% (CPU, 24 x 512 wikitext).
- Expected on the B580: writing speed about Inkling's (same shape; our file already uses Q2_0, IQ2_S and IQ2_XXS experts), so the gain is shorter thinking, i.e. answers sooner. To measure: thinking length, time to a finished answer, answer quality on the showcase prompts, accuracy against a processor-only reference, card memory at 32K and 64K.
- **Result, 8-9 December 2026 (19:40-01:58 AWST; branch `caveling-2-mini`; script `research-handover/scripts/cav-2-mini.sh`, sessions `cav-thinking-session.py`, summary `cav-summary.py`; logs `Testing/logs/cav-2-mini-20261208/`; build `build-b580-u3`, release profile; kernel monitor `Testing/logs/sync-20261206-kernel-monitor.log`, no card error; every step exit 0).** File sha256 `cbfa2196...` matches the published one. Same architecture and chat template as our Inkling file. What differs: our Inkling file keeps some expert layers in NVFP4, which needs 40 extra scale tensors (744 tensors against 704); Caveling uses IQ4_NL and IQ1_M for those layers instead, formats Inkling never used on the card. Before the run we checked the card supports both for expert layers, since otherwise those layers would quietly run on the processor: both are supported and all 18 of their `test-backend-ops -o MUL_MAT_ID` cases pass on SYCL0.
  - Accuracy against a processor-only run of the Caveling file itself: batched mean KL 0.0030, same top word 98.47%; one word at a time KL 0.0041, 98.24%. Inkling on the same method: 0.0044, 98.51%. Within the `VALIDATION.md` limits.
  - Speed, eight alternating llama-bench sessions: equal. Prompt reading 137.0 against 137.9 tokens/s, writing 17.2 against 17.4 (Caveling against Inkling). Expected, since only attention was retrained.
  - Card memory: Caveling peaks about 470 MiB lower than Inkling (llama-bench 9,303 against 9,777 MiB; server at 32K 10,022 against 10,540 MiB), although its file is slightly larger. Not yet explained; the NVFP4 layers are the likely place to look. At a 64K window Caveling peaks at 11,142 MiB, so it fits but leaves under 1 GB for the desktop.
  - Thinking, nine showcase prompts through llama-server, greedy, 8,192-token limit, at the owner's Inkling setting (reasoning effort 0.1): Caveling 13,130 thinking tokens against Inkling 18,934 (31% less); 63% less leaving out lighthouse (4,940 against 13,367). Whole set 44.9 against 55.5 minutes (19% sooner). On the five prompts both finished: 17.0 against 22.9 minutes (26% sooner). Finished pages: Caveling 6 of 9, Inkling 5 of 9 (navier-stokes finishes on Caveling only); every finished page has a complete code block and its scripts pass a syntax check (`pages/`).
  - The one bad result: on lighthouse Caveling fell into a loop while thinking (repeating `'>' done. '<' done. ...`) and used the whole limit without answering. Inkling also failed to finish lighthouse, but it did reach its answer. Greedy sampling makes such loops more likely, and the same greedy run always repeats them, so whether this happens with normal sampling is not measured.
  - At effort 0.9 (template default): Caveling 43,031 thinking tokens, 7 of 9 cut off, 2 with no answer; Inkling 73,710, all 9 still thinking at the limit. Neither is usable at this answer length; this supports the owner's 0.1 setting.
  - Noise check: Inkling repeated in reverse order gave 9 of 9 identical answers and thinking, and Caveling at 64K gave 9 of 9 identical to its 32K run, so greedy output on this model is repeatable on the card and the differences above are the models', not noise. The owner compiled a Rust program at about 00:20-00:39 AWST, during the Inkling repeat; its speed and time figures in that window are left out (`OWNER-NOTE-cpu-load.txt`); its answers are unaffected.
  - Loop check with normal sampling (owner decision, 9 December 2026; step F of `cav-2-mini.sh`, 02:40-05:37 AWST): lighthouse only, effort 0.1, the server's default sampling as `serve.sh` uses, three seeds per model, alternating. Caveling thought 4,527, 2,174 and 2,692 tokens, never looped, and reached its answer every time; all three answers were still being written at the 8,192 limit (lighthouse asks for a long page). Inkling thought to the limit all three times (8,190, 8,189, 8,190) without looping and never reached an answer. So the greedy loop is a greedy-mode effect, not something seen in normal use, and on this hard prompt Caveling is the one that gets to the answer.
- Also noted: `ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF` (base Inkling, IQ2_S 8.98 GB, Q2_K_XL 9.79 GB) as a possible quality upgrade over our current Inkling file. Not scheduled.
- Not a candidate: `caveman-so/trim-1` is a LightGBM context-compression helper for coding agents, not a model for this engine.
- Sources: https://huggingface.co/caveman-so/caveling-2-mini, https://huggingface.co/caveman-so/caveling-2-mini-GSQ-RCO-GGUF

### Ling 3.0 tiny (inclusionAI), tested 9 December 2026

Suggested by a friend; owner asked for the full set of checks on bartowski's Q6_K (`inclusionAI/Ling-3.0-tiny/Ling-3.0-tiny-Q6_K.gguf`, 6.4 GiB, sha256 matches the published file). Small expert model: 7.9B parts, 1.3B used per word, a new mix of linear and normal attention (`bailingmoe3`), thinking on by default. Our own conversion was considered and dropped: it would repeat bartowski's work with no gain.

**Result (16:23-18:22 AWST; script `research-handover/scripts/ling-tiny-20261209.sh`; logs `Testing/logs/ling-tiny-20261209/`; build `build-b580-sync-20261209`, release profile; kernel monitor `Testing/logs/sync-20261206-kernel-monitor.log`, no reset or card error line; every step exit 0).**

- Card checks: `test-backend-ops` for GATED_DELTA_NET, SSM_CONV, MUL_MAT_ID, MUL_MAT and GET_ROWS all pass on SYCL0. Everything runs on the card, 2 graph splits, so nothing falls back to the processor.
- Accuracy against a processor-only run of the same file: batched mean KL 0.0037 and 0.0041 (two runs), same top word 98.4% and 98.3%; one word at a time 0.0041, 98.3%. About Caveling's figures (0.0030 / 0.0041), inside the `VALIDATION.md` limits.
- Speed (llama-bench, four alternating sessions): writing 66-68 words/s at both precisions, about 4x Caveling's 17. Prompt reading 1,350-1,370 words/s at F32 (release profile) and 3,000-3,200 at F16: the F16 setting reads prompts 2.3x faster. Found the F16 gain, so the F16 accuracy matters before it is used: not measured yet.
- Long conversations (F16 / Q8_0 memory): the full 128K fits, card peak 8.3 / 7.9 GB. Writing slows with length: 68 at the start, 63 at 32K, 45 at 64K, 28 at 128K (F16 memory; Q8_0 is 5-10% slower and saves only 0.2-0.4 GB, so F16 memory suits this model). Prompt reading falls from 1,365 to 306 at 32K and 90 at 128K.
- Showcase, nine prompts, maker's sampling (temperature 1.0, top_p 0.95, top_k 20), 28,000-word limit, 32K window: 3 finished (fireworks, navier-stokes, pelican), 6 ran out of room, mostly still thinking. Screenshots after 8 seconds: pelican on a bicycle good; snake reaches its start screen; corvette, fireworks and lighthouse show only their control panels with an empty scene; glowing-tide and navier-stokes show a black screen; falling-sand and spinning-balls produced no page. Not the same method as Caveling's showcase (greedy, 8,192 limit, 6 of 9 finished pages), so only a rough comparison.
- Quick set (11 coding tasks, 6,144-word limit): 4 of 11 solved, all four easy tasks; all seven medium and hard tasks ran out of room before an answer. No desktop model has a quick-set score yet, so nothing to compare with.

Reading: fast and accurate on the card, but the answers are weak; it thinks at length and often runs out of room before finishing, and most of its pages do not work. Not a replacement for Caveling 2 Mini. Possible use: quick, short tasks where speed matters, with thinking turned down (`enable_thinking` off per request), which was not tested. Entry `ling-3.0-tiny` added to `benches/oddly-bench/models.json`.

## Recommended settings

All commands assume `source research-handover/runtime-env.sh` first and start from:

```
"$BIN/llama-server" -m FILE -ngl 99 -fa on --jinja -c CONTEXT
```

Sampling values are the makers' unless marked. Add `--min-p 0` wherever the maker says min_p 0, because llama.cpp's own default is not 0.

| # | Model | Sampling | Context and cache | Other settings |
|---:|---|---|---|---|
| 1 | Gemma 4 12B | `--temp 1.0 --top-p 0.95 --top-k 64` (Google) | Start at 16K; 64K fits at F16 | Thinking is off unless the system prompt starts with `<\|think\|>`; to force it off use `--chat-template-kwargs '{"enable_thinking":false}'`. Keep only final answers, not thinking, in the conversation history. Images: `--mmproj` with the projector on disk. The MTP drafter on disk is a later speed experiment. |
| 2 | Mellum 2.1 Instruct | `--temp 0.6 --top-p 0.95 --top-k 20` (JetBrains card) | Start at 16K; 128K is possible. Do not use `--swa-full` (about 7 GiB of cache) | One third-party guide says JetBrains ran its agent benchmarks at temp 1.0; test that for long agent runs. llama.cpp issue #30579 reports NaN on Apple GPUs from layer-27 values exceeding the F16 range, so check our SYCL F16 paths for NaN during validation. A community MLX build reports large quality loss when attention is quantised to 4-bit. |
| 3 | Qwen 3.8 27B | Thinking: `--temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0`. Thinking off: `--temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 --presence-penalty 1.5` (Qwen/Unsloth) | 16K at F16, or 32K with `-ctk q8_0 -ctv q8_0` (estimates) | Thinking effort defaults to the longest ("xhigh"); `--chat-template-kwargs '{"reasoning_effort":"medium"}'` shortens it. Leave out the image projector (0.93 GB) on this card. |
| 4 | Gemma 4 26B-A4B | Same as Gemma 4 12B | 16K to start | On-disk file: add `--n-cpu-moe N`, start around 4 and lower it until it no longer fits (no B580 figure exists). A 252 MB MTP drafter exists for later speed work. |
| 5 | Qwen3.5-9B | Thinking off (default): `--temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 --presence-penalty 1.5`. Thinking on, coding: `--temp 0.6 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0` | 32K to 64K at F16 | Turn thinking on with `--chat-template-kwargs '{"enable_thinking":true}'`. Typing /think in a prompt does not work on Qwen3.5. |
| 6 | Ornith 1.5 9B | Coding: `--temp 0.6 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0`. General: `--temp 1.0 ... --presence-penalty 1.5` (Ornith card) | 32K at F16 | Always thinks; no switch documented. Use the maker's `chat_template.jinja` with `--chat-template-file`, since the review found it fussy about templates. An MTP draft head (protoLabsAI) exists for later speed work. |
| 7 | MiMo-V2.6-Distill 9B | `--temp 0.6 --top-p 0.95 --top-k 20` (model's own config) | 32K at F16 | Thinking on or off with `enable_thinking` in `--chat-template-kwargs`. Allow at least 8,192 output tokens when thinking. Apply the chat-template patch from the ggml-org card. |
| 8 | GPT-OSS 20B | `--temp 1.0 --top-p 1.0 --top-k 0 --min-p 0` (community recipes) | 16K to 32K | `--n-cpu-moe 2` or `3` (raise if it does not fit), `-ub 512`. Thinking effort: `--chat-template-kwargs '{"reasoning_effort":"low"}'`, `"medium"` (default) or `"high"`. |
| 9 | Bonsai 2 27B | `--temp 1.0 --top-p 0.95 --top-k 20` (Prism) | 32K at F16; 64K with 8-bit cache (estimates) | Thinks by default; no switch documented. |
| 10 | Granite 4.2 8B | `--temp 1.0 --top-p 0.95` (IBM, for every task) | 16K at F16; 32K only with 8-bit cache (estimate) | IBM suggests up to 8,192 new tokens with thinking, 2,048 without. |
| 11 | Gemma 4 E4B | Same as Gemma 4 12B | 32K to 64K; model limit 128K | Needs main memory as well as card memory. |
| 12 | Qwen3-14B | Thinking (default): `--temp 0.6 --top-p 0.95 --top-k 20 --min-p 0`. Off: `--temp 0.7 --top-p 0.8 --top-k 20 --min-p 0` (Qwen card) | 8K at F16, 16K with 8-bit cache | Never use greedy decoding (temp 0); Qwen warns of endless repetition. |
| 13 | Devstral Small 2 | `--temp 0.15 --min-p 0.01` (Mistral/Unsloth) | 8K realistically | `--jinja` is required for the system prompt. |
| 14 | Trimmed Qwen3-Coder | No settings published for the trimmed model | 16K | Some experts in main memory with `--n-cpu-moe`. |

## Things that apply to several models

- **Four candidates share one design.** Qwen3.5-9B, Ornith 1.5, MiMo-V2.6 and Qwen 3.8 27B all use the `qwen35` design (attention mixed with state-space layers). Our SYCL code has the special operations they need (`GATED_DELTA_NET`, `SSM_CONV`), but their speed on the B580 is unmeasured. Running one of the 9B models is a cheap early look at the path Qwen 3.8 27B (target 5) will use, and work on that target should help all four.
- **Bonsai reuses Inkling work.** Bonsai 2's Q2_0 file uses the same weight format as part of Inkling, so it is the candidate most likely to benefit from what is already built.
- **Expert offload.** Gemma 4 26B-A4B, GPT-OSS 20B and the trimmed Qwen3-Coder are mixture-of-experts models; with `--n-cpu-moe` a few gigabytes go to main memory. The machine has 16 GiB, so this works for small offloads but not for 35B-class models that need 20 GB or more there.
- **Downloads need the owner's approval** (AGENTS.md), and each new file should get the inventory check in `MODEL-SUPPORT-MATRIX.md` before use.

## Sources

- Atomic Chat, best local LLMs for 12 GB (RTX 3080 Ti speed and memory, RTX 4070 coding tests): https://atomic.chat/blog/guides/best-local-llm-12gb
- RunAIHome, best local LLMs for 12 GB: https://runaihome.com/blog/best-local-llm-12gb-vram-2026/
- RunAIHome, Mellum 2.1 guide: https://www.runaihome.com/blog/jetbrains-mellum-2-1-local-coding-llm-gpu-guide-2026/
- JetBrains Mellum 2.1 Instruct GGUF card: https://huggingface.co/JetBrains/Mellum2.1-12B-A2.5B-Instruct-GGUF
- Agentpedia, best local coding LLM by VRAM: https://agentpedia.codes/blog/best-local-llm-for-coding-by-vram-2026
- Pactentia, best local LLM for 12 GB: https://pactentia.com/blog/best-local-llm-for-12gb-vram-2026
- OpenClawDC, best local LLM for 12 GB (Qwen 3.8 27B files, GPT-OSS offload): https://openclawdc.com/blog/best-local-llm-12gb-vram/
- OpenClawDC, Bonsai 2 27B on 12 GB: https://openclawdc.com/blog/ternary-bonsai-2-27b-rtx-3060-12gb/
- Unsloth, Gemma 4: https://unsloth.ai/docs/models/gemma-4
- Unsloth, Gemma 4 26B-A4B QAT GGUF: https://huggingface.co/unsloth/gemma-4-26B-A4B-it-qat-GGUF
- Unsloth, Qwen 3.8: https://unsloth.ai/docs/models/qwen3.8
- Qwen3.5-9B card: https://huggingface.co/Qwen/Qwen3.5-9B
- Qwen3-14B card: https://huggingface.co/Qwen/Qwen3-14B
- Ornith 1.5 9B GGUF card: https://huggingface.co/ornith-ai/Ornith-1.5-9B-GGUF
- MiMo-V2.6 guide (Codersera): https://codersera.com/blog/xiaomi-mimo-v2-6-flash-distill-9b-guide-2026/
- Granite 4.2 8B GGUF (IBM): https://huggingface.co/ibm-granite/granite-4.2-8b-GGUF
- Devstral Small 2 GGUF (bartowski): https://huggingface.co/bartowski/mistralai_Devstral-Small-2-24B-Instruct-2512-GGUF
- Unsloth, Devstral 2: https://unsloth.ai/docs/models/tutorials/devstral-2
- llama.cpp GPT-OSS guide: https://github.com/ggml-org/llama.cpp/discussions/15396
- GPT-OSS 20B on RTX 3060 (smeltcore): https://smeltcore.com/recipes/gpt-oss-20b-on-rtx-3060-mxfp4-chat-at-64-tok-s-in-12-gb-via-llama-cpp-expert-offload/
- continuum-ai trimmed Qwen3-Coder: https://huggingface.co/continuum-ai/qwen3-coder-30b-a3b-compacted-19b-256k
- Bonsai 2 on Arc B580 community fork (single-user, unverified): https://github.com/Torchit1/llama.cpp
