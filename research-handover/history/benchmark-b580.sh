#!/usr/bin/env bash
set -o pipefail
ROOT="/mnt/Data/Projects/llama.cpp-master"
BIN="$ROOT/build-b580-2026.2-jit/bin"
MODEL="/mnt/Data/Projects/Models/Gemma-4-12B-it-qat/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf"
LOGDIR="$ROOT/benchmarks-b580-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$LOGDIR" || exit 1
if [[ -z "${SETVARS_COMPLETED:-}" ]]; then
    source /opt/intel/oneapi/setvars.sh
fi
[[ -x "$BIN/llama-bench" ]] || { echo 'ERROR: llama-bench not found'; exit 1; }
[[ -f "$MODEL" ]] || { echo 'ERROR: model not found'; exit 1; }
export ONEAPI_DEVICE_SELECTOR=level_zero:gpu
export SYCL_UR_USE_LEVEL_ZERO_V2=0
export UR_LOADER_USE_LEVEL_ZERO_V2=0
export GGML_SYCL_ENABLE_OPT=1
export GGML_SYCL_ENABLE_FLASH_ATTN=1
export UR_L0_ENABLE_RELAXED_ALLOCATION_LIMITS=1
run_bench() {
    local name="$1" dnn="$2" graph="$3" vmm="$4" l0="$5" batch="$6" ubatch="$7" cache="$8"
    printf '\n========== %s ==========\n' "$name"
    env GGML_SYCL_ENABLE_DNN="$dnn" \
        GGML_SYCL_ENABLE_GRAPH="$graph" \
        GGML_SYCL_ENABLE_VMM="$vmm" \
        GGML_SYCL_USE_LEVEL_ZERO_API="$l0" \
        timeout --kill-after=15s 600s \
        "$BIN/llama-bench" -m "$MODEL" -ngl 99 -fa 1 \
        -ctk "$cache" -ctv "$cache" -p 512,1024,2048 -n 128 \
        -b "$batch" -ub "$ubatch" -r 5 \
        2>&1 | tee "$LOGDIR/$name.log"
    local status=$?
    echo "Exit status: $status" | tee -a "$LOGDIR/$name.log"
    if [[ "$status" -ne 0 ]]; then
        echo "WARNING: Benchmark failed: $name"
    fi
    if [[ "$status" == 124 || "$status" == 137 || "$status" == 130 ]]; then
        echo 'Stopping suite after timeout, kill or interruption; inspect GPU state before continuing.'
        return 1
    fi
    return 0
}
run_bench '01-baseline' 0 0 0 0 512 256 f16 &&
run_bench '02-onednn' 1 0 0 0 512 256 f16 &&
run_bench '03-sycl-graph' 0 1 0 0 512 256 f16 &&
run_bench '04-level-zero-api' 0 0 0 1 512 256 f16 &&
run_bench '05-vmm' 0 0 1 0 512 256 f16 &&
run_bench '06-batch1024-ub512' 0 0 0 0 1024 512 f16 &&
run_bench '07-batch1024-ub1024' 0 0 0 0 1024 1024 f16 &&
run_bench '08-kv-q8' 0 0 0 0 512 256 q8_0 &&
run_bench '09-kv-q4' 0 0 0 0 512 256 q4_0
suite_status=$?
COMBINED="$ROOT/benchmark-b580-combined.txt"
for file in "$LOGDIR"/*.log; do
    printf '\n========== %s ==========\n' "$(basename "$file")"
    cat "$file"
done > "$COMBINED"
printf '\nSuite status: %s\nIndividual logs: %s\nCombined log: %s\n' "$suite_status" "$LOGDIR" "$COMBINED"
exit "$suite_status"
