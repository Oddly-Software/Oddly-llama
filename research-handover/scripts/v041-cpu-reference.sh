#!/bin/bash
# v0.4.1 independent reference: CPU-only run (native f32 indexed bias), then GPU OFF (dense f16 mask on CPU FA)
# and GPU ON (SYCL indexed bias) scored against it. Run with plain bash after GPU timing is finished.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
MON=Testing/logs/v04-kernel-monitor-20261203.log
OUT=${OUT:-Testing/logs/v041-cpu-reference-20261203}
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
mkdir -p "$OUT"
run() { # prefix gate cmd...
  local prefix=$1 gate=$2; shift 2
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  GGML_SYCL_FA_INDEXED_BIAS=$gate python3 Testing/scripts/v04-monitored-run.py --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$prefix rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo STOP; exit $rc; fi
  return $rc
}
for mode in ub1 b512; do
  if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
  base="$OUT/cpu-ref-$mode.kld"
  run cpu-ref-$mode 0 "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -dev none -ngl 0 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$base" || exit 1
  for g in 0 1; do
    run kl-$mode-bias$g-vs-cpu $g "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$base" --kl-divergence || exit 1
  done
done
echo CPUREF_DONE
