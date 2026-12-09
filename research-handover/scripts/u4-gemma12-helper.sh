#!/bin/bash
# Review item U4 (8 Dec 2026): Gemma 4 12B QAT with its MTP helper (mtp-gemma-4-12B-it.gguf). llama-server with the
# models.json setting (gemma-4-12b, 32K window), the nine showcase prompts, 768 answer tokens, no prompt cache.
#   A  screen, greedy, one session each: no helper, helper guessing 3, 4 and 5 words, no helper again
#   D  accuracy at the batch sizes the helper makes the model check (n+1 words): llama-perplexity at ub 1-5,
#      2 chunks, against the overnight processor-only one-word reference, and against a card ub 1 base
#      (card ub 1 repeated as the run-to-run control)
#   P  processor control: processor-only ub 1-4 (ub 1 as the repeat control) against the same processor one-word reference, to see whether
#      checking several words at once moves Gemma's predictions on the processor as much as on the card
#   B  confirm, greedy: CAND_N against no helper, eight alternating sessions
#   C  sampled: Gemma's recommended sampling, CAND_N against no helper, four alternating sessions
# Run with plain bash (oneAPI setvars.sh aborts under set -u).
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
M=/mnt/Data/Projects/Models/Google/Gemma-4-12B-it-QAT
MODEL=$M/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf
DRAFT=$M/mtp-gemma-4-12B-it.gguf
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
OUT=${OUT:-Testing/logs/u4-gemma12-helper-20261208}
STEPS=${STEPS:-"A"}
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; echo "BIN=$BIN STEPS=$STEPS CAND_N=${CAND_N:-}"
  env | grep '^GGML_SYCL' | sort; sha256sum "$BIN/llama-server" "$BIN/llama-perplexity"; } > "$OUT/preflight-$(date +%H%M%S).txt"

stop_on() { if [ $1 -eq 3 ] || [ $1 -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $1; fi; }

run() { # name [session options]
  local name=$1; shift
  [ -e "$OUT/$name/results.json" ] && { echo "$name done"; return; }
  python3 research-handover/scripts/v055-mtp-session.py --model-key gemma-4-12b --port 8094 --out "$OUT/$name" \
    --monitor-log "$MON" "$@"
  local rc=$?; echo "$name rc=$rc"; stop_on $rc; sleep 10
}

ppl() { # prefix [llama-perplexity options]
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "$prefix done"; return; }
  python3 research-handover/scripts/v04-monitored-run.py --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- \
    "$BIN/llama-perplexity" -m "$MODEL" -f Testing/validation/validation-v03b4/evaluation.txt -c 512 -b 512 \
    --chunks 2 -ngl 99 -fa on -ctk f16 -ctv f16 "$@"
  local rc=$?; echo "$prefix rc=$rc"; stop_on $rc; sleep 10
}

for step in $STEPS; do case $step in
A)
  run screen-none
  for n in 3 4 5; do run screen-n$n --draft "$DRAFT" --n-max $n; done
  run screen-none2
  ;;
D)
  CPUREF=Testing/logs/overnight-20261208/gemma12-qat/cpu-ref-ub1.kld
  for ub in 1 2 3 4 5; do ppl kl-cpu-ub$ub -ub $ub --kl-divergence-base "$CPUREF" --kl-divergence; done
  ppl card-base-ub1 -ub 1 --kl-divergence-base "$OUT/card-ub1.kld"
  ppl kl-card-ub1 -ub 1 --kl-divergence-base "$OUT/card-ub1.kld" --kl-divergence
  for ub in 2 3 4 5; do ppl kl-card-ub$ub -ub $ub --kl-divergence-base "$OUT/card-ub1.kld" --kl-divergence; done
  ;;
P)
  CPUREF=Testing/logs/overnight-20261208/gemma12-qat/cpu-ref-ub1.kld
  for ub in 1 2 3 4; do ppl kl-proc-ub$ub -ub $ub -dev none -ngl 0 --kl-divergence-base "$CPUREF" --kl-divergence; done
  ;;
B)
  : "${CAND_N:?set CAND_N}"
  s=0
  for c in 0 1 1 0 1 0 0 1; do s=$((s+1))
    if [ $c = 1 ]; then run alt-s$s-n$CAND_N --draft "$DRAFT" --n-max $CAND_N; else run alt-s$s-none; fi
  done
  ;;
C)
  : "${CAND_N:?set CAND_N}"
  s=0
  for c in 1 0 0 1; do s=$((s+1))
    if [ $c = 1 ]; then run sampled-s$s-n$CAND_N --sampled --draft "$DRAFT" --n-max $CAND_N; else run sampled-s$s-none --sampled; fi
  done
  ;;
esac; done
echo U4_DONE
