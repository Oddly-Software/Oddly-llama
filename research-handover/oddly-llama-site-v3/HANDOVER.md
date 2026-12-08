# Local site handover - 9 December 2026

## Catch-up for 8-9 December 2026 - 9 December 2026

Eight journal entries added by `research-handover/scripts/catchup-20261209-site-update.py` (safe to rerun): the overnight test of every model that fits the card (`overnight-all-models-2026-12-08`), review items U1-U2 (`u1-u2-reference-spread-2026-12-08`), U3 (`u3-slice-conversion-2026-12-08`), U4 (`u4-gemma12-helper-2026-12-08`), U5 (`u5-repeatable-answers-2026-12-08`), U6 (`u6-bonsai-q2-reorder-2026-12-08`), U7 (`u7-q8-chat-memory-2026-12-08`) and Caveling 2 Mini (`caveling-2-mini-2026-12-09`). Each has a measured lookup control and a dated roadmap snapshot. Figures come from `PROJECT-HANDOVER.md`, `CODE-REVIEW-20261208.md` ("U1 result" to "U7 result") and `MODEL-CANDIDATES.md`. Stage text, `updated` (2026-12-09) and milestones updated: new Overnight, Review and Caveling milestones; the Strata milestone is now Complete, its code reading set aside by the owner on 8 December. The benchmark and accuracy record tables and the home page tiles were not changed (they hold the archive-based early results, as in the previous two catch-ups).

Checks: `check_site.py --rebuild` passed (five pages, 68 journal entries), `node --check site.js` passed. Brave headless screenshots and a DOM dump in `Testing/validation/site-catchup-20261209/`: home and journal at 1400 and 390 pixels wide; every new control title and the 9 December roadmap note are in the rendered page; the journal index lists the eight entries newest first at both widths. The featured entry was caught mid fade-in in the desktop screenshot (the page's reveal effect), and a reduced-motion render jumped to a deep link and came out blank, so reduced-motion appearance was not confirmed by eye. Keyboard operation of the new controls and a screen-reader pass were not checked.


## v0.3e F16 tile comparison - 3 December 2026

The site now reports the executed F16 joint-matrix comparison. The shared snapshot carries new stage text, an updated v0.3e milestone, the journal entry `v0-3e-f16-tile-comparison`, an `xmx_f16_tiles` evidence object, and archive provenance for `v03e-xmx-iq-f16-tile-20261202.tar.gz` (SHA-256 `a922673d8e5d6b3521bcce7c13e90c27af1f5e087a9dd7ccb50cf0d37c15376d`). The home page gains a summary tile showing the best measured change, 1.70%. The entry has a four-position IQ-format slider giving microseconds per run for both tiles, plus a dated roadmap snapshot through v0.5.4.

The bundled checker passed all five pages and 40 journal entries, the generated snapshot matches `data.json`, and `node --check site.js` passed. Brave headless rendered desktop and narrow screenshots into `Testing/validation/v03e-site-tiles-20261203/`, and DOM dumps confirmed the new entry, its interactive labels and measured values, twelve roadmap rows and the home page tile. Pixel inspection was not possible in this session because the agent could not view images, so first-viewport appearance is unverified by eye. Keyboard operation, screen-reader output, reduced-motion behaviour and a full accessibility review remain unchecked.

The bundled checker rejected sixteen historical roadmaps that use the earlier `Deferred` status. That predates this update. The checker now accepts `Deferred` as a historical status while new entries keep the four current statuses.

The site remains local and undeployed.

## Earlier snapshot - 30 November 2026

Latest snapshot: v0.3d.5 MXFP4 grouped GEMM research is complete for the tested scope. Backend correctness and three-format combined dispatch passed; isolated grouped latency was slower at both Inkling shapes, so the gate stays experimental/default OFF. The site stores the measured two-session timing comparison and a dated roadmap through the v0.4.5 owner gate. Inkling remains the only active target; four secondary models are queued.

The 30 November 2026 v0.3e update adds eight Inkling IQ performance cases at traced M=K=2304 dimensions, with n=1 controls and n=64 prefill for IQ1_S, IQ2_XXS, IQ2_XS and IQ2_S. They match the existing broadcast-input correctness fixture. The final `-j 10` catalogue build passed, all eight n=1/n=64 CPU fixture checks passed, and CPU perf mode selected all four n=1 entries; SYCL0 was skipped. CPU timings are not presented as XMX measurements. No GPU test or timing is reported. The new entry's slider shows the B580's prior joint-matrix availability mask `0x6f`; it is capability data, not performance. F16 shape comparison is pending readable live kernel monitoring.

The site is local and undeployed. Raw logs and the source archive remain in `Testing/`; the public-facing dataset contains summaries and relative evidence labels only. Follow `docs/PUBLISHING.md` for rebuild/check.

## Initial local visual check - 30 November 2026

The initial five-page render used Brave headless at 1280x1200 and 400x1000; its screenshots are retained locally in `Testing/validation/v03d3-site/`. A stale dense-test status in `site.js` was corrected after visual review. These screenshots cover the initial viewport only. Later current renders and slider keyboard checks are documented below. Full keyboard, screen-reader and accessibility review remain outstanding. Official brand assets were not supplied with the archived site, so provisional styling remains. No deployment occurred.

## v0.3e site check - 30 November 2026

After adding the XMX catalogue build entry, the bundled checker passed all five pages and 37 journal entries; generated data consistency and `node --check site.js` passed. Brave headless renders were captured at 1280x1700 and 400x1400 in `Testing/validation/v03e-site-preview-20261130/`. The desktop render shows the new entry, conceptual shape-availability slider and roadmap; the narrow render covers the page header and entry index, while the entry itself falls below that viewport. Keyboard operation of this new slider, screen-reader output, reduced-motion behavior and a full accessibility review were not checked. The site remains local and undeployed.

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

## v0.3f source preflight - 30 November 2026

The dated devlog now records the SYCL Graph compatibility source review. The current CMake cache compiles graph support, while prior Inkling logs keep runtime graph replay disabled. The entry's conceptual lookup explains source eligibility vetoes and is explicitly not measured Inkling behavior. Runtime graph eligibility, correctness, dispatch, timing and stability remain pending a readable live kernel monitor. The canonical evidence and next controlled comparison are documented in `docs/MASTER-ROADMAP.md` and `docs/VALIDATION.md`. The five-page site is local and undeployed.

The bundled checker passed all five pages and 38 journal entries; shared-data rebuild consistency and `node --check site.js` passed, and `git diff --check` is clean. A fresh Brave headless screenshot attempt hung before writing an image and was terminated; current visual rendering, interactive lookup operation, keyboard behavior, screen-reader output and full accessibility remain unverified. The browser stderr is retained in `Testing/validation/v03f-site-preview-20261130/`. No deployment occurred.

## v0.4 DSpark feasibility source review - 30 November 2026

The new entry records the documented Inkling 2 DSpark conversion/runtime path and the local model inventory. It labels the source capability separately from runtime verification: the target GGUF is present, but no HF checkpoint, `mtp.safetensors` or converted draft GGUF was found. An unconfirmed partial download is not treated as a model artifact. No conversion, download or runtime test occurred. The interactive lookup reports local artifact presence only; the names-and-sizes evidence is `Testing/logs/v04-dspark-local-inventory-20261130.txt`. Inkling remains the sole active target and the site remains private/undeployed.

`python3 build.py` completed from the site directory with `SITE_BUILD_EXIT=0` in `Testing/logs/v04-site-build-20261130-r3.log`. The bundled checker passed all five pages and 39 journal entries; generated-data consistency, JavaScript syntax and `git diff --check` passed. Visual rendering and interactive control behavior remain unverified because the preceding Brave headless attempt hung before producing a screenshot. No deployment occurred.

## First llama.cpp update - 3 December 2026

New devlog entry `upstream-sync-2026-12-03` (release build versus merged build speed lookup, model-target roadmap snapshot) and a new `stage` line. Older entries and snapshots are unchanged; the withdrawn v0.5.1-v0.5.5 plan stays in them as history. `python3 build.py` rebuilt `data.js`; the bundled checker passed all five pages and 48 journal entries. Brave headless rendered the devlog at 1400 and 420 pixels wide with the new entry first and its slider drawn; keyboard, theme and reduced-motion checks were not run.

## Gallery page - 4 December 2026

New sixth page `gallery.html` (script `gallery.js`, data `gallery-data.js`, files under `gallery/`), linked from every page's navigation; `check_site.py` now checks six pages. The data and files are written by `benches/oddly-bench/showcase/build_gallery.py`; do not edit `gallery-data.js` by hand. New devlog entry `oddly-bench-showcase-2026-12-04`, stage line and `updated` set to 2026-12-04. Checker passes six pages and 49 journal entries; `node --check gallery.js` passes. Brave headless (DevTools-driven, `shoot.mjs`) rendered gallery and devlog at 1280 and 400 wide with no console errors: `Testing/validation/oddly-bench-site-20261204/`. Not checked: keyboard use of the model filter, light theme, screen reader. Gallery pages run model-written code; before public deployment consider opening them in a sandboxed frame.

## Quick set and Mellum v0.5.1 - 4 December 2026

New devlog entries `oddly-bench-quickset-2026-12-04` and `v0-5-1-mellum-baseline`, milestone v0.5.1, Mellum 2.1 added to `models`, stage line and `updated` refreshed, written by `research-handover/scripts/v051-site-update.py` (safe to rerun). The roadmap snapshot marks Oddly bench as Deferred (the checker allows Complete, In progress, Planned, Blocked, Deferred). Checker passes 51 entries; devlog and home rendered in Brave headless at 1280 and 400 wide with no console errors (`Testing/validation/v051-site-20261204/`). Not checked: benchmark explorer with the new model, light theme, keyboard use.

## Mellum v0.5.3 - 4 December 2026

New devlog entry `v0-5-3-mellum-experts`, milestone v0.5.3 (In progress), a second Mellum run in `models`, stage line refreshed, written by `research-handover/scripts/v053-site-update.py` (safe to rerun). Checker passes 52 entries; devlog rendered at 1280 wide with no console errors (`Testing/validation/v053-site-20261204/`). Narrow width not re-rendered this time.

## Mellum v0.5.4 - 4 December 2026

New devlog entry `v0-5-4-mellum-long` (speed by conversation length lookup, roadmap snapshot), milestone v0.5.4, stage line refreshed, written by `research-handover/scripts/v054-site-update.py` (safe to rerun). Checker passes 53 entries; devlog rendered with `shoot.mjs` at 1280 and 400 wide with no console errors (`Testing/validation/v054-site-20261204/`). Not checked: the slider by keyboard, light theme.

## Mellum v0.5.6 - 7 December 2026

New devlog entry `v0-5-6-mellum-files` (files compared one measure at a time, roadmap snapshot with Sync 2 and the Strata comparison), milestone v0.5.6, a Q5_K_S run in Mellum's `models`, stage line and `updated` refreshed, written by `research-handover/scripts/v056-site-update.py` (safe to rerun). Checker passes 54 entries; devlog rendered with `shoot.mjs` at 1280 and 400 wide and 1280x3400 (the new chart) with no console errors (`Testing/validation/v056-site-20261207/`). Not checked: the slider by keyboard, light theme. Still missing from the site: devlog entries for v0.5.5 (settings sweep), the Mellum MTP draft test and the second llama.cpp update (6-7 December 2026).
