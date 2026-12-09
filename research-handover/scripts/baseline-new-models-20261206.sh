#!/bin/bash
# Baseline for three new targets (6 Dec 2026): LFM2.5 24B-A2B, Ternary Bonsai 2.5 27B (Q2_0), MiniCPM5 15B-A2.5B.
# Same method as the Mellum v0.5.1 baseline, on the merged build (build-b580-sync-20261206, includes the
# Q2_0 GET_ROWS fix) and the release profile, plus a context-fit sweep with F16 and Q8_0 KV.
# Per model: dispatch, expert route trace, timing, CPU-only references, the card against them, fit sweep.
# A failed run (for example out of memory) is recorded and the batch goes on; a GPU reset stops everything.
# Run with plain bash while the kernel monitor is live. Completed runs are skipped on a rerun.
# MODELS="lfm bonsai minicpm5" selects models; STEPS="ops dispatch perf ref kl fit" selects steps.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
export BIN="$PROJECT_ROOT/build-b580-sync-20261206/bin"
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
BASE=${BASE:-Testing/logs/baseline-new-models-20261206}
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
WRAP=research-handover/scripts/v04-monitored-run.py
M=/mnt/Data/Projects/Models
MODELS=${MODELS:-"lfm bonsai minicpm5"}
STEPS=${STEPS:-"ops dispatch perf ref kl fit"}
declare -A FILE=(
  [lfm]=$M/LiquidAI/LFM2.5-24B-A2B/LFM2.5-24B-A2B-UD-Q2_K_XL.gguf
  [bonsai]=$M/PrismML/Ternary-Bonsai-2.5-27B/Ternary-Bonsai-2.5-27B-Q2_0.gguf
  [minicpm5]=$M/OpenBMB/MiniCPM5-15B-A2.5B/MiniCPM5-15B-A2.5B-Q4_K_M.gguf
)
# context depths for the fit sweep (each model's own maximum is the last entry)
declare -A DEPTHS=(
  [lfm]="0,16384,32768,65536,130000"
  [bonsai]="0,16384,32768,65536,131072,260000"
  [minicpm5]="0,16384,32768,65536,131072,262144,520000"
)
mkdir -p "$BASE"

run() { # prefix cmd...; returns the command's status, stops the batch on a reset or lost monitor
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  python3 "$WRAP" --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$prefix rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
  sleep 10
  return $rc
}

# backend tests for the operations these models add (shared, once)
OUT=$BASE/ops
mkdir -p "$OUT"
if [[ " $STEPS " == *" ops "* ]]; then
  for op in GET_ROWS SSM_CONV GATED_DELTA_NET MUL_MAT MUL_MAT_ID; do
    run ops-$op "$BIN/test-backend-ops" test -o $op -b SYCL0
  done
fi

for m in $MODELS; do
  MODEL=${FILE[$m]}
  OUT=$BASE/$m
  mkdir -p "$OUT"
  { date -Is; git rev-parse HEAD; git status --short | head -20; echo "BIN=$BIN MODEL=$MODEL"
    sha256sum "$BIN"/{llama-bench,llama-perplexity}; env | grep -E '^(GGML_|ONEAPI_|SYCL_|UR_)' | sort
  } > "$OUT/preflight-$(date +%H%M%S).txt" 2>&1
  for step in $STEPS; do case $step in
  dispatch)
    # which operations run on SYCL0 and how many graph splits, batched prompt and single-token answers
    GGML_SCHED_DEBUG=2 run dispatch-p512 "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 0 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1 -v
    GGML_SCHED_DEBUG=2 run dispatch-tg "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 0 -n 4 -fa 1 -ctk f16 -ctv f16 -r 1 -v
    [ $m != bonsai ] && GGML_SYCL_TRACE_MMID=1 run mmid-trace "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 2 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1
    ;;
  perf)
    # release profile (F32) twice, then Mellum's F16 setting twice, alternating
    for s in 1 2 3 4; do
      if [ $((s % 2)) = 1 ]; then p=F32; else p=F16; fi
      GGML_SYCL_DYNAMIC_PRECISION=$p GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=$p \
        run perf-s$s-$p "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512,1024 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 3 -o jsonl
      sleep 10
    done
    ;;
  ref)
    # CPU-only references (no SYCL0 buffers), batched all chunks and decode 2 chunks
    for mode in b512 ub1; do
      if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
      run cpu-ref-$mode "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -dev none -ngl 0 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-$mode.kld"
    done
    ;;
  kl)
    # the card against the CPU-only references; batched twice, since single runs vary
    for mode in b512 ub1; do
      [ -e "$OUT/cpu-ref-$mode.kld" ] || { echo "no reference $m $mode"; continue; }
      if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); reps="a b"; else extra=(-b 512 -ub 1); chunks=(--chunks 2); reps="a"; fi
      for r in $reps; do
        run kl-$mode-$r "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-$mode.kld" --kl-divergence
      done
    done
    ;;
  fit)
    # how much conversation memory fits: one session per depth, F16 then Q8_0 KV; out of memory is a result
    for kv in f16 q8_0; do
      for d in ${DEPTHS[$m]//,/ }; do
        run fit-$kv-d$d "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 32 -d $d -b 512 -ub 512 -fa 1 -ctk $kv -ctv $kv -r 1 -o jsonl
      done
    done
    ;;
  ops) ;;
  esac; done
done
echo BASELINE_NEW_MODELS_DONE
