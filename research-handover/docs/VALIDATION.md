# Reproducible validation protocol

From the fork root, source `research-handover/runtime-env.sh`; it resolves the current checkout, selects `build-b580-v03d3-current/bin`, and restores conservative F32 defaults with both grouped features OFF. The old `build-b580-2026.2-inkling` cache points at the former checkout and must not be reused after the move. Check the current `CMakeCache.txt`: SYCL is enabled for INTEL with F16 OFF and XMX, oneDNN and Level Zero support enabled; CUDA, HIP and Vulkan are OFF. The cache is authoritative. Use modest build parallelism (`cmake --build build-b580-v03d3-current -j 2`) and capture output with pipefail.

## Preflight
`git status --short`, `git rev-parse HEAD`, `icpx --version`, `sycl-ls`, `ldd "$BIN/llama-bench"` (no missing libraries), binary version and model path. Include `/usr/sbin:/sbin` in PATH; `swapon --show` is optional, never fatal. Earlier script failed with exit 127 before GPU work because swapon was absent from PATH. Reinitialise oneAPI after reboot to resolve libsvml.so. Record actual runtime flags and compiler/driver/kernel. Do not run benchmark as sudo.

## Correctness / dispatch
Run test-backend-ops `support`, `test`, `perf` separately, check help. Example filters:
```
"$BIN/test-backend-ops" test -b SYCL0 -o MUL_MAT_ID -p 'scale_gran=[12]'
"$BIN/test-backend-ops" test -b SYCL0 -o MUL_MAT -p 'scale_gran=[12]'
"$BIN/test-backend-ops" test -b SYCL0 -o MUL_MAT_ID -p 'type_a=q2_0,.*n_mats=128,.*n=64,.*scale_gran=1'
```
Test F32, TF32, BF16, F16 with Q2 gate OFF/ON, NVFP4 OFF initially; the current scaled catalogue has 117 MoE and 24 dense cases per configuration; report actual counts and skips, and recheck if the catalogue changes. Use `GGML_SYCL_TRACE_MMID=1` for correctness/trace only. Require Q2_0 grouped-device ON for supported precision, per-expert-prefill OFF/F32, no change to single-token route. Trace full model `llama-bench -m "$MODEL" -ngl 99 -p 512 -n 1 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1`. Confirm counts from actual trace, do not assume 192 on a different workload. Disable traces before timing.

## Performance
Isolated `test-backend-ops perf` filter same as above (ensure registered perf cases). n1 negative control. Full model `llama-bench -m "$MODEL" -ngl 99 -p 128,256,512,1024 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 3`. Compare matched precision/configurations; counterbalance OFF/ON order (0 1 1 0 1 0 0 1), separate timestamped logs, 15–30s cooldown, save all sessions. Report session means and sample SD; within-session repetitions are not independent sessions. Monitor CPU/GPU clocks, temperatures, RAM/swap, pressure, interval CPU utilisation (vmstat/pidstat if installed); retain complete timestamps. Capture the privileged kernel journal separately (`sudo journalctl -kf`), never sudo the benchmark or whole script. Before starting a controlled run, verify the monitor process is alive and its output is readable; follow it throughout the workload, stop immediately on a GPU reset or a lost monitor, and retain the log. A quiet log alone is not proof that monitoring is live. Stop if GPU reset. No automatic driver reset on desktop. Use `journalctl -k -b -1` after reboot if logs persist. Peak transient VRAM distinct from persistent buffers. Avoid unrelated applications and background package jobs where practical.

### Completed v0.3d.3c run — 30 November 2026
The run used the Q2_0 source at `5e204ec` and binary SHA-256 `f90e247b19225fedd8eef59ea1a25039949abb3837dee6128ea01c9405ea670e`, TF32, NVFP4 OFF, and counterbalanced OFF/ON order. Isolated tests used four sessions per gate. n=1 controls were near flat; n=64,k=2304 ON latency was +35.32% paired mean (sample SD 1.11%). At n=64,k=1152, retain the severe 17.77 ms OFF outlier (most sessions were around 3.0 ms): paired means appear to favour ON, but medians show ON latency +8.88%, with high variability.

Full-model testing used four independent sessions per gate with three repetitions per workload. Paired ON/OFF mean throughput changes (tokens/s; paired sample SD) were PP128 +3.27% (2.10%), PP256 +2.37% (2.72%), PP512 +2.38% (1.88%), PP1024 +0.28% (1.14%), TG128 −0.09% (2.18%) and TG256 −0.86% (3.00%). Session means and sample SDs are: PP128 77.71±0.86 / 80.24±1.57; PP256 84.49±1.03 / 86.47±1.32; PP512 83.66±0.54 / 85.64±1.17; PP1024 77.43±0.89 / 77.64±0.49; TG128 11.34±0.26 / 11.33±0.09; TG256 11.05±0.22 / 10.95±0.15 (OFF / ON, tokens/s). All sessions passed six-workload coverage checks. The monitored journal stayed live; no reset or hang pattern was detected.

Telemetry recorded 850 approximately two-second samples: CPU Tctl maximum 81.1°C, xe package 54°C, VRAM temperature 60°C, minimum available RAM 11.21 GiB and maximum swap use 1.44 GiB. GPU utilisation and transient VRAM counters were unavailable. Accordingly, performance was measured, memory characterization is incomplete, and matched numerical model comparison remains pending. Full archive: `Testing/archives/v03d3c-performance-run-20261130.tar.gz` (SHA-256 `c199c773ae2127a83674841199157d4859a68de28b0a4e109c9949c50275dc94`). Summaries: `Testing/logs/v03d3c-model-performance-summary-20261130.json` and `Testing/logs/v03d3c-isolated-performance-summary-20261130.json`.

## Numerical acceptance
Same corpus, build, precision, context and microbatch for matched OFF reference and ON KL. Generate separate reference per precision, c512/b512/ub512, two chunks, F16 KV, flash attention on. Use `llama-perplexity --save-all-logits` and `--kl-divergence --kl-divergence-base` as supported by local help. Compare OFF/ON/ON/OFF; separate trace confirms grouped path with ub512. ub1 tests decode instead and cannot establish batched grouped correctness. Suggested limits mean KL <= .005, top prediction agreement >=98%, relative perplexity within ±1%, RMS probability difference <=2%, inspect maximum KL and baseline variability. These are project research criteria, not universal guarantees. Keep references locally, exclude large .bin from shared archives. Start one run at a time after any instability. No new test after a GPU reset until evidence collected.

### v0.3d.3d matched full-model numerical result - 30 November 2026

The OFF reference and four KL passes used the v0.3d.3a Q2_0 source, TF32, NVFP4 OFF, Q2_0 order OFF/ON/ON/OFF, Inkling-2-Mini-UD-Q2_K_XL.gguf, `validation-v03b4/evaluation.txt`, all 10 chunks (2,550 predicted rows), context/batch/ubatch 512/512/512, F16 KV and flash attention. Each process exited successfully under live privileged kernel monitor PID 141597. No GPU reset/hang pattern was detected. The tested `llama-perplexity` binary SHA-256 is `6d272ef41baa520569fab9b091d459d21c5382c24cabb417b6a8e79800c95b40`; it reports build 13 at base commit `5eaa988`, with the recorded Q2_0 source diff equivalent to source commit `5e204ec`.

| Pass | Gate | Mean KL | Maximum KL | RMS Δp | Top agreement | PPL ratio |
|---|---|---:|---:|---:|---:|---:|
| OFF-A | OFF | 0.001778 | 0.142272 | 1.362% | 99.333% | 1.002257 |
| ON-A | ON | 0.002422 | 0.292638 | 1.630% | 98.667% | 1.000421 |
| ON-B | ON | 0.002746 | 0.252313 | 1.683% | 98.784% | 1.001181 |
| OFF-B | OFF | 0.001742 | 0.126564 | 1.264% | 99.176% | 0.999905 |

All four runs satisfy provisional aggregate limits: mean KL <= 0.005, top agreement >= 98%, absolute relative PPL change <= 1%, RMS Δp <= 2%. The two ON maximum-KL values both exceed both OFF values, so this is not unconditional acceptance. An extra Q2_0 ON save-log-probability pass estimates the max at chunk 7, prediction position 338, target token 158041; its top token remained 150433. This location is approximate because the upstream summary omits row indices and the diagnostic used a separate run with quantised saved probabilities. A separate 512-token trace recorded 40 Q2_0 `grouped-device` prefill operations and 40 Q2_0 `mmvq` single-token operations.

Research disposition: retain `GGML_SYCL_Q2_0_GROUPED_GEMM` as experimental and default OFF. This gate covers TF32 batched prefill only. Fixed-token decode numerical validation, other-precision references, GPU utilisation/transient VRAM and full memory/context characterisation remain open. The original graphics-driver incident is not resolved by this monitored window. Archive `Testing/archives/v03d3d-validation-20261130.tar.gz` (SHA-256 `a732b1c977e6f50e7fc5b481e721d69edfe31f709c808eee5488dcdbbbc157fc`); reference and diagnostic logits remain local and are excluded from the archive. Summary: `Testing/logs/v03d3d-numerical-summary-20261130.md`.

## Acceptance
Record measured improvements, regressions, fallback and numerical checks. A repeatable >2% material regression merits review. Opt-in only until stronger evidence; if inconclusive, close research with limitations rather than cherry-pick. Current NVFP4 TG128 issue remains open for combined regression. Archive each stage under Testing/archives, preserve prior attempts. Include logs, timestamps, settings, source commit, trace summary, telemetry coverage and failure status.

### v0.3d.3d matched full-model numerical result - 30 November 2026

The saved OFF reference and four KL passes used the current v0.3d.3a Q2_0 source, TF32, NVFP4 OFF, Q2_0 order OFF/ON/ON/OFF, Inkling-2-Mini-UD-Q2_K_XL.gguf, `validation-v03b4/evaluation.txt`, 10 chunks (2,550 predicted rows), context/batch/ubatch 512/512/512, F16 KV and flash attention. Each comparison process exited successfully under live privileged kernel monitor PID 141597. No GPU reset/hang pattern was detected. The tested `llama-perplexity` binary SHA-256 is `6d272ef41baa520569fab9b091d459d21c5382c24cabb417b6a8e79800c95b40`; it reports build 13 at base commit `5eaa988`, with the recorded Q2_0 source diff equivalent to source commit `5e204ec`.

| Pass | Gate | Mean KL | Maximum KL | RMS Δp | Top agreement | PPL ratio |
|---|---|---:|---:|---:|---:|---:|
| OFF-A | OFF | 0.001778 | 0.142272 | 1.362% | 99.333% | 1.002257 |
| ON-A | ON | 0.002422 | 0.292638 | 1.630% | 98.667% | 1.000421 |
| ON-B | ON | 0.002746 | 0.252313 | 1.683% | 98.784% | 1.001181 |
| OFF-B | OFF | 0.001742 | 0.126564 | 1.264% | 99.176% | 0.999905 |

All four runs satisfy the provisional aggregate limits: mean KL <= 0.005, top agreement >= 98%, absolute relative PPL change <= 1%, RMS Δp <= 2%. The two ON maximum-KL values both exceed both OFF values, so the result is not treated as unconditional acceptance. An additional Q2_0 ON save-log-probability pass compared with the OFF reference gives an approximate max at chunk 7, prediction position 338, target token 158041; its top token stayed 150433. This location is approximate because the upstream KL summary does not emit row indices and the diagnostic used a separate run with quantised saved probabilities. A separate 512-token trace recorded 40 Q2_0 `grouped-device` prefill operations and 40 Q2_0 `mmvq` single-token operations.

Research disposition: retain `GGML_SYCL_Q2_0_GROUPED_GEMM` as experimental and default OFF. This gate covers TF32 batched prefill only. Fixed-token decode numerical validation, other-precision references, GPU utilisation/transient VRAM and full memory/context characterisation remain open. The original graphics-driver incident is not resolved by this monitored window. Raw evidence archive: `Testing/archives/v03d3d-validation-20261130.tar.gz` (SHA-256 `a732b1c977e6f50e7fc5b481e721d69edfe31f709c808eee5488dcdbbbc157fc`); reference and extra diagnostic logits remain local and are excluded from that archive. Full report: `Testing/logs/v03d3d-numerical-summary-20261130.md`.
