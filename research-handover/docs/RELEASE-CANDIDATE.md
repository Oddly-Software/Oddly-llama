# Inkling v0.4.5 release - accepted

Prepared 3 December 2026 (AWST). This is the candidate for the Inkling completion gate in `INKLING-ACCEPTANCE.md`. Accepted by the owner on 3 December 2026 (evening AWST). Before accepting, the owner was told that the release profile had not been run as a chat server (`llama-server` with the command above) and that no test watched memory inside one long-running process; the owner chose to accept without that check. It remains untested.

## What the candidate is

- Source: branch `main` of this repository at the commit that adds this file (see `git log`). Built tree: `build-b580-v04` (IntelLLVM 2026.2.1, Release, SYCL target INTEL, oneDNN, XMX, Level Zero API, graph support compiled but disabled at runtime). Binary hashes at test time: `Testing/logs/v041-r2-binary-sha256-20261203.txt`.
- Hardware: Intel Arc B580 12 GB (also drives the desktop), Ryzen 5 2600, 16 GiB RAM, Debian 13, kernel 7.3.4.
- Model: `Inkling-2-Mini-UD-Q2_K_XL.gguf` (9,138,716,608 bytes).
- Profile: `research-handover/runtime-env.sh`. Release settings in it:

| Setting | Value | Why |
|---|---|---|
| `GGML_SYCL_FA_INDEXED_BIAS` | 1 | Runs Inkling's attention on the GPU. PP512 +35.9%, TG128 +25.1% at short context; 64k context fits. As close to a CPU-only reference as the old path. |
| `GGML_SYCL_MUL_MAT_SLICE_MB` | 256 | Added 8 December 2026 (review item U3, owner decision). Converts a weight for the library GEMM in pieces of at most 256 MB, so scoring every token of a 512-token batch no longer runs out of card memory on large vocabularies. Same scores on Qwen3-VL 8B, Inkling and Mellum with it off and on; 2.2 GB less card memory on Qwen3-VL. Not used by chat or speed tests, which score one token per batch. |
| `GGML_SYCL_DNN_DETERMINISTIC` | 1 | Added 8 December 2026 (review item U5, owner decision). Asks oneDNN for matmul kernels that add in a fixed order, so the same request gives the same answer on every run and after a restart (Gemma 4 12B, Mellum checked token for token and log-probability for log-probability; Inkling's batched accuracy check repeats exactly). No measurable speed cost (Gemma 4 12B PP512 427.3 against 427.7, TG128 44.5 against 44.6; Inkling and Mellum inside their run-to-run noise). |
| `GGML_SYCL_Q2_0_REORDER` | 1 | Added 8 December 2026 (review item U6, owner decision). Puts dense Q2_0 weights in the reordered layout on their first one-word use, so writing takes the fast reordered one-word kernel. Ternary Bonsai 2.5 27B TG128 9.8 against 34.9 tokens/s, Bonsai 2 9B 29.7 against 75.6; prompts unchanged (PP512 217 both ways, 16-128 tokens identical); decode mean KL 0.00024 against 0.00018 off (same top 99.80% both), batched identical; Inkling's Q2_0 experts are never reordered and its results repeat exactly. About 100 MiB more card memory at peak (one-time reorder buffers). |
| `GGML_SYCL_FA_DPAS_Q8_DIRECT` | 1 | Added 8 December 2026 (review item U7, owner decision). With Q8_0 chat memory at head size 128, the XMX attention kernel reads the memory directly instead of staging it in shared local memory, which on the B580 was the bottleneck. Attention alone at a 32K history: 561 against 284 us (Qwen3-VL 8B layout), 203 against 84 us (MiniCPM5 layout); batches of 5-31 tokens 20-30% faster. Written words per second with Q8_0 memory: Qwen3-VL 8B at 32K 29.2 against 40.7 (F16 36.0), MiniCPM5 15B at 64K 54.6 against 67.2 (F16 38.2), Mellum 2.1 at 64K 72.2 against 77.4 (F16 70.6); short chats unchanged. One-word accuracy unchanged; all 4,573 attention backend tests pass both ways. No effect with F16 memory, on other head sizes, or on Inkling 2 Mini. |
| `GGML_SYCL_DYNAMIC_PRECISION` | F32 | Conservative precision. TF32/BF16/F16 also pass the accuracy limits (v0.4.5 open items) but stay opt-in. |
| `GGML_SYCL_NVFP4/Q2_0/MXFP4_GROUPED_GEMM` | 0 | Experimental; no accepted whole-model benefit (NVFP4 TG regressions, Q2_0 max-KL tail, MXFP4 isolated regression). |
| `GGML_SYCL_ENABLE_GRAPH` | 0 | Graphs cannot capture Inkling (v0.3f). |
| `GGML_SYCL_XMX_GATHER_SHAPES` | 255 (8x16x16 F16 tile) | Larger tile shows no whole-model gain (v0.3e). |
| KV cache | F16 | Q8_0 saves about 1 GB at 64k but decodes about 11% slower. |
| Speculative decoding | off | DSpark works but is 11% slower on average (v0.4). |

Compiled defaults are unchanged: every new or experimental switch is off unless the profile sets it.

## How to run it

```sh
cd "<repository>"
source research-handover/runtime-env.sh
"$BIN/llama-server" -m "$MODEL" -ngl 99 -fa on -c 32768 --jinja
```

Context up to 65,536 fits with F16 KV (peak 11,984 MiB measured; little headroom with the desktop running). Optional for code-heavy use: add `-md /mnt/Data/Projects/Models/ThinkingMachines/Inkling-2-Mini/Inkling-2-Mini-DSpark-bf16.gguf -ngld 99 --spec-type draft-dspark --spec-draft-n-max 3` (+1.6 GB VRAM).

## Measured performance (release profile)

Eight independent counterbalanced sessions, build `70eb4b5`, b/ub 512, F16 KV, flash attention on (`Testing/logs/v041-indexed-bias-20261203-r2/`):

| Workload | tokens/s (mean +/- SD of sessions) |
|---|---:|
| PP512, empty context | 141.32 +/- 2.30 |
| TG128, empty context | 16.23 +/- 0.26 |
| PP512 after 4,096 tokens | 140.69 +/- 2.31 |
| TG128 after 4,096 tokens | 16.31 +/- 0.28 |

A second eight-session campaign added TG256 (`Testing/logs/v045-open-items-20261203/`, order 0,1,1,0,1,0,0,1, r=2, empty context): with the profile switch on, PP512 140.48 +/- 1.45, TG128 16.15 +/- 0.35, TG256 16.14 +/- 0.25; off, 105.48 +/- 2.09, 13.24 +/- 0.17, 12.85 +/- 0.09 (PP512 +33.2%, TG128 +22.0%, TG256 +25.6%). Every on session was faster than every off session.

For comparison, the 30 November reference profile measured about 85 PP512 and 11.5 TG128, falling to 56 and 6.0 at 4k context.

Context sweep, one run per point (`Testing/logs/v042-sweep-20261203-r2/`): 0 / 8k / 16k / 32k / 64k depth gave PP512 132.8 / 136.7 / 136.0 / 129.5 / 108.5 and TG32 15.75 / 16.05 / 15.88 / 14.48 / 15.28 tokens/s, peak VRAM 9,776 to 11,984 MiB.

## Correctness evidence

- Backend tests on SYCL0: FLASH_ATTN_EXT 4424/4424 with the profile switch on, 4390/4390 off; GET_ROWS 228/228; SCALE 6/6; indexed bias 34/34.
- Dispatch: all 336 attention operations per run on the GPU; 2 graph splits.
- Numerical against a CPU-only reference (`Testing/logs/v041-cpu-reference-20261203/`): batched mean KL 0.00424 (old path 0.00468), max KL 0.138 (0.412), top-token agreement 98.59% (98.59%); decode mean KL 0.00739 (0.00704), max 0.144 (0.218), top agreement 98.63% (98.43%); RMS probability difference batched 2.09% (2.31%), decode 2.26% (2.60%).
- Other precisions, same reference (`Testing/logs/v045-open-items-20261203/`): batched mean KL TF32 0.00402, BF16 0.00459, F16 0.00445; top agreement 98.63 / 98.39 / 98.51%; RMS probability difference 2.05 / 2.16 / 2.18%; max KL 0.200 / 0.175 / 0.234. Decode results are identical for F32, TF32, BF16 and F16 (mean KL 0.00739): the precision switch only affects batched matrix multiplication.
- Accuracy limits: Owner decision, 3 December 2026: limits measured against an independent CPU-only reference are mean KL <= 0.005 batched and <= 0.010 decode (ub1), RMS probability difference <= 3%, top agreement >= 98% and absolute relative perplexity change <= 1%. The earlier 0.005 / 2% values were set against GPU-OFF references and do not account for GPU versus CPU rounding. The release profile and every precision pass.
- Stability: 60.4-minute soak, 36 consecutive monitored passes (PP512 and TG128 at 0 and 8k context), all exit 0, no GPU reset/hang/fault line, no speed drift (TG128 16.33 +/- 0.30 tokens/s), peak VRAM 10,499 MiB (`Testing/logs/v044-soak-20261203/`).

## Known limitations (not waived)

1. The accuracy limits were re-based on the CPU-only reference by owner decision (see Correctness evidence). Against the old GPU-referenced values (KL 0.005, RMS 2%), every GPU path, old and new, would fail decode KL and RMS.
2. The original November graphics-driver incident remains unexplained; no reset was seen today.
3. Host anonymous memory grows about 40 MiB per 1,000 tokens of context (2.5 GB at 64k); not investigated.
4. The SYCL tile flash attention accumulates in F16 for prefill; batched results are nevertheless closer to the CPU reference than the old path.

## Owner decision

Accepted, 3 December 2026. Phase 1 is closed; v0.5.1 Gemma-4-12B-it-qat is next.

5. Not run as a chat server with the release command, and no memory check inside one long-running process (owner accepted without it).
