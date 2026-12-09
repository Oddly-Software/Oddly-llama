# Staying current with llama.cpp

Oddly Llama is a copy of [llama.cpp](https://github.com/ggml-org/llama.cpp) with our Arc B580 work on top. The original project fixes bugs and adds model support every day. This file says when and how we bring those changes in, and records each update. Owner decision, 3 December 2026: bringing in upstream changes is a standard step of the workflow, done after our own changes for a milestone are finished and accepted.

## Where we stand

| Date | llama.cpp commit | Upstream date | How it got here | Checked against |
|---|---|---|---|---|
| 28 November 2026 | [`786da85`](https://github.com/ggml-org/llama.cpp/commit/786da85942d22520a5384a7a8f447422a6b4994e) | 28 November 2026 | Original copy (commits `398fe0d` and `5ea025b`). Identified on 3 December 2026 by comparing files: apart from our own changes, the copy differs from this commit only by three files it left out (`build-xcframework.sh`, one benchmark log and one Xcode settings file) | - |
| 3 December 2026 | [`c1d3746`](https://github.com/ggml-org/llama.cpp/commit/c1d374661) | 3 December 2026 | First update, 130 commits, branch `upstream-sync-20261203`. Histories linked at `786da85`. Conflicts: `AGENTS.md`, `CONTRIBUTING.md` (kept ours); SYCL flash attention K/V type check (upstream `c7a9208f7` replaces our `abcc847`); SYCL flash attention support check after upstream's bias API cleanup `aa631e031` (indexed bias only, opt-in; dense bias rejected); new `test-backend-ops` cases (kept both). Accepted by the owner | Inkling v0.4.5 release build, `Testing/logs/sync-20261203/`: all backend tests pass, 336/336 attention operations on the GPU, decode KL unchanged, batched mean KL 0.0045 (release 0.0041-0.0043, limit 0.005), TG128 +7.1%, TG256 +5.1%, PP512 unchanged, 15-minute soak clean |
| 9 December 2026 | [`4e79b86`](https://github.com/ggml-org/llama.cpp/commit/4e79b8616) | 8 December 2026 | Fourth update, 35 commits (from `527b671`; supersedes the untested branch `upstream-sync-20261207`), branch `upstream-sync-20261209`, stopping before `6e782a1e6` (XMX enablement 2/4, which rewrites `fused-gemm.cpp` where our grouped routes live; owner decision to compare it separately on Inkling). Includes #33612 and #33966 (expert pinning), SYCL TOP_K_MASK, GET_ROWS overflow fix, XMX 1/4, SYCL weight scales #33385. Conflicts: README (ours), `getrows.cpp` (upstream chunked launch, our narrow work-group, U6 reordered Q2_0 lookup), `ggml-sycl.cpp` (kept our weight-scale code, upstream's new tests run against it), `test-backend-ops.cpp` (both). Accepted by the owner, 9 December 2026. Checks on Inkling only (owner decision, 9 December 2026) | Inkling, `Testing/logs/sync-20261209/`: all backend tests pass, 2 graph splits, batched KL 0.0040, decode KL 0.0074, PP512 +1.7%, TG128 -1.5%, TG256 +1.3% (all inside the noise), no card error |

The histories were linked by the first update (3 December 2026), so step 3 is not needed again.

Check, 7 December 2026 (after Mellum's acceptance; fetched only, nothing merged): 26 new commits since the 6 December update (merge base `527b671`, upstream head `05446fd`). Three touch SYCL: `fd214da` SYCL `TOP_K_MASK` (the Qwen 4 roadmap item, now from upstream), `6dfe9da` GET_ROWS integer overflow fix (overlaps our Q2_0 GET_ROWS change), `e07f2c6` XMX enablement part 1 of 4 (an XMX compatibility layer in `fused-gemm.cpp`, `fused-gemm-esimd.cpp`, `esimd.hpp`, where our Q5_0/Q5_1 routes live). A dry-run merge (`git merge-tree`) conflicts only in `ggml/src/ggml-sycl/getrows.cpp` and `tests/test-backend-ops.cpp`; the fused-gemm files merge on their own (still to be checked by the backend tests). Also server fixes (media marker, Anthropic named tools).

## When to update

- **After each model target or milestone is accepted by the owner**, before the next one starts. Measuring on a moving base would mix our gains with upstream changes.
- **Sooner, only when needed:** a security fix, a crash we hit, or model support a planned milestone depends on. Record the reason.
- Never in the middle of a timing or accuracy campaign.

## The remote

Each clone needs the original project as a second, read-only source called `upstream`:

```sh
git remote add upstream https://github.com/ggml-org/llama.cpp.git
git remote set-url --push upstream DISABLED-read-only
git fetch --filter=blob:none --no-tags upstream master
```

`--filter=blob:none` downloads file contents only when they are needed, which keeps the download small. Pushing to `upstream` is disabled on purpose. We never push there; offering a fix to llama.cpp is a separate owner decision and follows their own rules (a person, not an AI, writes and defends the pull request).

## Steps

1. **See what is new.**
   ```sh
   git fetch --no-tags upstream master
   git log --oneline <last commit in the table>..upstream/master | wc -l
   git log --oneline <last commit in the table>..upstream/master -- ggml/src/ggml-sycl ggml/include tests/test-backend-ops.cpp
   ```
   The second list shows changes to the files we work on. Read those first; they are where conflicts and behaviour changes come from. Look out for changes to the Inkling or Gemma model code, `common/speculative.cpp` and the converter.

2. **Work on a branch.** `git switch -c upstream-sync-YYYYMMDD main`.

3. **First update only: link the histories.** Record that our files already contain `786da85`, without changing any file:
   ```sh
   git merge -s ours --allow-unrelated-histories -m "Record llama.cpp 786da85 as the base of this copy" 786da85942d22520a5384a7a8f447422a6b4994e
   ```
   From then on, git finds the right starting point by itself.

4. **Merge.** `git merge upstream/master`, or a specific upstream commit if `master` is in the middle of a known breakage. Resolve conflicts by keeping both sides' intent: upstream's fix and our opt-in switches. Our experimental switches stay off by default and the processor and other fallback paths stay working. If a conflict is large, stop and explain it to the owner before choosing. `README.md`, `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md` and `SECURITY.md` are Oddly's own: on a conflict there, keep ours (`git checkout --ours <file>`) and read upstream's change in case it holds something worth adopting.

5. **Build fresh** into a new build folder (for example `build-b580-sync-YYYYMMDD`); never reuse the accepted release build.

6. **Check that our results still hold**, using the methods in `VALIDATION.md`:
   - Backend tests on SYCL0 for `MUL_MAT`, `MUL_MAT_ID`, `FLASH_ATTN_EXT` (with `GGML_SYCL_FA_INDEXED_BIAS` off and on), `GET_ROWS` and `SCALE`, plus the full `test-backend-ops` run if time allows.
   - Dispatch: all 336 Inkling attention operations on the GPU.
   - Accuracy: KL against the processor-only reference, batched and decode, within the accepted limits.
   - Speed: PP512, TG128 and TG256 over alternating sessions, compared with the last accepted release.
   - A short monitored soak, with the kernel monitor running.
   - Every other optimised model target is checked the same way.

7. **Report to the owner** in plain words: how many upstream changes came in, anything notable for us, the check results against the last release, and any regression. A regression is fixed or explained before merging.

8. **Finish.** After the owner accepts: merge into `main`, push to `origin`, add a row to the table above, and note the update in `PROJECT-HANDOVER.md` and the research site devlog. If an update is abandoned, record why and keep the branch.

## Our fixes that may suit llama.cpp

These fix problems that exist in the original project too. Offering them upstream is the owner's decision; until then they stay ours and may conflict on update.

| Commit | Fix |
|---|---|
| `8d8230b` | SYCL float `GET_ROWS` launch range overflowed `int` (crash at 16k context) |
| `0dfea13` | SYCL tile flash attention selected for DKQ 576 with GQA 2, reaching an abort |
| `16d25d8` | `llama-speculative` crashed when the target or draft model failed to load |
| `c15498b`, `70eb4b5` | Indexed relative-position bias in SYCL flash attention (tile and vec kernels) |
| `f7cefdf` | SYCL `SCALE` with a strided f32 source |
