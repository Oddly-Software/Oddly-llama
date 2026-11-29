# Start here

Extract this handover into a separate directory (e.g. Testing/handover). Ask the local coding agent to read AGENTS.md and all docs, reconcile the live repo, and execute v0.3d.3a. Merge AGENTS instructions with any existing repository guidance; do not replace existing files automatically. `runtime-env.sh` is an optional Bash environment helper. The references directory includes unchanged website V4, publisher skill, prior NVFP4 patch and latest two raw performance archives. Other historical archives are indexed by filename and checksum, not duplicated in this package; use original Testing/archives. Latest Q2 source snapshot is not bundled because it was not supplied; local agent has live source. No C++ patch for Q2_0 is claimed here.

Copy this task into the local agent:

“Read this handover and existing repository instructions. Verify live HEAD/build and reconcile state. Continue v0.3d.3a: inspect actual Q2_0 format and grouped GEMM implementation, propose and implement minimal independent default-off GPU-resident Q2_0 support, preserve fallback and single-token paths, build and perform focused correctness and dispatch tests. Stop on failure or GPU reset. Update the existing research website and devlog with f/f1 evidence and any new results using the publisher skill. Report changed files, exact commands, measured results, limitations and next stage. Do not push, deploy, change drivers or enable features by default without approval.”

Documentation reflects project history through v0.3d.2f.1. Latest benchmark CSV recomputed from original uploaded archive rows; earlier historical findings are carried from project reports. No tests executed on local GPU, no repository modifications or site rebuild performed in creating this handover.

## Revision 2 — complete roadmap
Read docs/MASTER-ROADMAP.md, docs/MODEL-SUPPORT-MATRIX.md and docs/INKLING-ACCEPTANCE.md before beginning. Complete Inkling first; secondary model optimisation is blocked until owner acceptance. The bundled V4 website remains unchanged and must be reconciled with the revised roadmap and f/f1 results during the next local rebuild.
