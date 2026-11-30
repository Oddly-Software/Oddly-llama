# Master roadmap — Inkling first

Status as of 30 November 2026. This supersedes abbreviated roadmap references in the earlier handover. The user explicitly requires completion of Inkling before dedicated optimisation of the other four models. Version numbering after v0.4 is a proposed planning convention, not implemented releases.

## Phase 1 — Inkling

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
| v0.3d.4 | Combined NVFP4/Q2_0 factorial regression | Pending |
| v0.3d.5 | MXFP4 grouped GEMM research | Pending |
| v0.3e | Battlemage XMX optimisation | Pending |
| v0.3f | SYCL Graph compatibility | Pending |
| v0.4 | DSpark speculative decoding feasibility | Pending |
| v0.4.1 | Inkling CPU/GPU workload optimisation | Pending |
| v0.4.2 | Inkling VRAM/RAM/context optimisation | Pending |
| v0.4.3 | Review deferred v0.3c.3 Q2_0 fusion, v0.3c.4 IQ fusion and v0.3d.2d NVFP4 ESIMD | Pending review; not mandatory implementation |
| v0.4.4 | Final numerical, performance and stability regression | Pending |
| v0.4.5 | Inkling optimised release candidate | Pending; gate to phase 2 |

In matched TF32 Inkling prefill traces with NVFP4 OFF, grouped dispatch was 96/192 with Q2_0 OFF and 136/192 with Q2_0 ON. An earlier separate NVFP4-ON trace recorded 150/192. Combined NVFP4/Q2_0 coverage of 190/192 remains a projection until the factorial trace; MXFP4 accounts for the remaining two in that earlier trace. Dispatch counts are not throughput or utilisation. Negative or infeasible research outcomes may close individual experiments with evidence; unresolved release-blocking stability/correctness defects cannot be waived silently. See INKLING-ACCEPTANCE.md.

The v0.3d.3c performance run completed on 30 November 2026 with the monitored kernel journal live. Four counterbalanced sessions per gate showed mixed isolated results: n=1 controls were near flat; at n=64,k=2304, Q2_0 ON latency was 35.32% higher (paired sample SD 1.11%). At n=64,k=1152, one OFF session was a severe 17.77 ms outlier versus roughly 3.0 ms in most sessions. Keep it in the record: paired means make ON appear faster, while medians show ON latency 8.88% higher and variability is high.

Four independent full-model sessions per gate (three internal repetitions per workload) measured TF32, NVFP4 OFF, with Q2_0 as the varied gate, PP 128/256/512/1024, TG 128/256, batch and microbatch 512, F16 KV and flash attention. Paired mean throughput changes (ON versus OFF; paired sample SD) were PP128 +3.27% (2.10), PP256 +2.37% (2.72), PP512 +2.38% (1.88), PP1024 +0.28% (1.14), TG128 −0.09% (2.18), TG256 −0.86% (3.00). These are measured observations, not a general performance claim. All sessions passed six-workload coverage checks; no reset or hang pattern was detected. Telemetry comprised 850 roughly two-second samples: CPU Tctl maximum 81.1°C, xe package 54°C, VRAM temperature 60°C, minimum available RAM 11.21 GiB and maximum swap use 1.44 GiB. GPU utilisation and transient VRAM were unavailable, so memory characterization remains incomplete.

The v0.3d.3d matched TF32 comparison completed on the full 10-chunk corpus (2,550 prediction rows) in OFF/ON/ON/OFF order, with NVFP4 OFF, F16 KV, flash attention and 512/512/512 context/batch/ubatch. All four runs meet the provisional aggregate limits. Mean KL across the two OFF runs was 0.001760, versus 0.002584 across the two ON runs; ON top agreement averaged 98.726%, relative PPL remained within 1%, and RMS probability difference averaged 1.657%. Both ON maximum-KL values (0.292638, 0.252313) exceeded both OFF values (0.142272, 0.126564). An additional quantised-probability diagnostic points approximately to chunk 7, prediction position 338, with the top token unchanged; this is not the exact row from either reported run because the CLI omits max-row indices. Keep Q2_0 experimental and default OFF. A monitored 512-token prefill/decode trace logged 40 Q2_0 grouped-device prefill operations and 40 single-token MMVQ operations. No reset/hang pattern was observed. Evidence archive `Testing/archives/v03d3d-validation-20261130.tar.gz` (SHA-256 `a732b1c977e6f50e7fc5b481e721d69edfe31f709c808eee5488dcdbbbc157fc`); summary `Testing/logs/v03d3d-numerical-summary-20261130.json`. Fixed-token decode numerical validation, other-precision references and memory characterization remain open.

## Phase 2 — Secondary models (blocked until Inkling acceptance)

| Milestone | Target |
|---|---|
| v0.5.1 | Gemma-4-12B-it-qat |
| v0.5.2 | Gemma-4-12b-it-UD |
| v0.5.3 | Gemma4-26B-A4B |
| v0.5.4 | Qwen3.8-27B |
| v0.5.5 | Cross-model regression including Inkling |

Use MODEL-SUPPORT-MATRIX.md. These names are user-supplied target labels, not independently verified upstream releases or exact local files. Preserve existing compatibility while working on Inkling; do not start secondary campaigns or download models without approval. The local agent should verify each architecture and quantisation before choosing a path.

## Phase 3 — General backend

v0.6 cross-model CPU/GPU workload optimisation; v0.7 cross-model memory/context; v0.8 model/hardware-specific tuning; v0.9 reliability and compatibility testing; v1.0 production release candidate. Keep conservative fallbacks and independent experimental gates. Update all five research site pages, shared dataset, dated devlog and interactive roadmap every material update; public deployment requires approval.
