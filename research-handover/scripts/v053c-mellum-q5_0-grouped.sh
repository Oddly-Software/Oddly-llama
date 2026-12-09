#!/bin/bash
# v0.5.3c Mellum 2.1 (4 Dec 2026): GGML_SYCL_Q5_0_GROUPED_GEMM (new, off by default) moves the Q5_0 expert-down
# projections onto the grouped expert GEMM. Backend tests with the switch off and on, a route trace, eight
# counterbalanced sessions at F16 + unbounded schedule with the switch off (0) and on (1), batched and decode KL
# against the v0.5.1 CPU-only references, and an Inkling check on the new build with its release profile.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
NEW_BIN="$PROJECT_ROOT/build-b580-v053/bin"
INKLING="$MODEL"
MELLUM=/mnt/Data/Projects/Models/JetBrains/Mellum-2.1-12B-A2.5B/Mellum2.1-12B-A2.5B-Instruct-Q4_K_M.gguf
MON=${MON:-Testing/logs/v04-kernel-monitor-20261203.log}
OUT=${OUT:-Testing/logs/v053c-mellum-q5_0-20261204}
REF=Testing/logs/v051-mellum-baseline-20261204
IREF=Testing/logs/v041-cpu-reference-20261203
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
WRAP=research-handover/scripts/v04-monitored-run.py
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; git status --short | head; sha256sum "$NEW_BIN"/{llama-bench,llama-perplexity,test-backend-ops}; } > "$OUT/preflight.txt"

run() { # prefix cmd...
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  python3 "$WRAP" --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$prefix rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo STOP; exit $rc; fi
  return $rc
}
mellum() { # $1 = Q5_0 switch
  export GGML_SYCL_DYNAMIC_PRECISION=F16 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F16 GGML_SYCL_MMID_SCHED=3 GGML_SYCL_Q5_0_GROUPED_GEMM=$1
}

# 1. backend tests: release profile (F32), then F16 with the switch off and on; trace the Q5_0 route in the last
run ops-mmid-f32 "$NEW_BIN/test-backend-ops" test -o MUL_MAT_ID -b SYCL0 || exit 1
mellum 0; run ops-mmid-f16-q5off "$NEW_BIN/test-backend-ops" test -o MUL_MAT_ID -b SYCL0 || exit 1
mellum 1; GGML_SYCL_TRACE_MMID=1 run ops-mmid-f16-q5on "$NEW_BIN/test-backend-ops" test -o MUL_MAT_ID -b SYCL0 || exit 1
run ops-mm-f16-q5on "$NEW_BIN/test-backend-ops" test -o MUL_MAT -b SYCL0 || exit 1

# 2. full-model route trace with the switch on
mellum 1; GGML_SYCL_TRACE_MMID=1 run trace-q5on "$NEW_BIN/llama-bench" -m "$MELLUM" -ngl 99 -p 512 -n 0 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1 || exit 1

# 3. timing, eight sessions
s=0
for c in 0 1 1 0 1 0 0 1; do
  s=$((s+1)); mellum $c
  run perf-s$s-q5$c "$NEW_BIN/llama-bench" -m "$MELLUM" -ngl 99 -p 512,1024,4096 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 3 -o jsonl || exit 1
  sleep 20
done

# 4. accuracy with the switch on
mellum 1
for r in a b; do
  run kl-b512-q5on-$r "$NEW_BIN/llama-perplexity" -m "$MELLUM" -f "$CORPUS" -c 512 -b 512 -ub 512 -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$REF/cpu-ref-b512.kld" --kl-divergence || exit 1
done
run kl-ub1-q5on "$NEW_BIN/llama-perplexity" -m "$MELLUM" -f "$CORPUS" -c 512 -b 512 -ub 1 --chunks 2 -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$REF/cpu-ref-ub1.kld" --kl-divergence || exit 1

# 5. Inkling on the new build, release profile (no Q5_0 in Inkling, so this checks nothing else moved)
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
unset GGML_SYCL_Q5_0_GROUPED_GEMM
run inkling-kl-b512 "$NEW_BIN/llama-perplexity" -m "$INKLING" -f "$CORPUS" -c 512 -b 512 -ub 512 -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$IREF/cpu-ref-b512.kld" --kl-divergence || exit 1
run inkling-perf "$NEW_BIN/llama-bench" -m "$INKLING" -ngl 99 -p 512 -n 128 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 3 -o jsonl || exit 1
echo V053C_DONE
