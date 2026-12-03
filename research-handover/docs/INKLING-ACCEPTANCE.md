# Inkling completion gate

The user requires finishing Inkling first. This gate blocks dedicated secondary-model optimisation until the Inkling release candidate is reviewed and accepted by the owner. Research completion does not mean default activation or production certification.

## Checklist (pending unless evidence establishes otherwise)

- [ ] Q2_0 implementation, actual dispatch, correctness, performance/memory and numerical research disposition.
  - The implementation, tested backend correctness/dispatch, isolated/full-model performance and TF32 batched-prefill numerical disposition are recorded. Keep this item open: GPU utilisation/transient VRAM, fixed-token decode numerical checks and other-precision references remain incomplete; both ON max-KL tails also exceed both OFF values. The gate remains experimental/default OFF.
- [x] Combined NVFP4/Q2_0 four-switch backend regression and dispatch trace; both gates remain default OFF and disabled routes fall back.
  - Scope is backend correctness and actual dispatch only. No full-model factorial KL or performance campaign was run.
- [x] MXFP4 correctness, actual dispatch, isolated performance disposition and three-format combined coverage. MXFP4 remains experimental/default OFF after a measured isolated regression; see `MASTER-ROADMAP.md` and `MXFP4-GROUPED-GEMM.md`.
- [x] Battlemage XMX optimisation research.
  - Closed 3 December 2026: the isolated F16 `16x16x16` tile was 0.74-1.70% faster, but eight whole-model counterbalanced sessions showed no gain (all ranges overlap), so the shipped `8x16x16` default stays. See `PROJECT-HANDOVER.md`. Earlier note: eight Inkling IQ performance cases (four traced IQ types x n=1/64) match the existing broadcast-input fixture and compile successfully with `-j 10`; all eight n=1/n=64 CPU fixtures pass and CPU perf mode selects all four n=1 catalogue entries. SYCL0 was skipped; GPU validation and F16 tile comparison remain pending a readable live kernel monitor. CPU timing values are not XMX evidence. See `MASTER-ROADMAP.md` and `Testing/logs/v03e-xmx-iq-perf-catalog-build-j10-r2-20261130.log`.
- [x] SYCL Graph compatibility research.
  - Closed 3 December 2026 as blocked/negative: runtime probes show graphs disabled by the `MUL_MAT_ID` host wait (gates OFF) and by the weight-scale veto (gates ON); no capture or replay. `GGML_SYCL_ENABLE_GRAPH=0` stays. See `PROJECT-HANDOVER.md`. Earlier note: graph replay was disabled (`GGML_SYCL_ENABLE_GRAPH: 0`) in prior Inkling logs although `GGML_SYCL_GRAPH=ON` is in the current CMake cache. The source compatibility scan has explicit vetoes for weight-scale nodes, multiple active devices, non-local buffers, synchronising `MUL_MAT_ID` fallback and selected oneDNN/host-wait paths. Runtime graph eligibility, correctness, dispatch, stability and performance remain untested. See `MASTER-ROADMAP.md`.
- [x] DSpark speculative decoding compatibility/feasibility research.
  - Closed 3 December 2026: runtime works with a converted draft; 43% acceptance at n=3 but 11% slower mean decode (faster only on code prompts), +1.6 GB VRAM. Not in the release profile. See `PROJECT-HANDOVER.md`.
  - Source feasibility is confirmed: this checkout documents Inkling 2 `--dspark` conversion and `draft-dspark` runtime support. The local directory has the target GGUF but no HF checkpoint, `mtp.safetensors` or converted draft GGUF; runtime feasibility, correctness, acceptance and speed remain untested. No model was downloaded. See `MASTER-ROADMAP.md`.
- [x] Review deferred native Q2_0/IQ scale fusion and NVFP4 ESIMD; implement only if justified.
  - 3 December 2026: all three kept deferred; no whole-model hotspot evidence.
- [x] Inkling CPU/GPU workload optimisation.
  - 3 December 2026: attention ran on the CPU for every layer; SYCL indexed bias (tile + vec) and strided SCALE move it to the GPU. Eight counterbalanced sessions: PP512 +35.9%, TG128 +25.1% at d0. Enabled in the release profile.
- [x] Inkling VRAM/RAM/context optimisation, including transient peak measurement where possible.
  - 3 December 2026: xe fdinfo sampling at 0.25 s; 64k context with F16 KV at 11,984 MiB peak; 128k Q8_0 refused (VRAM).
- [x] Final matched full-model numerical evaluation, including batched prefill and fixed-token decode; separate references per precision/configuration.
  - 3 December 2026: batched and decode KL for the F32 release profile against GPU-OFF and CPU-only references; TF32/BF16/F16 against the CPU-only reference (`Testing/logs/v045-open-items-20261203/`). All pass the re-based limits (see Acceptance policy). Decode is precision-independent.
- [x] Extended graphics driver stability testing with accessible kernel logs and complete telemetry; stop on reset and preserve evidence.
  - 3 December 2026: 60.4-minute release-profile soak, 36/36 passes, no reset/hang/fault, GPU and CPU telemetry per pass. The November incident remains unexplained.
- [x] Reproducible end-to-end performance, including TG128/TG256, using independent counterbalanced sessions and all observations.
  - 3 December 2026: eight counterbalanced sessions for PP512/TG128 at 0 and 4k context, and a second eight for PP512/TG128/TG256 at empty context (TG256 16.14 +/- 0.25 on, 12.85 +/- 0.09 off, +25.6%). All observations kept.
- [x] Final Inkling release candidate with tested conservative defaults and documented experimental profiles.
  - `RELEASE-CANDIDATE.md`, 3 December 2026.
- [x] Complete evidence, website, devlog, roadmap and handover; owner review before transition.
  - 3 December 2026: owner accepted v0.4.5 (`RELEASE-CANDIDATE.md`). Chat-server and long-process memory check offered and declined; untested.

## Release readiness map for v0.4.1-v0.4.5

These are proposed planning milestones from `MASTER-ROADMAP.md`. Their evidence requirements do not replace the open v0.3e GPU gate or authorise secondary-model work.

| Milestone | Evidence already available | Still required before acceptance |
|---|---|---|
| v0.4.1 workload optimisation | Four-session full-model Q2_0 OFF/ON comparison for PP128/256/512/1024 and TG128/256; prior isolated tests and IQ/XMX case catalogue. See `VALIDATION.md` and the v0.3d.3c archive. | Complete the v0.3e IQ/XMX checks, define the intended conservative Inkling profile, then compare any selected workload changes against that profile with matched CPU/GPU workloads and actual dispatch. Existing Q2_0 results are not a general CPU/GPU tuning acceptance. |
| v0.4.2 memory/context | 97.3% weight residency from v0.2b; v0.3d.3c system telemetry includes available RAM, swap and temperatures. | Set context and memory targets; measure current persistent and transient VRAM plus system RAM/swap under representative prefill and decode. Earlier telemetry did not collect GPU utilisation/VRAM; collect them with `Testing/scripts/xe-gpu-sampler.py` (xe fdinfo, see `VALIDATION.md`). |
| v0.4.3 deferred-feature review | MXFP4 isolated regression is documented and remains default OFF. | Review Q2_0 and IQ scale-fusion proposals and dedicated NVFP4 ESIMD. Record a keep-deferred or evidence-backed trial decision for each; do not implement solely to close the milestone. |
| v0.4.4 final regression | TF32 batched-prefill numerical comparison and selected performance campaigns are recorded. | Run the release-profile numerical matrix including fixed-token decode and required precision references; complete matched performance and memory checks; establish a monitored stability duration/workload and preserve complete logs. Resolve or explicitly disposition release-blocking faults. |
| v0.4.5 release candidate | Conservative defaults and experimental gates are documented; roadmap, site and handover exist locally. | Verify final build/source identity, all required correctness/dispatch/numerical/performance/memory/stability evidence, reproducible instructions and site artifacts. Present the concrete candidate to the owner; phase 2 remains blocked until the owner accepts it. |

Current sequencing (3 December 2026, evening): v0.3e, v0.3f and v0.4-v0.4.4 are closed. v0.4.5 open items (other precisions, TG256, accuracy limits) are closed; the candidate in `RELEASE-CANDIDATE.md` awaits owner acceptance. The table above is the original plan and is kept for reference. The Q2_0 checklist item stays open because that gate is experimental and default OFF; it is not part of the release profile.

### v0.3d.3 status

Implementation, backend correctness, dispatch proof, isolated/full-model throughput and TF32 batched-prefill numerical comparison are recorded. The numerical comparison passed its provisional aggregate limits across four OFF/ON/ON/OFF passes and 2,550 prediction rows. Both ON maximum-KL values were higher than both OFF values; a separate quantised-probability diagnostic only estimates the outlier location. Q2_0 remains experimental and default OFF. The checklist item remains open because GPU utilisation/transient VRAM, fixed-token decode validation and broader precision coverage remain incomplete. See `MASTER-ROADMAP.md` and the v0.3d.3d section in `VALIDATION.md`.

## Acceptance policy

Use VALIDATION.md and live evidence. Prior provisional numerical thresholds: mean KL <=0.005, top agreement >=98%, absolute relative perplexity change <=1%, RMS probability difference <=2%; investigate max KL outliers and baseline variability. Current limits: Owner decision, 3 December 2026: limits measured against an independent CPU-only reference are mean KL <= 0.005 batched and <= 0.010 decode (ub1), RMS probability difference <= 3%, top agreement >= 98% and absolute relative perplexity change <= 1%. The earlier 0.005 / 2% values were set against GPU-OFF references and do not account for GPU versus CPU rounding. These are research thresholds, not universal accuracy guarantees. Require actual target dispatch proof, no numerical failures and no reproducible material regression in the intended release profile; investigate repeatable throughput loss around 2% or greater. Preserve original NVFP4 TG128 negative findings, unexplained driver crash and incomplete monitoring; do not claim solved without evidence. A failed experimental feature may remain disabled with documented negative result. Do not silently accept unresolved faults in the release profile. Establish and record stability duration/workloads and memory/context targets before final testing; no invented pass results. Owner approval is needed for default activation and phase transition. Secondary model work remains queued until this gate is satisfied.


### v0.3d.4 combined regression result - 30 November 2026

All four TF32 gate combinations passed 117/117 MoE and 24/24 dense backend cases. Actual Inkling traces recorded 96/192, 150/192, 136/192 and 190/192 grouped prefill operations (OFF/OFF, NVFP4 only, Q2_0 only, both). The combined trace contained 54 NVFP4 and 40 Q2_0 grouped-device operations; their single-token MMVQ routes were unchanged. Disabled formats used per-expert prefill fallback. This closes the combined correctness/dispatch sub-gate, not overall acceptance. Both features remain default OFF; Q2_0's maximum-KL tail and incomplete memory/decode coverage remain open. Evidence: `Testing/logs/v03d4-summary-20261130.md`.
