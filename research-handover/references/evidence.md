# Evidence and acceptance rules

Record for each new measurement: stable ID; model and GGUF variant; hardware; commit/build; command or settings (backend, context, batch, microbatch, cache precision, attention, sync/fusion); workload (PP/TG token count or actual prompt); repeats; mean and reported spread; unit; source archive/member or relative path; evidence date; limitations. Unknown fields remain unknown. Keep raw logs outside the public site; redact personal paths, credentials and sensitive content before publication.

## Status vocabulary

- Proposed: design only.
- Pending: patch prepared or tests requested, not yet completed.
- Failed / blocked: actual error, missing input or unavailable environment.
- Experimental validation: passed specified tests but broader acceptance outstanding.
- Validated: passed defined acceptance checks for stated scope, not universal support.

Do not promote a milestone on the basis of an assistant's prediction. Distinguish test cases from repeated test executions. Record the denominator and skipped/unsupported cases. For performance compare identical settings and token counts; record spread and repetitions. Keep actual chat throughput separate from synthetic benchmark throughput. For correctness retain reference and candidate conditions, sample sizes, aggregate and worst-case metrics where available. The v0.3b.4 saved-logit test is a batched evaluation, not exhaustive decoding validation.

For the first maintenance run, audit legacy benchmark notes against available original logs. In particular the existing v0.2b, v0.3b, v0.3c.1 Inkling points have different batch settings/repetitions; do not claim a controlled speedup from the whole series. Gemma and Inkling are different models. The 97.3% value denotes model weights on GPU, not hardware utilisation. The 99.1% scratch reduction refers to the earlier small-context setup only. Do not treat 15–20 t/s goals or proposed NVFP4 fusion savings as measured results.
