# History

Files from the early Inkling work, moved here from the top of the repository on 3 December 2026 (owner decision). Nothing in the current build or scripts uses them. They are kept so the record of each step stays complete. The version labels match the milestones in [../docs/MASTER-ROADMAP.md](../docs/MASTER-ROADMAP.md).

| File | What it is |
|---|---|
| `sycl-scaled-matmul-v0.1.patch` | v0.1: external weight scaling in the SYCL matrix multiplication |
| `sycl-residency-diagnostics-v0.2a.patch` | v0.2a: diagnostics for where model weights are placed |
| `sycl-residency-v0.2b.patch` | v0.2b: keep scaled weights resident on the GPU |
| `sycl-inkling-tests-v0.3a.patch` | v0.3a: expanded numerical regression tests for Inkling |
| `sycl-weight-scale-sync-v0.3b.patch` | v0.3b: asynchronous weight scale handling |
| `sycl-weight-scale-sync-trace-v0.3b1.patch` | v0.3b.1: report the effective weight scale synchronisation mode |
| `sycl-mmid-dispatch-trace-v0.3c1.patch` | v0.3c.1: trace which path each mixture-of-experts multiplication takes |
| `sycl-nvfp4-mmvq-scale-v0.3c2.patch` | v0.3c.2: NVFP4 weight scale fusion in the single-token path |
| `sycl-nvfp4-perf-cases-v0.3c2b1.patch` | v0.3c.2b.1: NVFP4 performance test cases |
| `sycl-nvfp4-grouped-gemm-v0.3d2a.patch` | v0.3d.2a: experimental GPU-resident NVFP4 grouped GEMM |
| `inkling-sycl-patch-context.txt` | Source excerpts gathered as context for the first patches |
| `inkling-sycl-v02-context.tar.gz`, `-v03-`, `-v03c-` | Source snapshots sent as context for v0.2, v0.3 and v0.3c |
| `benchmark-b580.sh` | The first Arc B580 benchmark script (Gemma 4 12B, before Inkling). Its paths point at an old folder layout and will not run as is |
| `benchmark-b580-combined.txt` | Output of that script |

Every patch here is already part of the source history on `main`; do not apply them again.
