#!/bin/bash
# Review item U6 (8 Dec 2026): Ternary Bonsai 2.5 27B (Q2_0 throughout) writes slowly because Q2_0 had no reordered
# one-word kernel. Checks GGML_SYCL_Q2_0_REORDER off against on, release profile otherwise.
#   P  speed: llama-bench, prompt 512 and 128 written words, four alternating sessions (off, on, off, on)
#   K  accuracy against the saved processor references of the overnight run: one word at a time (ub 1, 2 chunks)
#      and batched (ub 512, whole corpus), switch off and on
#   I  Inkling 2 Mini (its Q2_0 weights are experts, which this switch never reorders): save a base with the switch
#      off, score the switch on against it, batched and one word at a time; an exact repeat reads mean KL 0.000000
#   S  Ternary Bonsai 2 9B (Q2_0 throughout): speed, four alternating sessions
# Run with plain bash (oneAPI setvars.sh aborts under set -u). STEPS="P K I S" selects.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
MODEL=${U6_MODEL:-/mnt/Data/Projects/Models/PrismML/Ternary-Bonsai-2.5-27B/Ternary-Bonsai-2.5-27B-Q2_0.gguf}
REF=${REF:-Testing/logs/overnight-20261208/bonsai}
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
OUT=${OUT:-Testing/logs/u6-bonsai-decode-20261208}
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
STEPS=${STEPS:-"P K"}
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; echo "BIN=$BIN MODEL=$MODEL STEPS=$STEPS"
  env | grep '^GGML_SYCL' | sort; sha256sum "$BIN/llama-bench" "$BIN/llama-perplexity"; } > "$OUT/preflight-$(date +%H%M%S).txt"

run() { # prefix switch cmd...
  local prefix=$1 sw=$2; shift 2
  [ -e "$OUT/$prefix-summary.json" ] && { echo "$prefix done"; return; }
  GGML_SYCL_Q2_0_REORDER=$sw python3 research-handover/scripts/v04-monitored-run.py --prefix "$OUT/$prefix" \
    --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$(date +%H:%M) $prefix rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
  sleep 10
}

if [[ " $STEPS " == *" P "* ]]; then
  for s in 1 2 3 4; do
    sw=$(( (s + 1) % 2 ))
    run perf-s$s-reorder$sw $sw "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 128 -b 512 -ub 512 -fa 1 \
      -ctk f16 -ctv f16 -r 3 -o jsonl
  done
fi

INKLING=/mnt/Data/Projects/Models/ThinkingMachines/Inkling-2-Mini/Inkling-2-Mini-UD-Q2_K_XL.gguf
BONSAI9=/mnt/Data/Projects/Models/PrismML/Ternary-Bonsai-2-9B/Ternary-Bonsai-2-9B-Q2_0.gguf

if [[ " $STEPS " == *" I "* ]]; then
  for ub in 512 1; do
    run inkling-ub$ub-base-reorder0 0 "$BIN/llama-perplexity" -m "$INKLING" -f "$CORPUS" -c 512 -b 512 -ub $ub \
      --chunks 2 -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/inkling-ub$ub-reorder0.kld"
    run inkling-ub$ub-kl-reorder1 1 "$BIN/llama-perplexity" -m "$INKLING" -f "$CORPUS" -c 512 -b 512 -ub $ub \
      --chunks 2 -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/inkling-ub$ub-reorder0.kld" --kl-divergence
  done
fi

if [[ " $STEPS " == *" S "* ]]; then
  for s in 1 2 3 4; do
    sw=$(( (s + 1) % 2 ))
    run bonsai9-perf-s$s-reorder$sw $sw "$BIN/llama-bench" -m "$BONSAI9" -ngl 99 -p 512 -n 128 -b 512 -ub 512 \
      -fa 1 -ctk f16 -ctv f16 -r 3 -o jsonl
  done
fi

if [[ " $STEPS " == *" K "* ]]; then
  for sw in 0 1; do
    run kl-ub1-reorder$sw $sw "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 1 --chunks 2 \
      -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$REF/cpu-ref-ub1.kld" --kl-divergence
    run kl-b512-reorder$sw $sw "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 512 \
      -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$REF/cpu-ref-b512.kld" --kl-divergence
  done
fi
