# Project handover — 4 December 2026 (AWST)

## RESUME HERE - next session (written 7 December 2026, about 09:30 AWST)

Mellum 2.1 v0.5.5 settings sweep: done 7 December 2026 (08:22-09:20 AWST). Owner decision: Mellum uses 1,024-token micro-batches (`-ub 1024`, batch stays at the default 2048); now in `benches/oddly-bench/models.json` and `research-handover/scripts/serve.sh`. Next: the MTP draft test (file downloaded, checksum matches), then v0.5.6-v0.5.9 as scoped in "Mellum 2.1 (v0.5)" below, then the Strata comparison. Still open for the owner: whether llm.asm is a second idea source in the Strata step.

v0.5.5 details (script `research-handover/scripts/v055-mellum-settings.sh` steps A-F, summary `v055-summary.py`; logs `Testing/logs/v055-mellum-settings-20261207/`, console log beside it; build `build-b580-sync-20261206`, Mellum recommended setting, F16 KV; all 43 runs exit 0 under the kernel monitor `Testing/logs/sync-20261206-kernel-monitor.log`, no reset line). The machine was restarted at about 08:12 before the sweep.
- Screen, one session per pair, r=3 (A, depth 0) and r=1 (B, 64K): batch size makes no difference, only micro-batch (ubatch) does. ub 256: PP512 1,970, PP4096 2,061 (-16 to -20%). ub 512: PP4096 about 2,445; ub 1024 about 2,575 (+5%); ub 2048 about 2,534 but 1,300 at 64K against 1,480 (-12%) and +660 MiB card. Card peak at 64K: ub 512 9,340, ub 1024 9,559, ub 2048 10,259 MiB.
- Threads (C, -t 1/2/3/4/6/12): no effect on PP512 (2,452-2,476) or TG128 (81-86, session noise); the card does all the work. Keep the default.
- The very first session after the restart (b2048/ub512, run as a script check) measured PP512 2,334 and TG128 79.0, below every later session of the same setting (about 2,467 and 82-88); treat it as a cold-start outlier.
- Confirm (D and F), ub 1024 against the default (b 2048, ub 512), alternating sessions, PP4096 reading after a given depth: depth 0 2,567.4 +/- 2.0 against 2,436.8 +/- 0.8 (+5.4%, n=4 each); 16K 2,246.6 / 2,098.1 (+7.1%, n=2); 32K 1,835.8 / 1,841.1 (-0.3%); 64K 1,457.6 / 1,477.5 (-1.3%, n=2). Every session followed its side. PP512 equal (2,467). Answer speed unchanged (TG128 82.4 +/- 0.9 against 84.6 +/- 2.8, the gap from one 88.5 default session; 64K 67.0 / 67.2).
- Accuracy (E), 8K KL against the v0.5.4 CPU-only reference `cpu-ref-c8k.kld`, ub 1024: mean KL 0.00232, max 0.34, RMS 1.35%, top 99.27%, PPL ratio 1.0010; the v0.5.4 ub 512 run gave 0.00232, 1.38%, 99.28%, 1.0009. Unchanged and within the `VALIDATION.md` limits.
- Live check: `serve.sh mellum` with `-ub 1024` answered a coding request correctly at 81.4 tokens/s; the oddly-bench checks pass. Small note: `serve.sh` passes `--port 8080` before the user's options, so a user `--port` works but prints a "specified multiple times" warning.
- The small fix from the morning list is done for new scripts: `v055-mellum-settings.sh` moves a half-written run to `interrupted-attempts/` before a rerun. Older scripts are unchanged.

## Earlier resume notes (written 7 December 2026, morning AWST)

Owner decision, 7 December 2026 (morning, after reading the overnight results): the second upstream update is accepted. The branch `upstream-sync-20261206` was committed (Q2_0 GET_ROWS fix for Ternary Bonsai, `research-handover/scripts/serve.sh`, `research-handover/scripts/baseline-new-models-20261206.sh`, the paper archive and the record changes), merged into `main` and pushed to `origin`.

Start the next session with Mellum 2.1 v0.5.5, the best-settings sweep (batch/ubatch and threads; KV type is settled as F16 with a 64K window), using the recommended setting (`GGML_SYCL_DYNAMIC_PRECISION=F16`, `GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F16`, `GGML_SYCL_MMID_SCHED=3`, `GGML_SYCL_Q5_0_GROUPED_GEMM=1`). Then the MTP draft test (file downloaded, checksum matches), then v0.5.6-v0.5.9 as scoped in "Mellum 2.1 (v0.5)" below. Use the new build: `BIN=$PROJECT_ROOT/build-b580-sync-20261206/bin` (it has the Q5_0 switch and the Q2_0 fix; `runtime-env.sh` still defaults to `build-b580-sync-20261203`, and moving that default stays a v0.5.9 decision). After Mellum: the Strata comparison, per `MASTER-ROADMAP.md`.

Owner decision, 7 December 2026 (morning): the top-agreement limit stays at 98%; lowering it to 89% is rejected and `VALIDATION.md` is unchanged. Still open for the owner: whether llm.asm is a second idea source in the Strata step. Small fix to do when convenient: the scripts should move a partial log aside before a rerun (the monitored-run wrapper refuses to overwrite). (Done in new scripts from v0.5.5 on.)

## Earlier resume notes (written 7 December 2026, about 01:00 AWST, results added 04:00)

Branch `upstream-sync-20261206` (second upstream update merged, not yet on `main` at the time). Uncommitted then: the Q2_0 GET_ROWS fix for Ternary Bonsai (`ggml/src/ggml-sycl/getrows.cpp`, `ggml-sycl.cpp`), `research-handover/scripts/serve.sh` (one launcher for every model), `research-handover/scripts/baseline-new-models-20261206.sh`, the paper archive and that day's record changes.

Overnight 6-7 December 2026: `Testing/scripts/sync-20261206-checks.sh` (update checks on Inkling and Mellum, new build `build-b580-sync-20261206` against `build-b580-v053`), then `research-handover/scripts/baseline-new-models-20261206.sh` (first look at LFM2.5, Ternary Bonsai, MiniCPM5). Earlier attempts left half-written logs that blocked reruns (the monitored-run wrapper refuses to overwrite a log); they are kept in `Testing/logs/sync-20261206/interrupted-attempts/`. Results, read 7 December 2026 04:00 AWST. Both scripts finished; every run that was meant to fit exited 0; no reset line in `Testing/logs/sync-20261206-kernel-monitor.log` (monitor live throughout).

Second upstream update (`Testing/logs/sync-20261206/`, new build `build-b580-sync-20261206` against `build-b580-v053`):
- Backend tests on SYCL0 all OK: FLASH_ATTN_EXT with indexed bias off and on, MUL_MAT, MUL_MAT_ID, GET_ROWS, SCALE, OUT_PROD.
- Dispatch: 2 graph splits for both models, as before.
- Accuracy on the new build, within all `VALIDATION.md` limits and matching earlier values: Inkling batched mean KL 0.004163, top 98.90%, RMS 2.07%, PPL ratio 1.0000; decode 0.007386, 98.63%, 2.26%, 0.9953. Mellum (recommended setting) batched 0.003300, 98.13%, 1.90%, 1.0020; decode 0.003311, 98.24%, 1.21%, 1.0058.
- Speed, eight alternating sessions per model (build0 = old, build1 = new): Inkling PP512 136.0 +/- 3.9 / 135.0 +/- 0.7, TG128 16.8 / 17.4, TG256 17.1 / 17.1; Mellum PP512 2,425.7 +/- 107.4 / 2,463.6 +/- 26.5, TG128 83.2 / 82.7, TG256 84.3 / 84.1. No real change either way.
- Soak, 52 passes of Mellum (PP512 and TG128 at depth 0 and 8,192): no failure, card memory flat at 8,579-8,581 MiB; speed range PP512 1,893-2,503, TG128 70-88 tokens/s, last pass among the fastest.
- Verdict: the update shows no regression. Merging `upstream-sync-20261206` into `main` and pushing is the owner's decision.

First look at the three new models (`Testing/logs/baseline-new-models-20261206/`, release profile unless noted; per-model `preflight-*.txt`):
- New backend tests all OK: GATED_DELTA_NET 98/98, SSM_CONV 75/75, GET_ROWS 236/236 (includes the new Q2_0 case), MUL_MAT 2720/2720, MUL_MAT_ID 1411/1411. All three models run with 2 graph splits (only the token lookup on the processor).
- LFM2.5 24B-A2B (UD-Q2_K_XL): PP512 951 at F32, 1,808 at F16 dynamic precision (+90%); TG128 78 / 76. Fits to 130,000 tokens (11,065 MiB F16 KV, 9,887 MiB Q8_0 KV); at 130K PP512 518, TG 45.5 (F16 KV). **Accuracy outside the limits:** batched mean KL 0.0149 / 0.0150 (limit 0.005), top agreement 95.8 / 95.6% (98%), RMS 3.09 / 3.06% (3%), PPL ratio 1.002 / 1.000; decode KL 0.0121 (limit 0.010), top 96.7%, PPL 1.0157 (over 1%).
- Ternary Bonsai 2.5 27B (Q2_0): loads and runs with the Q2_0 GET_ROWS fix. PP512 230, TG128 10.4 tokens/s (dense 27B; F16 makes no difference). Decode accuracy excellent: mean KL 0.000179, top 99.80%, RMS 0.36%, PPL 1.0017. **Batched KL crashed twice** with `UR_RESULT_ERROR_OUT_OF_RESOURCES` in `ggml_sycl_op_mul_mat_sycl` (llama-perplexity, c 512, b 512) although llama-bench PP512 runs; to investigate. Fit: F16 KV to 32,768 (10,625 MiB), Q8_0 KV to 65,536 (10,788 MiB); longer contexts fail to allocate (expected).
- MiniCPM5 15B-A2.5B (Q4_K_M): PP512 898 at F32, 2,388 at F16 (+166%); TG128 76-77. Fits F16 KV to 65,536 (11,268 MiB), Q8_0 KV to 131,072 (11,328 MiB). **Accuracy outside the limits:** batched mean KL 0.0134 / 0.0135, top 96.6 / 96.4%, RMS 3.52 / 3.54%, PPL ratio 0.992 / 0.991; decode KL 0.0099 (just inside 0.010), top 96.7%, PPL 0.993.
- The LFM and MiniCPM5 misses occur at F32 precision and in decode too, so they are not caused by the F16 setting; each model's target must find the cause before any tuning (compare per-operation against the processor). The F16 speed figures have no accuracy check yet. Ubatch-1 decode checks used 2 chunks (wide intervals).

A one-time 04:00 check read these results. Open small fix: the wrapper's refusal to overwrite should be handled by the scripts (move a partial log aside before a rerun); do not edit a script while it is running.

Owner decisions, 7 December 2026 (early morning): (1) arXiv research review done (Claude Doc "Oddly Llama: arXiv research review (Dec 2026)", https://claude.ai/artifact/CjD9TVt2KY7i18kW7UJ2E9); 40 papers plus Strata's paper archived in `research-handover/references/papers-20261207/` with an index. (2) After Mellum comes a comparison with the Strata engine's Intel Arc build on the B580, then the research ideas, then Gemma 4 12B, Gemma 4 26B-A4B, Qwen 3.8 27B, then LFM2.5, Bonsai and MiniCPM5; details in `MASTER-ROADMAP.md` ("Updated order", "Strata comparison", "Ideas to build"). (3) Strata goes into a separate folder, built with the existing oneAPI, without Docker or system changes; ask before Docker. (4) Fair test: same file, `VALIDATION.md` limits, alternating timing. (5) Borrowed ideas are rewritten in our own code, credited, off by default until tested and reviewed; the owner has all code reviewed by humans and non-Anthropic AI agents. (6) Work within 15 GB main memory, no upgrade. (7) Qwen 4 35B-A3B UD-IQ2_M and UD-IQ1_M download approved; downloading to `/mnt/Data/Projects/Models/Qwen4-35B-A3B/` (`download.sh`, `download.log`, checksums from Hugging Face in `checksums.sha256`; part 2 of both files is the same 11.5 GB lookup table, downloaded once and hard-linked). (8) Report the Strata comparison as a Claude Doc plus a research site entry. (9) A third paper search added 16 papers (56 in total in the archive); three new roadmap items accepted: size-aware matrix tuning right after the Strata comparison, faster chat follow-ups for linear-memory models, and extra code safety checks as a standing rule. (10) Open, not decided: the owner raised lowering the top-agreement limit to 89% and then set the follow-up questions aside; the limits in `VALIDATION.md` are unchanged (98% top agreement) until the owner decides.

## Earlier resume notes (written 4 December 2026, about 10:00 AWST)

Mellum 2.1 (v0.5): steps v0.5.1, v0.5.3 and v0.5.4 are done; v0.5.2 needed no fixes. Start the next session with v0.5.5, the best-settings sweep (batch/ubatch, threads; KV type is settled), then the MTP draft test (file downloaded, checksum matches), then v0.5.6-v0.5.9 as scoped below. Mellum runs need `BIN=$PROJECT_ROOT/build-b580-v053/bin` (see the decisions below).

Mellum v0.5.4 long conversations, 4 December 2026 (08:06-09:41 AWST; script `research-handover/scripts/v054-mellum-long.sh`, steps A-G, compare runner `v054-long-compare.py`, summary `v054-summary.py`; logs `Testing/logs/v054-mellum-long-20261204/`, console log there; build `build-b580-v053`, Mellum recommended setting including the Q5_0 switch; never `--swa-full`). All runs exit 0 under the kernel monitor, no reset line.
- Owner decision, 4 December 2026 (start of session): long-text accuracy is checked by a 64K compare: the card and a processor-only llama-server each read the first 65,000 tokens of a fixed code corpus and write 100 greedy tokens with top-5 probabilities. `llama-perplexity` cannot run at 64K here: it keeps n_ctx x vocab floats (about 25 GB) in main memory. Corpus: `Testing/validation/v054-long/corpus.txt`, the sorted `src/*.cpp` files of commit ad461d1c1 cut to 600,000 bytes (211,747 tokens), sha256 in `corpus.sha256`.
- Fit (llama-bench -p 512 -n 32, one session per depth): card peak 8,241 / 8,642 / 8,870 / 9,318 / 10,194 MiB at depth 0 / 16K / 32K / 64K / 130,528 with F16 KV; Q8_0 KV 8,425 / 8,559 / 8,695 / 8,965 / 9,425 MiB. PP512 F16 2,458 / 1,819 / 1,866 / 1,550 / 1,175, TG32 78.8 / 75.5 / 73.0 / 65.3 / 49.8; Q8_0 PP512 2,212 / 1,803 / 1,842 / 1,524 / 1,131, TG32 73.5 / 69.7 / 69.9 / 64.4 / 52.5 tokens/s. llama-bench host anonymous memory grows with depth (2.1 GB at 128K F16, 1.3 GB Q8_0), as with Inkling; not investigated.
- 64K, eight alternating sessions (order f16,q8,q8,f16,q8,f16,f16,q8, -d 65536 -r 2): PP512 F16 1,559.1 +/- 2.9, Q8_0 1,525.4 +/- 3.1 (-2.2%, every Q8_0 session lower); TG128 67.2 +/- 0.9 against 67.9 +/- 1.0 (overlapping).
- Accuracy against CPU-only references, all within the `VALIDATION.md` limits: short batched Q8_0 KV mean KL 0.0033 / 0.0033 (two runs), top 98.21%, PPL ratio 0.9992 / 0.9995 (same-day F16 control 0.0034, 98.08%); 8K (new reference `cpu-ref-c8k.kld`, code corpus, 2 chunks) F16 0.0023, top 99.28%, PPL 1.0009; Q8_0 0.0024, 99.33%, 1.0006. Decode: the two-chunk check gave Q8_0 PPL ratio 1.0136 +/- 0.0088 (over the 1% limit, within its own uncertainty), so step G repeated decode over all nine chunks with a new reference (`cpu-ref-ub1-all.kld`): F16 mean KL 0.0044, max 0.44, RMS 2.16%, top 98.43%, PPL 1.0024; Q8_0 0.0046, max 0.61, RMS 2.17%, top 98.13%, PPL 1.0058.
- 64K compare (processor run 56 minutes, 19.8 tokens/s reading): the card with F16 KV matched the processor's first 21 of 100 tokens, with Q8_0 KV the first 31; top-token probability differed by 0.018 / 0.014 on average (max 0.09 / 0.11) before that. Both splits are a choice between two field names in a list of `.clear()` lines (processor idx 0.52 / pos 0.47 at token 21; id 0.69 / pos 0.31 at token 31, where the card gave pos 0.53 / id 0.47). All texts are valid continuations. 128K on the card (130,000-token prompt, no processor reference): F16 10,048 MiB peak, 1,544 tokens/s reading, 48.8 answering; Q8_0 9,403 MiB, 1,514, 51.5; both texts coherent and nearly identical.
- Owner decisions, 4 December 2026 (after the results): Mellum's recommended setting uses F16 conversation memory (KV) and a 64K window; 128K stays documented as possible, not default; Q8_0 KV is documented as the fallback when the card is tight. `benches/oddly-bench/models.json` now starts Mellum with `-c 65536`.
- Not done: alternating-session timing at depths other than 64K; a processor-only compare at 128K; any long-memory recall test (part of the paused Oddly bench).

Owner decisions, 4 December 2026 (late morning, before v0.5.4): (1) Mellum's recommended setting is `GGML_SYCL_DYNAMIC_PRECISION=F16`, `GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F16`, `GGML_SYCL_MMID_SCHED=3` (+70% prompt reading); Inkling keeps its F32 release profile. (2) The Q5_0 grouped switch `GGML_SYCL_Q5_0_GROUPED_GEMM=1` is accepted for Mellum (+8% more) although top-token agreement measured 97.996-98.21% over six batched runs against the 98% limit; the owner accepted that miss for this switch. The switch stays off by default in the code. (3) Stop for the day after pushing. These settings are in `benches/oddly-bench/models.json` (`env` of `mellum-2.1`), which `oddly_server.start` now passes to llama-server (checks pass; not yet exercised with a live server). The Q5_0 switch needs binaries from commit 330dafb5d or later: `build-b580-v053` has them, while `runtime-env.sh` still points `BIN` at `build-b580-sync-20261203`, so set `BIN=$PROJECT_ROOT/build-b580-v053/bin` for Mellum runs (decide whether to move the default `BIN` when Inkling has been fully re-checked on the new build, v0.5.9). There is no Mellum release document yet; `RELEASE-CANDIDATE.md` still describes Inkling v0.4.5.

## Earlier resume notes (written 4 December 2026, about 03:50 AWST)

Owner decision, 4 December 2026 (about 03:50 AWST): leave the other benchmarks for now, return to the original testing method (accuracy against the processor-only reference with the `VALIDATION.md` limits, plus alternating on/off timing) and move to the next model: Mellum 2.1 (v0.5) resumes at v0.5.1, the baseline (section "Mellum 2.1 (v0.5)" below). The rest of Oddly bench (private agent tasks, Aider Polyglot subset, instruction following, long-memory check, overnight full set) is paused, not dropped. Also open, until the owner raises it: workshop our own easy-to-hard set of quick-set prompts with the owner ("the suggested doesn't work for me" about the agent's first draft of 11 home-written tasks).

Quick set, built 4 December 2026 (`benches/oddly-bench/quickset/`, README there). Owner decisions that morning: coding problems only (no accuracy/speed, instruction or showcase parts), from a well-known public set for now, public in the repository, one request per problem through llama-server, each run compared with the model's last accepted run; Python only, easy-to-hard ladder, Inkling thinking effort 0.1. Set: LiveCodeBench `code_generation_lite` newest part (`test6.jsonl`, 175 AtCoder and LeetCode problems, January-April 2025, 134 MB, download approved, stored in `Testing/oddly-bench/datasets/livecodebench/`, sha256 in `quickset.json`); 11 problems picked by fixed seed 20261204 (4 easy, 4 medium, 3 hard). LiveCodeBench's prompt wording and marking rules (MIT); programs run without network, 4 GB memory cap. 13 checks pass, including hand-written correct answers for 5 problems against the real hidden tests. The showcase runner now shares `benches/oddly-bench/oddly_server.py`; its 9 checks still pass.

First Inkling quick-set run (`Testing/oddly-bench/quickset/inkling-2-mini/20261204-first/`, 03:06-03:46, max 6,144 tokens per answer): 6/11 solved (easy 4/4, medium 2/4, hard 0/3), 39.5 minutes, 17.39 tokens/s answers, 104.9 tokens/s reading, VRAM peak 10,483 MiB, no reset line. Five problems hit the 6,144-token limit while still thinking (about 6 minutes each, no code written). Over the 20-30 minute target; the owner was offered a 4,000-token limit (about 28 minutes), keeping 40 minutes, 9 problems, or a 16,000-token limit, and chose to pause the benchmarks instead. Not accepted as a baseline (`baselines/` is empty). When the quick set is picked up again, settle the time fit first.

Mellum v0.5.1 baseline, done 4 December 2026 (04:00-04:07 AWST; script `research-handover/scripts/v051-mellum-baseline.sh`, logs `Testing/logs/v051-mellum-baseline-20261204/`, build `build-b580-sync-20261203`, release profile, no Mellum-specific change; all 12 runs exit 0 under the kernel monitor, no reset line):
- Dispatch (`GGML_SCHED_DEBUG=2`, PP512 and decode): 1,379 of 1,381 graph operations on SYCL0, 2 splits; only the two token-embedding GET_ROWS run on the CPU (normal). All 28 FLASH_ATTN_EXT on SYCL0, sliding-window layers included (n_swa 1024).
- Expert route (`GGML_SYCL_TRACE_MMID=1`): decode uses `mmvq-reorder` (Q4_K, Q8_0) and `mmvq` (Q5_0); batched prompt reading uses `per-expert-prefill` for every expert type (Q4_K gate/up, Q5_0, Q8_0 down): no grouped route. This is the v0.5.3 target.
- No NaN or infinity in any run; the F16 overflow reported upstream (#30579) does not appear here.
- Accuracy against new CPU-only references (`cpu-ref-b512.kld` 9 chunks, `cpu-ref-ub1.kld` 2 chunks): batched mean KL 0.003099 / 0.003337 (two runs), max 0.235 / 0.236, RMS dp 1.77 / 1.90%, top agreement 98.21 / 98.13%, PPL ratio 1.0037 / 1.0043; decode mean KL 0.003311, max 0.084, RMS dp 1.21%, top 98.24%, PPL ratio 1.0058. All within the `VALIDATION.md` limits; top agreement has the least headroom.
- Speed, four identical sessions (-r 3, F16 KV, b/ub 512): PP128 638.7 +/- 5.6, PP256 981.9 +/- 10.8, PP512 1369.9 +/- 7.9, PP1024 1387.2 +/- 7.3, TG128 86.0 +/- 2.0, TG256 85.9 +/- 1.0 tokens/s. VRAM peak 8.7 GB timing, 9.2 GB perplexity.
- v0.5.2 (fixes): nothing found to fix. Next: v0.5.3, a grouped Q4_K (and Q5_0/Q8_0) expert route for prompt reading, with Inkling re-checked for regressions. The MTP draft download (about 1.8 GB) is still an owner decision.

Mellum v0.5.3 expert speed-up, 4 December 2026 (morning; owner chose step 3 next and approved the MTP draft download and the push). All runs exit 0 under the kernel monitor, no reset line.
- Finding: the grouped expert GEMM already covers Q4_K and Q8_0 but is gated off at F32 dynamic precision, which the release profile sets. Q5_0 (the expert-down projection in 14 of 28 layers, 28 calls per PP512) had no grouped support.
- v0.5.3a screen (`research-handover/scripts/v053a-mellum-precision-screen.sh`, `Testing/logs/v053a-mellum-precision-20261204/`, one session each): PP512 F32 1377, TF32 1156 (bounded schedule) / 1141 (unbounded), BF16 2297, F16 2317; TG128 unchanged (81.5-86.7); batched KL 0.0032-0.0034 for all, top agreement 98.04-98.30%. TF32 is slower and is dropped.
- v0.5.3b confirmation (`v053b-mellum-f16-confirm.sh`, `Testing/logs/v053b-mellum-f16-20261204/`), eight sessions order 0,1,1,0,1,0,0,1, 0 = release profile (F32, `GGML_SYCL_MMID_SCHED=1`), 1 = `GGML_SYCL_DYNAMIC_PRECISION=F16` + `GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F16` + `GGML_SYCL_MMID_SCHED=3`: PP512 1359.5 +/- 26.4 -> 2308.7 +/- 13.4 (+69.8%), PP1024 +68.9%, PP4096 1362.3 -> 2291.2 (+68.2%), every F16 session above every F32 session; TG128 82.8 -> 85.9 and TG256 84.7 -> 84.3 (overlapping, no real change). Batched KL at F16 0.0033 (two runs, top 98.17 / 98.30%); decode KL identical to F32 (0.003311), as decode does not use the grouped path. Bounded schedule at F16, one session: PP512 2243 (unbounded about 3% faster; not isolated with alternating sessions).
- v0.5.3c new switch `GGML_SYCL_Q5_0_GROUPED_GEMM` (off by default; code in `ggml/src/ggml-sycl/fused-gemm.cpp`, `fused-gemm.hpp`, `common.hpp`; Mellum-shaped MUL_MAT_ID cases for Q4_K, Q5_0 and Q8_0 added to `tests/test-backend-ops.cpp`). Build `build-b580-v053` (same CMake settings as `build-b580-sync-20261203`; the server web-UI download failed during the build, which only affects the built-in chat page). First attempt: the new tests caught NaN on every grouped Q5_0 case (the 5-bit value was computed unsigned, so subtracting 16 wrapped); fixed by making it signed before subtracting; failed attempt and debug runs kept in `Testing/logs/v053c-mellum-q5_0-20261204-attempt1-nan/`. Rerun (`v053c-mellum-q5_0-grouped.sh`, `Testing/logs/v053c-mellum-q5_0-20261204/`): MUL_MAT_ID 1406/1406 at F32, at F16 switch off and at F16 switch on; MUL_MAT 2691/2691 at F16 switch on; full-model trace shows all 28 Q5_0 calls on `grouped-device`. Eight sessions at F16 + unbounded, switch off/on: PP512 2238.3 +/- 38.8 -> 2422.9 +/- 82.3 (+8.2%), PP1024 +8.7%, PP4096 +7.6%, every on session above every off session; TG128 81.2 -> 81.0, TG256 82.2 -> 80.0 (overlapping). Accuracy, six batched runs each at F16: switch off top agreement 98.17-98.34%, mean KL 0.0032-0.0033; switch on top agreement 97.996-98.21% (three of six at 97.996%, just under the 98% limit, about one predicted token in 2,300), mean KL 0.0033-0.0034, PPL ratio 1.0018-1.0027. Decode unchanged. Disposition: the switch stays experimental and off; it does not meet the top-agreement limit in every run.
- Inkling on `build-b580-v053` with its release profile: batched KL 0.004317, top 98.78%, PPL ratio 1.0000; PP512 142.5, TG128 17.96 tokens/s (one session; the sync build measured 138 / 17.6). No sign of a change.
- Open for the owner: whether Mellum's recommended setting becomes F16 + unbounded schedule (a profile choice only; no code change; only the owner promotes settings), and what to do with the Q5_0 switch. The MTP draft (`/mnt/Data/Projects/Models/JetBrains/mtp-Mellum2.1-12B-A2.5B-Instruct-BF16.gguf`, 1,766,608,480 bytes, sha256 `1077027a...88172ed`, matches Hugging Face) is downloaded and not yet tested.

Research site: devlog entries `oddly-bench-quickset-2026-12-04` and `v0-5-1-mellum-baseline`, milestone v0.5.1, Mellum in the model list (`research-handover/scripts/v051-site-update.py`); checker passes 51 entries; devlog and home rendered at 1280 and 400 wide with no console errors (`Testing/validation/v051-site-20261204/`).

## Earlier resume notes (written 4 December 2026, early morning AWST)

Oddly bench, step 1 (showcase) is built and has run on Inkling 2 Mini; results are in the research site Gallery (`research-handover/oddly-llama-site-v3/gallery.html`). Owner decisions, 4 December 2026: skip rating the pages for now (rate later when more models can be compared); re-run only the lighthouse with 64k context and up to 64,000 tokens (`--ctx 65536 --max-tokens 64000`, run folder `20261204-lighthouse-64k`), keeping the cut-off run on record. Next: build the quick set (20-30 minutes, for each tweak), then the private agent tasks. Mellum 2.1 (v0.5) stays paused until the suite is built.

Owner decisions, 3 December 2026 (late evening): private tasks live on this computer only, outside the repository and Gitea (no backup unless the owner adds one); showcase runs are one request, one page (llama-server, not OpenCode); the gallery is a page in the research site until the Oddly Software web server exists; one run per prompt for now; Inkling showcase runs use thinking effort 0.1 (`chat_template_kwargs.reasoning_effort`, the template's "minimal" level; default 0.9). The Gitea repository needed a sign-in to view on 3 December 2026 (private).

What exists (`benches/oddly-bench/`, README there): `models.json` (Inkling, Mellum), `showcase/prompts/` (Bob's six word for word with credit, fireworks = text after his `---` line; plus pelican SVG, spinning heptagon balls, Snake), `showcase.json` (one fixed closing line asks for a single HTML file or SVG), `run_showcase.py` (llama-server under `research-handover/scripts/v04-monitored-run.py`, seed 1, max 28,000 tokens, 32k context), `shoot_showcase.py` + `shoot.mjs` (headless Brave over the DevTools protocol, screenshots at 2 s and 8 s, console errors; Brave's `--screenshot` flag hangs on this machine), `build_gallery.py` (copies pages and screenshots into the site `gallery/` and writes `gallery-data.js`), `test_showcase.py` (9 checks, pass). The site checker now covers six pages including `gallery.html`.

Inkling results (`Testing/oddly-bench/showcase/inkling-2-mini/20261203-effort01/`, run 21:45-00:04, 9/9 requests, no GPU reset, VRAM peak 10,541 MiB, about 13.5 tokens/s): fireworks works (8.6 min), falling sand loads its controls (9.4 min, needs painting to show), lighthouse cut off at 28,000 tokens after 40k characters of thinking (34.8 min, blank), Navier-Stokes WebGL program error (21.7 min, blank), Glowing Tide shows title and grain over near-black, no errors (18.6 min), Corvette kiosk works with UI, boxy pink car (30.8 min), pelican good (3.0 min), spinning balls and Snake stop on JavaScript syntax errors (6.5 and 5.2 min). Smoke runs: effort 0.9 pelican 17.9 min / 16,162 tokens (`smoke-20261203/`), effort 0.1 pelican 2.8 min / 2,213 tokens (`smoke-effort01-20261203/`). Not checked: the Navier-Stokes error and the dark Glowing Tide in a normal (non-headless) browser; interactive pages were not played. Speed caveat: leftover headless Brave processes from the screenshot tool (its stop step only ended the launcher script) ran on the processor from about 20:45 on 3 December until 02:24 on 4 December, so this run's times are about 15-17% slow (13.5 tokens/s against 16.1-16.2 without them); the pages are unaffected because the seed is fixed. Fixed in shoot.mjs (stops the whole process group). Lighthouse re-run (owner decision), 4 December 2026, 64k context, max 64,000 tokens (`20261204-lighthouse-64k/`): finished in 21.9 min, 22,489 tokens, 17.3 tokens/s, VRAM peak 11,571 MiB, no reset; the page is complete but stops at start-up on a JavaScript error (reading a property of null), so only its timeline bar draws.

## Earlier resume notes (written 3 December 2026, evening AWST)

State: Phase 1 (Inkling) is closed. The owner accepted v0.4.5 on 3 December 2026 (evening AWST). Before accepting, the owner was offered a 30-45 minute real-use check (start `llama-server` with the release command in `RELEASE-CANDIDATE.md`, hold several chats including a long one, watch VRAM/RSS and the kernel log in one long-running process) and declined it; it is recorded as untested. Offer it again if a later change touches the server path or memory.

Next: build the whole Oddly Llama model benchmark suite (section "Model quality benchmark" below). Owner decision, 3 December 2026, late evening AWST: the whole suite comes before any further Mellum work, not only the showcase and quick set. Nothing of the suite exists yet (no prompts, scripts, results or gallery; the `showcase` files under `Testing/validation/` are the old research site). Start with its build order: Bob's six showcase prompts plus the extra visual prompts on Inkling 2 Mini and the gallery page, then the quick set, then the private agent tasks (drafted in easy-to-hard ladders, each approved by the owner from a plain summary), the Aider Polyglot subset, instruction following, the long-memory check and the overnight full set. Open question to ask before writing private tasks: if the Gitea repository is public, the private tasks need a separate private home. Mellum 2.1 (v0.5) is paused with its scope agreed (section "Mellum 2.1 (v0.5)" below); resume at v0.5.1, the baseline, once the suite is built, and use the suite for v0.5.6 and v0.5.7. The first upstream update is done (see "First upstream update" below). The Gemma notes below still apply when its target comes up. Local files in `/mnt/Data/Projects/Models/Gemma-4-12B-it-qat/`: `gemma-4-12B-it-qat-UD-Q4_K_XL.gguf` (6.7 GB), mmproj BF16/F16/F32, MTP draft `mtp-gemma-4-12B-it.gguf` (+Q4_0), and a README. Start each target by agreeing its scope with the owner (plain-language questions), then a baseline: load, dispatch trace, PP512/TG128 and a CPU-only KL reference, using the Inkling method in `VALIDATION.md`.

v0.4.5 open-items results (`Testing/logs/v045-open-items-20261203/`, summary `open-items-summary.json`; all 14 runs exit 0, no reset line, monitor live):
- Precisions against the CPU-only reference, batched c512 all chunks: mean KL TF32 0.00402, BF16 0.00459, F16 0.00445 (F32 0.00424); RMS dp 2.05 / 2.16 / 2.18% (F32 2.09%); top agreement 98.63 / 98.39 / 98.51%. Decode ub1 2 chunks is bit-identical for F32/TF32/BF16/F16 (mean KL 0.00739, RMS dp 2.26%): dynamic precision only affects batched GEMM.
- Timing, 8 sessions order 0,1,1,0,1,0,0,1, r=2, indexed bias off/on: PP512 105.48 +/- 2.09 / 140.48 +/- 1.45 (+33.2%), TG128 13.24 +/- 0.17 / 16.15 +/- 0.35 (+22.0%), TG256 12.85 +/- 0.09 / 16.14 +/- 0.25 (+25.6%). Every on session beat every off session.
- Owner decisions (3 December 2026), accuracy limits against an independent CPU-only reference: mean KL <= 0.005 batched and <= 0.010 decode; RMS probability difference <= 3% (was 2%; every GPU path, old included, measured 2.05-2.60% against CPU); top agreement >= 98% and |relative PPL change| <= 1% unchanged. Recorded in `VALIDATION.md`, `INKLING-ACCEPTANCE.md` and `RELEASE-CANDIDATE.md`. The owner is not a programmer: explain limits in plain words (they asked for this).
- The first open-items attempt (stopped by the owner) is in `Testing/logs/v045-open-items-20261203-aborted/` with its console log; no result.

Push: done; `main` is pushed to `origin` (https://git.oddsoul.net/Oddly_Software/Oddly-llama.git). Push new commits with `git push origin main`, which `.claude/settings.local.json` allows in both `Oddly llama/` and `llama-master/` (force pushes denied). Never force push.

Environment notes: build tree `build-b580-v04` (configured for the current folder name); `source research-handover/runtime-env.sh` sets the release profile. DSpark draft at `/mnt/Data/Projects/Models/Inkling/Inkling-2-Mini-DSpark-bf16.gguf`; HF checkpoint at `/mnt/Data/Projects/Models/Inkling/Inkling-2-Mini-hf/` (about 20 GB, can be deleted once no further conversion is needed). Converter venv `llama-master/.venv`. Use `tee -a` for the kernel monitor so a restart does not overwrite the log. When killing processes, do not use `pkill -f`/`pgrep -f` with a pattern that also matches the calling shell.

## Mellum 2.1 (v0.5) - scope agreed 3 December 2026, late evening AWST

Owner decisions (3 December 2026, three question rounds). Mellum 2.1 12B-A2.5B Instruct is target 2 and takes version v0.5; status In progress. File: `/mnt/Data/Projects/Models/JetBrains/Mellum2.1-12B-A2.5B-Instruct-Q4_K_M.gguf` (8.07 GB), architecture `mellum`, supported by this copy.

- Goal: a complete model probe for baseline metrics first, then speed up reading (prompt processing) and answers (generation), then long conversations, plus other goals that fit the roadmap.
- Steps, each measured before the next, with a report to the owner after every step:
  1. v0.5.1 full baseline: load, dispatch trace (which operations run on SYCL0, graph splits), PP512/TG128, CPU-only KL reference with the Inkling method in `VALIDATION.md`. Check for NaN or infinity on the F16 paths (llama.cpp issue #30579 reports NaN on Apple GPUs from layer-27 values exceeding the F16 range) and that sliding-window attention runs on the card.
  2. v0.5.2 fixes for whatever the baseline finds.
  3. v0.5.3 speed-tuning the Q4_K expert paths (shared code: Inkling must not regress).
  4. v0.5.4 long conversations: 64K is the everyday target, 128K measured and documented as possible but not default; F16 and 8-bit conversation memory (KV cache). Do not use `--swa-full`.
  5. v0.5.5 best-settings sweep (batch/ubatch, threads, KV type) to choose Mellum's recommended setup from measurements.
  6. v0.5.6 higher-quality file comparison (about 9-10 GB, for example Q5_K_M or Q6_K): speed, memory and answer quality. The download needs the owner's approval first.
  7. v0.5.7 real coding test: some of Bob's showcase prompts and a small coding job through OpenCode on Mellum (overlaps the model quality benchmark plan).
  8. v0.5.8 real-use server check: `llama-server` for 30-45 minutes with a long chat, watching VRAM/RSS and the kernel log.
  9. v0.5.9 re-check Inkling (accuracy and speed) after the shared kernel changes, then owner acceptance.
- Accuracy: the same limits as Inkling (`VALIDATION.md`): mean KL <= 0.005 batched and <= 0.010 decode, RMS probability difference <= 3%, top agreement >= 98%, |relative PPL change| <= 1%, against a CPU-only reference.
- Speed add-on (MTP / NextN draft): this copy's `src/models/mellum.cpp` supports an MTP block, but our file has none. Look up whether JetBrains publishes one and its size, and bring it to the owner; no download without approval.
- Web lookup, 3 December 2026 (desk research, nothing downloaded; sizes approximate):
  - MTP: the original checkpoint has no MTP weights. JetBrains publishes a standalone draft `mtp-Mellum2.1-12B-A2.5B-Instruct-BF16.gguf` (about 1.8 GB) in `JetBrains/Mellum2.1-12B-A2.5B-Instruct-GGUF`, plus combined model+MTP files in its `mtp/` folder (Q4_K_M 8.38 GB). Run with `--spec-type draft-mtp --spec-draft-n-max 1`. Owner decision pending.
  - Higher-quality files: JetBrains Q6_K 10.9 GB, Q8_0 12.9 GB (too big with the desktop), MXFP4_MOE 7.0 GB; no Q5_K_M from JetBrains. bartowski (imatrix) has Q5_K_M 9.97 GB and Q6_K 11.45 GB. JetBrains' KL against BF16 (Wikitext-2, c512): Q8_0 0.010, Q6_K 0.022, Q4_K_M 0.100, MXFP4_MOE 0.166 (their figures). Our Q4_K_M differs noticeably from full precision, so a better file may matter more than usual.
  - F16 overflow: llama.cpp issue #30579 (NaN on Metal, last-layer expert-down input about 2.9e5 against the F16 limit 65504) was fixed by PR #30584 (16 October 2026, higher precision for that step). This copy has the related handling (`llm_arch_mmid_down_bf16` and `TAG_MOE_AMAX_SCALE` for `LLM_ARCH_MELLUM` in `src/llama-arch.cpp`). Upstream reports the CUDA version of that step falling back to the processor and slowing down; v0.5.1 must check where it runs on SYCL.
- Recommended sampling from the JetBrains card: `--temp 0.6 --top-p 0.95 --top-k 20` (see `MODEL-CANDIDATES.md`).

## First upstream update - 3 December 2026, late evening AWST

Done and accepted by the owner. 130 llama.cpp commits (`786da85` to `c1d374661`) merged on branch `upstream-sync-20261203`, then into `main`. Histories are now linked, so later updates are a plain `git merge upstream/master`. Conflicts and resolutions are in the `UPSTREAM-SYNC.md` table. The one with lasting effect: upstream's bias API cleanup (`aa631e031`) added a dense flash attention bias; SYCL now accepts only the indexed bias, and only with `GGML_SYCL_FA_INDEXED_BIAS=1`, and our kernels use `ggml_flash_attn_ext_has_bias` / `ggml_flash_attn_ext_bias_is_indexed` instead of the deprecated `ggml_flash_attn_ext_has_indexed_bias`.

Checks (`Testing/scripts/sync-20261203-checks.sh`, logs `Testing/logs/sync-20261203/`, all runs exit 0 under the kernel monitor, no reset line): FLASH_ATTN_EXT 4428/4428 off and 4462/4462 on, MUL_MAT 2691/2691, MUL_MAT_ID 1397/1397, GET_ROWS 228/228, SCALE 6/6; 336/336 attention operations on SYCL0, 2 splits; decode KL against the CPU-only reference unchanged (mean 0.00739, top 98.63%); batched mean KL 0.00454 / 0.00446 (two runs) versus the release build re-run the same day 0.00408 / 0.00428, all within 0.005; max KL varies between identical runs (release build 0.138 to 0.284), so compare means, not single maxima. Timing, eight sessions release/merged order 0,1,1,0,1,0,0,1: PP512 137.95 / 138.48, TG128 16.46 / 17.63 (+7.1%), TG256 16.34 / 17.17 (+5.1%); every merged TG session beat every release session. Soak 15 minutes, 9/9 passes. Not isolated: which upstream change moved batched KL, and which made generation faster. The owner was told batched accuracy has less headroom and accepted.

Build: `runtime-env.sh` now points `BIN` at `build-b580-sync-20261203` (same configuration as `build-b580-v04`). `build-b580-v04` is kept as the v0.4.5 release build for comparison. `RELEASE-CANDIDATE.md` still describes v0.4.5 as measured on that build. The research site has a devlog entry `upstream-sync-2026-12-03` with the current model-target roadmap, which closes the open item about the site roadmap showing v0.5.1-v0.5.5.

## Model quality benchmark - plan agreed 3 December 2026, late evening AWST

Not started; a separate workstream from the model targets. Owner decisions (3 December 2026, three question rounds):

- Background: Unbiased Bob's Bob-Bench Wide (86 agentic coding tasks) is private by design ("held out private, not in the training data"). Only task names, per-task grades and run settings are public (`https://unbiasedbob.com/bbw/unbiasedstrata-r2-audit.html`). His GitHub repo `robertkarl/Unbiased-Bob` holds setup files only (the `12gb-vram-config` folder is a llama-server + Pi setup for Qwen 3.5 9B Q4_K_M on 12 GB). His harness holds hardware, llama.cpp version, timeouts and system prompts constant and changes only the model and context/KV settings; tasks have a 900 s budget and timeout deductions.
- Purpose: both a private task set (honest scores, ranking models) and a public showcase gallery.
- Contents: Bob's six showcase prompts word for word with credit (fireworks, falling sand by "luke", lighthouse cutaway idea by @loktar00, Navier-Stokes idea by @aijoey, Glowing Tide beach, 1984 Corvette kiosk; source `https://unbiasedbob.com/showcase/<name>-prompt.txt`; the beach and Corvette prompts load three.js from a CDN, allowed for the viewer), plus extra vibe prompts (pelican on a bicycle SVG, bouncing balls in a spinning shape, Snake); small auto-checked coding tasks; agent tasks in a sealed folder; honesty traps (impossible / do-nothing tasks); a 30-50 exercise subset of Aider Polyglot; IFEval-style instruction following; a RULER-style long-memory check at our real context sizes. The existing KL/perplexity checks stay as they are.
- Private tasks: the agent drafts them in ladders (easy to hard) with checking scripts; the owner approves each from a plain summary.
- Scoring: scripts for code; the owner rates the showcase pages by eye from side-by-side screenshots.
- Runs: a quick set of 20-30 minutes for each tweak and a full set overnight for model comparisons.
- Harness: OpenCode (v2.4.3 installed at `~/.opencode/bin/opencode`), version pinned; upgrade only on purpose and re-run the baseline afterwards. Measure how much context its built-in instructions use, since memory is tight on 12 GB.
- Publishing: results go on the Oddly Llama website. For private tasks only task names, scores and times are published; task text, checking scripts and model answers stay out of the site and out of the public repository.
- Website: the owner created a DNS record for `oddly-software.oddsoul.net` (3 December 2026). A small web server is still to be set up there for the live Oddly Software site, with a dedicated Oddly Llama parent page and its own child pages (the benchmark results and showcase gallery among them). Not started.
- Build order: showcase first (Bob's six prompts on Inkling 2 Mini plus the gallery page), then the quick set, then the private agent tasks.
- Note: public tests (Aider Polyglot, IFEval) are good for before/after checks of one model, weaker for ranking models, because models may have trained on them.

## Documents and upstream link - 3 December 2026, late evening AWST

Owner decisions (3 December 2026): rewrite the repository documents for Oddly Software. Front page for curious visitors, official Oddly horizontal logo (dark file, unchanged, copied to `media/oddly/`), name written "Oddly Llama", headline results table, research site linked as files in the repo. The `research-handover` folder keeps its name. The 16 loose early patches, context archives and the first benchmark script moved from the top folder into `research-handover/history/` (with a README). The llama.cpp contributor rules in `AGENTS.md`, `CONTRIBUTING.md` and `SECURITY.md` were replaced with Oddly versions; the old `research-handover/AGENTS.md` was merged into the top-level `AGENTS.md`.

Owner decision: keep referencing the original llama.cpp and bring in its fixes as a standard step after each accepted milestone. The original project is now a fetch-only remote `upstream` (push disabled; remotes are local, so other clones add it with the commands in `UPSTREAM-SYNC.md`). Our base was identified as upstream `786da85` (28 November 2026) by comparing trees: apart from our own changes, only three files differ (left out of the original copy). Upstream was 129 commits ahead on 3 December 2026. The histories are not linked yet; the first update links them (`UPSTREAM-SYNC.md` step 3).

Open items from this work:
- Model targets (owner decisions, 3 December 2026, after a model inventory): the fixed Phase 2 milestones v0.5.1-v0.5.5 are withdrawn. Each differently shaped model is a target in `MODEL-SUPPORT-MATRIX.md`, labelled Not yet optimised / In progress / Optimised, numbered when work starts. Order: Mellum 2.1 12B-A2.5B (new, `JetBrains/` in the models folder), Gemma 4 12B (QAT and UD files as one target), Gemma 4 26B-A4B (measure the card/main-memory split, then compare a smaller file that fits; download needs approval), Qwen 3.8 27B. The old v0.6-v0.9 general backend milestones are now unnumbered backend goals; v1.0 remains the production release.
- Done 3 December 2026: the research site devlog now carries the model-target roadmap (entry `upstream-sync-2026-12-03`); older dated snapshots keep the withdrawn v0.5.x plan as history.
- First upstream update: done and accepted 3 December 2026 (section above). The owner reviewed the document changes ("everything seems good") and asked for the model roadmap change; both were merged into `main` and pushed.
- The research site still uses provisional styling; moving it onto the official brand tokens, fonts and logo is a separate web task.
- `.github/` still holds llama.cpp's issue and pull request templates, which Gitea also shows; replace or remove them when convenient.
- Offering our crash fixes to llama.cpp (listed in `UPSTREAM-SYNC.md`) is an owner decision.

## Active work update - 3 December 2026, afternoon (v0.4 DSpark, v0.4.1 workload, v0.4.2 memory/context)

Owner decisions this session: download of the Inkling checkpoint for DSpark approved; approval gates lifted ("continue in full"); commit and push approved. The push was refused by the agent's permission layer at the time; it has since been pushed (see RESUME HERE). Build tree is now `build-b580-v04` (configured fresh because the old tree pointed at the former folder name `llama.cpp-inkling-sycl`); `research-handover/runtime-env.sh` points at it. Kernel monitor: `Testing/logs/v04-kernel-monitor-20261203.log` (restarted by the owner at about 11:35 when changing terminal; `tee` without `-a` overwrote the 10:18-11:35 lines, so each run's harness summary is the record for that window). No GPU reset, hang or fault line was seen by any run's harness.

### Tooling
- `Testing/scripts/xe-gpu-sampler.py` (tracked copy `research-handover/scripts/xe-gpu-sampler.py`): per-process GPU engine busy and VRAM from xe `/proc/PID/fdinfo`, no root or packages. `v03d3c-process-cpu.py` now also records RssAnon/RssFile/VmSwap.
- `Testing/scripts/v04-monitored-run.py`: runs one workload with both samplers, stops it on a reset signature or lost monitor (exit 3/4), writes `<prefix>-summary.json`.

### Bugs found and fixed (each confirmed pre-existing where stated)
| Commit | Fix | Evidence |
|---|---|---|
| `16d25d8` | `llama-speculative` segfault when the draft model fails to load; now exits 1 | `Testing/logs/v04-missing-draft-fixed-20261203.log` |
| `8d8230b` | SYCL float GET_ROWS launch range overflowed `int` for narrow rows: Inkling failed at 16k context (`GET_ROWS` of the relative position bias, 512 x 16928 x 256 work-items) | `Testing/logs/v042-sweep-20261203/kv-f16-d16384.log`; test 228/228 `v042-getrows-fix-tests-20261203.log` |
| `0dfea13` | SYCL FA tile selected for DKQ 576 / GQA 2, reaching `GGML_ABORT`; also crashes the 30 Nov binary | `v041-fa576-oldbinary-20261203.log` |
| `abcc847` | SYCL FA accepted K=F16 V=F8_E4M3 and called a null converter (segfault); also crashes the 30 Nov binary | `v041-fa-regression-*-crashf8*` |

### v0.4.1 CPU/GPU workload - main finding and fix
SYCL did not support flash attention with Inkling's indexed relative-position bias, so the graph fell back to a dense `n_kv x n_ubatch x n_head` bias mask and the scheduler ran **all 336 FLASH_ATTN_EXT nodes on the CPU** (7 graphs x 48 layers; 289 graph splits per graph), copying the KV cache to the host every layer. Proof: `Testing/logs/v041-sched-debug-fa-placement-20261203.log`, `Testing/logs/v041-indexed-bias-20261203/dispatch-bias*.log`.
- `c15498b`: CUDA indexed bias ported to the SYCL tile kernel, opt-in `GGML_SYCL_FA_INDEXED_BIAS=1` (compiled default 0). A fully masked row without sinks now gives 0 like ggml-cpu.
- `70eb4b5`: indexed bias in the SYCL vec kernel for single-query decode (f16 K/V, head 64/128, n_kv multiple of 256).
- `f7cefdf`: SYCL SCALE accepts a strided f32 source; the MoE router scale no longer leaves the GPU. This also speeds up the default path.
- Backend tests: FLASH_ATTN_EXT 4390/4390 (opt-in off) and 4424/4424 (on, 34 indexed bias cases) on SYCL0 (`v041-fa-regression-bias{0,1}-20261203.log`); SCALE 6/6; indexed bias 34/34 after the vec change.
- Dispatch with the opt-in on: 336/336 FA nodes on SYCL0; graph splits 289 -> 2 (`v041-dispatch-vec-scale-20261203.log`: 96 TILE prefill calls, 240 VEC decode calls).
- Timing, 8 independent sessions, order 0,1,1,0,1,0,0,1, F32 profile, grouped gates OFF, b/ub 512, F16 KV, FA on, r=2. Build `70eb4b5` (`Testing/logs/v041-indexed-bias-20261203-r2/`):

| Workload | OFF t/s | ON t/s | Change |
|---|---:|---:|---:|
| PP512 d0 | 103.97 +/- 2.69 | 141.32 +/- 2.30 | +35.9% |
| TG128 d0 | 12.97 +/- 0.34 | 16.23 +/- 0.26 | +25.1% |
| PP512 d4096 | 63.13 +/- 0.68 | 140.69 +/- 2.31 | +122.9% |
| TG128 d4096 | 6.39 +/- 0.02 | 16.31 +/- 0.28 | +155.3% |

Every ON session beat every OFF session in all four workloads. The earlier run on `c15498b` (tile only, no SCALE fix; `v041-indexed-bias-20261203/`) measured OFF 85.30 / 11.49 and ON 107.76 / 13.76 at d0, so the SCALE fix alone moved the default path from 85.3 to 104.0 PP and 11.49 to 12.97 TG.
- Numerical. Against the OFF path the decode KL was 0.00445 (tile) and 0.00508 (vec), RMS dp 2.2-2.5%; but the OFF path rounds the bias+mask to F16 before the CPU attention, so it is not an exact reference. A CPU-only run (`-dev none`, native f32 indexed bias, no SYCL0 buffers) was used as an independent reference (`Testing/logs/v041-cpu-reference-20261203/`):

| vs CPU-only reference | Mean KL | Max KL | RMS dp | Same top | PPL ratio |
|---|---:|---:|---:|---:|---:|
| batched c512 all 10 chunks, OFF | 0.00468 | 0.412 | 2.307% | 98.588% | 0.9994 |
| batched, ON | 0.00424 | 0.138 | 2.090% | 98.588% | 1.0009 |
| decode ub1 2 chunks, OFF | 0.00704 | 0.218 | 2.600% | 98.431% | 1.0014 |
| decode, ON | 0.00739 | 0.144 | 2.264% | 98.627% | 0.9953 |

Disposition: the opt-in is as close to an independent reference as the default path (closer for batched; decode mean KL +5% but lower max KL and RMS dp). `9e74dcd` enables it in the release profile (`runtime-env.sh`, overridable). Neither GPU path meets the provisional 0.005 mean KL in decode against a CPU-only reference; the provisional limits were defined against GPU-OFF references, so this is recorded, not waived.

### v0.4 DSpark - feasible, not recommended for the release profile
Checkpoint `thinkingmachines/Inkling-2-Mini` downloaded to `/mnt/Data/Projects/Models/Inkling/Inkling-2-Mini-hf/` (model shard 19,526,019,168 bytes). Draft converted with `convert_hf_to_gguf.py ... --dspark --outtype bf16` to `/mnt/Data/Projects/Models/Inkling/Inkling-2-Mini-DSpark-bf16.gguf` (749,372,288 bytes, SHA-256 `9182b37a...`, arch dflash, 3 blocks, block size 8). Converter venv `.venv` (git-ignored). `llama-server` comparison, release profile, 6 prompts x 128 tokens, greedy, one session per setting (`Testing/logs/v04-dspark-20261203/comparison.json`):

| Setting | Mean t/s | Accepted | Identical to target | Peak VRAM MiB |
|---|---:|---:|---:|---:|
| target only | 15.53 | - | 6/6 | 9405 |
| DSpark n=3 | 13.78 | 427/992 (43%) | 4/6 | 11014 |
| DSpark n=7 | 11.93 | 464/2022 (23%) | 5/6 | 11028 |

The non-identical outputs diverge at near-ties ("number." vs "number iteratively."), from batched versus single-token verification kernels. DSpark is faster only on the two code prompts (about +16%). Keep it out of the release profile; document as optional for code-heavy use. Single session per setting: exploratory.

### v0.4.2 memory/context
Sweep: `llama-bench -p 512 -n 32 -d <depth> -b 512 -ub 512 -fa 1 -r 1 -v`, one process per point, xe fdinfo VRAM sampled every 0.25 s (peak can miss transients shorter than that). Script `Testing/scripts/v042-memory-context-sweep.sh`, summary `v042-sweep-summary.py`.

Default path before this session's fixes (`Testing/logs/v042-sweep-20261203/`): F16 KV PP512/TG32 at d0/4k/8k 79.0/10.8, 50.5/5.7, 44.3/4.0 t/s; d16k failed (GET_ROWS range, fixed `8d8230b`); d32k and d64k could not allocate the compute buffer (3.4 GB and 6.6 GB, the dense bias mask). Q8_0 KV was slower still in prefill (62.2 / 22.9 / 14.8 PP).

Release profile (`Testing/logs/v042-sweep-20261203-r2/`):

| KV | Depth | KV MiB | Compute MiB | Peak VRAM MiB | Anon host RSS MiB | PP512 t/s | TG32 t/s |
|---|---:|---:|---:|---:|---:|---:|---:|
| f16 | 0 | 96 | 788 | 9776 | 343 | 132.8 | 15.75 |
| f16 | 8192 | 512 | 792 | 10198 | 763 | 136.7 | 16.05 |
| f16 | 16384 | 768 | 792 | 10450 | 1025 | 136.0 | 15.88 |
| f16 | 32768 | 1280 | 788 | 10962 | 1538 | 129.5 | 14.48 |
| f16 | 65536 | 2304 | 788 | 11984 | 2563 | 108.5 | 15.28 |
| q8_0 | 65536 | 1224 | 788 | 10910 | 1645 | 109.7 | 13.59 |
| q8_0 | 131072 | 2312 | - | (failed) | - | - | - |

Disposition: practical ceiling 64k with F16 KV (232 MiB headroom on a card that also drives the desktop). Q8_0 saves about 1 GB at 64k but decodes about 11% slower; 128k Q8_0 is refused cleanly (needs 1048 MiB more). Compute buffer no longer grows with context. Anonymous host RSS grows about 40 MiB per 1k tokens of context; not investigated further. Single process per point (r=1), so speeds here are indicative; the controlled timing is the v0.4.1 campaign.

### v0.4.3 deferred-feature review (updated with today's evidence)
Previous note `Testing/logs/v043-deferred-review-20261203.md` kept Q2_0 fusion, IQ fusion and NVFP4 ESIMD deferred pending hotspot evidence. Today's evidence: the largest workload problem was attention placement, not MoE kernels; with it fixed, GPU compute busy is 99% at 8k-64k depth and the graph is 2 splits. Keep all three deferred; none has evidence of a material whole-model gain, and the earlier isolated results (NVFP4 fusion 1.6% isolated, Q2_0 grouped +2-3% PP, MXFP4 grouped regression) do not justify new kernels before the release candidate. New candidates recorded for after v0.4.5: (1) f32 accumulation in the SYCL tile FA for prefill (tile accumulates in f16; batched ON is nevertheless closer to the CPU reference than OFF); (2) DSpark verification cost (multi-token target verification is much slower per token than single-token decode on this backend).


### v0.4.4 final regression and stability
- Numerical: v0.4.1 batched and decode KL against GPU-OFF and CPU-only references (above). F32 profile only.
- Performance: v0.4.1 eight-session counterbalanced campaign (above). TG256 not included.
- Stability soak, release profile, 14:05-15:06 AWST: 36 consecutive monitored `llama-bench -p 512 -n 128 -d 0,8192 -r 1` processes (`Testing/scripts/v044-soak.sh`, logs `Testing/logs/v044-soak-20261203/`, summary `soak-summary.json`). All 36 exited 0; the harness saw no reset/hang/fault line and the monitor never dropped; the monitor log has no xe reset, hang, wedged or fault line. Peak VRAM 10,499 MiB, peak anonymous RSS 767 MiB. PP512 d0 139.50 +/- 2.92 (131.27-144.63), TG128 d0 16.33 +/- 0.30, PP512 d8192 138.43 +/- 3.27, TG128 d8192 16.21 +/- 0.38 tokens/s; the first pass was the slowest (warm-up), with no downward drift. One hour on one workload is not proof against the unexplained November incident.

### v0.4.5 release candidate
`research-handover/docs/RELEASE-CANDIDATE.md` describes the candidate, the profile, the evidence and the seven open limitations. It awaits owner review; Phase 2 stays blocked until the owner accepts it.

## Active work update - v0.3f SYCL Graph compatibility (negative) and v0.4 DSpark feasibility (artifact-blocked)

### v0.3f SYCL Graph compatibility — negative/blocked for current Inkling MoE path
- Probed on B580 with readable kernel monitor (`Testing/logs/v03e-kernel-monitor-20261202.log`, PID 36891 live). Build `c9310bf`, `build-b580-v03d3-current`, oneAPI 2026.2.1, Inkling Q2_K_XL (`b4284160...`). CMake/runtime graph compiled and enabled (`GGML_SYCL_GRAPH=ON`, `GGML_SYCL_ENABLE_GRAPH=1`).
- F32/TF32 probes with grouped gates OFF hit `check_graph_compatibility: disabling SYCL graphs due to host wait in MUL_MAT_ID` (`ggml/src/ggml-sycl/ggml-sycl.cpp` needs-sync path; per-expert-prefill Q2_0/NVFP4/MXFP4 prefill triggers host sync).
- TF32 with all grouped gates ON (NVFP4/Q2_0/MXFP4=1) showed repeated enable/disable churn, no "due to" debug, no warmup/replay. Code path: `ggml_sycl_graph_has_weight_scale()` rejects weight-scale graphs silently in `check_graph_compatibility()` and forces ordinary dispatch in `ggml_backend_sycl_graph_compute_impl()`; Inkling MoE tensors carry external weight scales.
- TG trace (all grouped ON) ran via MMVQ; no SYCL graph replay observed. `llama_perf_context_print` "graphs reused" is llama.cpp graph reuse, not SYCL command-graph replay.
- **Disposition:** blocked/negative for current Inkling MoE graph. No capture/replay observed. Fix would require weight-scale-aware graph capture/replay and removal of host-sync MUL_MAT_ID fallback constraints — correctness-sensitive, not attempted. Default remains `GGML_SYCL_ENABLE_GRAPH=0`. Evidence: `Testing/logs/v03f-graph-*-20261203.log`, `Testing/logs/v03f-sycl-graph-summary-20261203.md`.

### v0.4 DSpark speculative decoding feasibility — source-feasible, artifact-blocked
- Source/build support present: `common/speculative.cpp` implements `COMMON_SPECULATIVE_TYPE_DRAFT_DSPARK`; `llama-speculative --help` exposes `--spec-type ... draft-dspark ...`; docs describe Inkling 2 export: `python convert_hf_to_gguf.py /path/to/Inkling-2-Mini --dspark --outtype bf16 --outfile Inkling-2-Mini-DSpark.gguf`, then `llama-server -m Inkling-2-Mini.gguf -md Inkling-2-Mini-DSpark.gguf --spec-type draft-dspark --spec-draft-n-max 3 -fa on --jinja`.
- Local inventory (`/mnt/Data/Projects/Models/Inkling/`) contains only `Inkling-2-Mini-UD-Q2_K_XL.gguf` (9138716608 bytes). No local Inkling HF checkpoint, no `mtp.safetensors`, no DSpark draft GGUF, no `.crdownload`. Feasibility script: `Testing/scripts/v04-dspark-feasibility.py`, output `Testing/logs/v04-dspark-feasibility-20261203.json`.
- **Blocker:** cannot run DSpark runtime correctness/acceptance/throughput without matching local draft artifact. Owner approval required before downloading/converting external checkpoints. No runtime DSpark claim made.

## Active work update - v0.3e whole-model F16 tile comparison

The same two F16 joint-matrix tile settings were run through real Inkling `llama-bench` on the B580 with the existing readable kernel monitor (`Testing/logs/v03e-kernel-monitor-20261202.log`, `journalctl -kf` PID 36891). Settings: `GGML_SYCL_DYNAMIC_PRECISION=F16`, `GGML_SYCL_MMID_ESIMD=0`, mask 1 = `8x16x16` (`allowed 0x1`), mask 2 = `16x16x16` (`allowed 0x2`), NVFP4/Q2_0/MXFP4 grouped gates default OFF, `-m Inkling-2-Mini-UD-Q2_K_XL.gguf -ngl 99 -p 128,256,512,1024 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 3`. Eight independent counterbalanced sessions (`1,2,2,1,2,1,1,2`), 20 s cooldown, all exits 0. Preflight recorded HEAD `c9310bf6bd89db7a9e6918f08301818e281a3f07`, binary/model SHA-256, oneAPI 2026.2.1, Level Zero B580 and CMake cache.

Support/correctness/dispatch before timing: 8/8 passed for both masks. Both traces showed n=1 `mmvq` and n=64 `grouped-device` for iq1_s/iq2_xxs/iq2_xs/iq2_s; mask 1 selected `f16xf16 8x16x16 sg16`, mask 2 selected `f16xf16 16x16x16 sg16`.

Session means (tokens/s, 4 sessions per mask, sample SD):

| Workload | Mask 1 8x16x16 | Mask 2 16x16x16 | Change (mask2/mask1) | Paired mean (SD) | All mask2>mask1 | Ranges overlap |
|---|---:|---:|---:|---:|:---:|:---:|
| PP128 | 82.97 ± 2.21 | 82.44 ± 3.19 | -0.63% | -0.60% (4.05%) | no | yes |
| PP256 | 88.84 ± 1.95 | 88.39 ± 3.17 | -0.51% | -0.49% (3.79%) | no | yes |
| PP512 | 88.44 ± 2.50 | 87.40 ± 3.19 | -1.18% | -1.16% (3.13%) | no | yes |
| PP1024 | 80.35 ± 2.62 | 80.12 ± 2.69 | -0.29% | -0.26% (2.88%) | no | yes |
| TG128 | 11.21 ± 0.49 | 10.92 ± 0.60 | -2.56% | -2.55% (3.57%) | no | yes |
| TG256 | 11.03 ± 0.47 | 10.72 ± 0.61 | -2.79% | -2.78% (3.81%) | no | yes |

Interpretation: no workload favours mask 2; all ranges overlap and paired SDs are larger than the mean deltas. The isolated IQ n=64 tile advantage (0.74–1.70%) does not appear as a whole-model gain here. TG shows a small negative mean for mask 2, but variability is too high to treat as a confirmed regression. Keep the shipped default F16 tile selection (`8x16x16` via `fg_pick_combo` when shapes=0xff); do not change device-wide defaults.

Stability/coverage: kernel monitor remained readable throughout; captured interval shows USB disconnects and AppArmor audit lines only, no GPU reset/hang/fault signature observed. This is not an extended stability claim. GPU utilisation and transient VRAM were not measured. Evidence: `Testing/logs/v03e-wholemodel-f16-preflight-20261203.log`, `Testing/logs/v03e-wholemodel-f16-mask{1,2}-support/correctness-20261203.log`, `Testing/logs/v03e-wholemodel-f16-mask{1,2}-session{1..8}-20261203.log`, `Testing/logs/v03e-wholemodel-f16-tile-summary-20261203.json`, campaign scripts `Testing/scripts/v03e-wholemodel-f16-tile-campaign.sh` and `Testing/scripts/v03e-wholemodel-f16-tile-summary.py`.

## Active work update - v0.3e F16 tile comparison measured (isolated)

The F16 joint-matrix comparison ran on the B580 with a readable kernel monitor started in a separate terminal. Support reported all eight filtered IQ cases supported under both masks. Correctness passed 8/8 under each mask, and the dispatch trace confirmed mask 1 selecting `f16xf16 8x16x16 sg16` and mask 2 selecting `f16xf16 16x16x16 sg16`, with all four IQ types on `grouped-device` at n=64 and all four n=1 controls on MMVQ. With the shipped `GGML_SYCL_XMX_GATHER_SHAPES=0xff`, `fg_pick_combo` already chooses the `8x16x16` tile.

Four counterbalanced sessions per mask (`1,2,2,1,2,1,1,2`, n=64 only) measured the `16x16x16` tile faster by 1.70% (`iq1_s`), 0.82% (`iq2_xxs`), 0.74% (`iq2_xs`) and 1.15% (`iq2_s`). Every mask 2 session beat every mask 1 session for `iq1_s`; the `iq2_xxs` and `iq2_s` session ranges overlap. This is an isolated synthetic operation result below the threshold for changing a device-wide default, so no default changed. The monitor was readable throughout with no reset, hang or GPU error signature. Evidence: `Testing/logs/v03e-xmx-iq-f16-*`, summary `Testing/logs/v03e-xmx-iq-f16-tile-summary-20261202.json`, archive `Testing/archives/v03e-xmx-iq-f16-tile-20261202.tar.gz` (SHA-256 `a922673d8e5d6b3521bcce7c13e90c27af1f5e087a9dd7ccb50cf0d37c15376d`).

The site snapshot now carries this result: updated stage text, the v0.3e milestone, journal entry `v0-3e-f16-tile-comparison` with a per-format latency slider and dated roadmap, an `xmx_f16_tiles` evidence object, and archive provenance. The bundled checker passed all five pages and 40 journal entries, and Brave headless DOM dumps confirmed the entry, slider labels, values, roadmap rows and the new home page tile. Screenshots were captured under `Testing/validation/v03e-site-tiles-20261203/` but could not be inspected by eye in this session, so first-viewport appearance is unverified. The checker was updated locally to accept the historical `Deferred` roadmap status used by sixteen older entries; without that it rejected them. The site remains local and undeployed.

The campaign scripts are `Testing/scripts/v03e-xmx-iq-f16-tile-campaign.sh` and `v03e-xmx-iq-f16-tile-summary.py`. Run the campaign with plain `bash`: under `set -u` the oneAPI `setvars.sh` aborts with status 127 on an unset `OCL_ICD_FILENAMES`. The next session starts with the whole-model F16 grouped comparison: the same two tile settings through `llama-bench` on the real Inkling model, with matched sessions, so prefill and decode speed decide whether the isolated 1 percent gap matters. GPU work still needs a fresh readable monitor per session.

## Active work update - v0.3e XMX catalogue build

Added eight Inkling IQ `MUL_MAT_ID` performance cases to `tests/test-backend-ops.cpp`: `IQ1_S`, `IQ2_XXS`, `IQ2_XS` and `IQ2_S`, each at n=1 and n=64, M=K=2304, 128 experts, 8 selected, broadcast input and scale granularity 1. The broadcast setting matches existing exact-shape correctness fixtures. The first draft used non-broadcast input and was corrected before GPU execution. The final configured build completed with `-j 10`, exit code 0; exact output is `Testing/logs/v03e-xmx-iq-perf-catalog-build-j10-r2-20261130.log`. All eight n=1/n=64 fixture checks passed on CPU, and CPU perf mode selected all four n=1 catalogue entries; SYCL0 was skipped. CPU timing results are retained but excluded from XMX findings. No GPU support/correctness/dispatch/timing tests for the new cases have run. Evidence: `Testing/logs/v03e-xmx-iq-cpu-fixture-n1-20261130.log`, `Testing/logs/v03e-xmx-iq-cpu-fixture-n64-20261130.log` and `Testing/logs/v03e-xmx-iq-perf-catalog-cpu-n1-20261130.log`.

Existing B580 logs report matrix mask `0x6f`, with TF32 and BF16 each limited to one listed shape and F16 offering multiple shapes. A controlled F16 tile comparison was the remaining XMX tuning opportunity; it has since run, see the 3 December update at the top. The v0.4.5 gate remains open; secondary models remain queued.

The comparison is prepared in `VALIDATION.md`: F16 shape mask `1` selects joint-matrix combination 0 (`8x16x16`, subgroup 16) and mask `2` selects combination 1 (`16x16x16`, subgroup 16). Set `GGML_SYCL_MMID_ESIMD=0` so the grouped path cannot remap either candidate to ESIMD. First check n=1/n=64 support, CPU-comparison correctness and expected routes; then compare n=64 in four sessions per mask with order `1,2,2,1,2,1,1,2`. This is a run plan only; no GPU XMX result is claimed.

## Active work update - 30 November 2026 (AWST)

### Latest status: v0.3d.5 MXFP4 research complete — negative performance

The MXFP4 grouped-device path now has an independent opt-in and passes its tested backend correctness scope. The TF32 MXFP4 catalogue passed 102/102; the three-format NVFP4/Q2_0/MXFP4 catalogue passed 285/285. Inkling traces show two MXFP4 prefill operations switching from fallback to grouped-device, while decode stays on reordered MMVQ. With all three gates on, the model trace measured 192/192 grouped prefill operations.

Isolated perf measured a repeatable regression in two sessions per gate: K=1152 2.071 ms fallback vs 3.948 ms grouped (+90.63% latency); K=2304 2.587 ms vs 7.989 ms (+208.86%). This is a negative isolated result, not a whole-model throughput finding. Keep `GGML_SYCL_MXFP4_GROUPED_GEMM` experimental and default OFF. Build/test evidence: `Testing/logs/v03d5-mxfp4-summary-20261130.md`; archive `Testing/archives/v03d5-mxfp4-20261130.tar.gz` (SHA-256 `2edcad911e02959f6caf3d128ed39e38a4893cdb7989db22c05e1e4e2291191e`).

Next: v0.3e Battlemage XMX optimisation, then proceed through the Inkling v0.4.5 release-candidate gate. Four secondary models remain queued. GPU utilisation, transient VRAM, fixed-token decode numerical validation and extended stability remain open for overall acceptance.

### Latest status: v0.3d.4 factorial regression complete

The matched TF32 four-way NVFP4/Q2_0 regression completed on the current build. All four switch combinations passed 117/117 MoE and 24/24 dense SYCL0 backend cases. Four monitored full-model traces measured 96 grouped prefill operations with both gates OFF, 150 with NVFP4 only, 136 with Q2_0 only, and 190 with both enabled. The combined trace observed 54 NVFP4 and 40 Q2_0 grouped-device prefill operations; their 54/40 single-token MMVQ counts were unchanged. Disabled paths fell back to per-expert prefill. This closes v0.3d.4 for the tested correctness catalogue and model dispatch only; no factorial KL, throughput, GPU utilisation or memory result is implied. Logs and trace summaries are in `Testing/validation/v03d4-factorial-20261130-r2/`; archive `Testing/archives/v03d4-factorial-20261130.tar.gz` (SHA-256 `12b5010664d62734381db6d1a2e67fdf1aefb33fd2d9c6b20961dc8af5608a75`). The Q2_0 max-KL caveat, NVFP4 prior TG128 regressions, incomplete memory/context work and unexplained driver incident remain open.

Next: v0.3d.5 MXFP4 grouped GEMM research, then continue the Inkling roadmap through v0.4.5. Secondary models remain queued pending owner acceptance.

### Latest status: v0.3d.3d numerical comparison and v0.3d.3e disposition

Matched full-model numerical validation is complete for TF32 batched prefill. The OFF reference and OFF/ON/ON/OFF comparison covered all 10 evaluation chunks (2,550 prediction rows) at c512/b512/ub512, F16 KV and flash attention, with NVFP4 OFF. Each run met the provisional aggregate limits: mean KL <=0.005, top agreement >=98%, absolute relative PPL change <=1%, and RMS Δp <=2%. The ON maximum-KL values, 0.292638 and 0.252313, both exceed the OFF values, 0.142272 and 0.126564. A separate quantised-probability diagnostic estimates the largest row at chunk 7, prediction position 338, with unchanged top token; the exact index is unavailable from the built-in summary. Q2_0 remains experimental and default OFF, with max-KL and memory work open. The batched trace recorded 40 Q2_0 grouped-device prefill operations and 40 single-token MMVQ operations. No reset/hang pattern was observed during the monitored runs. Evidence archive `Testing/archives/v03d3d-validation-20261130.tar.gz` (SHA-256 `a732b1c977e6f50e7fc5b481e721d69edfe31f709c808eee5488dcdbbbc157fc`); full results are in `VALIDATION.md`.

At the time of the preceding update, the next milestone was v0.3d.4. It is now complete for backend correctness and traced dispatch; continue with v0.3d.5 and the remaining Inkling milestones through v0.4.5. Secondary models remain queued pending owner acceptance.


The fork now lives in the directory containing this handover. Source baseline is `5eaa988`; the Q2_0 implementation and test catalogue are committed locally as `5e204ec` and fast-forwarded to `main` from `sycl-inkling-v03d3`; it has not been pushed. The tested binaries were built from the equivalent uncommitted source on `5eaa988`; the exact source diff and artifact hashes are in `Testing/logs/v03d3a-source.diff` and `v03d3a-artifact-sha256.txt`. The Q2_0 implementation source is commit `5e204ec`; the binary used for v0.3d.3c performance runs has SHA-256 `f90e247b19225fedd8eef59ea1a25039949abb3837dee6128ea01c9405ea670e`. The old build cache points to the former location and must not be reused. A fresh Ninja configuration is in `build-b580-v03d3-current`, using IntelLLVM 2026.2.1, Release, Intel SYCL, oneDNN, XMX and Level Zero; CUDA, HIP and Vulkan are off. Configure evidence: `Testing/logs/v03d3a-configure-current.log`. The fresh build succeeded; evidence is `Testing/logs/v03d3a-build-current.log`. The cleaned source was rebuilt after a gate correction; see `Testing/logs/v03d3a-final-rebuild.log`. The final test-catalogue rebuild succeeded; see `Testing/logs/v03d3a-tests-rebuild.log`.

Q2_0 uses canonical 64-value blocks, with four consecutive two-bit values per byte and decoded value `(q - 1) * d`. The opt-in device-scheduled implementation passed three deterministic cases for each of F16, TF32 and BF16 in a diagnostic build with grouped-device traces. Eight additional F16 cases passed, with n=1 tracing MMVQ and n=32 tracing grouped-device. Earlier gate-ON runs fell back; a distinct static gate name corrected the compiled opt-in check. Clean-build deterministic tests passed 3/3 in each precision: F32 traced fallback; TF32, BF16 and F16 traced grouped-device. Q2_0 regression passed 19/19 for all eight precision/gate configurations. Inkling-sized F16 ON and TF32 OFF/ON each passed 2/2 with expected routes. Broader MoE regression passed 117/117 in each of eight precision/gate configurations (936 executions); the dense matrix passed 24/24 each (192 executions). Support probes reported 117 MoE and 24 dense cases supported. Matched TF32 Inkling traces with NVFP4 OFF showed 40 Q2_0 prefill operations switching from fallback to grouped-device, with 40 Q2_0 single-token operations on MMVQ in both runs; total grouped prefill changed from 96/192 to 136/192. See `Testing/logs/v03d3b-*`. These correctness and dispatch results alone did not establish speed or full-model numerical acceptance; subsequent v0.3d.3c performance results are recorded below. Logs are under `Testing/logs/v03d3a-*`. NVFP4 stays opt-in. The remaining Inkling Phase 1 milestones and owner acceptance remain outstanding; secondary targets remain blocked.

Kernel journal and /dev/kmsg are not accessible unprivileged. A separate privileged monitor was started and remained live throughout the v0.3d.3c controlled performance runs. On 30 November, the read-only `Testing/scripts/v03d3c-preflight.py` confirmed the current build cache and artifact hashes, the recorded source diff, the model file and four matching correctness-case names; it did not run or verify perf-mode selection. Evidence is `Testing/logs/v03d3c-preflight-20261130-2.json` and `Testing/archives/v03d3c-preflight-20261130-2.tar.gz`. The xe hwmon sensors and GT frequencies are readable. GPU utilisation and per-process VRAM were not collected in the v0.3d.3c runs, but the xe driver exposes both through `/proc/PID/fdinfo` with no extra packages or root; from 3 December 2026 use `Testing/scripts/xe-gpu-sampler.py` (method in `VALIDATION.md`). `nvtop` is installed for live viewing. `vmstat` can report system CPU utilisation, and `Testing/scripts/v03d3c-process-cpu.py` samples per-process CPU and RSS from `/proc/PID/stat`. It passed a CPU-only synthetic self-test (eight samples; `Testing/logs/v03d3c-process-sampler-selftest.jsonl`); the v0.3d.3c telemetry is in the archived run. The script and self-test are archived at `Testing/archives/v03d3c-cpu-sampler-20261130.tar.gz`. Run `source research-handover/runtime-env.sh` followed by `python3 Testing/scripts/v03d3c-preflight.py` to repeat the read-only check. The original driver incident remains unexplained. The local offline research site was restored from V4 under `research-handover/oddly-llama-site-v3`; it is not deployed. Its automated checker passed after retaining the historical `Deferred` roadmap status. The five initial page viewports were rendered at desktop and 400px widths; screenshots are in `Testing/validation/v03d3-site/`. Earlier scripted Brave checks passed for theme switching, benchmark show/hide, journal search and status, and a journal slider. The latest isolated-copy check passed theme switching, journal search/status filtering and slider values 96/0, 136/40, 150/0 and 190/40 for positions 0–3; 190/40 remains a projection. Real keyboard operation, screen-reader checks and a full accessibility review remain outstanding.

### v0.3d.3c performance observations — 30 November 2026

The run used TF32 with NVFP4 OFF and the Q2_0 gate varied. Isolated tests used four counterbalanced sessions per gate; n=1 controls were near flat. At n=64,k=2304, Q2_0 ON latency increased by 35.32% paired mean (sample SD 1.11%). At n=64,k=1152, one OFF session measured 17.77 ms while most sessions were around 3.0 ms. Retain this outlier: it makes the paired mean suggest ON is faster, but median latency is 8.88% higher with ON and variability is high.

Full-model testing used four independent sessions per gate, three internal repetitions per workload, in OFF/ON/ON/OFF/ON/OFF/OFF/ON order; PP 128/256/512/1024, TG 128/256, batch and microbatch 512, F16 KV and flash attention. Mean throughput (tokens/s; session mean ± sample SD across four sessions), OFF / ON:

| Workload | OFF | ON | Paired ON/OFF mean change (paired SD) |
|---|---:|---:|---:|
| PP128 | 77.71 ± 0.86 | 80.24 ± 1.57 | +3.27% (2.10%) |
| PP256 | 84.49 ± 1.03 | 86.47 ± 1.32 | +2.37% (2.72%) |
| PP512 | 83.66 ± 0.54 | 85.64 ± 1.17 | +2.38% (1.88%) |
| PP1024 | 77.43 ± 0.89 | 77.64 ± 0.49 | +0.28% (1.14%) |
| TG128 | 11.34 ± 0.26 | 11.33 ± 0.09 | −0.09% (2.18%) |
| TG256 | 11.05 ± 0.22 | 10.95 ± 0.15 | −0.86% (3.00%) |

All full-model sessions passed the six-workload coverage checks. The journal monitor remained live; no reset or hang pattern was detected. Across 850 approximately two-second telemetry samples, maxima were CPU Tctl 81.1°C, xe package 54°C and VRAM temperature 60°C; minimum available RAM was 11.21 GiB and maximum swap use was 1.44 GiB. GPU utilisation and transient VRAM were unavailable. These results establish performance observations only: memory characterisation remains incomplete. The separate v0.3d.3d TF32 batched-prefill numerical study is now complete, with aggregate limits passing and the higher maximum-KL tail recorded above. Evidence archive `Testing/archives/v03d3c-performance-run-20261130.tar.gz` (SHA-256 `c199c773ae2127a83674841199157d4859a68de28b0a4e109c9949c50275dc94`); summaries `Testing/logs/v03d3c-model-performance-summary-20261130.json` and `Testing/logs/v03d3c-isolated-performance-summary-20261130.json`.


## Historical baseline before the active update
Oddly Llama is a research fork of llama.cpp optimising Inkling 2 Mini MoE inference on Intel Arc Battlemage. Latest reported source and executable commit `0f6e14c07ab2cfbba885ca7b45e40a4607396b7c` (build 12), branch `sycl-inkling-v03d2`. Last Git status showed only untracked historical archives/patches. Verify locally; subsequent changes unknown. Existing tag `sycl-inkling-v0.3c2d` at `ea48e5c`; research tag `sycl-inkling-v0.3d2-research` was proposed, not confirmed created.

**Current next step: v0.3d.4 combined NVFP4/Q2_0 factorial regression.** Q2_0 implementation and initial correctness, dispatch, performance and TF32 batched-prefill numerical gates are complete. Its research disposition is experimental only and default OFF; the maximum-KL tail and memory/context gates remain open. NVFP4 research remains closed with its opt-in retained. The original graphics crash remains unexplained. Do not start a standalone NVFP4 campaign unless needed to diagnose a new issue.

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

## v0.3f source preflight - 30 November 2026

SYCL Graph source compatibility was reviewed for the next Inkling milestone. `GGML_SYCL_GRAPH` is ON in the current build cache, but historical Inkling logs show runtime graph enablement OFF. The source rejects graph capture for weight-scale nodes, multiple devices, non-local nodes, host-synchronising `MUL_MAT_ID` fallback, selected oneDNN paths and explicit oneMKL host-wait operations; `MUL_MAT` also needs async memory operations. Runtime eligibility, correctness, replay, stability and performance remain untested. Next: resolve readable live kernel monitoring, complete v0.3e GPU validation, then run matched Inkling graph OFF/ON support, correctness, dispatch, numerical, timing and stability checks. Details are in `MASTER-ROADMAP.md` and `VALIDATION.md`.

## v0.4 DSpark feasibility source review - 30 November 2026

This checkout has documented Inkling 2 `--dspark` conversion and `draft-dspark` runtime support, including probabilistic draft sampling. The inventoried local model directory contains the 9.14 GB target GGUF, but no HF source checkpoint, `mtp.safetensors` or converted draft GGUF. An unconfirmed `.crdownload` remains untouched and is not considered model evidence; the names-and-sizes inventory is `Testing/logs/v04-dspark-local-inventory-20261130.txt`. No download, conversion or runtime test occurred. Source-level feasibility is established; numerical correctness, acceptance rate, speed, memory and GPU stability remain open. See `MASTER-ROADMAP.md` and `VALIDATION.md`; the next step requires the matching local HF checkpoint and readable kernel monitoring.

The local site shared data now has 39 dated journal entries and a conceptual artifact-availability lookup; `python3 build.py` exited 0 and the five-page bundled checker passes. JavaScript syntax and `git diff --check` pass. Brave headless rendering remains unverified after a prior capture hung. Nothing was deployed. The current GPU blocker is unchanged: kernel monitor PID 141597 is root-owned and unreadable from this account.

## Kernel monitor handoff

The current terminal blocker is operational: PID 141597 is a root-owned `journalctl -kf` process with no readable output file. To start a user-readable monitor before GPU work, run from the repository root in a separate terminal and keep it open:

```sh
sudo journalctl -kf -o short-iso | tee Testing/logs/v03e-kernel-monitor-20261130.log
```

Only `journalctl` runs under sudo; `tee` creates a user-owned file. Confirm the monitor process remains live and the log is readable before starting the benchmark as the normal user. The site already reports GPU validation pending a readable monitor, so this procedure update does not change its evidence or status.

The acceptance file now maps the outstanding v0.4.1-v0.4.5 evidence to the existing performance, numerical and telemetry records. No gate status changed: work remains sequenced at v0.3e, with later source preflights treated as preparation. The site roadmap already represents the same statuses; the five-page checker still passes all 39 entries.
