#!/bin/bash
# Review item U5 (8 Dec 2026): why the card does not repeat itself, and why its one-word and several-word routes part.
# Gemma 4 12B QAT, llama-perplexity, 2 chunks of 512, release profile unless a step changes one switch.
#   R  repeatability: for each setting, save a base, then score a second run against it (KL 0 and same top 100% =
#      exact repeat). Settings: release profile, then one card path switched off at a time.
#   V  routes: card ub 2 as the base, then ub 1, with the release profile and with one card path switched off at a
#      time, to see which path makes the 0.237 gap found in U4 (the Gemma 4 12B QAT file is Q4_0 throughout).
# Run with plain bash (oneAPI setvars.sh aborts under set -u). Extra settings: R_ONLY="name ..." / V_ONLY="name ...".
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
MODEL=${U5_MODEL:-/mnt/Data/Projects/Models/Google/Gemma-4-12B-it-QAT/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf}
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
OUT=${OUT:-Testing/logs/u5-repeatability-20261208}
STEPS=${STEPS:-"R V"}
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; echo "BIN=$BIN MODEL=$MODEL STEPS=$STEPS"
  env | grep '^GGML_SYCL' | sort; sha256sum "$BIN/llama-perplexity"; } > "$OUT/preflight-$(date +%H%M%S).txt"

stop_on() { if [ $1 -eq 3 ] || [ $1 -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $1; fi; }

ppl() { # prefix "ENV=1 ..." [llama-perplexity options]
  local prefix=$1 envs=$2; shift 2
  [ -e "$OUT/$prefix-summary.json" ] && { echo "$prefix done"; return; }
  env $envs python3 research-handover/scripts/v04-monitored-run.py --prefix "$OUT/$prefix" --monitor-log "$MON" \
    --interval 1 -- "$BIN/llama-perplexity" -m "$MODEL" -f Testing/validation/validation-v03b4/evaluation.txt \
    -c 512 -b 512 --chunks 2 -ngl 99 -fa on -ctk f16 -ctv f16 "$@"
  local rc=$?; echo "$prefix rc=$rc"; stop_on $rc; sleep 5
}

# name|environment|extra options
R_SETTINGS=(
  "release||"
  "no-dnn|GGML_SYCL_ENABLE_DNN=0|"
  "no-fa-onednn|GGML_SYCL_FA_ONEDNN=0|"
  "no-mkl-fa|GGML_SYCL_ENABLE_MKL_FA=0|"
  "no-fa-dpas|GGML_SYCL_FA_DPAS=0|"
  "no-xmx|GGML_SYCL_ENABLE_XMX_ESIMD=0|"
  "no-opt|GGML_SYCL_ENABLE_OPT=0|"
  "dnn-det|GGML_SYCL_DNN_DETERMINISTIC=1|"
)
V_SETTINGS=(
  "release||"
  "fa-off||-fa off"
  "no-fa-dpas|GGML_SYCL_FA_DPAS=0|"
  "no-mkl-fa|GGML_SYCL_ENABLE_MKL_FA=0|"
  "no-fa-onednn|GGML_SYCL_FA_ONEDNN=0|"
  "no-mmvq-wide|GGML_SYCL_MMVQ_WIDE=0|"
  "no-opt|GGML_SYCL_ENABLE_OPT=0|"
  "dnn-det|GGML_SYCL_DNN_DETERMINISTIC=1|"
)
pick() { [ -z "$1" ] && return 0; [[ " $1 " == *" $2 "* ]]; }

for step in $STEPS; do case $step in
R)
  for s in "${R_SETTINGS[@]}"; do IFS='|' read -r name envs extra <<< "$s"; pick "$R_ONLY" "$name" || continue
    ppl r-$name-a "$envs" --kl-divergence-base "$OUT/r-$name.kld" $extra
    ppl r-$name-b "$envs" --kl-divergence-base "$OUT/r-$name.kld" --kl-divergence $extra
  done
  ;;
V)
  for s in "${V_SETTINGS[@]}"; do IFS='|' read -r name envs extra <<< "$s"; pick "$V_ONLY" "$name" || continue
    ppl v-$name-base-ub2 "$envs" -ub 2 --kl-divergence-base "$OUT/v-$name-ub2.kld" $extra
    ppl v-$name-ub2-again "$envs" -ub 2 --kl-divergence-base "$OUT/v-$name-ub2.kld" --kl-divergence $extra
    ppl v-$name-ub1 "$envs" -ub 1 --kl-divergence-base "$OUT/v-$name-ub2.kld" --kl-divergence $extra
  done
  ;;
esac; done
echo U5_DONE

# Speed of the fixes (step S): llama-bench prompt reading and writing, release profile against oneDNN off and oneDNN
# deterministic, alternating order, three rounds, on Gemma 4 12B, Inkling 2 Mini and Mellum 2.1.
bench() { # prefix "ENV=1 ..." model [llama-bench options]
  local prefix=$1 envs=$2 model=$3; shift 3
  [ -e "$OUT/$prefix-summary.json" ] && { echo "$prefix done"; return; }
  env $envs python3 research-handover/scripts/v04-monitored-run.py --prefix "$OUT/$prefix" --monitor-log "$MON" \
    --interval 1 -- "$BIN/llama-bench" -m "$model" -ngl 99 -fa 1 -r 3 -o md "$@"
  local rc=$?; echo "$prefix rc=$rc"; stop_on $rc; sleep 5
}
if [[ " $STEPS " == *" S "* ]]; then
  declare -A SM=([gemma12]=/mnt/Data/Projects/Models/Google/Gemma-4-12B-it-QAT/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf
                 [inkling]=/mnt/Data/Projects/Models/ThinkingMachines/Inkling-2-Mini/Inkling-2-Mini-UD-Q2_K_XL.gguf
                 [mellum]=/mnt/Data/Projects/Models/JetBrains/Mellum-2.1-12B-A2.5B-bartowski/Mellum2.1-12B-A2.5B-Instruct-Q5_K_S.gguf)
  for m in gemma12 inkling mellum; do
    for round in 1 2 3; do
      case $round in 1) order="release no-dnn dnn-det";; 2) order="dnn-det release no-dnn";; 3) order="no-dnn dnn-det release";; esac
      for s in $order; do
        case $s in release) e="";; no-dnn) e="GGML_SYCL_ENABLE_DNN=0";; dnn-det) e="GGML_SYCL_DNN_DETERMINISTIC=1";; esac
        bench s-$m-$s-r$round "$e" "${SM[$m]}" -p 512,2048 -n 128 -ub 512
      done
    done
  done
fi
