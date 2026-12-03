# Model support matrix

Inkling was completed with the v0.4.5 release, accepted by the owner on 3 December 2026. The secondary models are now worked on one at a time in this order, starting with v0.5.1. No support, fit, speed or architecture verification is claimed for them by this document until their milestone records it.

| User target | Priority / status | Investigation after Inkling |
|---|---|---|
| Inkling (Inkling 2 Mini) | Complete: v0.4.5 accepted 3 December 2026 | Q2_0, combined grouped scheduling, MXFP4, XMX, graph, speculative feasibility, memory and stability |
| Gemma-4-12B-it-qat | Next: v0.5.1 | Verify QAT export and tensor types, compare numerical reference, dense/attention paths as applicable |
| Gemma-4-12b-it-UD | Queued v0.5.2 | Verify UD GGUF quantisation mix, compare with QAT under matched workload |
| Gemma4-26B-A4B | Queued v0.5.3 | Verify MoE architecture, expert routing, grouped support and residency |
| Qwen3.8-27B | Queued v0.5.4 | Verify exact model identity/architecture, quantisation, memory fit and fallback paths |

## Required per-model evidence

Record exact local filename, checksum, GGUF metadata, architecture, tensor types and shapes, model size, tokenizer/template, context support and optional modalities. Do not assume naming implies a particular architecture or available weights. Record source/build revision, kernel/runtime, precision, feature switches, offload, batch, microbatch and KV format. Establish conservative reference before changes. Verify supported/unsupported dispatch, CPU fallback, numerical correctness and matched logits/perplexity (where supported), prompt and decode throughput separately, persistent and sampled peak memory, repeated stability and compatibility with other models. Use model-appropriate corpus and matching reference; do not reuse Inkling logits for another model. Document any partial offload, quantisation tradeoffs, unsupported functionality or failure to fit. No guaranteed full GPU residency for 26-27B models on 12 GB VRAM. No default promotion without evidence and owner approval.

Hardware target: Arc B580 12 GB, Ryzen 5 2600, 16 GB DDR4, Debian 13, SYCL/XMX/Level Zero. Prior project context records Gemma-4-12B-it-qat-UD-Q4_K_XL.gguf and Gemma-4-12b-it-UD-Q5_K_XL.gguf as previously used/present; verify actual local files before use. Do not infer exact filenames for other targets.
