# MXFP4 grouped GEMM research (v0.3d.5)

Date: 30 November 2026 (AWST). Target: Inkling 2 Mini Q2_K_XL on Intel Arc B580, SYCL/Level Zero, TF32. Source base: `3596723`; the validated delta was committed locally as `92dcbf1` after the build. The build reports the base commit but used the same source tree.

## Implementation and correctness

MXFP4 uses 32-value blocks with an E8M0 scale and packed E2M1 nibbles. The grouped A-stage decoder applies `e8m0_to_fp32(e) * 0.5`, and reads the lower-nibble values before the upper-nibble values to match the canonical dequantizer. Reordered weights use the existing `[qs stream][e stream]` layout. The path has a separate `GGML_SYCL_MXFP4_GROUPED_GEMM` opt-in, remains OFF by default, keeps one-token MMVQ, and leaves the host grouped path disabled. The shared shape predicate admits MXFP4 only for K divisible by its 32-value block size.

Initial F32-mode attempts passed only through fallback because F32 intentionally disables grouped XMX kernels. The TF32 opt-in trace then exposed a stale disabled gate value despite `getenv` returning `1`; the new MXFP4 gate now reads the runtime value on dispatch. After rebuilding, the enabled TF32 SYCL0 catalogue passed 102/102. Inkling-shaped M=2304, K=1152/2304, 128 experts, 8 selected and n=64 passed 2/2 with actual grouped-device traces. Decode n=1 stayed on reordered MMVQ. With NVFP4 and Q2_0 also enabled, their combined three-format catalogue passed 285/285.

## Dispatch and isolated performance

The matched full-model prefill traces use the same Inkling model and `-p 512 -n 1 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1` settings. MXFP4 OFF sends two MXFP4 operations to per-expert fallback; MXFP4 ON sends those two to grouped-device. With NVFP4, Q2_0 and MXFP4 all enabled, the trace measured 192/192 grouped prefill operations (96 existing IQ + 54 NVFP4 + 40 Q2_0 + 2 MXFP4). Decode remained on MMVQ, including two MXFP4 routes. These are dispatch counts, not performance or utilisation.

Two independent isolated perf invocations per gate, TF32, n=64 and identical expert shapes, measured:

| K | Fallback mean | Grouped mean | Grouped latency change |
|---:|---:|---:|---:|
| 1152 | 2.07111 ms | 3.948155 ms | +90.63% |
| 2304 | 2.586585 ms | 7.989045 ms | +208.86% |

The perf tool internally repeated each operation (481/518 runs OFF at K=1152, 399/399 OFF at K=2304; 259/259 ON at K=1152 and 133/133 ON at K=2304). It did not report between-session spread. The two sessions show a consistent and large slowdown. The single-run full-model trace is dispatch-only, not a throughput comparison.

## Research disposition

Close v0.3d.5 as a negative isolated-performance result. Retain the implementation behind an independent opt-in for future kernel work, but keep the gate default OFF and do not include it in a recommended release profile. It covers only two of Inkling's 192 prefill MoE operations, and those shapes regress substantially in isolation. This does not establish full-model speed impact, numerical parity beyond the tested backend cases, memory benefit, GPU utilisation, transient VRAM or long-duration stability.

Raw logs, build records and kernel monitor output are in `Testing/validation/v03d5-mxfp4-20261130-r1/`; archive `Testing/archives/v03d5-mxfp4-20261130.tar.gz` (SHA-256 `2edcad911e02959f6caf3d128ed39e38a4893cdb7989db22c05e1e4e2291191e`). Readable summary: `Testing/logs/v03d5-mxfp4-summary-20261130.md`.

Next: v0.3e Battlemage XMX optimisation, then the remaining Inkling milestones through the v0.4.5 owner gate. Secondary models remain queued.
