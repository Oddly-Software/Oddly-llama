#!/bin/bash
# Review item U7 (8 Dec 2026): chat memory format per model. Q8_0 memory was slower than F16 on Qwen3-VL 8B because the
# XMX attention kernel stages q8_0 rows of head size 128 through SLM; GGML_SYCL_FA_DPAS_Q8_DIRECT=1 reads them directly.
# Release profile otherwise. Only head size 128 models are affected: Qwen3-VL 8B, MiniCPM5 15B, Inkling 2 Mini, Mellum 2.1.
#   S  speed: llama-bench, 64 written words at depth 0 and at a long depth, F16 memory, Q8_0 with the switch off and on,
#      two sessions in alternating order
#   K  accuracy one word at a time (ub 1, 2 chunks, the route the switch changes) against the processor reference:
#      F16, Q8_0 off, Q8_0 on. Mellum has no ub 1 processor reference: its card F16 run is the base instead.
#   L  Mellum at an 8K history (owner decision, 8 Dec 2026): new processor reference for the Q5_K_S file on the v0.5.4
#      code corpus (2 chunks of 8,192), then the card with Mellum's own settings, F16 and Q8_0 with the switch on,
#      batched (ub 512), one word (ub 1) and three words (ub 3, what its 2-token helper sends)
#   G  Gemma 4 12B QAT (owner decision, 8 Dec 2026; head sizes 256/512, the switch does not apply): F16 against Q8_0
#      memory, ub 1 (2 chunks) and batched, against the overnight processor references
# Run with plain bash (oneAPI setvars.sh aborts under set -u). STEPS="S K L G" and MODELS="..." select.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
M=/mnt/Data/Projects/Models
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
OUT=${OUT:-Testing/logs/u7-kv-format-20261208}
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
STEPS=${STEPS:-"S K L G"}
MODELS=${MODELS:-"qwen3vl minicpm5 inkling mellum"}
declare -A FILE=(
  [qwen3vl]=$M/Qwen/Qwen3-VL-8B/Qwen3-VL-8B-Instruct-UD-Q4_K_XL.gguf
  [minicpm5]=$M/OpenBMB/MiniCPM5-15B-A2.5B/MiniCPM5-15B-A2.5B-Q4_K_M.gguf
  [inkling]=$M/ThinkingMachines/Inkling-2-Mini/Inkling-2-Mini-UD-Q2_K_XL.gguf
  [mellum]=$M/JetBrains/Mellum-2.1-12B-A2.5B-bartowski/Mellum2.1-12B-A2.5B-Instruct-Q5_K_S.gguf
)
# long depth: where the overnight fit sweep has both memory types (Qwen3-VL F16 stops at 32K)
declare -A DEPTH=( [qwen3vl]=32768 [minicpm5]=65536 [inkling]=32768 [mellum]=65536 )
declare -A REF=(
  [qwen3vl]=Testing/logs/overnight-20261208/qwen3vl/cpu-ref-ub1.kld
  [minicpm5]=Testing/logs/overnight-20261208/minicpm5/cpu-ref-ub1.kld
  [inkling]=Testing/logs/v041-cpu-reference-20261203/cpu-ref-ub1.kld
  [mellum]=$OUT/mellum-ub1-card-f16.kld
)
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; echo "BIN=$BIN STEPS=$STEPS MODELS=$MODELS"
  env | grep '^GGML_SYCL' | sort; sha256sum "$BIN/llama-bench" "$BIN/llama-perplexity"; } > "$OUT/preflight-$(date +%H%M%S).txt"

run() { # prefix switch cmd...
  local prefix=$1 sw=$2; shift 2
  [ -e "$OUT/$prefix-summary.json" ] && { echo "$prefix done"; return; }
  GGML_SYCL_FA_DPAS_Q8_DIRECT=$sw python3 research-handover/scripts/v04-monitored-run.py --prefix "$OUT/$prefix" \
    --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$(date +%H:%M) $prefix rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
  sleep 10
}

# configuration name -> memory type and switch
kv_of() { [ "$1" = f16 ] && echo f16 || echo q8_0; }
sw_of() { [ "$1" = q8-direct ] && echo 1 || echo 0; }

for m in $MODELS; do
  MODEL=${FILE[$m]}
  if [[ " $STEPS " == *" S "* ]]; then
    for s in 1 2; do
      if [ $s = 1 ]; then order="f16 q8-staged q8-direct"; else order="q8-direct q8-staged f16"; fi
      for c in $order; do
        kv=$(kv_of $c)
        run $m-speed-s$s-$c $(sw_of $c) "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 0 -n 64 -d 0,${DEPTH[$m]} \
          -b 512 -ub 512 -fa 1 -ctk $kv -ctv $kv -r 2 -o jsonl
      done
    done
  fi
  if [[ " $STEPS " == *" K "* ]]; then
    if [ $m = mellum ]; then
      run mellum-ub1-base-f16 0 "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 1 --chunks 2 \
        -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "${REF[mellum]}"
    fi
    for c in f16 q8-staged q8-direct; do
      [ $m = mellum ] && [ $c = f16 ] && continue
      kv=$(kv_of $c)
      run $m-kl-ub1-$c $(sw_of $c) "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 1 --chunks 2 \
        -ngl 99 -fa on -ctk $kv -ctv $kv --kl-divergence-base "${REF[$m]}" --kl-divergence
    done
  fi
done

if [[ " $STEPS " == *" L "* ]]; then
  MODEL=${FILE[mellum]}
  LONG=Testing/validation/v054-long/corpus.txt
  run mellum-c8k-cpu-ref 0 "$BIN/llama-perplexity" -m "$MODEL" -f "$LONG" -c 8192 -b 512 -ub 512 --chunks 2 -dev none \
    -ngl 0 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/mellum-c8k-cpu-ref.kld"
  export GGML_SYCL_DYNAMIC_PRECISION=F16 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F16 GGML_SYCL_MMID_SCHED=3 \
    GGML_SYCL_Q5_0_GROUPED_GEMM=1 GGML_SYCL_Q5_1_GROUPED_GEMM=1
  for ub in 512 1 3; do
    for kv in f16 q8_0; do
      run mellum-c8k-ub$ub-$kv 1 "$BIN/llama-perplexity" -m "$MODEL" -f "$LONG" -c 8192 -b 512 -ub $ub --chunks 2 \
        -ngl 99 -fa on -ctk $kv -ctv $kv --kl-divergence-base "$OUT/mellum-c8k-cpu-ref.kld" --kl-divergence
    done
  done
  unset GGML_SYCL_Q5_0_GROUPED_GEMM GGML_SYCL_Q5_1_GROUPED_GEMM
  source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
fi

if [[ " $STEPS " == *" G "* ]]; then
  MODEL=$M/Google/Gemma-4-12B-it-QAT/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf
  GREF=Testing/logs/overnight-20261208/gemma12-qat
  for kv in f16 q8_0; do
    run gemma12-kl-ub1-$kv 1 "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 1 --chunks 2 \
      -ngl 99 -fa on -ctk $kv -ctv $kv --kl-divergence-base "$GREF/cpu-ref-ub1.kld" --kl-divergence
    run gemma12-kl-b512-$kv 1 "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 512 \
      -ngl 99 -fa on -ctk $kv -ctv $kv --kl-divergence-base "$GREF/cpu-ref-b512.kld" --kl-divergence
  done
fi
