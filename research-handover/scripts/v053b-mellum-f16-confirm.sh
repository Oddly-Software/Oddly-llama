#!/bin/bash
# v0.5.3b Mellum 2.1 (4 Dec 2026): confirm the v0.5.3a screen. Eight counterbalanced sessions F32 + bounded schedule
# (0, release profile) against F16 + unbounded schedule (1), a bounded F16 control for the schedule flag, a second
# batched KL run and a decode KL run at F16, all against the v0.5.1 CPU-only references.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
MODEL=/mnt/Data/Projects/Models/JetBrains/Mellum-2.1-12B-A2.5B/Mellum2.1-12B-A2.5B-Instruct-Q4_K_M.gguf
MON=${MON:-Testing/logs/v04-kernel-monitor-20261203.log}
OUT=${OUT:-Testing/logs/v053b-mellum-f16-20261204}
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
cfg() { # 0 = F32 bounded, 1 = F16 unbounded, c = F16 bounded
  case $1 in
    0) export GGML_SYCL_DYNAMIC_PRECISION=F32 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F32 GGML_SYCL_MMID_SCHED=1 ;;
    1) export GGML_SYCL_DYNAMIC_PRECISION=F16 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F16 GGML_SYCL_MMID_SCHED=3 ;;
    c) export GGML_SYCL_DYNAMIC_PRECISION=F16 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F16 GGML_SYCL_MMID_SCHED=1 ;;
  esac
}
BENCH=(-m "$MODEL" -ngl 99 -p 512,1024,4096 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 3 -o jsonl)

s=0
for c in 0 1 1 0 1 0 0 1; do
  s=$((s+1)); cfg $c
  run perf-s$s-cfg$c "$BIN/llama-bench" "${BENCH[@]}" || exit 1
  sleep 20
done
cfg c
GGML_SYCL_TRACE_MMID=1 run trace-cfgc "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 0 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1 || exit 1
run perf-cfgc "$BIN/llama-bench" "${BENCH[@]}" || exit 1

cfg 1
run kl-b512-cfg1-b "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 512 -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$REF/cpu-ref-b512.kld" --kl-divergence || exit 1
run kl-ub1-cfg1 "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 1 --chunks 2 -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$REF/cpu-ref-ub1.kld" --kl-divergence || exit 1
echo V053B_DONE
