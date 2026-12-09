#!/bin/bash
# Full check of the small models considered for the zeus home server (7 Dec 2026), on the B580.
# Same method as the new-model first look (baseline-new-models-20261206.sh): dispatch, timing (F32 and
# F16 alternating), CPU-only references, the card against them, context fit with F16 and Q8_0 KV; then the
# oddly-bench showcase (screenshots) and quick set with the planned server settings (models.json).
# A failed run is recorded and the batch goes on; a GPU reset stops everything. A model whose file is not
# there yet is waited for. Completed steps are skipped on a rerun.
# MODELS="qwen3.5-4b ..." selects models; STEPS="dispatch perf ref kl fit showcase quickset" selects steps.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
export BIN="$PROJECT_ROOT/build-b580-sync-20261206/bin"
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
BASE=${BASE:-Testing/logs/zeus-small-models-20261207}
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
WRAP=research-handover/scripts/v04-monitored-run.py
BENCH=benches/oddly-bench
M=/mnt/Data/Projects/Models
MODELS=${MODELS:-"qwen3.5-4b bonsai-2-9b lfm3-1.7b minicpm5-2b lfm2.5-8b-a1b"}
STEPS=${STEPS:-"dispatch perf ref kl fit showcase quickset"}
declare -A FILE=(
  [bonsai-2-9b]=$M/PrismML/Ternary-Bonsai-2-9B/Ternary-Bonsai-2-9B-Q2_0.gguf
  [qwen3.5-4b]=$M/Qwen/Qwen3.5-4B/Qwen3.5-4B-Q4_K_M.gguf
  [lfm3-1.7b]=$M/LiquidAI/LFM3-1.7B/LFM3-1.7B-Q8_0.gguf
  [minicpm5-2b]=$M/OpenBMB/MiniCPM5-2B/MiniCPM5-2B-Q8_0.gguf
  [lfm2.5-8b-a1b]=$M/LiquidAI/LFM2.5-8B-A1B/LFM2.5-8B-A1B-Q4_0.gguf
)
DEPTHS="0,16384,32768,65536"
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

bench_step() { # name cmd...; the bench runners use the monitor themselves; a done marker skips reruns
  local name=$1; shift
  [ -e "$OUT/$name.done" ] && { echo "skip $name"; return 0; }
  "$@" > "$OUT/$name.log" 2>&1
  local rc=$?; echo "$name rc=$rc"
  [ $rc -eq 0 ] && date -Is > "$OUT/$name.done"
  sleep 10
}

for m in $MODELS; do
  MODEL=${FILE[$m]}
  OUT=$BASE/$m
  mkdir -p "$OUT"
  until [ -e "$MODEL" ]; do echo "waiting for $MODEL"; sleep 60; done
  { date -Is; git rev-parse HEAD; git status --short | head -20; echo "BIN=$BIN MODEL=$MODEL"
    sha256sum "$MODEL" "$BIN"/{llama-bench,llama-perplexity,llama-server}; env | grep -E '^(GGML_|ONEAPI_|SYCL_|UR_)' | sort
  } > "$OUT/preflight-$(date +%H%M%S).txt" 2>&1
  for step in $STEPS; do case $step in
  dispatch)
    GGML_SCHED_DEBUG=2 run dispatch-p512 "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 0 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1 -v
    GGML_SCHED_DEBUG=2 run dispatch-tg "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 0 -n 4 -fa 1 -ctk f16 -ctv f16 -r 1 -v
    ;;
  perf)
    for s in 1 2 3 4; do
      if [ $((s % 2)) = 1 ]; then p=F32; else p=F16; fi
      GGML_SYCL_DYNAMIC_PRECISION=$p GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=$p \
        run perf-s$s-$p "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512,1024 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 3 -o jsonl
    done
    ;;
  ref)
    for mode in b512 ub1; do
      if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
      run cpu-ref-$mode "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -dev none -ngl 0 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-$mode.kld"
    done
    ;;
  kl)
    for mode in b512 ub1; do
      [ -e "$OUT/cpu-ref-$mode.kld" ] || { echo "no reference $m $mode"; continue; }
      if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); reps="a b"; else extra=(-b 512 -ub 1); chunks=(--chunks 2); reps="a"; fi
      for r in $reps; do
        run kl-$mode-$r "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-$mode.kld" --kl-divergence
      done
    done
    ;;
  fit)
    for kv in f16 q8_0; do
      for d in ${DEPTHS//,/ }; do
        run fit-$kv-d$d "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 32 -d $d -b 512 -ub 512 -fa 1 -ctk $kv -ctv $kv -r 1 -o jsonl
      done
    done
    ;;
  showcase)
    bench_step showcase python3 $BENCH/showcase/run_showcase.py --model $m --monitor-log "$MON" --out "$OUT/showcase"
    [ -e "$OUT/showcase.done" ] && bench_step showcase-shots python3 $BENCH/showcase/shoot_showcase.py "$OUT/showcase"
    ;;
  quickset)
    bench_step quickset python3 $BENCH/quickset/run_quickset.py --model $m --monitor-log "$MON" --out "$OUT/quickset"
    ;;
  esac; done
done
echo ZEUS_SMALL_MODELS_DONE
