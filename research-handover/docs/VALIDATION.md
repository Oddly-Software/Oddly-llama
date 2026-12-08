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
Isolated `test-backend-ops perf` filter same as above (ensure registered perf cases). n1 negative control. Full model `llama-bench -m "$MODEL" -ngl 99 -p 128,256,512,1024 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 3`. Compare matched precision/configurations; counterbalance OFF/ON order (0 1 1 0 1 0 0 1), separate timestamped logs, 15–30s cooldown, save all sessions. Report session means and sample SD; within-session repetitions are not independent sessions. Monitor CPU/GPU clocks, temperatures, RAM/swap, pressure, per-process CPU and GPU utilisation and VRAM (see GPU telemetry below); retain complete timestamps.

### GPU telemetry (no extra packages, no root)

The xe driver already reports per-process GPU use. Run the sampler against the workload PID for the whole run:

```sh
python3 Testing/scripts/xe-gpu-sampler.py --pid "$PID" --interval 1 --output Testing/logs/<run>-gpu.jsonl &
python3 Testing/scripts/v03d3c-process-cpu.py --pid "$PID" --interval 1 --output Testing/logs/<run>-cpu.jsonl &
```

- Utilisation: `/proc/PID/fdinfo/N` for each `/dev/dri` file gives `drm-cycles-<class>` and `drm-total-cycles-<class>`; busy % = delta cycles / (delta total cycles x `drm-engine-capacity-<class>`). SYCL kernels run on `ccs`; copies on `bcs`.
- VRAM: `drm-resident-vram0` / `drm-total-vram0` in the same files, per process. Peak is the sampled maximum, so transients shorter than the interval can be missed; quote the interval.
- Device awake: `/sys/class/drm/card0/device/tile0/gt*/gtidle/idle_residency_ms` gives time out of RC6. Awake is not busy, and includes the desktop.
- Interactive: `nvtop` (installed, supports xe) shows the same fdinfo data live.
- Clocks and temperatures: `tile0/gt*/freq0/act_freq` and the xe hwmon, as in `v03d3c-monitored-perf.py`.

A tracked copy of the sampler is in `research-handover/scripts/xe-gpu-sampler.py`. Earlier runs (to 3 December 2026) did not collect these counters; their "unavailable" notes are historical.

For a readable privileged kernel monitor, open a separate terminal at the repository root and run:

```sh
sudo journalctl -kf -o short-iso | tee Testing/logs/v03e-kernel-monitor-20261130.log
```

`sudo` applies only to `journalctl`; `tee` and the log file remain owned/readable by the project user. Leave this terminal running throughout the workload. In the benchmark terminal, verify the `journalctl -kf` process is still live and the named log is readable before starting; monitor both throughout the run. Do not run the benchmark or its harness as root. Stop immediately on a GPU reset or lost monitor and preserve the log. A quiet kernel log alone is not proof that monitoring is live. No automatic driver reset on desktop. Use `journalctl -k -b -1` after reboot if logs persist. Peak transient VRAM is distinct from persistent buffers. Avoid unrelated applications and background package jobs where practical.

### Completed v0.3d.3c run — 30 November 2026
The run used the Q2_0 source at `5e204ec` and binary SHA-256 `f90e247b19225fedd8eef59ea1a25039949abb3837dee6128ea01c9405ea670e`, TF32, NVFP4 OFF, and counterbalanced OFF/ON order. Isolated tests used four sessions per gate. n=1 controls were near flat; n=64,k=2304 ON latency was +35.32% paired mean (sample SD 1.11%). At n=64,k=1152, retain the severe 17.77 ms OFF outlier (most sessions were around 3.0 ms): paired means appear to favour ON, but medians show ON latency +8.88%, with high variability.

Full-model testing used four independent sessions per gate with three repetitions per workload. Paired ON/OFF mean throughput changes (tokens/s; paired sample SD) were PP128 +3.27% (2.10%), PP256 +2.37% (2.72%), PP512 +2.38% (1.88%), PP1024 +0.28% (1.14%), TG128 −0.09% (2.18%) and TG256 −0.86% (3.00%). Session means and sample SDs are: PP128 77.71±0.86 / 80.24±1.57; PP256 84.49±1.03 / 86.47±1.32; PP512 83.66±0.54 / 85.64±1.17; PP1024 77.43±0.89 / 77.64±0.49; TG128 11.34±0.26 / 11.33±0.09; TG256 11.05±0.22 / 10.95±0.15 (OFF / ON, tokens/s). All sessions passed six-workload coverage checks. The monitored journal stayed live; no reset or hang pattern was detected.

Telemetry recorded 850 approximately two-second samples: CPU Tctl maximum 81.1°C, xe package 54°C, VRAM temperature 60°C, minimum available RAM 11.21 GiB and maximum swap use 1.44 GiB. GPU utilisation and transient VRAM were not collected in this run (the xe fdinfo method above was adopted later). Accordingly, performance was measured, memory characterization is incomplete, and matched numerical model comparison remains pending. Full archive: `Testing/archives/v03d3c-performance-run-20261130.tar.gz` (SHA-256 `c199c773ae2127a83674841199157d4859a68de28b0a4e109c9949c50275dc94`). Summaries: `Testing/logs/v03d3c-model-performance-summary-20261130.json` and `Testing/logs/v03d3c-isolated-performance-summary-20261130.json`.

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

### v0.4.1 indexed bias numerical result and reference choice - 3 December 2026

With `GGML_SYCL_FA_INDEXED_BIAS=0`, Inkling's attention falls back to a dense bias mask that the graph casts to F16 before the CPU flash attention reads it. A GPU-OFF reference therefore carries an F16-rounded bias and is not exact for attention changes. Scored against it, the opt-in looked worse in decode (mean KL 0.0044-0.0051, RMS dp 2.2-2.5%), while the OFF runs matched themselves exactly. For any change to attention, also generate an independent CPU-only reference:

```sh
llama-perplexity -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 1 --chunks 2 -dev none -ngl 0 -fa on -ctk f16 -ctv f16 --kl-divergence-base cpu-ref-ub1.kld
```

Check the log has no `SYCL0` buffer lines. Against that reference the opt-in is as close as the default path (results table in `PROJECT-HANDOVER.md`; logs `Testing/logs/v041-cpu-reference-20261203/`). Script: `Testing/scripts/v041-cpu-reference.sh`. Neither GPU path reaches mean KL <= 0.005 in decode against the CPU-only reference; the provisional limits were set against GPU-OFF references. Owner decision, 3 December 2026: limits measured against an independent CPU-only reference are mean KL <= 0.005 batched and <= 0.010 decode (ub1), RMS probability difference <= 3%, top agreement >= 98% and absolute relative perplexity change <= 1%. The earlier 0.005 / 2% values were set against GPU-OFF references and do not account for GPU versus CPU rounding.

Two cautions found 8 December 2026 (review item U1, `research-handover/scripts/u1-reference-precision.sh`, logs `Testing/logs/u1-reference-precision-20261208/`):
- The PPL ratio printed by `--kl-divergence` reads the base perplexity back from the saved file, which stores each row only down to 16 below the top logit. Where the right word is rarer than that, the base perplexity comes out too low. On Gemma 4 E4B it reads 6.76 instead of the reference run's own 7.01, so every comparison shows about +3.7%, even processor against processor. Judge the PPL limit from the two runs' own "Final estimate" lines when the printed ratio fails.
- The CPU-only reference is not unique. A gcc CPU-only build and our icx build (same code, same CPU features, each repeatable to KL 0.000000 at any thread count) differ batched by mean KL 0.0036 (Qwen3-VL 8B), 0.0051 (Gemma 4 E4B), 0.0059 (Ornith 1.5 9B), 0.0129 (LFM2.5 24B), 0.0130 (MiniCPM5 15B) and 0.198 (Gemma 4 12B QAT). icx with `-fp-model=precise` does not match gcc either (0.0039 / 0.0070). Before calling a card result a failure, measure this processor-to-processor spread for the model; a card result inside it is not evidence of a card fault.
- Repeat checks (review item U5, 8 December 2026): scoring a run against a saved base never gives exactly 0, because the base file stores rounded log-probs. An exact repeat reads mean KL 0.000000 and maximum KL about 0.00004-0.00006; anything above that floor is a real run-to-run difference. For bit-exact checks of chat answers use `research-handover/scripts/u5-server-repeat.py`, which compares every answer token and its top-5 log-probs. Since U5 the release profile sets `GGML_SYCL_DNN_DETERMINISTIC=1`, so card runs repeat exactly; a measurement taken without it carries run-to-run noise (Inkling batched about 0.002).

Owner decision, 8 December 2026 (review item U2): judge a model's card accuracy against its own processor-to-processor spread. For each model, score a second CPU-only build (gcc, `build-cpu-gcc-20261208`) against the usual icx CPU-only reference with the same settings; the card passes on KL, RMS probability difference and top agreement if it is no further from the icx reference than the gcc build is. The fixed limits above stay as the target for models whose spread is inside them. Reason: on Gemma 4 12B two correct processor builds differ by mean KL 0.198 (QAT) and 0.152 (Q5) because the model magnifies rounding at the attention output (`CODE-REVIEW-20261208.md`, "U2 result so far"), so fixed limits would fail any engine. A higher-precision Gemma 4 12B file to confirm the cause was not downloaded (owner, same date: skip for now).

## Acceptance
Record measured improvements, regressions, fallback and numerical checks. A repeatable >2% material regression merits review. Opt-in only until stronger evidence; if inconclusive, close research with limitations rather than cherry-pick. Current NVFP4 TG128 issue remains open for combined regression. Archive each stage under Testing/archives, preserve prior attempts. Include logs, timestamps, settings, source commit, trace summary, telemetry coverage and failure status.


### v0.3d.4 combined NVFP4/Q2_0 regression - 30 November 2026

With the live privileged journal monitor present, the TF32 backend catalogue ran sequentially in four settings: both gates unset (default OFF), NVFP4 ON only, Q2_0 ON only, then both ON. For each, `test-backend-ops support` and `test` ran `MUL_MAT_ID` and `MUL_MAT` using `-b SYCL0 -p 'scale_gran=[12]'`. Each setting passed 117/117 MoE and 24/24 dense cases. Each model trace used `GGML_SYCL_TRACE_MMID=1` and `llama-bench -m "$MODEL" -ngl 99 -p 512 -n 1 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1`. Measured grouped-prefill totals were 96/192 (OFF/OFF), 150/192 (NVFP4 only), 136/192 (Q2_0 only) and 190/192 (both). The combined trace measured 54 NVFP4 and 40 Q2_0 grouped-device operations, while single-token MMVQ remained at 54 and 40. The remaining two MXFP4 operations fell back.

This was a correctness and dispatch regression. It did not run factorial full-model KL, performance, GPU utilisation or transient VRAM measurements. Both switches stay default OFF. Raw evidence is `Testing/validation/v03d4-factorial-20261130-r2/`, archive `Testing/archives/v03d4-factorial-20261130.tar.gz`, and readable summary `Testing/logs/v03d4-summary-20261130.md`.


### v0.3d.5 MXFP4 grouped GEMM — 30 November 2026

The full SYCL build completed after the requested restart at `-j 10`. Initial F32-mode attempts used fallback by design. A TF32 gate trace then showed the opt-in cached as disabled while `getenv` reported `1`; the gate now reads the runtime setting directly. The rebuilt MXFP4 SYCL0 catalogue passed 102/102 with TF32 and its opt-in; matched Inkling cases passed 2/2 OFF on fallback and 2/2 ON on grouped-device. Inkling-shaped n=64, M=2304, K=1152/2304 cases passed 2/2 and traced grouped-device; n=1 remained MMVQ. The three-format NVFP4/Q2_0/MXFP4 catalogue passed 285/285 with all gates ON. A matched Inkling trace showed 2 MXFP4 grouped-device prefill ops when ON and per-expert fallback when OFF; with all three gates ON the total was 192/192 grouped prefill ops. Single-token MXFP4 remained reordered MMVQ.

### v0.3e XMX Inkling IQ performance catalogue build - 30 November 2026

Added eight `MUL_MAT_ID` performance cases in `tests/test-backend-ops.cpp`: `IQ1_S`, `IQ2_XXS`, `IQ2_XS` and `IQ2_S`, each with n=1 and n=64, M=K=2304, 128 experts, 8 selected, broadcast input and scale granularity 1. These shapes match the grouped IQ types and projection dimensions in the Inkling traces and the existing exact-shape correctness cases. An initial draft used non-broadcast input; source review corrected it before GPU execution. The existing `build-b580-v03d3-current` CMake configuration re-ran and the final `-j 10` build completed with exit code 0; see `Testing/logs/v03e-xmx-iq-perf-catalog-build-j10-r2-20261130.log`.

The existing exact-shape n=1 CPU fixtures for the four IQ types passed 4/4 with this command:

```sh
source research-handover/runtime-env.sh
"$BIN/test-backend-ops" test -b CPU -o MUL_MAT_ID -p 'type_a=(iq1_s|iq2_xxs|iq2_xs|iq2_s),.*n_mats=128,.*n=1,.*k=2304,.*scale_gran=1'
"$BIN/test-backend-ops" test -b CPU -o MUL_MAT_ID -p 'type_a=(iq1_s|iq2_xxs|iq2_xs|iq2_s),.*n_mats=128,.*n=64,.*k=2304,.*scale_gran=1'
```

The harness enumerated the B580 and skipped SYCL0; all four n=1 cases ran on the Ryzen 5 2600 CPU and passed (4/4). The four corresponding n=64 cases also passed on CPU (4/4). These runs validate CPU fixture shapes and fallback only. The performance catalogue selection was also checked with CPU backend:

```sh
"$BIN/test-backend-ops" perf -b CPU -o MUL_MAT_ID -p 'type_a=(iq1_s|iq2_xxs|iq2_xs|iq2_s),.*n_mats=128,.*n=1,.*k=2304,.*scale_gran=1'
```

The filtered performance mode selected all four corresponding n=1 cases on CPU; SYCL0 was skipped. The harness's CPU timings are retained in the log but excluded from the XMX findings. No GPU support or correctness run is recorded in this section; the GPU comparison that followed is in the F16 joint-matrix section below. The comparison retained n=1 as the route control and used n=64 for prefill. Existing device-query logs report B580 mask `0x6f`: the TF32 and BF16 modes each have one listed joint-matrix shape, while F16 has multiple listed shapes. These build and CPU checks do not establish XMX performance or numerical acceptance. Outputs: `Testing/logs/v03e-xmx-iq-cpu-fixture-n1-20261130.log`, `Testing/logs/v03e-xmx-iq-cpu-fixture-n64-20261130.log` and `Testing/logs/v03e-xmx-iq-perf-catalog-cpu-n1-20261130.log`.

#### F16 joint-matrix comparison - executed 2 to 3 December 2026

On the recorded B580 availability mask `0x6f`, the F16 alternatives are combination 0 (`8x16x16`, subgroup 16) and combination 1 (`16x16x16`, subgroup 16). `GGML_SYCL_XMX_GATHER_SHAPES=1` allows only combination 0; value `2` allows only combination 1. Keep `GGML_SYCL_DYNAMIC_PRECISION=F16` for both and set `GGML_SYCL_MMID_ESIMD=0`; the latter disables ESIMD selection/remapping for grouped GEMM, so the shape mask isolates the joint-matrix candidate. Do not use `GGML_SYCL_ENABLE_ESIMD` as the sole control: the grouped path also checks `GGML_SYCL_MMID_ESIMD`.

A readable kernel monitor was started for this campaign, and support, correctness, dispatch and timing ran on the B580. `build-b580-v03d3-current` was unchanged from the 30 November IQ catalogue build; `tests/test-backend-ops.cpp` predates the binary. `Testing/scripts/v03e-xmx-iq-f16-tile-campaign.sh` drives the eight sessions and `Testing/scripts/v03e-xmx-iq-f16-tile-summary.py` reads them; run the campaign script with `bash`, not under `set -u`, because oneAPI `setvars.sh` reads unset variables such as `OCL_ICD_FILENAMES` and aborts with status 127.

Results:

- Support: all eight filtered cases reported `SUPPORTED` on SYCL0 under both masks.
- Correctness and dispatch: 8/8 passed under each mask. The trace reported `XMX dequant-GEMM combinations available 0x6f, allowed 0x1` with `f16xf16 8x16x16 sg16` for mask 1, and `allowed 0x2` with `f16xf16 16x16x16 sg16` for mask 2. All four IQ types routed `grouped-device` at n=64, and all four n=1 controls routed `mmvq` in both runs.
- Default selection: with `GGML_SYCL_XMX_GATHER_SHAPES` at the shipped `0xff`, `fg_pick_combo` chose combination 0 (`8x16x16`). The default F16 F32-src1 path therefore already uses the smaller tile.

Timing used n=64 only, four independent sessions per mask in the counterbalanced order `1,2,2,1,2,1,1,2`, with tracing unset. Values are microseconds per run, mean plus or minus sample SD across four sessions:

| IQ type | Mask 1 (8x16x16) | Mask 2 (16x16x16) | Change |
|---|---:|---:|---:|
| iq1_s | 2937.977 ± 12.755 | 2888.013 ± 9.367 | -1.70% |
| iq2_xxs | 3584.863 ± 10.630 | 3555.468 ± 34.175 | -0.82% |
| iq2_xs | 3978.350 ± 17.776 | 3948.733 ± 17.147 | -0.74% |
| iq2_s | 3859.128 ± 30.158 | 3814.730 ± 36.874 | -1.15% |

Every mask 2 session was faster than every mask 1 session for `iq1_s`. For `iq2_xxs` and `iq2_s` the session ranges overlap, so those three smaller deltas rest on the mean rather than a clean separation.

Disposition: the `16x16x16` tile is consistently but marginally faster for these four IQ grouped shapes at n=64, k=2304, M=2304, by 0.74% to 1.70%. Keep the shipped default, which selects `8x16x16`; a sub-2% isolated operation change on one shape family does not justify altering a device-wide default, and no other shapes, token counts or full-model workloads were measured. This is an isolated synthetic operation result, not whole-model throughput. The kernel monitor was readable throughout and no reset, hang or GPU error signature appeared in the captured interval, which is not an extended stability claim. Evidence archive `Testing/archives/v03e-xmx-iq-f16-tile-20261202.tar.gz` (SHA-256 `a922673d8e5d6b3521bcce7c13e90c27af1f5e087a9dd7ccb50cf0d37c15376d`).

```sh
source research-handover/runtime-env.sh
FILTER='type_a=(iq1_s|iq2_xxs|iq2_xs|iq2_s),.*n_mats=128,.*n=(1|64),.*k=2304,.*scale_gran=1'
for mask in 1 2; do
  GGML_SYCL_DYNAMIC_PRECISION=F16 GGML_SYCL_MMID_ESIMD=0 GGML_SYCL_XMX_GATHER_SHAPES=$mask \
    "$BIN/test-backend-ops" support -b SYCL0 -o MUL_MAT_ID -p "$FILTER"
  GGML_SYCL_DYNAMIC_PRECISION=F16 GGML_SYCL_MMID_ESIMD=0 GGML_SYCL_XMX_GATHER_SHAPES=$mask \
    GGML_SYCL_TRACE_MMID=1 "$BIN/test-backend-ops" test -b SYCL0 -o MUL_MAT_ID -p "$FILTER"
done
```

After both masks pass, compare only n=64 performance cases in four independent sessions per shape, counterbalanced by mask order `1,2,2,1,2,1,1,2`; n=1 remains a separate MMVQ route control and is not part of the tile timing. Leave `GGML_SYCL_TRACE_MMID` unset during timing. Use this command for each of the eight sessions, changing `mask` in the counterbalanced order and saving each output separately:

```sh
PERF_FILTER='type_a=(iq1_s|iq2_xxs|iq2_xs|iq2_s),.*n_mats=128,.*n=64,.*k=2304,.*scale_gran=1'
GGML_SYCL_DYNAMIC_PRECISION=F16 GGML_SYCL_MMID_ESIMD=0 GGML_SYCL_XMX_GATHER_SHAPES=$mask \
  "$BIN/test-backend-ops" perf -b SYCL0 -o MUL_MAT_ID -p "$PERF_FILTER"
```

Keep CPU timings separate; these candidate shapes are an F16 grouped-GEMM comparison, not the default TF32 profile. These commands produced the results above on 2 and 3 December 2026; the logs are `Testing/logs/v03e-xmx-iq-f16-*` and the summary is `Testing/logs/v03e-xmx-iq-f16-tile-summary-20261202.json`.

Two isolated perf invocations per gate measured 2.07111 ms fallback vs 3.948155 ms grouped at K=1152, and 2.586585 ms vs 7.989045 ms at K=2304. These synthetic operation timings are not full-model throughput. The gate remains experimental/default OFF because grouped GEMM was 90.63% and 208.86% slower, respectively. The tool supplied internal run counts but no between-session spread. GPU utilisation and transient VRAM were unavailable. Kernel journal monitor PID 141597 was live through the tests; no GPU reset/hang signature appeared in the captured interval, which is not an extended stability claim. Raw logs and summary are archived at `Testing/archives/v03d5-mxfp4-20261130.tar.gz`; SHA-256 `2edcad911e02959f6caf3d128ed39e38a4893cdb7989db22c05e1e4e2291191e`.

### v0.3f SYCL Graph compatibility source preflight - 30 November 2026

The current `build-b580-v03d3-current/CMakeCache.txt` has `GGML_SYCL_GRAPH:BOOL=ON`, so graph code is compiled into this build. Prior Inkling run logs report `GGML_SYCL_ENABLE_GRAPH: 0`; those runs therefore do not test runtime graph capture or replay.

Source review of `ggml/src/ggml-sycl/ggml-sycl.cpp` found these runtime eligibility checks in `check_graph_compatibility()`:

- Any graph node with source weight-scale metadata rejects graph capture.
- More than one active SYCL device or any computed node/source outside the selected local device buffer rejects capture.
- `MUL_MAT_ID` rejects capture when `ggml_sycl_mul_mat_id_needs_sync()` selects a fallback that waits on the host. The graph checker may prepare reordered expert weights before recording.
- `MUL_MAT` requires async memory operations; selected oneDNN paths reject capture unless the graph/oneDNN compatibility define is available.
- `OUT_PROD`, `CONV_3D` and `SOLVE_TRI` reject capture because their paths call oneMKL and wait on the host. Flash-attention oneDNN use is also rejected without the compatibility define.
- The graph is keyed by the first node and checked against graph UID/node properties. Replay begins only after stable warmup; changed properties reset warmup and return to ordinary graph compute.

These are source facts, not proof that the current Inkling graph hits any particular veto or succeeds in capture. Existing run logs have runtime graph off, so there is no measured graph-on Inkling result. The next controlled graph campaign requires a readable live kernel monitor, a graph-off baseline, graph-on support/correctness and trace evidence, and matched performance/stability sessions. For both settings, first record device aspects, active-device count, actual graph enablement logs, weight-scale-node presence, and the `MUL_MAT_ID` dispatch/synchronisation path. Preserve automatic fallback when the graph scan rejects a graph. Do not interpret a compiled graph feature or eligibility message as proof of replay or speedup.

### v0.4 DSpark feasibility source review - 30 November 2026

Source/documentation inspection found an Inkling 2 DSpark route in `docs/speculative.md`: the local Hugging Face checkpoint is exported with `python convert_hf_to_gguf.py <checkpoint-dir> --dspark --outtype bf16 --outfile <draft.gguf>`, then paired with the Inkling target GGUF using `--spec-type draft-dspark --spec-draft-n-max 3 -fa on --jinja`. `--spec-draft-sampling probabilistic` is documented for Inkling 2 at positive request temperature. In `common/speculative.cpp`, the DSpark driver is selected from the draft model variant; it requires a DSpark Markov head. The converter source gates `--dspark` to supported architectures including Inkling 2.

A read-only inventory of the configured Inkling model directory found the 9,138,716,608-byte `Inkling-2-Mini-UD-Q2_K_XL.gguf`. It did not find a local HF checkpoint directory, `mtp.safetensors`, or a converted DSpark draft GGUF. An unconfirmed `.crdownload` file is present; its contents and relation to the target are unknown, and it is not treated as a usable checkpoint. The names-and-sizes-only record is `Testing/logs/v04-dspark-local-inventory-20261130.txt`. No files were downloaded, converted, removed or modified. No runtime load, numerical check, acceptance-rate measurement, speed comparison or GPU test was run.

Conclusion: Inkling 2 DSpark is feasible in the current source tree, but cannot be exercised from the inventoried model files. To continue, use the matching local HF checkpoint and export a draft to `Testing/`; then verify tokenizer/head metadata and target-draft pairing, run a short greedy and positive-temperature correctness check, record accepted tokens per drafted block, and compare target-only versus DSpark end-to-end TG throughput over independent sessions. Keep the draft and target memory footprint within the measured B580/RAM budget. Runtime work also requires a readable live kernel monitor. This source review does not establish compatibility of the UD Q2_K target GGUF with any particular external DSpark checkpoint.
