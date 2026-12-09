#!/bin/bash
# v0.5.3a Mellum 2.1 screen (4 Dec 2026): the grouped expert GEMM already covers Q4_K and Q8_0 but is gated off at
# F32 dynamic precision (release profile). Try TF32/BF16/F16, with the expert schedule bounded (1) and unbounded (3):
# route trace, one timing session each, and batched KL against the v0.5.1 CPU-only reference. Screening only;
# the chosen setting gets counterbalanced sessions afterwards. Run with plain bash while the kernel monitor is live.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
MODEL=/mnt/Data/Projects/Models/JetBrains/Mellum-2.1-12B-A2.5B/Mellum2.1-12B-A2.5B-Instruct-Q4_K_M.gguf
MON=${MON:-Testing/logs/v04-kernel-monitor-20261203.log}
OUT=${OUT:-Testing/logs/v053a-mellum-precision-20261204}
REF=Testing/logs/v051-mellum-baseline-20261204
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
WRAP=research-handover/scripts/v04-monitored-run.py
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; echo "BIN=$BIN"; sha256sum "$BIN"/{llama-bench,llama-perplexity}; } > "$OUT/preflight.txt"

run() { # prefix cmd...
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  python3 "$WRAP" --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$prefix rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo STOP; exit $rc; fi
  return $rc
}

for cfg in F32-1 TF32-1 TF32-3 BF16-3 F16-3; do
  prec=${cfg%-*}; sched=${cfg#*-}
  export GGML_SYCL_DYNAMIC_PRECISION=$prec GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=$prec GGML_SYCL_MMID_SCHED=$sched
  GGML_SYCL_TRACE_MMID=1 run trace-$cfg "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 0 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1 || exit 1
  run perf-$cfg "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512,1024 -n 128 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 3 -o jsonl || exit 1
  run kl-b512-$cfg "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 512 -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$REF/cpu-ref-b512.kld" --kl-divergence || exit 1
  sleep 15
done
echo V053A_DONE
