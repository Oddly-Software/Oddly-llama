#!/usr/bin/env bash
# Review item U3 (8 December 2026): batched KL on the three models whose 512-token run crashed with
# "out of resources", now with GGML_SYCL_MUL_MAT_SLICE_MB set. Same commands as the overnight batch
# (overnight-20261208-all-models.sh, kl mode b512) against the same processor references.
# Usage: bash research-handover/scripts/u3-mul-mat-slices.sh [model ...]   (run with bash, not under set -u)
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null || exit 1
export BIN="$PWD/build-b580-u3/bin"
export GGML_SYCL_MUL_MAT_SLICE_MB=${GGML_SYCL_MUL_MAT_SLICE_MB:-256}

MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
WRAP=research-handover/scripts/v04-monitored-run.py
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
REFS=Testing/logs/overnight-20261208
OUTROOT=Testing/logs/u3-mul-mat-slices-20261208

declare -A MODELS=(
  [gemma12-ud]=/mnt/Data/Projects/Models/Google/Gemma-4-12B-it-UD/gemma-4-12b-it-UD-Q5_K_XL.gguf
  [qwen38]=/mnt/Data/Projects/Models/Qwen/Qwen3.8-27B/Qwen3.8-27B-UD-Q2_K_XL.gguf
  [bonsai]=/mnt/Data/Projects/Models/PrismML/Ternary-Bonsai-2.5-27B/Ternary-Bonsai-2.5-27B-Q2_0.gguf
)
LIST=("$@"); [ ${#LIST[@]} -eq 0 ] && LIST=(gemma12-ud qwen38 bonsai)
[ "$1" = --recheck ] && LIST=()

for m in "${LIST[@]}"; do
  OUT="$OUTROOT/$m"; mkdir -p "$OUT"
  for p in F32 F16; do
    prefix="$OUT/kl-b512-${p,,}-slice$GGML_SYCL_MUL_MAT_SLICE_MB"
    [ -e "$prefix-summary.json" ] && { echo "skip $prefix"; continue; }
    GGML_SYCL_DYNAMIC_PRECISION=$p GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=$p \
      python3 "$WRAP" --prefix "$prefix" --monitor-log "$MON" --interval 1 -- \
      "$BIN/llama-perplexity" -m "${MODELS[$m]}" -f "$CORPUS" -c 512 -b 512 -ub 512 -ngl 99 -fa on -ctk f16 -ctv f16 \
      --kl-divergence-base "$REFS/$m/cpu-ref-b512.kld" --kl-divergence
    rc=$?; echo "$(date +%H:%M) $m $p rc=$rc"
    if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
    sleep 10
  done
done

# Optimised models, switch off against on (before promoting it into runtime-env.sh): the scores must not move.
# Same settings as sync-20261207-checks.sh steps C and E. Usage: bash research-handover/scripts/u3-mul-mat-slices.sh --recheck
[ "$1" = --recheck ] || exit 0
MELLUM=/mnt/Data/Projects/Models/JetBrains/Mellum-2.1-12B-A2.5B-bartowski/Mellum2.1-12B-A2.5B-Instruct-Q5_K_S.gguf
for s in 0 256; do
  OUT="$OUTROOT/inkling"; mkdir -p "$OUT"
  ( export GGML_SYCL_DYNAMIC_PRECISION=F32 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F32 GGML_SYCL_MMID_SCHED=1 \
           GGML_SYCL_Q5_0_GROUPED_GEMM=0 GGML_SYCL_Q5_1_GROUPED_GEMM=0 GGML_SYCL_MUL_MAT_SLICE_MB=$s
    python3 "$WRAP" --prefix "$OUT/kl-b512-slice$s" --monitor-log "$MON" --interval 1 -- \
      "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 512 -ngl 99 -fa on -ctk f16 -ctv f16 \
      --kl-divergence-base Testing/logs/v041-cpu-reference-20261203/cpu-ref-b512.kld --kl-divergence )
  rc=$?; echo "$(date +%H:%M) inkling slice$s rc=$rc"; [ $rc -eq 3 ] || [ $rc -eq 4 ] && exit $rc; sleep 10
  OUT="$OUTROOT/mellum"; mkdir -p "$OUT"
  ( export $(python3 -c "import json;print(' '.join(f'{k}={v}' for k,v in json.load(open('benches/oddly-bench/models.json'))['mellum-2.1']['env'].items()))")
    export GGML_SYCL_MUL_MAT_SLICE_MB=$s
    python3 "$WRAP" --prefix "$OUT/kl-b512-slice$s" --monitor-log "$MON" --interval 1 -- \
      "$BIN/llama-perplexity" -m "$MELLUM" -f "$CORPUS" -c 512 -b 512 -ub 512 -ngl 99 -fa on -ctk f16 -ctv f16 \
      --kl-divergence-base Testing/logs/v056-mellum-files-20261207/cpu-ref-q5ks.kld --kl-divergence )
  rc=$?; echo "$(date +%H:%M) mellum slice$s rc=$rc"; [ $rc -eq 3 ] || [ $rc -eq 4 ] && exit $rc; sleep 10
done
