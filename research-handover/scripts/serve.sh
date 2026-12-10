#!/bin/bash
# Start llama-server for one local model with its recommended settings (6 Dec 2026).
# Usage: bash research-handover/scripts/serve.sh <model> [extra llama-server options]
# HELPER=0 starts Mellum and Gemma 4 12B without their MTP helper (--spec-type adds to the list, so it cannot be undone by an option).
# Chat page: http://127.0.0.1:8080. Run with plain bash (oneAPI setvars.sh aborts under set -u).
# MEASURED = settings measured and accepted on the B580. ESTIMATE = context worked out from the file's
# layout, not yet measured; if it does not fit, use the Q8_0 memory line or a smaller -c.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
# BIN comes from runtime-env.sh (build-b580-sync-20261206 since 7 Dec 2026); before that this launcher
# silently ran the 3 Dec build, because runtime-env.sh always set BIN before a fallback here could apply.
M=${MODELS_DIR:-/mnt/Data/Projects/Models}  # set MODELS_DIR to use your own models folder (same <maker>/<model>/ layout)
Q8=(-ctk q8_0 -ctv q8_0)
F16ENV=(GGML_SYCL_DYNAMIC_PRECISION=F16 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F16)
m=$1; shift
ENVS=(); ARGS=()
case $m in
inkling)  # MEASURED, release profile, owner settings 3 Dec 2026; 9 Dec 2026 (owner decision): Caveling 2 Mini, Inkling
          # with retrained attention, thinks about a third less and answers about a quarter sooner, same accuracy and speed
  ARGS=(-m $M/caveman-so/Caveling-2-Mini/Caveling-2-Mini-GSQ-RCO-IQ2_S.gguf -c 32768
        --chat-template-kwargs '{"reasoning_effort":0.1}') ;;
inkling-orig)  # MEASURED, the original Inkling file used until 9 Dec 2026
  ARGS=(-m $M/ThinkingMachines/Inkling-2-Mini/Inkling-2-Mini-UD-Q2_K_XL.gguf -c 32768
        --chat-template-kwargs '{"reasoning_effort":0.1}') ;;
mellum)   # MEASURED, v0.5.4/v0.5.5 owner decisions: 64K, F16 memory (128K fits at 10.2 GB peak), 1,024-token micro-batches;
          # 7 Dec 2026: MTP draft (local Q8_0 copy), 2 tokens ahead; v0.5.6: bartowski's Q5_K_S file with the
          # Q5_1 grouped route (much closer to full quality, about 90 words/s answers, 11.1 GB peak at 64K);
          # 8 Dec 2026 (U7): Q8_0 memory, 10% faster answers at 64K, about 0.4 GB less, accuracy equal to F16
  ENVS=("${F16ENV[@]}" GGML_SYCL_MMID_SCHED=3 GGML_SYCL_Q5_0_GROUPED_GEMM=1 GGML_SYCL_Q5_1_GROUPED_GEMM=1)
  ARGS=(-m $M/JetBrains/Mellum-2.1-12B-A2.5B-bartowski/Mellum2.1-12B-A2.5B-Instruct-Q5_K_S.gguf -c 65536 -ub 1024 "${Q8[@]}"
        -md $M/JetBrains/Mellum-2.1-12B-A2.5B/mtp-Mellum2.1-12B-A2.5B-Instruct-Q8_0.gguf -ngld 99 --spec-type draft-mtp --spec-draft-n-max 2
        --temp 0.6 --top-p 0.95 --top-k 20) ;;
gemma12)  # ESTIMATE, 64K at F16 memory; 8 Dec 2026 (U4, owner decision): MTP helper drafting 3 tokens, about 2x answer speed
  ARGS=(-m $M/Google/Gemma-4-12B-it-QAT/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf -c 65536
        -md $M/Google/Gemma-4-12B-it-QAT/mtp-gemma-4-12B-it.gguf -ngld 99 --spec-type draft-mtp --spec-draft-n-max 3
        --mmproj $M/Google/Gemma-4-12B-it-QAT/mmproj-F16.gguf --temp 1.0 --top-p 0.95 --top-k 64) ;;
gemma-e4b) # ESTIMATE, full 128K; Q8_0 memory (U7, 8 Dec 2026: 49 against 34 words/s at 128K, 5.7 GB peak)
  ARGS=(-m $M/Google/Gemma-4-E4B/gemma-4-E4B-it-UD-Q4_K_XL.gguf -c 131072 "${Q8[@]}"
        --mmproj $M/Google/Gemma-4-E4B/mmproj-F16.gguf --temp 1.0 --top-p 0.95 --top-k 64) ;;
lfm)      # ESTIMATE, 128K with Q8_0 memory (U7, 8 Dec 2026: 9.9 GB peak at 130K, 51 against 46 words/s)
  ARGS=(-m $M/LiquidAI/LFM2.5-24B-A2B/LFM2.5-24B-A2B-UD-Q2_K_XL.gguf -c 131072 "${Q8[@]}"
        --temp 0.1 --top-k 50 --top-p 0.1 --repeat-penalty 1.05) ;;
ornith)   # ESTIMATE, 128K with Q8_0 memory (U7, 8 Dec 2026: 9.8 GB peak; 64K 41 against 32 words/s); coding sampling from the Ornith card
  ARGS=(-m $M/Ornith-AI/Ornith-1.5-9B/Ornith-1.5-9B-Q6_K.gguf -c 131072 "${Q8[@]}"
        --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0) ;;
bonsai)   # ESTIMATE, 64K with Q8_0 memory (U7, 8 Dec 2026: 10.8 GB peak measured before the U6 speed-up)
  ARGS=(-m $M/PrismML/Ternary-Bonsai-2.5-27B/Ternary-Bonsai-2.5-27B-Q2_0.gguf -c 65536 "${Q8[@]}"
        --temp 1.0 --top-p 0.95 --top-k 20) ;;
minicpm5) # ESTIMATE, 64K with Q8_0 memory (U7, 8 Dec 2026: 67 against 38 words/s at 64K, 10.5 GB peak); 128K not shown to fit
  ARGS=(-m $M/OpenBMB/MiniCPM5-15B-A2.5B/MiniCPM5-15B-A2.5B-Q4_K_M.gguf -c 65536 "${Q8[@]}"
        --temp 0.7 --top-p 0.95 --top-k 20) ;;
qwen3-vl) # ESTIMATE, 32K with Q8_0 memory and the image projector (U7, 8 Dec 2026: 41 against 36 words/s at 32K, 8.4 GB peak without the projector)
  ARGS=(-m $M/Qwen/Qwen3-VL-8B/Qwen3-VL-8B-Instruct-UD-Q4_K_XL.gguf -c 32768 "${Q8[@]}"
        --mmproj $M/Qwen/Qwen3-VL-8B/mmproj-F16.gguf
        --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 --presence-penalty 1.5) ;;
qwen38)   # ESTIMATE, 32K with Q8_0 memory (U7, 8 Dec 2026: 11.4 GB peak, the most of any model); thinking on
  ARGS=(-m $M/Qwen/Qwen3.8-27B/Qwen3.8-27B-UD-Q2_K_XL.gguf -c 32768 "${Q8[@]}"
        --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0) ;;
qwen36)   # MEASURED, bigger than the card (10 Dec 2026, Oddsoul selected 32K for every big model): 24 layers' experts in
          # main memory, 3,250 MiB expert cache, Q8_0 memory; 38.5 tokens/s at 32K, 10.6 GB card peak
  ARGS=(-m $M/Qwen/Qwen3.6-35B-A3B/Qwen3.6-35B-A3B-UD-IQ3_S.gguf -c 32768 "${Q8[@]}" -ncmoe 24 --moe-cache-mib 3250
        --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0) ;;
qwen4)    # MEASURED, bigger than the card (10 Dec 2026): UD-IQ1_M, 16 layers' experts in main memory, 3,000 MiB cache,
          # Q8_0 memory; 34.2 tokens/s at 32K, 10.8 GB card peak
  ARGS=(-m $M/Qwen/Qwen4-35B-A3B/UD-IQ1_M/Qwen4-35B-A3B-UD-IQ1_M-00001-of-00002.gguf -c 32768 "${Q8[@]}" -ncmoe 16 --moe-cache-mib 3000
        --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0) ;;
qwen4-iq2m) # MEASURED, bigger than the card (10 Dec 2026): the larger UD-IQ2_M file, 26 layers' experts in main memory,
          # 3,250 MiB cache, Q8_0 memory; 30.5 tokens/s at 32K, 10.7 GB card peak
  ARGS=(-m $M/Qwen/Qwen4-35B-A3B/UD-IQ2_M/Qwen4-35B-A3B-UD-IQ2_M-00001-of-00002.gguf -c 32768 "${Q8[@]}" -ncmoe 26 --moe-cache-mib 3250
        --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0) ;;
minicpm-v) # MEASURED, bigger than the card (10 Dec 2026): 24 layers' experts in main memory, Q8_0 memory; the image
          # projector takes about 1.1 GB of card memory, so the cache is 1,750 MiB here: 27.0 tokens/s at 32K, 10.6 GB card
          # peak (without the projector a 3,000 MiB cache gives 33.6)
  ARGS=(-m $M/OpenBMB/MiniCPM-V-4.7-35B-A3B/MiniCPM-V-4_7-35B-A3B-IQ3_M.gguf -c 32768 "${Q8[@]}" -ncmoe 24 --moe-cache-mib 1750
        --mmproj $M/OpenBMB/MiniCPM-V-4.7-35B-A3B/mmproj-model-f16.gguf --temp 0.7 --top-p 0.8 --top-k 20) ;;
gemma26)  # MEASURED, bigger than the card (10 Dec 2026): 16 layers' experts in main memory, 1,750 MiB cache, Q8_0 memory;
          # 32.1 tokens/s at 32K, 10.8 GB card peak
  ARGS=(-m $M/Google/Gemma-4-26B-A4B/gemma-4-26B-A4B-it-UD-Q3_K_XL.gguf -c 32768 "${Q8[@]}" -ncmoe 16 --moe-cache-mib 1750
        --temp 1.0 --top-p 0.95 --top-k 64) ;;
*) echo "models: inkling inkling-orig mellum gemma12 gemma-e4b lfm ornith bonsai minicpm5 qwen3-vl qwen38 qwen36 qwen4 qwen4-iq2m minicpm-v gemma26"; exit 1 ;;
esac
if [ "${HELPER:-1}" = 0 ]; then
  for i in "${!ARGS[@]}"; do [ "${ARGS[i]}" = -md ] && { ARGS=("${ARGS[@]:0:i}" "${ARGS[@]:i+8}"); break; }; done
fi
# every layer goes to the card; for the bigger models -ncmoe keeps some layers' experts in main memory
[[ " ${ARGS[*]} " == *" --fit on "* ]] || ARGS+=(-ngl 99)
exec env "${ENVS[@]}" "$BIN/llama-server" "${ARGS[@]}" -fa on --jinja --host 127.0.0.1 --port 8080 "$@"
