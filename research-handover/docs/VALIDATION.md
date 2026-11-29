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

## Numerical acceptance
Same corpus, build, precision, context and microbatch for matched OFF reference and ON KL. Generate separate reference per precision, c512/b512/ub512, two chunks, F16 KV, flash attention on. Use `llama-perplexity --save-all-logits` and `--kl-divergence --kl-divergence-base` as supported by local help. Compare OFF/ON/ON/OFF; separate trace confirms grouped path with ub512. ub1 tests decode instead and cannot establish batched grouped correctness. Suggested limits mean KL <= .005, top prediction agreement >=98%, relative perplexity within ±1%, RMS probability difference <=2%, inspect maximum KL and baseline variability. These are project research criteria, not universal guarantees. Keep references locally, exclude large .bin from shared archives. Start one run at a time after any instability. No new test after a GPU reset until evidence collected.

## Acceptance
Record measured improvements, regressions, fallback and numerical checks. A repeatable >2% material regression merits review. Opt-in only until stronger evidence; if inconclusive, close research with limitations rather than cherry-pick. Current NVFP4 TG128 issue remains open for combined regression. Archive each stage under Testing/archives, preserve prior attempts. Include logs, timestamps, settings, source commit, trace summary, telemetry coverage and failure status.
