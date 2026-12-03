#!/bin/bash
# v0.4.5 open items: (A) TF32/BF16/F16 release-profile KL against the CPU-only reference, batched and decode;
# (B) TG256 with TG128 and PP512 in eight counterbalanced sessions, indexed bias off/on. Run with plain bash.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
MON=Testing/logs/v04-kernel-monitor-20261203.log
REF=Testing/logs/v041-cpu-reference-20261203
OUT=${OUT:-Testing/logs/v045-open-items-20261203}
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
mkdir -p "$OUT"
run() { # prefix cmd...
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  python3 Testing/scripts/v04-monitored-run.py --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$prefix rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo STOP; exit $rc; fi
  return $rc
}
for p in TF32 BF16 F16; do
  for mode in b512 ub1; do
    if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
    run kl-$p-$mode-vs-cpu env GGML_SYCL_FA_INDEXED_BIAS=1 GGML_SYCL_DYNAMIC_PRECISION=$p GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=$p "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$REF/cpu-ref-$mode.kld" --kl-divergence || exit 1
  done
done
s=0
for g in 0 1 1 0 1 0 0 1; do
  s=$((s+1))
  run perf-s$s-bias$g env GGML_SYCL_FA_INDEXED_BIAS=$g "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 2 -o jsonl
  sleep 20
done
echo OPEN_ITEMS_DONE
