# Oddly Llama: instructions for AI agents

This repository is Oddly Llama, Oddly Software's research copy of llama.cpp, tuned for an Intel Arc B580. It is not the upstream llama.cpp repository. The upstream contributor rules (no pushes, `Assisted-by` lines, human-written pull requests) apply only when offering a change to ggml-org/llama.cpp, which is a separate owner decision; see `research-handover/docs/UPSTREAM-SYNC.md`.

## Start of a session

1. Read the `oddly-way` skill if your tool has it. It covers how to work with the owner.
2. Read `research-handover/docs/PROJECT-HANDOVER.md` from "RESUME HERE", then `MASTER-ROADMAP.md`, `VALIDATION.md`, `RELEASE-CANDIDATE.md` and `MODEL-SUPPORT-MATRIX.md` in the same folder.
3. Check the live state: `git status`, `git log`, the current branch and the build folder named in `research-handover/runtime-env.sh`. Never assume a patch was applied.

## The owner

- The owner directs the project and is not a programmer. Explain results in plain Australian English: what changed, what it means in practice, what was not tested.
- Ask decisions as rounds of selectable questions, in plain words, with a recommendation.
- "Flavour text" (owner's name for this rule, 8 December 2026): write-ups keep the checks and surprises found along the way: what was found, then what it means or could have broken. Usually one sentence, up to a short paragraph of 5 sentences when needed to make it clear to someone who is not a programmer or AI specialist. Owner's example, 8 December 2026: "The Inkling file puts some expert layers in NVFP4 and Caveling uses IQ4_NL and IQ1_M, so I need to check the card supports those for expert layers or parts will fall back to the CPU." Technical names are fine when the same note says why they matter.
- The owner's latest instruction overrides anything here. Record each decision with its date in the handover and the relevant record.

## Priorities

- Each differently shaped model is a target, listed in order in `MODEL-SUPPORT-MATRIX.md`. Inkling 2 Mini is optimised (v0.4.5, accepted 3 December 2026). Mellum 2.1 is optimised (v0.5, accepted 7 December 2026; the rest of our model benchmark suite stays paused, see the handover). Next comes the Strata comparison and the research ideas in `MASTER-ROADMAP.md`, then Gemma 4 12B, Gemma 4 26B-A4B and Qwen 3.8 27B, one at a time. A target takes the next version number when work starts and stays "Not yet optimised" until the owner accepts it.
- After each target is accepted, bring in upstream llama.cpp changes and re-check every optimised model, following `UPSTREAM-SYNC.md`.

## Hardware and safety

- Target: Intel Arc B580 12 GB (it also drives the desktop), Ryzen 5 2600, 16 GiB RAM, Debian 13, SYCL with Level Zero. No CUDA dependency.
- Source `research-handover/runtime-env.sh` (it initialises oneAPI) before running binaries. Do not build or test as root.
- Run the kernel monitor during GPU work and append to its log (`tee -a`). Stop on a GPU reset, hang or numerical failure and keep the evidence.
- Avoid heavy concurrent GPU work; the desktop shares the card. When stopping processes, do not use `pkill -f` or `pgrep -f` with a pattern that also matches your own shell.
- Ask before driver or kernel changes, model downloads, system tools or new dependencies.

## Code

- Change as little as needed and blend in with the surrounding llama.cpp code, so updates from upstream merge cleanly and fixes can be offered back. Prefer existing infrastructure to new subsystems. Read `skills/code-review/SKILL.md` before writing code.
- Every new or experimental behaviour gets its own environment switch, off by default. Keep the processor and other SYCL fallback paths working. Only the owner promotes a switch into the release profile.
- ASCII only in code, comments and docs: `-`, `->`, `x`, `...`. No em-dashes, arrows or other Unicode symbols.
- Comments are short, say why rather than what, use simple wording and are not hard-wrapped.
- llama.cpp has its own Jinja engine in `common/jinja`; it does not use Minja.
- Tests ship with the code: add cases to `tests/test-backend-ops.cpp` for new kernel paths and run them on SYCL0.

## Evidence

- Correctness and actual dispatch first, timing second. Time with alternating on/off sessions and report every session.
- Keep measured results, estimates and goals separate. Never invent a measurement or claim a test that was not run. Report skipped checks.
- Raw logs and archives go in `Testing/` (local, not committed). Records cite them by path.
- Accuracy is judged against the processor-only reference using the limits in `VALIDATION.md`.

## Records

After each material change, in the same session: update `PROJECT-HANDOVER.md`, the roadmap and other affected records, and the research site with the publisher workflow in `research-handover/SKILL.md` and `research-handover/docs/PUBLISHING.md`.

## Git

- Work on a topic branch and merge into `main` when the item works. Push to `origin` (the Oddly Gitea) when a milestone lands or the owner asks: `git push origin main`.
- Never force push, never `git reset --hard` or `git clean` work that is not yours, and never push to `upstream`.
- Commit messages: an imperative summary line, then what changed and why in full sentences, and how it was checked.
- No AI attribution anywhere: no `Co-Authored-By` or `Assisted-by` trailers, no "Generated with" lines, no AI names in commits, docs or metadata.
- Studio-wide conventions are in `style/CODE_STYLE.md` of the Oddly Software brand repository. Where it disagrees with this file on AI attribution, this file wins.
