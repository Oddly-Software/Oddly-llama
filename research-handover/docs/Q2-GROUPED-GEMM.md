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
