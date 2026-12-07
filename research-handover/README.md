# Oddly Llama research records

Everything Oddly Software has added to llama.cpp, apart from the source code itself: the plan, the records of every milestone, the run profile, the test scripts, the research site and the history. The project overview is in the top-level [README](../README.md).

## Current state

Inkling 2 Mini is optimised: the owner accepted release v0.4.5 on 3 December 2026. Two upstream updates are merged. Mellum 2.1 (v0.5) is in progress: steps v0.5.1-v0.5.5 and the MTP draft test are done (Mellum now runs with its draft, +20-35% answer speed); v0.5.6, a higher-quality file comparison, is next. The model targets and their order are in [MODEL-SUPPORT-MATRIX.md](docs/MODEL-SUPPORT-MATRIX.md). For the exact point to resume from, read the "RESUME HERE" section of [PROJECT-HANDOVER.md](docs/PROJECT-HANDOVER.md).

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
| `docs/INKLING-ACCEPTANCE.md` | The Inkling completion checklist and acceptance policy |
| `docs/Q2-GROUPED-GEMM.md`, `docs/MXFP4-GROUPED-GEMM.md` | Research notes on two closed experiments |
| `docs/PUBLISHING.md` | How the research site is updated and checked |
| `docs/latest-benchmarks.csv`, `docs/archive-inventory.tsv` | Benchmark rows and the index of evidence archives |
| `runtime-env.sh` | The run profile: source it in Bash to set oneAPI, the build folder, the model and the accepted switches |
| `scripts/` | Test campaigns, samplers and site update scripts, named by milestone |
| `oddly-llama-site-v3/` | The research site: home, benchmarks, showcase, report and devlog. Open `index.html` in a browser |
| `SKILL.md`, `references/` | The site publisher workflow and its reference material, plus older site and result archives |
| `history/` | Early patches and context files from v0.1 to v0.3d; see its README |

Raw logs and evidence archives live in `Testing/` on the test machine and are not committed. The records name the files they rely on.
