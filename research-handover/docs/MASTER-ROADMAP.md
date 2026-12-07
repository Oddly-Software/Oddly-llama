# Master roadmap

Phase 1 (Inkling) is below with its full history. Since 3 December 2026 the plan after Inkling is a list of model targets plus backend goals; see "Model targets" further down.

Status as of 3 December 2026 (table); earlier text dated 30 November 2026. This supersedes abbreviated roadmap references in the earlier handover. The user explicitly requires completion of Inkling before dedicated optimisation of the other four models. Version numbering after v0.4 is a proposed planning convention, not implemented releases.

## Phase 1 - Inkling (complete)

| Milestone | Scope | Status |
|---|---|---|
| v0.1 | External weight scaling | Complete |
| v0.2a/b | GPU residency and diagnostics | Complete |
| v0.3a | Expanded numerical regression | Complete |
| v0.3b–b4 | Asynchronous scaling, instrumentation and numerical evaluation | Complete research |
| v0.3c.1 | Dispatch trace | Complete |
| v0.3c.2–c2d | Native NVFP4 scale fusion | Research closed; default OFF |
| v0.3d.1 | Dynamic precision and IQ grouped scheduling | Research complete |
| v0.3d.2a–f.1 | NVFP4 grouped GEMM, regression, memory, numerical and stability investigations | Research closed; default OFF; dedicated ESIMD deferred |
| v0.3d.3a | Q2_0 grouped GEMM source review and implementation | Complete; experimental and default OFF |
| v0.3d.3b | Correctness, regression and dispatch proof | Complete for tested backend cases and traced Inkling workload; see handover |
| v0.3d.3c | Isolated/full-model performance and memory | In progress; performance measured, GPU memory characterization incomplete |
| v0.3d.3d | Matched full-model numerical validation | Complete for TF32 batched prefill; aggregate limits pass, repeated max-KL tail remains under review |
| v0.3d.3e | Research disposition | Complete; Q2_0 remains experimental and default OFF |
| v0.3d.4 | Combined NVFP4/Q2_0 factorial regression | Complete for tested backend correctness and traced dispatch |
| v0.3d.5 | MXFP4 grouped GEMM research | Complete; negative isolated performance, experimental gate remains default OFF |
| v0.3e | Battlemage XMX optimisation | Complete; F16 tile difference sub-2% isolated and not visible whole-model, default unchanged |
| v0.3f | SYCL Graph compatibility | Complete, negative: graphs disabled by MUL_MAT_ID host wait and weight-scale veto; default stays off |
| v0.4 | DSpark speculative decoding feasibility | Complete; works, 43% acceptance at n=3 but 11% slower overall (faster on code only); not in release profile |
| v0.4.1 | Inkling CPU/GPU workload optimisation | Complete; attention moved from CPU to GPU (SYCL indexed bias) and router scale kept on GPU: PP512 +35.9%, TG128 +25.1% (d0), +123%/+155% at 4k |
| v0.4.2 | Inkling VRAM/RAM/context optimisation | Complete; 16k crash fixed, ceiling 8k -> 64k with F16 KV (11,984 MiB peak), compute buffer flat at about 790 MiB |
| v0.4.3 | Review deferred v0.3c.3 Q2_0 fusion, v0.3c.4 IQ fusion and v0.3d.2d NVFP4 ESIMD | Complete; all kept deferred (no whole-model hotspot evidence) |
| v0.4.4 | Final numerical, performance and stability regression | Complete for the F32 release profile: CPU-reference KL, 8-session timing, 60-minute soak with no reset |
| v0.4.5 | Inkling optimised release candidate | Accepted by the owner 3 December 2026 (all precisions pass re-based CPU-reference limits; TG256 +25.6%; chat-server check not run). Phase 1 closed |

In the completed v0.3d.4 TF32 factorial traces, grouped dispatch was 96/192 with both gates OFF, 150/192 with NVFP4 only, 136/192 with Q2_0 only, and 190/192 with both. MXFP4 uses fallback for the remaining two operations. Dispatch counts are not throughput or utilisation. Negative or infeasible research outcomes may close individual experiments with evidence; unresolved release-blocking stability/correctness defects cannot be waived silently. See INKLING-ACCEPTANCE.md.

The v0.3d.3c performance run completed on 30 November 2026 with the monitored kernel journal live. Four counterbalanced sessions per gate showed mixed isolated results: n=1 controls were near flat; at n=64,k=2304, Q2_0 ON latency was 35.32% higher (paired sample SD 1.11%). At n=64,k=1152, one OFF session was a severe 17.77 ms outlier versus roughly 3.0 ms in most sessions. Keep it in the record: paired means make ON appear faster, while medians show ON latency 8.88% higher and variability is high.

Four independent full-model sessions per gate (three internal repetitions per workload) measured TF32, NVFP4 OFF, with Q2_0 as the varied gate, PP 128/256/512/1024, TG 128/256, batch and microbatch 512, F16 KV and flash attention. Paired mean throughput changes (ON versus OFF; paired sample SD) were PP128 +3.27% (2.10), PP256 +2.37% (2.72), PP512 +2.38% (1.88), PP1024 +0.28% (1.14), TG128 −0.09% (2.18), TG256 −0.86% (3.00). These are measured observations, not a general performance claim. All sessions passed six-workload coverage checks; no reset or hang pattern was detected. Telemetry comprised 850 roughly two-second samples: CPU Tctl maximum 81.1°C, xe package 54°C, VRAM temperature 60°C, minimum available RAM 11.21 GiB and maximum swap use 1.44 GiB. GPU utilisation and transient VRAM were unavailable, so memory characterization remains incomplete.

The v0.3d.3d matched TF32 comparison completed on the full 10-chunk corpus (2,550 prediction rows) in OFF/ON/ON/OFF order, with NVFP4 OFF, F16 KV, flash attention and 512/512/512 context/batch/ubatch. All four runs meet the provisional aggregate limits. Mean KL across the two OFF runs was 0.001760, versus 0.002584 across the two ON runs; ON top agreement averaged 98.726%, relative PPL remained within 1%, and RMS probability difference averaged 1.657%. Both ON maximum-KL values (0.292638, 0.252313) exceeded both OFF values (0.142272, 0.126564). An additional quantised-probability diagnostic points approximately to chunk 7, prediction position 338, with the top token unchanged; this is not the exact row from either reported run because the CLI omits max-row indices. Keep Q2_0 experimental and default OFF. A monitored 512-token prefill/decode trace logged 40 Q2_0 grouped-device prefill operations and 40 single-token MMVQ operations. No reset/hang pattern was observed. Evidence archive `Testing/archives/v03d3d-validation-20261130.tar.gz` (SHA-256 `a732b1c977e6f50e7fc5b481e721d69edfe31f709c808eee5488dcdbbbc157fc`); summary `Testing/logs/v03d3d-numerical-summary-20261130.json`. Fixed-token decode numerical validation, other-precision references and memory characterization remain open.

### v0.3e Battlemage XMX optimisation - 3 December 2026 (complete)

The Inkling trace shows four grouped IQ expert types (`IQ1_S`, `IQ2_XXS`, `IQ2_XS`, `IQ2_S`) at M=K=2304, 128 experts and 8 selected. Eight matching performance cases are now registered for n=1 controls and n=64 prefill, with broadcast input and scale granularity 1, matching the existing correctness fixture. The configured oneAPI build completed with `-j 10` and exit code 0; see `Testing/logs/v03e-xmx-iq-perf-catalog-build-j10-r2-20261130.log`. Exact-shape CPU fixture checks passed 8/8 across n=1 and n=64.

Existing Arc B580 device-query logs report joint-matrix availability mask `0x6f`. TF32 has one listed shape (8x16x8, subgroup 16); BF16 has one (8x16x16, subgroup 16); F16 has several listed shapes and is the only mode with a shape comparison available on this device. This capability mask is not performance evidence.

The F16 tile comparison has now run on the GPU with a readable kernel monitor. Support reported all eight filtered cases supported under both masks, correctness passed 8/8 under each mask, and the traces confirmed `f16xf16 8x16x16 sg16` for mask 1 and `f16xf16 16x16x16 sg16` for mask 2, with n=64 on `grouped-device` and n=1 on MMVQ. The shipped default `0xff` already selects the `8x16x16` tile. Four counterbalanced sessions per mask measured the `16x16x16` tile 0.74% to 1.70% faster for the four IQ types at n=64 (for example `iq1_s` 2937.977 ± 12.755 versus 2888.013 ± 9.367 microseconds per run). That is an isolated operation result below the threshold for changing a device-wide default, so no default changed and no whole-model claim follows. Details are in `VALIDATION.md`; archive `Testing/archives/v03e-xmx-iq-f16-tile-20261202.tar.gz` (SHA-256 `a922673d8e5d6b3521bcce7c13e90c27af1f5e087a9dd7ccb50cf0d37c15376d`). Keep Inkling as the only active target and continue through v0.4.5.

### v0.3f SYCL Graph source preflight - 30 November 2026

Source inspection found `GGML_SYCL_GRAPH` is enabled in the current CMake cache, while prior Inkling runtime logs report `GGML_SYCL_ENABLE_GRAPH: 0`; this establishes that runtime graph replay was disabled in those runs. The graph compatibility scan in `ggml/src/ggml-sycl/ggml-sycl.cpp` declines a graph containing weight-scaled nodes, multiple active SYCL devices, non-local nodes, a `MUL_MAT_ID` fallback requiring a host wait, selected oneDNN paths without the compile-time compatibility define, or several explicitly unsupported host-wait operations. It also requires async memory operations for `MUL_MAT` graph capture. Stable graph replay needs an unchanged graph across warmup calls.

This is source-level compatibility evidence only. We have not established whether the current Inkling graph contains weight-scale metadata, which `MUL_MAT_ID` routes pass `ggml_sycl_mul_mat_id_needs_sync()`, whether this runtime advertises the needed graph aspects, or whether graph capture/replay is numerically correct and stable on the B580. Keep graph runtime off in comparisons until the v0.3e GPU monitor blocker is resolved, then compare graph OFF/ON using the same Inkling model, precision, workload, dispatch checks, numerical reference, and reset monitoring. Preserve ordinary backend fallback if graph eligibility rejects the graph.

### v0.4 DSpark feasibility source review - 30 November 2026

This checkout documents an Inkling 2 DSpark export route and implements the `draft-dspark` runtime. The converter accepts `--dspark` for Inkling 2, exporting from the original local HF checkpoint; the documented runtime pairs the resulting draft GGUF with the Inkling target GGUF, `--spec-type draft-dspark`, block maximum 3, flash attention and the model template. The Inkling 2 drafter also has a documented probabilistic-sampling mode for positive temperature. The speculative driver requires the draft model's DSpark Markov head; a mismatched head prevents initialization.

The local model directory inventory found `Inkling-2-Mini-UD-Q2_K_XL.gguf` but no HF checkpoint directory, `mtp.safetensors`, or converted DSpark draft GGUF. It also contains an unconfirmed `.crdownload` file, which is not treated as a usable checkpoint. No conversion, model acquisition, runtime load, correctness, acceptance-rate or speed test was performed. Feasibility is established at the source/documentation level; runtime feasibility and benefit remain unverified until the owner supplies the matching local checkpoint and the v0.3e readable-kernel-monitor blocker is resolved. Do not download weights or infer that the partial file is related. See `docs/speculative.md`, `convert_hf_to_gguf.py`, `common/speculative.cpp` and `Testing/` evidence inventory.

## Model targets (owner decision, 3 December 2026)

The fixed Phase 2 model milestones (v0.5.1 to v0.5.5) are withdrawn. Each differently shaped model is now a target: a main goal for high-performance inference on the B580, listed in order in `MODEL-SUPPORT-MATRIX.md` and on the README. A target is "Not yet optimised" until its work is accepted, then "Optimised". It takes the next version number when work starts; there are no gates between targets beyond working one at a time.

Order: Mellum 2.1 12B-A2.5B (in progress as v0.5 since 3 December 2026; paused the same evening for the model quality benchmark suite in `PROJECT-HANDOVER.md`, then resumed by owner decision on 4 December 2026 after the showcase and quick set were built in `benches/oddly-bench/`, with the rest of the suite paused and testing back on the original accuracy and timing method; v0.5.1 baseline, v0.5.3 expert speed-up and v0.5.4 long conversations done 4 December 2026): baseline, fixes, Q4_K expert tuning, 64K/128K context, settings sweep, higher-quality file comparison, real coding test, server check, Inkling re-check; details in `PROJECT-HANDOVER.md`), Gemma 4 12B (QAT and UD files as one target), Gemma 4 26B-A4B (split between card and main memory, then compared with a smaller file that fits; downloading it needs approval), Qwen 3.8 27B.

### Updated order (owner decisions, 7 December 2026)

1. **Mellum 2.1 (v0.5):** finish as planned (v0.5.5 settings sweep, the MTP draft test and v0.5.6 higher-quality file done 7 December 2026, Mellum now on bartowski's Q5_K_S; next v0.5.7-v0.5.9).
2. **Strata comparison:** compare Oddly Llama with the Strata engine's Intel Arc (SYCL) build on the B580 (section below).
3. **Ideas from the research review and the comparison,** one at a time, biggest likely win first (section below).
4. **Gemma 4 12B, Gemma 4 26B-A4B, Qwen 3.8 27B,** as before.
5. **LFM2.5 24B-A2B, Ternary Bonsai 2.5 27B, MiniCPM5 15B-A2.5B,** in the order their first look (overnight 6-7 December 2026) suggests.

Constraint (owner decision, 7 December 2026): plan within this computer's 15 GB of main memory and 12 GB card; no memory upgrade.

### Strata comparison (owner decisions, 7 December 2026)

Strata (https://github.com/Niko1221/Strata, MIT) is an inference engine built from parts of llama.cpp, with its own SYCL engine for Intel Arc on Linux (A- and B-series, including the B580). Its documents claim llama.cpp's SYCL backend runs the same GGUF at about a third of its speed; that claim is untested and was made against upstream, not this copy.

- **Install:** clone into a separate folder outside this repository; read its setup and build scripts before running anything; build with the oneAPI already installed, without Docker or system changes. If that fails, ask the owner before trying Docker.
- **Models:** every model both engines can run, including Inkling 2 Mini, Mellum 2.1, Qwen 3.6 35B-A3B and Qwen 4 35B-A3B. Qwen 4 files: UD-IQ2_M (26.6 GB) and UD-IQ1_M (22.3 GB), download approved 7 December 2026, in `/mnt/Data/Projects/Models/Qwen4-35B-A3B/` (part 2, the shared lookup table, is one file hard-linked into both folders). Our copy supports Qwen 4 as `qwen4exp`; its `TOP_K_MASK` operation has no SYCL version yet and falls back to the processor.
- **Fair test:** the same model file wherever both engines can load it; accuracy against the processor-only reference with the `VALIDATION.md` limits; alternating-session timing between the two engines; memory peaks and the kernel monitor as usual.
- **What comes across:** an idea is worth building only if it is clearly faster, passes the accuracy limits and keeps llama.cpp compatibility and stability. Code is rewritten in our own form, never copied in bulk; the source is credited as its licence requires; each feature sits behind a switch that is off by default until it passes the tests and the owner's outside review (humans and non-Anthropic AI agents review all code).
- **Report:** a plain-language Claude Doc (speed, accuracy and memory side by side per model, and which ideas are worth building and why), plus a research site entry.

### Ideas to build, in order (owner decisions, 7 December 2026)

Source: the arXiv research review of 7 December 2026 (Claude Doc "Oddly Llama: arXiv research review (Dec 2026)"); the papers are archived in `research-handover/references/papers-20261207/` with an index. Each idea is its own step, measured and accepted before the next. The order may change after the Strata comparison.

0. **Extra code safety checks (standing rule from 7 December 2026, applies to every step):** a batch-invariance test (the same request gives bit-identical output whatever else shares the card, for the chat server; paper 2610.36623), and stricter acceptance rules for new card code following 2607.17979 and 2608.02712 (a fixed harness for build, correctness against reference, aligned timing and archived artifacts; full-coverage tests that cannot be passed by special-casing). No speed gain; supports the owner's outside review.
1. **Draft-and-check with built-in or bundled draft models** (same answers, faster): Mellum's MTP draft, Inkling's DSpark draft, Qwen 4's MTP layer; then the expert-model variants (S2-MoE, RIVET, MoE-Spec, EVICT) and context-copy drafts (Goose, Cacheback).
2. **Size-aware matrix tuning** (owner decision, 7 December 2026; paper 2605.29752, measured on an Arc B580): choose tile size, padding and splitting per matrix shape from a once-measured table, so odd shapes do not fall into slow spots (paper: +30% mean throughput, 70% less step-to-step variation). Output unchanged; low risk. Right after the Strata comparison.
3. **What the Strata comparison shows is worth building:** likely a learned expert cache on the card with the processor computing the rest (also MoE-CORE 2610.01950), streaming the next layer's experts during attention, and int8 XMX expert maths on Battlemage (also Integer-Exact Microscaling 2611.00486); a fused expert decode step (MonoMoE 2609.04244), live choice of expert kernel by routing skew (2607.23099) and a fused gate/up projection (2605.23911); plus a SYCL `TOP_K_MASK` for Qwen 4.
4. **Long-chat memory:** per-layer KV precision (KVTuner), then sparse attention for 128K (Kascade, Coverage-Verified Sparse Attention, Faster Than Flash 2609.00097).
5. **Faster chat follow-ups on linear-memory models** (owner decision, 7 December 2026): save the recurrent (Gated DeltaNet / SSM) state at positions in the conversation so llama-server can reuse an earlier prefix without rereading it (papers 2606.24031, 2608.30310 Tail-Replay). For Qwen 3.6, Qwen 3.8, Qwen 4 and LFM2.5. With the chat-server work.
6. **Less overthinking** for thinking models such as Inkling (PUMA early exit).
7. **Skipping near-zero work** (SpQt activation sparsity): the riskiest for accuracy, so last; it must pass the limits. Use 2609.33889 to decide per model and chat length whether skipping weights or skipping chat memory pays more.

Also for the targets: FlashQLA (2611.32039) for long-prompt reading on Gated DeltaNet models (Qwen 3.8, Qwen 4, LFM2.5). Reference only: Xe-Forge (2605.26118, Intel card rules for AI tuning), Cascadia (2610.07219, Inkling on Arc integrated graphics), Ozaki II on Xe2 (2610.26945, INT8 library speed traps on Battlemage).

After each target is accepted, bring in upstream llama.cpp changes and re-check every optimised model before the next target starts (`UPSTREAM-SYNC.md`). Do not download models without approval. Verify each architecture and quantisation before choosing a path.

## Backend goals

Cross-model processor and card workload, cross-model memory and context, model and hardware tuning, and reliability and compatibility testing, leading to a v1.0 production release covering every optimised target. These carry no fixed version numbers. Keep conservative fallbacks and independent experimental switches. Update the research site for every material update; public deployment requires approval.


### v0.3d.4 combined regression - 30 November 2026

The TF32 factorial regression covered NVFP4/Q2_0 OFF/OFF, ON/OFF, OFF/ON and ON/ON. Each configuration passed 117/117 MoE (`MUL_MAT_ID`) and 24/24 dense (`MUL_MAT`) backend cases on SYCL0. Full-model traces measured 96, 150, 136 and 190 grouped prefill operations in that order. With both gates enabled, 54 NVFP4 and 40 Q2_0 operations used grouped-device; their 54 and 40 single-token routes remained MMVQ. The two remaining MXFP4 operations fell back. This closes backend correctness and traced dispatch only; no factorial KL or performance acceptance was run. See `Testing/logs/v03d4-summary-20261130.md` and `Testing/archives/v03d4-factorial-20261130.tar.gz`.


### v0.3d.5 MXFP4 grouped GEMM research - 30 November 2026

The corrected MXFP4 decoder and reordered SoA layout built successfully. Initial F32-mode attempts used fallback by design; the TF32 trace exposed a stale cached opt-in, which was corrected to read the runtime value. Matched Inkling cases passed 2/2 OFF on fallback and 2/2 ON on grouped-device. The SYCL0 MXFP4 backend catalogue passed 102/102 with the gate enabled; the combined NVFP4/Q2_0/MXFP4 catalogue passed 285/285. Matched Inkling traces confirmed 2 MXFP4 prefill operations fall back when disabled and use `grouped-device` when enabled; decode remained reordered MMVQ. With all three format gates enabled, the Inkling trace covered 192/192 grouped prefill operations.

Isolated TF32 timing was negative in two independent runs per gate. At n=64, M=2304, 128 experts/8 selected, grouped latency averaged 3.948 ms vs 2.071 ms fallback for K=1152 (+90.63%) and 7.989 ms vs 2.587 ms for K=2304 (+208.86%). Keep the independent `GGML_SYCL_MXFP4_GROUPED_GEMM` opt-in default OFF; the measured dispatch benefit is coverage only and does not justify enabling this slower path. This does not establish full-model performance, GPU utilisation, transient VRAM or extended stability. Evidence: `Testing/logs/v03d5-mxfp4-summary-20261130.md`, archive `Testing/archives/v03d5-mxfp4-20261130.tar.gz` (SHA-256 `2edcad911e02959f6caf3d128ed39e38a4893cdb7989db22c05e1e4e2291191e`). Continue with v0.3e Battlemage XMX optimisation; only Inkling is active.
