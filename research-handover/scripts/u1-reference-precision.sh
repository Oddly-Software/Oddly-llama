#!/bin/bash
# Review item U1 (8 Dec 2026): is part of the card's measured accuracy gap on the reference side? The usual
# CPU-only references come from the icx build, where ggml-cpu is compiled with icx's default -fp-model=fast.
# A: gcc CPU-only build scored against the icx reference (how far apart the two references are).
# B: gcc references saved. C: the card (release profile) scored against the gcc references.
# P: CPU-only icx build with -fp-model=precise everywhere, scored against the gcc reference (is fast maths the cause?).
# MODELS="qwen3vl gemma-e4b", STEPS="A B C" and MODES="b512 ub1" select. Completed runs are skipped on a rerun.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
GCCBIN=${GCCBIN:-build-cpu-gcc-20261208/bin}
PRECBIN=${PRECBIN:-build-cpu-icx-precise-20261208/bin}
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
BASE=${BASE:-Testing/logs/u1-reference-precision-20261208}
OLD=Testing/logs/overnight-20261208
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
WRAP=research-handover/scripts/v04-monitored-run.py
M=/mnt/Data/Projects/Models
MODELS=${MODELS:-"qwen3vl gemma-e4b"}
STEPS=${STEPS:-"A B C"}
MODES=${MODES:-"b512 ub1"}
declare -A FILE=(
  [qwen3vl]=$M/Qwen/Qwen3-VL-8B/Qwen3-VL-8B-Instruct-UD-Q4_K_XL.gguf
  [gemma-e4b]=$M/Google/Gemma-4-E4B/gemma-4-E4B-it-UD-Q4_K_XL.gguf
  [gemma12-qat]=$M/Google/Gemma-4-12B-it-QAT/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf
  [gemma12-ud]=$M/Google/Gemma-4-12B-it-UD/gemma-4-12b-it-UD-Q5_K_XL.gguf
  [lfm]=$M/LiquidAI/LFM2.5-24B-A2B/LFM2.5-24B-A2B-UD-Q2_K_XL.gguf
  [minicpm5]=$M/OpenBMB/MiniCPM5-15B-A2.5B/MiniCPM5-15B-A2.5B-Q4_K_M.gguf
  [ornith]=$M/Ornith-AI/Ornith-1.5-9B/Ornith-1.5-9B-Q6_K.gguf
)

run() { # prefix cmd...; stops on a reset signature or a lost monitor
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  python3 "$WRAP" --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$(date +%H:%M) $m $prefix rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
  return $rc
}

for m in $MODELS; do
  OUT=$BASE/$m; MODEL=${FILE[$m]}
  mkdir -p "$OUT"
  for mode in $MODES; do
    if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
    common=(-m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -fa on -ctk f16 -ctv f16)
    for step in $STEPS; do case $step in
    A) run gcc-vs-icxref-$mode "$GCCBIN/llama-perplexity" "${common[@]}" -ngl 0 -t 12 --kl-divergence-base "$OLD/$m/cpu-ref-$mode.kld" --kl-divergence ;;
    B) run gccref-$mode "$GCCBIN/llama-perplexity" "${common[@]}" -ngl 0 -t 12 --kl-divergence-base "$OUT/gcc-ref-$mode.kld" ;;
    C) [ -e "$OUT/gcc-ref-$mode.kld" ] && run card-vs-gccref-$mode "$BIN/llama-perplexity" "${common[@]}" -ngl 99 --kl-divergence-base "$OUT/gcc-ref-$mode.kld" --kl-divergence ;;
    P) [ -e "$OUT/gcc-ref-$mode.kld" ] && run precise-vs-gccref-$mode "$PRECBIN/llama-perplexity" "${common[@]}" -ngl 0 -t 12 --kl-divergence-base "$OUT/gcc-ref-$mode.kld" --kl-divergence ;;
    esac; done
  done
done
