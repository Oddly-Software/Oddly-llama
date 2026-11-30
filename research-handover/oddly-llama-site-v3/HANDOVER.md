# Local site handover — 30 November 2026

Latest snapshot: v0.3d.5 MXFP4 grouped GEMM research is complete for the tested scope. Backend correctness and three-format combined dispatch passed; isolated grouped latency was slower at both Inkling shapes, so the gate stays experimental/default OFF. The site stores the measured two-session timing comparison and a dated roadmap through the v0.4.5 owner gate. Inkling remains the only active target; four secondary models are queued.

The site is local and undeployed. Raw logs and the source archive remain in `Testing/`; the public-facing dataset contains summaries and relative evidence labels only. Follow `docs/PUBLISHING.md` for rebuild/check.

## Initial local visual check - 30 November 2026

The initial five-page render used Brave headless at 1280x1200 and 400x1000; its screenshots are retained locally in `Testing/validation/v03d3-site/`. A stale dense-test status in `site.js` was corrected after visual review. These screenshots cover the initial viewport only. Later current renders and slider keyboard checks are documented below. Full keyboard, screen-reader and accessibility review remain outstanding. Official brand assets were not supplied with the archived site, so provisional styling remains. No deployment occurred.

## Latest site data update - v0.3d.4 - 30 November 2026

The bundled checker passed all five pages and 35 journal entries; generated data schema and JavaScript syntax passed. Current browser screenshots, keyboard behavior and accessibility are unverified. The desktop Brave session was left undisturbed; prior isolated headless capture attempts timed out.

The shared snapshot now records all four NVFP4/Q2_0 TF32 backend combinations (117/117 MoE and 24/24 dense each), measured 96/150/136/190 grouped-prefill dispatch counts, and v0.3d.4 archive provenance. A devlog entry contains a four-state interactive lookup and dated roadmap through v0.4.5; secondary targets remain blocked. The live report and showcase copy reflect this limited correctness/dispatch result. No timing or quality claim was added. Rebuild with `python3 build.py`; run the bundled checker. The site remains local and undeployed.

# Oddly Llama research handover - 30 November 2026

## Latest numerical update - v0.3d.3d

Matched TF32 full-model numerical validation is complete for batched prefill: 10 corpus chunks, 2,550 prediction rows, OFF/ON/ON/OFF, F16 KV, flash attention, c512/b512/ub512. All four passes meet provisional aggregate limits. Both ON maximum-KL values are higher than both OFF values (0.292638 and 0.252313 versus 0.142272 and 0.126564), so Q2_0 remains experimental and default OFF. An approximate saved-probability diagnostic points to chunk 7, target position 338, with the same top token; it is not exact max-row attribution. The trace recorded 40 Q2_0 grouped-device prefill operations and 40 single-token MMVQ operations. No reset/hang pattern was seen during the monitored runs. GPU memory, fixed-token decode and other-precision checks remain open. Archive `Testing/archives/v03d3d-validation-20261130.tar.gz`, SHA-256 `a732b1c977e6f50e7fc5b481e721d69edfe31f709c808eee5488dcdbbbc157fc`; raw logits are local only.


## Latest performance update

The monitored v0.3d.3c performance comparison completed on 30 November 2026. Four independent sessions per Q2_0 gate, each with three repetitions per workload, used TF32, NVFP4 OFF, the Inkling Q2_K model, PP128/256/512/1024, TG128/256, batch/ubatch 512 and F16 KV. Paired mean throughput changed +3.27% at PP128, +2.37% at PP256, +2.38% at PP512, +0.28% at PP1024, −0.09% at TG128 and −0.86% at TG256. The live kernel journal stayed monitored and no reset/hang pattern was detected. GPU utilisation and transient VRAM were not available; memory characterisation remains pending; matched TF32 batched-prefill numerical validation now meets provisional aggregate limits with a repeated max-KL caveat. The gate remains opt-in.

The evidence bundle is `Testing/archives/v03d3c-performance-run-20261130.tar.gz`, SHA-256 `c199c773ae2127a83674841199157d4859a68de28b0a4e109c9949c50275dc94`. Session summaries are in `Testing/logs/v03d3c-model-performance-summary-20261130.json` and `Testing/logs/v03d3c-isolated-performance-summary-20261130.json`.

## Earlier preparation checkpoint

At the earlier read-only preflight checkpoint, `research-handover/runtime-env.sh` resolved the relocated checkout and current `build-b580-v03d3-current/bin`; Q2_0 grouped GEMM was default OFF. `VALIDATION.md` recorded 117 MoE and 24 dense scaled cases per precision/gate configuration and the exact dense filter `test-backend-ops test -b SYCL0 -o MUL_MAT -p 'scale_gran=[12]'`. The read-only preflight (`Testing/scripts/v03d3c-preflight.py`, `Testing/logs/v03d3c-preflight-20261130-2.json`, archived as `Testing/archives/v03d3c-preflight-20261130-2.tar.gz`) verified cache/source/binary hashes and four matching correctness case names, but ran no timing and did not prove performance-mode selection. No live kernel monitor or log was detected at that checkpoint. xe GPU hwmon and GT frequency were readable, as was vmstat; pidstat, intel_gpu_top and legacy VRAM counters were absent. A `/proc` PID CPU/RSS sampler had an eight-sample CPU-only synthetic self-test, but had not yet been used with llama-bench. GPU utilisation and transient VRAM coverage remained gaps.

The dispatch scenarios remain separate: matched TF32 with NVFP4 OFF measured 96/192 grouped operations with Q2 OFF and 136/192 with Q2 ON; the earlier separate NVFP4-ON trace measured 150/192. Combined NVFP4+Q2 coverage of 190/192 remains a projection until the factorial trace. Dispatch coverage is not speed or utilisation. The monitored performance comparison and TF32 batched-prefill numerical comparison are complete for their stated workloads; memory characterisation, fixed-token decode and other-precision numerical work remain open.

The updated devlog was checked in Brave headless on an isolated copy of the site. Theme switching, journal search and status filtering passed; the dispatch slider returned 96/0, 136/40, 150/0 and 190/40 for positions 0-3. The last point is a projection, not measured coverage. Current screenshots for all five pages at desktop and 400px widths are in `Testing/validation/v03d3c-site-final-20261130-1/screenshots/`. Theme, filtering, dispatch and performance sliders were checked, including keyboard operation of both sliders. Screen-reader use and a complete accessibility review remain outstanding. The automated five-page site checker also passes.

## Current snapshot

The private offline site is updated from the research handover and `latest-benchmarks.csv`. The v0.3d.3b correctness/regression/dispatch gate is complete: Q2-only backend cases pass 152/152, the MoE matrix passes 936/936, and the dense matrix passes 192/192. TF32 gate-on support reports 117 MUL_MAT_ID and 24 MUL_MAT cases supported. TF32 full-model traces with NVFP4 off show 96/192 grouped prefill operations with the Q2 gate off and 136/192 with it on. The 40 Q2_0 prefill operations switch to grouped-device; 96 IQ operations remain grouped, NVFP4 54 and MXFP4 2 fall back, and all 40 Q2_0 single-token operations remain MMVQ. These are dispatch results, not performance or utilisation. The monitored full-model performance comparison is complete for the stated workloads; memory characterisation remains pending; matched TF32 batched-prefill numerical validation now meets provisional aggregate limits with a repeated max-KL caveat. Source commit `5e204ec` is local on `main` and unpushed; the tested binary was built from equivalent baseline `5eaa988` plus the recorded diff. The privileged journal monitor remained live during the v0.3d.3c sessions, and no reset/hang pattern was detected in that window. This is limited session coverage, not extended stability acceptance. The site remains private and undeployed.

The live benchmark explorer and report now include the v0.3d.2f and v0.3d.2f.1 TF32 NVFP4 studies. They remain separate: each condition has four independent sessions with three repetitions per workload. The slow ON run 8 in f and slow OFF sessions in f1 are retained. No study pooling is shown. The reported PP512/TG128 changes are f: -0.25% / -3.90%; f1: +4.99% / -3.18%. NVFP4 remains opt-in. These are measured throughput results, not evidence of Q2_0 performance.

The newest devlog roadmap follows `MASTER-ROADMAP.md`: Inkling remains the only active optimisation target through v0.4.5 and owner acceptance. Gemma-4-12B-it-qat, Gemma-4-12b-it-UD, Gemma4-26B-A4B and Qwen3.8-27B are listed individually as blocked/queued. Earlier dated roadmap snapshots and the 29 November animated report are preserved.

## Evidence and limitations

- The benchmark chart adds PP512 and TG128 means for f and f1 from the handover's recomputed summary. The report table includes each study's available workloads and session counts from `latest-benchmarks.csv`.
- The archive explorer retains the source archive and member provenance. Raw logs and source archives are not redistributed.
- The 150/192 grouped-prefill figure refers to measured NVFP4 dispatch coverage from an earlier representative trace. It is not throughput or utilisation. The combined NVFP4+Q2_0 figure of 190/192 remains a projection. In separate matched TF32 traces with NVFP4 OFF, 40 Q2_0 prefill operations were directly observed switching from fallback to grouped-device when the Q2_0 gate was enabled.
- The numerical report retains the short-sequence limits, worst TF32 max-KL outlier, unresolved original graphics-driver crash and incomplete monitoring coverage. The earlier read-only preflight verified provenance but did not run timing; subsequent monitored runs verified the four isolated Q2_0 perf cases and six full-model workloads in each session. The process sampler self-test is synthetic only. GPU utilisation and transient VRAM coverage remain open. No broader quality or stability claim is made. The new grouped-device fixture passes are from a diagnostic build and do not establish full-model acceptance.
- The five pages have current desktop and mobile viewport renders; theme, filters and both dispatch/performance sliders were checked on isolated copies. Real keyboard operation, screen-reader use and full accessibility review remain outstanding.

## Latest page validation

The site rebuild and bundled data/navigation/schema checker pass for all five live pages. JavaScript syntax also passes `node --check`. The 30 November Brave headless screenshot attempt timed out before producing a capture, so current visual rendering, slider keyboard operation and light-theme review for the new entry are unverified. No accessibility review or deployment occurred.

## Build and check

From this directory, rebuild shared page data with `python3 build.py`. The bundled checker is run from the research handover directory as:

```sh
python3 scripts/check_site.py oddly-llama-site-v3 --rebuild
```

The checker validates the site data schema, generated snapshot and five-page navigation. It does not validate numerical evidence or browser rendering. There is no automatic workspace synchronisation or deployment. Keep the site private unless publication is explicitly approved.
