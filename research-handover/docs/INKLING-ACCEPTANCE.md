# Inkling completion gate

The user requires finishing Inkling first. This gate blocks dedicated secondary-model optimisation until the Inkling release candidate is reviewed and accepted by the owner. Research completion does not mean default activation or production certification.

## Checklist (pending unless evidence establishes otherwise)

- [ ] Q2_0 implementation, actual dispatch, correctness, performance/memory and numerical research disposition.
- [ ] Combined NVFP4/Q2_0 four-switch regression, preserving default OFF and fallback behaviour.
- [ ] MXFP4 research and combined coverage verification.
- [ ] Battlemage XMX optimisation research.
- [ ] SYCL Graph compatibility research.
- [ ] DSpark speculative decoding compatibility/feasibility research.
- [ ] Review deferred native Q2_0/IQ scale fusion and NVFP4 ESIMD; implement only if justified.
- [ ] Inkling CPU/GPU workload optimisation.
- [ ] Inkling VRAM/RAM/context optimisation, including transient peak measurement where possible.
- [ ] Final matched full-model numerical evaluation, including batched prefill and fixed-token decode; separate references per precision/configuration.
- [ ] Extended graphics driver stability testing with accessible kernel logs and complete telemetry; stop on reset and preserve evidence.
- [ ] Reproducible end-to-end performance, including TG128/TG256, using independent counterbalanced sessions and all observations.
- [ ] Final Inkling release candidate with tested conservative defaults and documented experimental profiles.
- [ ] Complete evidence, website, devlog, roadmap and handover; owner review before transition.

### v0.3d.3 status

Implementation, backend correctness, dispatch proof, isolated/full-model throughput and TF32 batched-prefill numerical comparison are recorded. The numerical comparison passed its provisional aggregate limits across four OFF/ON/ON/OFF passes and 2,550 prediction rows. Both ON maximum-KL values were higher than both OFF values; a separate quantised-probability diagnostic only estimates the outlier location. Q2_0 remains experimental and default OFF. The checklist item remains open because GPU utilisation/transient VRAM, fixed-token decode validation and broader precision coverage remain incomplete. See `MASTER-ROADMAP.md` and the v0.3d.3d section in `VALIDATION.md`.

### v0.3d.3 status

Implementation, backend correctness, dispatch proof, isolated/full-model throughput and TF32 batched-prefill numerical comparison are recorded. The numerical comparison passed provisional aggregate limits across four OFF/ON/ON/OFF passes and 2,550 prediction rows. Both ON maximum-KL values were higher than both OFF values; the separate quantised-probability diagnostic only estimates the outlier location. Q2_0 remains experimental and default OFF. The checklist item remains open because GPU utilisation/transient VRAM, fixed-token decode validation and broader precision coverage remain incomplete. See `MASTER-ROADMAP.md` and the v0.3d.3d section in `VALIDATION.md`.

## Acceptance policy

Use VALIDATION.md and live evidence. Prior provisional numerical thresholds: mean KL <=0.005, top agreement >=98%, absolute relative perplexity change <=1%, RMS probability difference <=2%; investigate max KL outliers and baseline variability. These are research thresholds, not universal accuracy guarantees. Require actual target dispatch proof, no numerical failures and no reproducible material regression in the intended release profile; investigate repeatable throughput loss around 2% or greater. Preserve original NVFP4 TG128 negative findings, unexplained driver crash and incomplete monitoring; do not claim solved without evidence. A failed experimental feature may remain disabled with documented negative result. Do not silently accept unresolved faults in the release profile. Establish and record stability duration/workloads and memory/context targets before final testing; no invented pass results. Owner approval is needed for default activation and phase transition. Secondary model work remains queued until this gate is satisfied.
