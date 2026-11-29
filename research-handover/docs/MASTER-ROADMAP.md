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
| v0.3d.3c | Isolated/full-model performance and memory | Pending; kernel monitor required |
| v0.3d.3d | Matched full-model numerical validation | Pending |
| v0.3d.3e | Research disposition | Pending |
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
