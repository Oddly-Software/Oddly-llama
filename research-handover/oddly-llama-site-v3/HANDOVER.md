## Local visual check - 30 November 2026

The five live pages were rendered with Brave headless at 1280x1200 and 400x1000; screenshots are retained locally in `Testing/validation/v03d3-site/`. A stale dense-test status in `site.js` was corrected after visual review. These screenshots cover the initial viewport only. Scripted Brave checks on a local copy passed theme switching, benchmark show/hide, journal search and status, and a journal slider; full keyboard and accessibility checks remain outstanding. Official brand assets were not supplied with the archived site, so provisional styling remains. No deployment occurred.

# Oddly Llama research handover - 30 November 2026

## Current snapshot

The private offline site is updated from the research handover and `latest-benchmarks.csv`. The v0.3d.3b correctness/regression/dispatch gate is complete: Q2-only backend cases pass 152/152, the MoE matrix passes 936/936, and the dense matrix passes 192/192. TF32 gate-on support reports 117 MUL_MAT_ID and 24 MUL_MAT cases supported. TF32 full-model traces with NVFP4 off show 96/192 grouped prefill operations with the Q2 gate off and 136/192 with it on. The 40 Q2_0 prefill operations switch to grouped-device; 96 IQ operations remain grouped, NVFP4 54 and MXFP4 2 fall back, and all 40 Q2_0 single-token operations remain MMVQ. These are dispatch results, not performance or utilisation. Performance/memory and full-model numerical gates remain pending. Source commit `5e204ec` is local on `main` and unpushed; the tested binary was built from equivalent baseline `5eaa988` plus the recorded diff. The separate privileged kernel monitor is pending; the earlier unprivileged journal access check was denied. No kernel-level stability evidence is claimed. The site remains private and undeployed.

The live benchmark explorer and report now include the v0.3d.2f and v0.3d.2f.1 TF32 NVFP4 studies. They remain separate: each condition has four independent sessions with three repetitions per workload. The slow ON run 8 in f and slow OFF sessions in f1 are retained. No study pooling is shown. The reported PP512/TG128 changes are f: -0.25% / -3.90%; f1: +4.99% / -3.18%. NVFP4 remains opt-in. These are measured throughput results, not evidence of Q2_0 performance.

The newest devlog roadmap follows `MASTER-ROADMAP.md`: Inkling remains the only active optimisation target through v0.4.5 and owner acceptance. Gemma-4-12B-it-qat, Gemma-4-12b-it-UD, Gemma4-26B-A4B and Qwen3.8-27B are listed individually as blocked/queued. Earlier dated roadmap snapshots and the 29 November animated report are preserved.

## Evidence and limitations

- The benchmark chart adds PP512 and TG128 means for f and f1 from the handover's recomputed summary. The report table includes each study's available workloads and session counts from `latest-benchmarks.csv`.
- The archive explorer retains the source archive and member provenance. Raw logs and source archives are not redistributed.
- The 150/192 grouped-prefill figure refers to measured NVFP4 dispatch coverage from the earlier representative trace. It is not throughput or utilisation. The Q2_0 figure of 40 additional operations is a projection from that trace, not measured dispatch.
- The numerical report retains the short-sequence limits, worst TF32 max-KL outlier, unresolved original graphics-driver crash and incomplete monitoring coverage. No broader quality or stability claim is made. The new grouped-device fixture passes are from a diagnostic build and do not establish full-model acceptance.
- Browser rendering, mobile layout, keyboard interaction and accessibility were not reviewed in this update.

## Build and check

From this directory, rebuild shared page data with `python3 build.py`. The bundled checker is run from the research handover directory as:

```sh
python3 scripts/check_site.py oddly-llama-site-v3 --rebuild
```

The checker validates the site data schema, generated snapshot and five-page navigation. It does not validate numerical evidence or browser rendering. There is no automatic workspace synchronisation or deployment. Keep the site private unless publication is explicitly approved.
