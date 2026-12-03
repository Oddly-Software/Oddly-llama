# v0.3d.3a implementation brief

Goal: migrate Q2_0 batched MoE expert calculations to existing device-scheduled grouped GEMM, using joint_matrix initially. Representative trace: 96 IQ, 54 NVFP4, 40 Q2_0, 2 MXFP4 out of 192 operations. Both NVFP4 and Q2_0 ON could reach 190/192 = 98.96%; Q2_0 alone 136/192 = 70.83%. These are projected dispatch counts, not throughput gains or GPU utilisation.

## Source review before patch
Read live `ggml/src/ggml-sycl/fused-gemm.cpp`, `.hpp`, `common.hpp`, `fused-gemm-esimd.*`, dispatch callers (search `ggml_sycl_fused_dequant_gemm`, `fg_visit_type`, `fg_stage_a`, `fg_block_traits`, `fg_plain_ok`, `grouped-device`, `GGML_SYCL_NVFP4_GROUPED_GEMM`), `ggml/src/ggml-common.h`, `ggml/src/ggml-quants.c`, and `tests/test-backend-ops.cpp`. Search actual Q2_0 decoder and layout; Q2_0 is NOT Q2_K. Do not assume packing, scaling or block size. Verify row offsets, K stages, pair order, signs, external scale and canonical vs reordered layout against CPU dequantization. Review the supplied NVFP4 patch as a pattern, not as an already-applied Q2 patch.

Latest source context archive available to ChatGPT predates NVFP4 patch; local agent should use live repo. Do not reapply NVFP4 blindly. If not working locally, request `inkling-sycl-v03d3-context.tar.gz` (not present in this handover). 

## Implementation constraints
1. Add proposed independent `GGML_SYCL_Q2_0_GROUPED_GEMM=1` opt-in, default OFF, evaluated consistently with existing gate. No change to NVFP4 default.
2. Add format-specific stage decoder and traits/dispatch eligibility only as needed. Retain F32 fallback; require supported precision, full stored blocks, canonical layout, in-order queue, device-scheduled path, and batched workload. Preserve host grouped/dense and single-token MMVQ routes. Ensure type eligibility does not accidentally activate other callers.
3. External per-expert scaling remains separate and applied exactly once. Preserve buffer lifetime and synchronization; no unrelated fusion or ESIMD change. Validate unsupported shapes/layouts fall back safely.
4. Add Q2_0 perf test cases to actual perf catalogue (`make_test_cases_perf` separate from eval catalogue). Cover n=1 control and n=64 target, both actual Inkling K/M shapes, 128 experts/8 selected, scale granularity 1; add edge cases as existing harness permits. Test nontrivial scale and block values, tail and alignment handling. Verify test filters match before running.
5. Build using existing CMake cache after checking compiler/build options, low parallelism to suit 16 GiB RAM. Capture build log and exact Git revision. No claim of success until compiled and tested.

## Gate order
- a: source review, patch, static checks, build; b: regression plus trace OFF/ON; c: isolated and controlled full-model performance/memory; d: matched batched KL; e: research acceptance. Stop if driver reset or numerical failure. Do not activate by default merely because isolated throughput improves.
- v0.3d.4: factorial NVFP4 OFF/ON × Q2_0 OFF/ON under matched TF32, investigate interactions and recurring TG128 regression. Evaluate production acceptance separately.


## v0.3d.3d result and disposition - 30 November 2026

The full 10-chunk Inkling corpus was compared in TF32 with NVFP4 OFF and Q2_0 OFF/ON/ON/OFF at c512/b512/ub512, F16 KV and flash attention. All four runs meet provisional aggregate limits. OFF mean KL values were 0.001778 and 0.001742; ON values were 0.002422 and 0.002746. ON top agreement was 98.667% and 98.784%; RMS Δp was 1.630% and 1.683%; PPL ratios were 1.000421 and 1.001181. However, ON maximum KL (0.292638 and 0.252313) exceeded both OFF maxima (0.142272 and 0.126564). A separate compressed-log-probability diagnostic estimates a max at chunk 7, target position 338, but not the exact row from either KL run. Retain Q2_0 as experimental, default OFF; this is not release acceptance.

The full-model TF32 trace recorded 40 Q2_0 grouped-device operations for 512-token prefill and 40 MMVQ operations for single-token decode. Performance was measured in v0.3d.3c, but GPU utilisation and transient VRAM were not collected; use the xe fdinfo sampler in `VALIDATION.md` for later runs. Fixed-token decode numerical validation and other-precision comparisons remain pending. Evidence archive: `Testing/archives/v03d3d-validation-20261130.tar.gz`; full values and limitations are in `docs/VALIDATION.md` and `Testing/logs/v03d3d-numerical-summary-20261130.md`.


## v0.3d.4 interaction regression - 30 November 2026

The combined NVFP4/Q2_0 four-way TF32 regression passed the 117-case MoE and 24-case dense backend catalogues in all four switch settings. Actual Inkling traces measured 40 Q2_0 and 54 NVFP4 grouped-device prefill operations when both gates were enabled, for 190/192 grouped operations total. The 40 Q2_0 single-token operations remained on MMVQ. This demonstrates gate interaction and fallback behaviour on the tested binary; it does not add numerical or throughput acceptance. Q2_0 remains experimental/default OFF because the matched TF32 prefill comparison showed a repeated higher maximum-KL tail and memory/decode coverage is incomplete. See `VALIDATION.md` for evidence and limits.
