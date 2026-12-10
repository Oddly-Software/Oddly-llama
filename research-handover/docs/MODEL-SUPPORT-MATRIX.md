# Model targets

Owner decision, 3 December 2026: each differently shaped model is a main goal for high-performance inference on the Arc B580. There are no gates between targets other than working on one at a time, in the order below. A target is **Not yet optimised** until its work is measured and accepted by the owner, **In progress** while it is being worked on, and **Optimised** once accepted. It takes the next version number when work starts. The same table, in plain words, is on the README.

| Order | Target | Status |
|---:|---|---|
| 1 | Inkling 2 Mini | Optimised: v0.1 to v0.4.5, accepted 3 December 2026. Since 9 December 2026 (owner decision) everyday use runs Caveling 2 Mini (`caveman-so/Caveling-2-Mini/Caveling-2-Mini-GSQ-RCO-IQ2_S.gguf`), Inkling with retrained attention that thinks less, on the same code and settings (`serve.sh inkling`; the original file is `serve.sh inkling-orig`); results in `MODEL-CANDIDATES.md` |
| 2 | Mellum 2.1 12B-A2.5B | Optimised: v0.5, accepted 7 December 2026 (owner decision; the owner's own OpenCode/pi coding test, v0.5.7, follows as extra evidence). Runs bartowski's Q5_K_S with the Q5_1 grouped route and the Q8_0 MTP draft at 64K (`serve.sh mellum`); Q8_0 chat memory since 8 December 2026 (review item U7, owner decision). History: scope agreed 3 December 2026; v0.5.1 baseline done 4 December 2026 (all on the card, within accuracy limits, PP512 1,370 / TG128 86 tokens/s); v0.5.3 done: owner-accepted setting F16 + unbounded expert schedule + Q5_0 grouped switch, PP512 about 2,400 (+77%); v0.5.4 done: 64K and 128K fit with F16 KV (9.3 / 10.2 GB peak) within the accuracy limits, owner chose a 64K window with F16 KV; v0.5.5 done 7 December 2026: owner chose 1,024-token micro-batches (+5-7% prompt reading below about 30K, -1.3% at 64K), threads make no difference; MTP draft test done 7 December 2026: owner turned the draft on (local Q8_0 copy, 2 tokens ahead), answer speed +20-35% on coding replies, no gain after about 32K tokens of input, 10.4 GB peak at 64K, accuracy within the limits; v0.5.6 done 7 December 2026: Q5_K_S picks the near-full-quality top word 97.3% of the time (Q4_K_M 93.9%), about 90 tokens/s showcase answers with the draft; v0.5.8 done: 40-minute long-chat server check; v0.5.9 done: Inkling unchanged on the current build |
| 3 | Gemma 4 12B (QAT and UD files, one target) | Not yet optimised |
| 4 | Gemma 4 26B-A4B | Runs, bigger than the card (10 Dec 2026); not yet optimised |
| 5 | Qwen 3.8 27B | Not yet optimised |
| 6-8 | LFM2.5 24B-A2B, Ternary Bonsai 2.5 27B, MiniCPM5 15B-A2.5B | Not yet optimised; first look done 7 December 2026 (all run on the card with 2 splits; LFM2.5 and MiniCPM5 outside the accuracy limits even at F32; Bonsai decode accurate; its batched accuracy check crashed with an out-of-resources error until review item U3 fixed it on 8 December 2026, now batched mean KL 0.00008; Bonsai writing 9.8 -> 34.9 tokens/s with the Q2_0 reorder of review item U6, 8 December 2026; details in `PROJECT-HANDOVER.md`); order set by the owner |

Owner decision, 7 December 2026: after Mellum and before Gemma 4 12B comes a comparison with the Strata engine on the B580 (all models both engines run, including Qwen 4 35B-A3B), then the research ideas in `MASTER-ROADMAP.md`. Qwen 4 is a comparison model there; whether it becomes a target of its own is the owner's decision.

Other models considered for later targets, with recommended settings, are in `MODEL-CANDIDATES.md` (desk research, 3 December 2026, nothing run).

## Inventory

Taken 3 December 2026 from the files in the local models folder, by reading each GGUF header with `gguf-py` (no model was loaded or run). Sizes are file sizes in GB (10^9 bytes); the type mix is by bytes. Every architecture below is known to this repository's llama.cpp and to upstream.

| Target | File | Size | Architecture | Shape | Weight types | Extras on disk |
|---|---|---:|---|---|---|---|
| Inkling 2 Mini | `ThinkingMachines/Inkling-2-Mini/Inkling-2-Mini-UD-Q2_K_XL.gguf` | 9.14 | `inkling2_loop` | MoE, 24 blocks, 128 experts / 8 used, 1M context | IQ2_S, NVFP4, Q2_0, IQ2_XXS, IQ1_S and others | DSpark drafter `Inkling-2-Mini-DSpark-bf16.gguf` (0.75), HF checkpoint (about 20 GB, deletable when no longer needed) |
| Mellum 2.1 12B-A2.5B | `JetBrains/Mellum-2.1-12B-A2.5B-bartowski/Mellum2.1-12B-A2.5B-Instruct-Q5_K_S.gguf` (in use since v0.5.6, 7 December 2026); `JetBrains/Mellum-2.1-12B-A2.5B/Mellum2.1-12B-A2.5B-Instruct-Q4_K_M.gguf` (8.07 GB, used until v0.5.5) | 8.96 | `mellum` | MoE, 28 blocks, 64 experts / 8 used, 12.2B total and about 2.5B active, 128k context (8k native, scaled), sliding-window attention | Q5_K, Q5_1 experts, Q8_0 (the Q4_K_M file: Q4_K, Q8_0, Q5_0, Q6_K) | MTP draft `JetBrains/Mellum-2.1-12B-A2.5B/mtp-...-Q8_0.gguf` (0.94, made from JetBrains' BF16 draft, kept beside it); `JetBrains/Mellum-2.1-12B-A2.5B-bartowski/...-Q5_K_M.gguf` (9.97) and `JetBrains/Mellum-2.1-12B-A2.5B/...-Q8_0.gguf` (12.93, the v0.5.6 reference) |
| Gemma 4 12B | `Google/Gemma-4-12B-it-QAT/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf` | 6.72 | `gemma4` | Dense, 48 blocks, 11.9B, 256k context, sliding-window and global attention (head size 512 global) | Q4_0 only (QAT, despite the file name) | Image and audio projector (BF16/F16/F32), MTP drafter `mtp-gemma-4-12B-it.gguf` and its Q4_0 copy |
| Gemma 4 12B | `Google/Gemma-4-12B-it-UD/gemma-4-12b-it-UD-Q5_K_XL.gguf` | 8.61 | `gemma4` | Same as above | Q5_K, Q6_K, Q4_K, Q8_0 | Image projector (BF16/F16) |
| Gemma 4 26B-A4B | `Google/Gemma-4-26B-A4B/gemma-4-26B-A4B-it-UD-Q3_K_XL.gguf` | 12.91 | `gemma4` | MoE, 30 blocks, 128 experts / 8 used, 25.2B total, 256k context | IQ3_XXS, IQ4_NL, Q8_0, IQ4_XS | Image projector F16 (1.19) |
| Qwen 3.8 27B | `Qwen/Qwen3.8-27B/Qwen3.8-27B-UD-Q2_K_XL.gguf` | 9.95 | `qwen35` | Dense hybrid: attention plus state-space (SSM) layers, 65 blocks, 27.3B, 256k context, one MTP layer | IQ3_XXS, IQ2_S, IQ2_XXS, IQ4_XS, IQ3_S and other K and IQ types | Image projector F16 (0.93) |

## Notes per target

- **Mellum 2.1:** a new shape for us (64-expert MoE with Q4_K experts, unlike Inkling's IQ and NVFP4 experts). Check whether its attention runs fully on the GPU, as Inkling's did not before v0.4.1. Coding workloads matter most for this model. Scope and steps v0.5.1-v0.5.9 (owner decisions, 3 December 2026) are in `PROJECT-HANDOVER.md`, section "Mellum 2.1 (v0.5)".
- **Gemma 4 12B:** one target, both files tested within it. They share the shape but exercise different kernels (Q4_0 against K-quants). The image projector is an optional part to evaluate. The MTP drafter is evaluated (review item U4, owner decision 8 December 2026): the QAT file runs with it drafting 3 tokens, about twice the answer speed (94 against 45 tokens/s), no loss of accuracy against the processor reference; the target itself stays "Not yet optimised".
- **Gemma 4 26B-A4B:** the file alone (12.91 GB) is slightly larger than the card's whole memory (12 GiB, 12.88 GB), and the desktop also uses the card, so some weights must stay in main memory. Owner decision: first measure the best split with this file, then compare with a smaller quantisation that fits fully on the card. Downloading that file needs the owner's approval when this target starts.
- **Qwen 3.8 27B:** the state-space layers use operations (convolution and recurrent state updates) that Inkling and Gemma do not; check their SYCL support and placement first. About 2 GB of card memory is left for context and buffers.

## Evidence a target needs

Record exact local filename, checksum, GGUF metadata, architecture, tensor types and shapes, model size, tokenizer/template, context support and optional modalities. Do not assume naming implies a particular architecture or available weights. Record source/build revision, kernel/runtime, precision, feature switches, offload, batch, microbatch and KV format. Establish conservative reference before changes. Verify supported/unsupported dispatch, CPU fallback, numerical correctness and matched logits/perplexity (where supported), prompt and decode throughput separately, persistent and sampled peak memory, repeated stability and compatibility with other models. Use model-appropriate corpus and matching reference; do not reuse Inkling logits for another model. Document any partial offload, quantisation tradeoffs, unsupported functionality or failure to fit. No guaranteed full GPU residency for 26-27B models on 12 GB VRAM. No default promotion without evidence and owner approval.

Hardware: Arc B580 12 GB (also drives the desktop), Ryzen 5 2600, 16 GB DDR4, Debian 13, SYCL with XMX and Level Zero.

## Models bigger than the card, 10 December 2026

Since the split-model copy fix (`SPLIT-MODEL-FIX-20261210.md`) these run with some layers' experts in main memory and upstream's expert cache. Oddsoul selected 32K Q8_0 chat memory for all of them, because it keeps close to top speed while leaving room for long chats. Settings are in `research-handover/scripts/serve.sh`; measurements in `PROJECT-HANDOVER.md` (10 December entries).

| Model | Layers' experts in main memory | Expert cache | Writing at 32K | Card peak |
|---|---|---|---:|---:|
| Gemma 4 26B-A4B UD-Q3_K_XL | 16 | 1,750 MiB | 32.1 | 10,761 MiB |
| Qwen 4 35B-A3B UD-IQ1_M | 16 | 3,000 MiB | 34.2 | 10,788 MiB |
| Qwen 4 35B-A3B UD-IQ2_M | 26 | 3,250 MiB | 30.5 | 10,699 MiB |
| Qwen 3.6 35B-A3B UD-IQ3_S | 24 | 3,250 MiB | 38.5 | 10,582 MiB |
| MiniCPM-V 4.7 35B-A3B IQ3_M, with image reader | 24 | 1,750 MiB | 27.0 | 10,612 MiB |
