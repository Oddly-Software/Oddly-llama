# Code review against the paper archive - 8 December 2026

Requested by the owner, 8 December 2026, before the model targets resume. Scope: this repository's own Intel card
code (`ggml/src/ggml-sycl/`), the draft-and-check code (`common/speculative*`), the chat server, the file maker
(`ggml/src/ggml-quants.c`), set against the 69 papers and Strata's paper in
`research-handover/references/papers-20261207/` (verdicts in its `README.md`). Nothing here was measured today;
each item says what it would take to find out. Strata findings are left aside (owner decision, 8 December 2026).

Ranking: **A** = affects a model we are about to work on, do it inside that target; **B** = worthwhile, own step;
**C** = rule or check, no speed gain; **D** = noted, not worth doing now.

## A. Problems and gaps that the next models will hit

| # | What | Where | Evidence | What to do | Size |
|---|---|---|---|---|---|
| A1 | LFM2.5 24B and MiniCPM5 15B give answers outside our accuracy limits on the card, even at full (F32) precision and one word at a time. Points to a wrong result in one card operation, not a rounding setting. | Unknown operation; both are expert (MoE) models with new shapes | First look, 7 Dec: LFM2.5 batched KL 0.0149 (limit 0.005), MiniCPM5 0.0134 | Inside each target: compare every operation's output with the processor's, layer by layer, until the first one that differs; then fix it with a backend test that covers the model's real shape. Paper 2607.17979 rule: test all real shapes, not one. | Hours to days each |
| A2 | Ternary Bonsai 2.5 27B crashes the batched accuracy check with "out of resources" in the general matrix path, although the speed test runs. | `ggml_sycl_op_mul_mat_sycl` (`ggml-sycl.cpp`), Q2_0 weights | First look, 7 Dec: crashed twice | Reproduce with the backend tests at Bonsai's shapes; likely a too-large temporary buffer when Q2_0 is turned into F16 for a 512-token batch. Fix or route Q2_0 batches through a smaller-chunk path. | Hours |
| A3 | Qwen 3.8 27B's state-space layers read prompts one token at a time on the card. | `gated_delta_net.cpp:448` ("TODO: Add chunked kernel") | FlashQLA 2611.32039 (chunked form); our code comment | Inside the Qwen 3.8 target: first measure what share of prompt time these layers take. Write the chunked version only if it is above about 20%. Keep the recurrent state in F32 (LeapQuant 2609.38166). | Measure: hours. Kernel: days |
| A4 | Gemma 4 12B ships a small guessing helper (`mtp-gemma-4-12B-it.gguf`, `gemma4-assistant`); Qwen 3.8 27B has a built-in guessing layer. Neither has been tried on the card. | `common/speculative*`, `src/llama-arch.cpp` | Mellum's helper gave +20-30% in chats; LumoTree 2609.23900 | Inside each target: test the helper like Mellum's (same answers, speed, card memory, acceptance rate). | Hours each |
| A5 | Gemma 4's global attention uses a large head size (512). The card's attention code has a 512 path, but it was written for other models' shapes. | `fattn.cpp` lines 193-252, 366 | Code reading only | Inside Gemma 4 12B: confirm with the operation trace that the fast attention path runs for Gemma's shapes and is not falling back; add backend test cases at Gemma's shapes. Paper 2608.02712 rule: check the new path is the one actually launched. | Hours |
| A6 | Gemma 4 26B-A4B does not fit on the card; part must run from main memory. Our code has no card-side expert cache: llama.cpp places whole layers or whole expert tensors. | Model loader, `--override-tensor` / `-ncmoe` | MoE-CORE 2610.01950, FlashMoE 2601.17063, 2512.16473 | Inside the target: find the best split with the existing options first (which expert layers stay in main memory). A real expert cache is a separate, larger step (B1). | Hours (split). Weeks (cache) |

## B. Worthwhile improvements, each its own step

| # | What | Where | Source | Expected gain | Size |
|---|---|---|---|---|---|
| B1 | Expert cache on the card for models that do not fit (keep recently and often used experts on the card, the rest in main memory; fetch one expert ahead). | New code near the MoE dispatch in `ggml-sycl.cpp` and the loader | MoE-CORE 2610.01950, FlashMoE 2601.17063, 2512.16473, S2-MoE 2608.15018 | Unknown until measured: first measure how often the same experts repeat between tokens and how fast the PCIe 3.0 link copies them. Matters for Gemma 4 26B-A4B and the 35B models. | Measure: a day. Build: weeks |
| B2 | Choose how many words to guess from a measured cost table instead of a fixed number (today `n_max = 3`, `p_min = 0`). | `common/common.h:346-350`, `common/speculative.cpp` | EVICT 2605.00342, 2601.11580 | Small but free: a few percent on Mellum, more where checking a longer guess is cheap. Same answers. | Hours to a day |
| B3 | Self-guessing for models without a helper: run the same model with fewer experts as its own guesser. | `--override-kv` expert count, `common/speculative.cpp` | RIVET 2612.01990 | Possible speed-up for LFM2.5 and MiniCPM5, which have no helper. Same answers (the full model still checks). | A day to try |
| B4 | Chat memory at mixed precision: 8-bit keys with 4-bit or 5-bit values. Our cache already allows a separate key and value type, so this is a test, not new code. The fast attention path needs matching types, so speed may drop. | `-ctk q8_0 -ctv q4_0`, `fattn.cpp` type checks | KVTuner 2502.04420, 2607.05399 | Longer chats in the same card memory. Must pass the accuracy limits, including a long summary task. | Hours |
| B5 | File maker: NVFP4 files ignore the importance data (`quantize_nvfp4` marks `quant_weights` unused and uses plain largest-value scales). | `ggml/src/ggml-quants.c:2318` | H-Scale 2608.28113 | Recovers roughly half the NVFP4 quality loss in the paper, zero cost at run time. Only helps NVFP4/MXFP4 files we make ourselves. | A day |
| B6 | Measure gaps between card jobs inside one expert layer when writing answers. Fuse more only if the idle gaps are above about 10%. | `topk-moe.cpp`, `fused-gemm*.cpp`, `mmvq.cpp` | MonoMoE 2609.04244, Apple study 2610.31479 | Unknown; the main fusions already exist. | Measure: hours |
| B7 | Matrix-size check for prompt reading: does oneDNN slow down at certain sizes, as one paper measured on this same card? | oneDNN calls in `ggml-sycl.cpp` | 2605.29752 (measured on a B580) | Build size-aware tuning only if a slowdown above 5% appears for our real shapes. | Measure: a day |
| B8 | Qwen 4's `TOP_K_MASK` operation has no card version and runs on the processor. | `ggml/include/ggml.h:417`; no SYCL case | Code reading | Removes a processor round trip per layer for Qwen 4. Only if Qwen 4 becomes a target. | Hours |
| B9 | Thinking budget and a repeat stop for thinking models (Inkling, Qwen 3.8): limit thinking length and stop when the model starts repeating itself. | Chat server sampling settings | PUMA 2605.17672 (simpler form first) | Shorter waits on hard questions; can change answers, so it is a setting, off by default. | Hours |

## C. Rules and checks (no speed gain; support the outside review)

| # | What | Where | Source |
|---|---|---|---|
| C1 | **No batch-invariance test exists.** The card's answer-writing code picks its summation layout by how many columns it processes at once (`mmvq.cpp` lines 47-60, `ncols_dst` 1, 2 or 3 and up). So a one-word step, a 3-word guess check and a second chat on the card may add the same numbers in a different order, which can change a close word choice. Write a test that runs the same position as a 1-token step, inside a 2-8-token check and with a second busy slot, and compares outputs exactly. | `mmvq.cpp`, `tools/server` | 2610.36623 |
| C2 | The faster general matrix path (MMQ) is switched off for all types because of old accuracy problems (`ggml-sycl.cpp:4395`). Leave it off; re-test only if a model shows prompt reading below expectation, with the full-shape rule. | `ggml-sycl.cpp:4394-4398` | 2607.17979 |
| C3 | Battlemage memory over-commit guard: a workaround because the driver can hand out more card memory than exists (`common.cpp:156`). Keep it; re-check when the driver is updated. | `common.cpp:150-160` | Intel compute-runtime issue 1047 |
| C4 | Every new card path: switch off by default, backend tests on all real shapes and types, trace that the new path actually runs, many random seeds for anything with top-k, routing or sampling, keep rejected attempts. Already the standing rule; this review found no new path that breaks it. | All new code | 2607.17979, 2608.02712, Xe-Forge 2605.26118 |
| C5 | Measure our own noise: when comparing two files or settings, run the reference twice (once in a different order) and count answers cut off by the length limit. | Test scripts | 2612.01085 |

## D. Noted, not worth doing now

Activation skipping (SpQt 2511.04477, parked: weakest option for compressed expert models); sparse attention
(Kascade, Faster Than Flash: only if attention proves a large share of answer time at our chat lengths); integer-exact
4-bit expert formats (2611.00486: prompt reading only, answer writing already uses 8-bit integer dot products);
routing-skew kernel choice (2607.23099); 1-3 bit special formats (NariQ, ITQ3_S, ProQuant: new formats and NVIDIA
kernels); Tail-Replay (approximate; exact chat checkpoints already exist as `--ctx-checkpoints`, `common/arg.cpp:1689`).

## Smaller code notes found on the way

- `ggml-sycl.cpp:1862` "FIXME: this is not thread safe" and `:1957` "a hack to avoid a new buffer type": from upstream; only matters with more than one card.
- `getrows.cpp:714` "TODO: k-quants": token lookup for K-quant embedding tables runs another way; it is why every model shows "2 graph splits" (the lookup runs on the processor). Cost is small for chat; worth measuring once.
- `softmax.cpp:67` non-contiguous inputs unsupported; no current model needs it.
- `ggml-sycl.cpp:8063` Mamba-1 not ported; none of our targets are Mamba-1.

## Recommended order

Inside the model targets, in the owner's order (8 December 2026): A5 and A4 with Gemma 4 12B; A6 with Gemma 4 26B-A4B
(split only, no download approved); A3 and A4 with Qwen 3.8 27B; A1 with LFM2.5 and MiniCPM5; A2 with Bonsai. C1 is
cheap and protects every result that uses a guessing helper, so it is worth running once before the Gemma helper test.
B-items wait until the owner picks them after the model targets.
