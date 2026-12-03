# Staying current with llama.cpp

Oddly Llama is a copy of [llama.cpp](https://github.com/ggml-org/llama.cpp) with our Arc B580 work on top. The original project fixes bugs and adds model support every day. This file says when and how we bring those changes in, and records each update. Owner decision, 3 December 2026: bringing in upstream changes is a standard step of the workflow, done after our own changes for a milestone are finished and accepted.

## Where we stand

| Date | llama.cpp commit | Upstream date | How it got here | Checked against |
|---|---|---|---|---|
| 28 November 2026 | [`786da85`](https://github.com/ggml-org/llama.cpp/commit/786da85942d22520a5384a7a8f447422a6b4994e) | 28 November 2026 | Original copy (commits `398fe0d` and `5ea025b`). Identified on 3 December 2026 by comparing files: apart from our own changes, the copy differs from this commit only by three files it left out (`build-xcframework.sh`, one benchmark log and one Xcode settings file) | - |

On 3 December 2026 the original project was 129 commits ahead of this point.

Our history did not start as a git clone, so git does not yet know that `786da85` is our starting point. The first update must link the two histories (step 3).

## When to update

- **After each milestone is accepted by the owner**, before the next one starts. Measuring a milestone on a moving base would mix our gains with upstream changes.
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
   - Each model accepted in Phase 2 and later is checked the same way.

7. **Report to the owner** in plain words: how many upstream changes came in, anything notable for us, the check results against the last release, and any regression. A regression is fixed or explained before merging.

8. **Finish.** After the owner accepts: merge into `main`, push to `origin`, add a row to the table above, and note the update in `PROJECT-HANDOVER.md` and the research site devlog. If an update is abandoned, record why and keep the branch.

## Our fixes that may suit llama.cpp

These fix problems that exist in the original project too. Offering them upstream is the owner's decision; until then they stay ours and may conflict on update.

| Commit | Fix |
|---|---|
| `8d8230b` | SYCL float `GET_ROWS` launch range overflowed `int` (crash at 16k context) |
| `0dfea13` | SYCL tile flash attention selected for DKQ 576 with GQA 2, reaching an abort |
| `abcc847` | SYCL flash attention accepted K=F16 with V=F8_E4M3 and called a missing converter |
| `16d25d8` | `llama-speculative` crashed when the target or draft model failed to load |
| `c15498b`, `70eb4b5` | Indexed relative-position bias in SYCL flash attention (tile and vec kernels) |
| `f7cefdf` | SYCL `SCALE` with a strided f32 source |
