# Oddly Llama — local agent instructions

Read `docs/PROJECT-HANDOVER.md`, `docs/Q2-GROUPED-GEMM.md`, `docs/VALIDATION.md` and `docs/PUBLISHING.md` before changing code. These describe a research fork, not upstream llama.cpp. Merge these instructions into existing AGENTS.md; do not overwrite owner instructions.

- Target Intel Arc B580, SYCL/Level Zero, Debian 13, Ryzen 2600, 16 GiB RAM. No CUDA dependency. Preserve CPU and other SYCL fallback paths; no unnecessary upstream rewrites.
- Inspect actual repository, Git status, build options and source before making changes. Do not assume proposed switches exist. Preserve historical patches and logs; keep generated evidence under Testing/. Never use git clean/reset --hard or force push.
- Current task: v0.3d.3a Q2_0 GPU-resident grouped GEMM. NVFP4 research is closed with opt-in retained, not production accepted. Do not rerun standalone NVFP4 campaigns unless needed to diagnose a new issue.
- Implement small reviewable commits, keep independent opt-in gates default OFF. Validate correctness and actual dispatch before timing; stop on GPU reset or numerical failure. Report measured versus projected results separately.
- Initialise oneAPI before using binaries. Avoid running builds/tests as root. Avoid heavy concurrent workloads and preserve the desktop GPU; obtain approval before driver/kernel changes, publishing or pushing.
- For each material update run the bundled publisher skill workflow. Update all five live pages, shared data, devlog with interactive visual and dated roadmap, and handover. Do not claim deployment without verification.
- Explain decisions in plain Australian English, with exact commands, evidence and limitations. Never invent measurements or claim tests were run if not executed.

## Mandatory model priority
Read `docs/MASTER-ROADMAP.md`, `docs/MODEL-SUPPORT-MATRIX.md` and `docs/INKLING-ACCEPTANCE.md`. Inkling exclusively remains the primary optimisation target until the release candidate gate is accepted by the owner. Other targets (Gemma-4-12B-it-qat, Gemma-4-12b-it-UD, Gemma4-26B-A4B, Qwen3.8-27B) are queued, not active. Preserve general compatibility and reusable implementations. The master roadmap supersedes abbreviated older sequencing.
