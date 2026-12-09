# Source this file in Bash, do not run as root.
source /opt/intel/oneapi/setvars.sh --force || return 1
export PATH="$PATH:/usr/sbin:/sbin"
export PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
export TEST_DIR="$PROJECT_ROOT/Testing"
export LOG_DIR="$TEST_DIR/logs" BENCH_DIR="$TEST_DIR/benchmarks" VALIDATION_DIR="$TEST_DIR/validation" ARCHIVE_DIR="$TEST_DIR/archives"
# BIN: the build folder; set BIN before sourcing to use your own (default: our current build)
export BIN="${BIN:-$PROJECT_ROOT/build-b580-sync-20261209/bin}"
export MODEL=/mnt/Data/Projects/Models/ThinkingMachines/Inkling-2-Mini/Inkling-2-Mini-UD-Q2_K_XL.gguf
export REF_DIR="$VALIDATION_DIR/validation-v03b4"
export ONEAPI_DEVICE_SELECTOR=level_zero:gpu SYCL_UR_USE_LEVEL_ZERO_V2=0 UR_LOADER_USE_LEVEL_ZERO_V2=0 UR_L0_ENABLE_RELAXED_ALLOCATION_LIMITS=1
export GGML_SYCL_ENABLE_OPT=1 GGML_SYCL_ENABLE_DNN=1 GGML_SYCL_ENABLE_GRAPH=0 GGML_SYCL_ENABLE_VMM=0 GGML_SYCL_ENABLE_FUSION=0 GGML_SYCL_ENABLE_FLASH_ATTN=1 GGML_SYCL_USE_LEVEL_ZERO_API=1
export GGML_SYCL_WEIGHT_SCALE_SYNC_MODE=3 GGML_SYCL_MMVQ_SCALE_FUSION=0 GGML_SYCL_MMID_SCHED=1 GGML_SYCL_MMID_ESIMD=1
export GGML_SYCL_XMX_GATHER_TYPES=-1 GGML_SYCL_XMX_GATHER_SHAPES=255 GGML_SYCL_ENABLE_XMX_ESIMD=1
export GGML_SYCL_DYNAMIC_PRECISION=F32 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F32 GGML_SYCL_NVFP4_GROUPED_GEMM=0
# Experimental Q2_0 grouped GEMM remains disabled by default.
export GGML_SYCL_Q2_0_GROUPED_GEMM=0
# Inkling release profile (v0.4.1, 3 Dec 2026): run the relative position bias inside SYCL flash attention.
# Without it every attention layer runs on the CPU. Compiled default stays 0; set 0 here to compare.
export GGML_SYCL_FA_INDEXED_BIAS=${GGML_SYCL_FA_INDEXED_BIAS:-1}
# Release profile (review item U3, 8 Dec 2026): convert a weight for the library GEMM in slices of at most 256 MB.
# Without it a 512-token batch that scores every token (KL, perplexity) runs out of card memory on vocabulary-sized
# output weights (Qwen 3.8 27B, Ternary Bonsai 27B, Gemma 4 12B). Compiled default stays 0; set 0 here to compare.
export GGML_SYCL_MUL_MAT_SLICE_MB=${GGML_SYCL_MUL_MAT_SLICE_MB:-256}
# Release profile (review item U5, 8 Dec 2026): ask oneDNN for matmul kernels that give the same result on every run.
# Without it the same question gives slightly different answers from run to run (prompt reading is not repeatable).
# Compiled default stays 0; set 0 here to compare.
export GGML_SYCL_DNN_DETERMINISTIC=${GGML_SYCL_DNN_DETERMINISTIC:-1}
# Release profile (review item U6, 8 Dec 2026): put dense Q2_0 weights in the reordered layout on first use so writing
# takes the fast one-word kernel. Ternary Bonsai 2.5 27B writes 3.6x faster, Bonsai 2 9B 2.5x; same accuracy.
# Compiled default stays 0; set 0 here to compare.
export GGML_SYCL_Q2_0_REORDER=${GGML_SYCL_Q2_0_REORDER:-1}
export GGML_SYCL_FA_DPAS_Q8_DIRECT=${GGML_SYCL_FA_DPAS_Q8_DIRECT:-1}
unset GGML_SYCL_TRACE_MMID LLAMA_TRACE_WEIGHT_PLACEMENT GGML_TRACE_SCHED_COPIES
