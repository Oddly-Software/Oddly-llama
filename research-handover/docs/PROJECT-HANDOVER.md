# Project handover — 30 November 2026 (AWST)

## Active work update - 30 November 2026 (AWST)

The fork now lives in the directory containing this handover. Source baseline is `5eaa988`; the Q2_0 implementation and test catalogue are committed locally as `5e204ec` and fast-forwarded to `main` from `sycl-inkling-v03d3`; it has not been pushed. The tested binaries were built from the equivalent uncommitted source on `5eaa988`; the exact source diff and artifact hashes are in `Testing/logs/v03d3a-source.diff` and `v03d3a-artifact-sha256.txt`. The old build cache points to the former location and must not be reused. A fresh Ninja configuration is in `build-b580-v03d3-current`, using IntelLLVM 2026.2.1, Release, Intel SYCL, oneDNN, XMX and Level Zero; CUDA, HIP and Vulkan are off. Configure evidence: `Testing/logs/v03d3a-configure-current.log`. The fresh build succeeded; evidence is `Testing/logs/v03d3a-build-current.log`. The cleaned source was rebuilt after a gate correction; see `Testing/logs/v03d3a-final-rebuild.log`. The final test-catalogue rebuild succeeded; see `Testing/logs/v03d3a-tests-rebuild.log`.

Q2_0 uses canonical 64-value blocks, with four consecutive two-bit values per byte and decoded value `(q - 1) * d`. The opt-in device-scheduled implementation passed three deterministic cases for each of F16, TF32 and BF16 in a diagnostic build with grouped-device traces. Eight additional F16 cases passed, with n=1 tracing MMVQ and n=32 tracing grouped-device. Earlier gate-ON runs fell back; a distinct static gate name corrected the compiled opt-in check. Clean-build deterministic tests passed 3/3 in each precision: F32 traced fallback; TF32, BF16 and F16 traced grouped-device. Q2_0 regression passed 19/19 for all eight precision/gate configurations. Inkling-sized F16 ON and TF32 OFF/ON each passed 2/2 with expected routes. Broader MoE regression passed 117/117 in each of eight precision/gate configurations (936 executions); the dense matrix passed 24/24 each (192 executions). Support probes reported 117 MoE and 24 dense cases supported. Matched TF32 Inkling traces with NVFP4 OFF showed 40 Q2_0 prefill operations switching from fallback to grouped-device, with 40 Q2_0 single-token operations on MMVQ in both runs; total grouped prefill changed from 96/192 to 136/192. See `Testing/logs/v03d3b-*`. No speed or full-model numerical result has been established. Logs are under `Testing/logs/v03d3a-*`. NVFP4 stays opt-in. The remaining Inkling Phase 1 milestones and owner acceptance remain outstanding; secondary targets remain blocked.

Kernel journal and /dev/kmsg are not accessible unprivileged; a separate privileged monitor has been requested before controlled performance and stability runs. On 30 November, the read-only `Testing/scripts/v03d3c-preflight.py` confirmed the current build cache and artifact hashes, the recorded source diff, the model file and four matching correctness-case names; it did not run or verify perf-mode selection. Evidence is `Testing/logs/v03d3c-preflight-20261130-2.json` and `Testing/archives/v03d3c-preflight-20261130-2.tar.gz`. At the latest monitor check, no live journal monitor or monitor log was found; verify again before any GPU workload. The xe hwmon sensors and GT frequencies are readable, but `pidstat`, `intel_gpu_top` and the legacy VRAM counters are absent, so GPU utilisation and transient VRAM coverage need an available alternative or explicit limitation. `vmstat` can report system CPU utilisation, and `Testing/scripts/v03d3c-process-cpu.py` samples per-process CPU and RSS from `/proc/PID/stat`. It passed a CPU-only synthetic self-test (eight samples; `Testing/logs/v03d3c-process-sampler-selftest.jsonl`), but has not yet been used with llama-bench. The script and self-test are archived at `Testing/archives/v03d3c-cpu-sampler-20261130.tar.gz`. Run `source research-handover/runtime-env.sh` followed by `python3 Testing/scripts/v03d3c-preflight.py` to repeat the read-only check. The original driver incident remains unexplained. The local offline research site was restored from V4 under `research-handover/oddly-llama-site-v3`; it is not deployed. Its automated checker passed after retaining the historical `Deferred` roadmap status. The five initial page viewports were rendered at desktop and 400px widths; screenshots are in `Testing/validation/v03d3-site/`. Earlier scripted Brave checks passed for theme switching, benchmark show/hide, journal search and status, and a journal slider. The latest isolated-copy check passed theme switching, journal search/status filtering and slider values 96/0, 136/40, 150/0 and 190/40 for positions 0–3; 190/40 remains a projection. Real keyboard operation, screen-reader checks and a full accessibility review remain outstanding.


## Historical baseline before the active update
Oddly Llama is a research fork of llama.cpp optimising Inkling 2 Mini MoE inference on Intel Arc Battlemage. Latest reported source and executable commit `0f6e14c07ab2cfbba885ca7b45e40a4607396b7c` (build 12), branch `sycl-inkling-v03d2`. Last Git status showed only untracked historical archives/patches. Verify locally; subsequent changes unknown. Existing tag `sycl-inkling-v0.3c2d` at `ea48e5c`; research tag `sycl-inkling-v0.3d2-research` was proposed, not confirmed created.

**Next: v0.3d.3a Q2_0 GPU-resident grouped GEMM.** NVFP4 research closed with experimental opt-in retained. No unrestricted end-to-end acceptance, no default activation. Original graphics crash remains unexplained; numerical retest completed. Do not hold up Q2_0 for another standalone NVFP4 benchmark campaign.

## Hardware and paths
- Debian 13, last kernel `7.3.4+deb13-amd64`; Ryzen 5 2600 (6c/12t), 16 GiB DDR4-2600, Arc B580 12 GB (reported 12216 MiB). Last system snapshot 11 GiB available RAM, 12 GiB swap. GPU also drives desktop.
- IntelLLVM 2026.2.1, compiler directory `/opt/intel/oneapi/compiler/2026.2`, oneDNN 2026.1, Level Zero runtime reported `1.17.39758+10`. Prefer same versions when reproducing.
- Repository `/mnt/Data/Projects/llama.cpp-inkling-sycl`; binaries `build-b580-2026.2-inkling/bin`; model `/mnt/Data/Projects/Models/Inkling/Inkling-2-Mini-UD-Q2_K_XL.gguf` (26.07B, 128 experts, 8 selected, 24 physical/48 logical layers).
- Testing/{logs,benchmarks,validation,archives,scripts}. Keep artifacts outside tracked source, using existing local exclude rules. Corpus `Testing/validation/validation-v03b4/evaluation.txt`. Historical logits references may be local only.

## Engineering history (prior project reports; inspect raw evidence for publication)
| Stage | Finding / decision |
|---|---|
| v0.1 | External weight scaling enabled; 64 MoE +24 dense tests passed. |
| v0.2a/b | Capability check corrected from active_device_count to device_count before initialisation. GPU weights 2222→8469.32 MiB, host 6481→234.65 MiB; 97.3% weight residency (not utilisation). Compute buffer 4125.79→38.48 MiB at c2048/ub64. CLI PP 4.8→12.5, TG 4.1→10.1 t/s. |
| v0.3a | Expanded tests 112 MoE +24 dense; Inkling gate/up K2304 M2304, down K1152 M2304. |
| v0.3b–b4 | Scale sync modes 0 both waits, 1 skip post, 2 skip pre, 3 skip both on eligible in-order queues. 544 executions passed. Mode3 TG128 11.24 vs 10.66; KL prefill comparison small, greedy nondeterminism also observed in mode0. No proof of race freedom. |
| v0.3c1 | Dispatch trace identified 27 NVFP4 native MMVQ operations per generated token in representative trace. |
| v0.3c2–c2d | Native scale fusion optional; isolated 1.6% latency benefit vs already asynchronous path, negligible model gain; 816 regression executions, matched fixed-token decode numerical validation F32/TF32. Default OFF. |
| v0.3d1 | Dynamic precision F32 conservative, TF32 balanced, BF16/F16 experimental. Grouped IQ types cover 96/192 representative prefill dispatches; F32 disables grouped path. |
| v0.3d2a/b | NVFP4 canonical GPU-resident joint_matrix path with independent gate; 1088/1088 regression executions, 150/192 grouped dispatches with feature ON. |
| v0.3d2c | Isolated n64 latency TF32 10.636→4.472 ms; BF16 10.376→2.391; F16 10.468→2.107. Persistent buffers unchanged at tested c2048/ub512; transient peak not measured. TF32 PP512 88.72→92.81. |
| v0.3d2d | Dedicated ESIMD deferred; joint_matrix already works. |
| v0.3d2e | Original driver crash during KL attempt, cause unknown. Retest 12 complete sessions, all six grouped-ON met provisional numerical limits; BF16 OFF one low top agreement, TF32 grouped ON max KL outlier 0.092042 warrants review. |
| v0.3d2f/f1 | Eight sessions each, all retained. PP512 −0.25% then +4.99%, TG128 −3.90% then −3.18%. No default promotion. |

## Latest evidence (recomputed from raw uploaded benchmark rows)
See `latest-benchmarks.csv` for individual values, within-session SD and archive member names. Four independent sessions per condition in each study; three repetitions per workload. Do not pool campaigns or discard slow run 8.
| Study | Workload | OFF t/s | ON t/s | Change |
|---|---|---:|---:|---:|
| f | PP128 | 81.70 | 86.92 | +6.39% |
| f | PP256 | 89.07 | 90.58 | +1.70% |
| f | PP512 | 89.83 | 89.61 | −0.25% |
| f | PP1024 | 83.31 | 82.62 | −0.83% |
| f | TG128 | 12.20 | 11.72 | −3.90% |
| f | TG256 | 11.86 | 11.51 | −3.01% |
| f1 | PP512 | 82.30 | 86.40 | +4.99% |
| f1 | PP1024 | 77.60 | 77.51 | −0.11% |
| f1 | TG128 | 11.15 | 10.80 | −3.18% |
| f1 | TG256 | 10.62 | 10.78 | +1.51% |

Earlier f session 8 ON slow PP512 80.23, TG128 10.65; CPU peak 82.9°C, sampled GPU clock 2850 MHz, cause unconfirmed. f1 slow OFF sessions demonstrate variability is not exclusive to feature ON. f kernel log permission insufficient; f1 monitor spans only sessions 1–2 and part of 3, missing vmstat and kernel-monitor logs. Background applications present but causality unproven. Do not infer driver stability from successful process exits.

## Roadmap
The authoritative expanded roadmap is `MASTER-ROADMAP.md`, with `INKLING-ACCEPTANCE.md` defining the mandatory gate and `MODEL-SUPPORT-MATRIX.md` recording the five targets. Finish Inkling through v0.4.5 before dedicated optimisation of Gemma-4-12B-it-qat, Gemma-4-12b-it-UD, Gemma4-26B-A4B and Qwen3.8-27B. The active update above and `MASTER-ROADMAP.md` supersede the historical task status below. Future version numbers are proposals, not completed releases.

## Git checkpoints
`9065ec8` scale sync instrumentation; `b1214ee` trace; `17a7cbb` NVFP4 native fusion; `ea48e5c` perf cases; `0f6e14c` NVFP4 grouped GEMM. Verify existing research tag and create branch `sycl-inkling-v03d3` from current verified baseline if not already created. No force operations.
