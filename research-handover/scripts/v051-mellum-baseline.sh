#!/bin/bash
# v0.5.1 Mellum 2.1 baseline (4 Dec 2026): load, dispatch trace, expert route trace, timing, CPU-only references
# and the card scored against them, on the current build and release profile with no Mellum-specific changes.
# Run with plain bash while the kernel monitor is live; stops on a GPU reset.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
MODEL=/mnt/Data/Projects/Models/JetBrains/Mellum-2.1-12B-A2.5B/Mellum2.1-12B-A2.5B-Instruct-Q4_K_M.gguf
MON=${MON:-Testing/logs/v04-kernel-monitor-20261203.log}
OUT=${OUT:-Testing/logs/v051-mellum-baseline-20261204}
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
WRAP=research-handover/scripts/v04-monitored-run.py
mkdir -p "$OUT"

# 0. what was run
{
  date -Is; git rev-parse HEAD; git status --short | head -20; echo "BIN=$BIN"
  sha256sum "$BIN"/{llama-bench,llama-perplexity,llama-cli}
  env | grep -E '^(GGML_|ONEAPI_|SYCL_|UR_)' | sort
} > "$OUT/preflight.txt" 2>&1

run() { # prefix cmd...
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  python3 "$WRAP" --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$prefix rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo STOP; exit $rc; fi
  return $rc
}

# 1. dispatch: which operations run on SYCL0 and how many graph splits, batched prompt and single-token answers
GGML_SCHED_DEBUG=2 run dispatch-p512 "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 0 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1 -v || exit 1
GGML_SCHED_DEBUG=2 run dispatch-tg "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 0 -n 4 -fa 1 -ctk f16 -ctv f16 -r 1 -v || exit 1

# 2. expert route trace (correctness/trace only, never timed)
GGML_SYCL_TRACE_MMID=1 run mmid-trace "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 2 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1 || exit 1

# 3. timing: four identical sessions to see the spread, 20 s apart
for s in 1 2 3 4; do
  run perf-s$s "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 128,256,512,1024 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 3 -o jsonl || exit 1
  sleep 20
done

# 4. CPU-only references (no SYCL0 buffers), batched all chunks and decode 2 chunks
for mode in b512 ub1; do
  if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
  run cpu-ref-$mode "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -dev none -ngl 0 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-$mode.kld" || exit 1
done

# 5. the card scored against the CPU-only references; batched twice, since single runs vary
for mode in b512 ub1; do
  if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); reps="a b"; else extra=(-b 512 -ub 1); chunks=(--chunks 2); reps="a"; fi
  for r in $reps; do
    run kl-$mode-$r "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-$mode.kld" --kl-divergence || exit 1
  done
done
echo V051_BASELINE_DONE
