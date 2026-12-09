# Oddly Llama research records

Everything Oddly Software has added to llama.cpp, apart from the source code itself: the plan, the records of every milestone, the run profile, the test scripts, the research site and the history. The project overview is in the top-level [README](../README.md).

## Current state

Two models are optimised: Inkling 2 Mini (release v0.4.5, accepted 3 December 2026) and Mellum 2.1 12B-A2.5B (v0.5, accepted 7 December 2026). Since 9 December 2026 everyday chat runs Caveling 2 Mini, a retrained Inkling that thinks less, on the same code and settings. The code review fixes of 8 December 2026 (U1-U7) are in the release profile, every other model on hand has a first measured look, and four llama.cpp updates are merged (now at `4e79b86`). Paused next step: comparing llama.cpp's XMX rewrite with our own routes on Inkling, at F16 and TF32 precision. The model targets and their order are in [MODEL-SUPPORT-MATRIX.md](docs/MODEL-SUPPORT-MATRIX.md); other models tried are in [MODEL-CANDIDATES.md](docs/MODEL-CANDIDATES.md). For the exact point to resume from, read the "RESUME HERE" section of [PROJECT-HANDOVER.md](docs/PROJECT-HANDOVER.md).

## Read in this order

1. [docs/PROJECT-HANDOVER.md](docs/PROJECT-HANDOVER.md): where things stand, what is open, environment notes.
2. [docs/MASTER-ROADMAP.md](docs/MASTER-ROADMAP.md): every milestone, its status and the plan.
3. [docs/VALIDATION.md](docs/VALIDATION.md): how correctness, accuracy and speed are measured, and the accepted limits.
4. [docs/RELEASE-CANDIDATE.md](docs/RELEASE-CANDIDATE.md): the accepted Inkling release, its settings and evidence.
5. [docs/MODEL-SUPPORT-MATRIX.md](docs/MODEL-SUPPORT-MATRIX.md): the model targets, the inventory of model files and what each target needs.
6. [docs/UPSTREAM-SYNC.md](docs/UPSTREAM-SYNC.md): how we bring in llama.cpp updates after each milestone.

## What is here

| Path | Contents |
|---|---|
| `docs/MODEL-CANDIDATES.md` | Models considered and tried beyond the targets, with results (Caveling 2 Mini, Ling 3.0 tiny, ...) |
| `docs/CODE-REVIEW-20261208.md` | The 8 December 2026 code review and the results of its items U1-U7 |
| `docs/FLAVOUR-NOTES.md` | Checks and surprises found along the way |
| `docs/INKLING-ACCEPTANCE.md` | The Inkling completion checklist and acceptance policy |
| `docs/Q2-GROUPED-GEMM.md`, `docs/MXFP4-GROUPED-GEMM.md` | Research notes on two closed experiments |
| `docs/PUBLISHING.md` | How the research site is updated and checked |
| `docs/latest-benchmarks.csv`, `docs/archive-inventory.tsv` | Benchmark rows and the index of evidence archives |
| `runtime-env.sh` | The run profile: source it in Bash to set oneAPI, the build folder (set `BIN` first to use your own), the model and the accepted switches |
| `scripts/serve.sh` | Starts `llama-server` for one model with its tested settings (`serve.sh mellum`, `serve.sh inkling`, ...); set `MODELS_DIR` for your own models folder |
| `scripts/` | Test campaigns, samplers and site update scripts, named by milestone |
| `oddly-llama-site-v3/` | The research site: home, benchmarks, showcase, report and devlog. Open `index.html` in a browser |
| `SKILL.md`, `references/` | The site publisher workflow and its reference material, plus older site and result archives |
| `history/` | Early patches and context files from v0.1 to v0.3d; see its README |

Raw logs and evidence archives live in `Testing/` on the test machine and are not committed. The records name the files they rely on.
