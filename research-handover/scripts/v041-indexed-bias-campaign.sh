#!/bin/bash
# v0.4.1 SYCL flash attention indexed bias: dispatch, numerical (batched + decode), then counterbalanced timing.
# Conservative profile otherwise (F32, grouped gates OFF). Run with plain bash.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
MON=Testing/logs/v04-kernel-monitor-20261203.log
OUT=${OUT:-Testing/logs/v041-indexed-bias-20261203}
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

# 1. dispatch: where FLASH_ATTN_EXT runs, and graph splits
for g in 0 1; do
  GGML_SCHED_DEBUG=2 run dispatch-bias$g $g "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 64 -n 0 -fa 1 -r 1 -v
done

# 2. numerical: OFF reference, then OFF/ON/ON/OFF KL, batched (ub512, all chunks) and decode (ub1, 2 chunks)
for mode in b512 ub1; do
  if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
  base="$OUT/ref-$mode.kld"
  run ref-$mode 0 "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$base" || exit 1
  i=0
  for g in 0 1 1 0; do
    i=$((i+1))
    run kl-$mode-$i-bias$g $g "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$base" --kl-divergence || exit 1
  done
done

# 3. timing: eight independent sessions, order 0 1 1 0 1 0 0 1, depth 0 and 4096
s=0
for g in 0 1 1 0 1 0 0 1; do
  s=$((s+1))
  run perf-s$s-bias$g $g "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 128 -d 0,4096 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 2 -o jsonl
  sleep 20
done
echo CAMPAIGN_DONE
