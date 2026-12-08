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
M=/mnt/Data/Projects/Models
Q8=(-ctk q8_0 -ctv q8_0)
F16ENV=(GGML_SYCL_DYNAMIC_PRECISION=F16 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F16)
m=$1; shift
ENVS=(); ARGS=()
case $m in
inkling)  # MEASURED, release profile, owner settings 3 Dec 2026
  ARGS=(-m $M/Inkling/Inkling-2-Mini-UD-Q2_K_XL.gguf -c 32768
        --chat-template-kwargs '{"reasoning_effort":0.1}') ;;
mellum)   # MEASURED, v0.5.4/v0.5.5 owner decisions: 64K, F16 memory (128K fits at 10.2 GB peak), 1,024-token micro-batches;
          # 7 Dec 2026: MTP draft (local Q8_0 copy), 2 tokens ahead; v0.5.6: bartowski's Q5_K_S file with the
          # Q5_1 grouped route (much closer to full quality, about 90 words/s answers, 11.1 GB peak at 64K)
  ENVS=("${F16ENV[@]}" GGML_SYCL_MMID_SCHED=3 GGML_SYCL_Q5_0_GROUPED_GEMM=1 GGML_SYCL_Q5_1_GROUPED_GEMM=1)
  ARGS=(-m $M/bartowski-Mellum/Mellum2.1-12B-A2.5B-Instruct-Q5_K_S.gguf -c 65536 -ub 1024
        -md $M/JetBrains/mtp-Mellum2.1-12B-A2.5B-Instruct-Q8_0.gguf -ngld 99 --spec-type draft-mtp --spec-draft-n-max 2
        --temp 0.6 --top-p 0.95 --top-k 20) ;;
gemma12)  # ESTIMATE, 64K at F16 memory; 8 Dec 2026 (U4, owner decision): MTP helper drafting 3 tokens, about 2x answer speed
  ARGS=(-m $M/Gemma-4-12B-it-qat/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf -c 65536
        -md $M/Gemma-4-12B-it-qat/mtp-gemma-4-12B-it.gguf -ngld 99 --spec-type draft-mtp --spec-draft-n-max 3
        --mmproj $M/Gemma-4-12B-it-qat/mmproj-F16.gguf --temp 1.0 --top-p 0.95 --top-k 64) ;;
gemma-e4b) # ESTIMATE, full 128K fits (about 2 GB of memory)
  ARGS=(-m $M/Gemma-4-E4B/gemma-4-E4B-it-UD-Q4_K_XL.gguf -c 131072
        --mmproj $M/Gemma-4-E4B/mmproj-F16.gguf --temp 1.0 --top-p 0.95 --top-k 64) ;;
lfm)      # ESTIMATE, 64K F16 (about 1.3 GB); 128K needs Q8_0 memory: add -c 131072 -ctk q8_0 -ctv q8_0
  ARGS=(-m $M/LFM2.5-24B-A2B/LFM2.5-24B-A2B-UD-Q2_K_XL.gguf -c 65536
        --temp 0.1 --top-k 50 --top-p 0.1 --repeat-penalty 1.05) ;;
ornith)   # ESTIMATE, 64K F16 (about 2 GB); coding sampling from the Ornith card
  ARGS=(-m $M/Ornith-1.5-9B/Ornith-1.5-9B-Q6_K.gguf -c 65536
        --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0) ;;
bonsai)   # ESTIMATE, 32K F16 (about 2 GB); 64K: add -c 65536 -ctk q8_0 -ctv q8_0
  ARGS=(-m $M/Ternary-Bonsai-2.5-27B/Ternary-Bonsai-2.5-27B-Q2_0.gguf -c 32768
        --temp 1.0 --top-p 0.95 --top-k 20) ;;
minicpm5) # ESTIMATE, 64K F16 (about 1.8 GB); 128K: add -c 131072 -ctk q8_0 -ctv q8_0
  ARGS=(-m $M/MiniCPM5-15B-A2.5B/MiniCPM5-15B-A2.5B-Q4_K_M.gguf -c 65536
        --temp 0.7 --top-p 0.95 --top-k 20) ;;
qwen3-vl) # ESTIMATE, 24K F16 with the image projector (every layer keeps memory: 144 KB per word)
  ARGS=(-m $M/Qwen3-VL-8B/Qwen3-VL-8B-Instruct-UD-Q4_K_XL.gguf -c 24576
        --mmproj $M/Qwen3-VL-8B/mmproj-F16.gguf
        --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 --presence-penalty 1.5) ;;
qwen38)   # ESTIMATE, 16K F16 (or 32K with -ctk q8_0 -ctv q8_0); thinking on
  ARGS=(-m $M/Qwen3.8-27B/Qwen3.8-27B-UD-Q2_K_XL.gguf -c 16384
        --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0) ;;
qwen36)   # ESTIMATE, bigger than the card: --fit moves some experts to main memory; 64K F16
  ARGS=(-m $M/Qwen3.6-35B-A3B/Qwen3.6-35B-A3B-UD-IQ3_S.gguf -c 65536 --fit on
        --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0) ;;
minicpm-v) # ESTIMATE, bigger than the card, as qwen36; 32K F16 with the image projector
  ARGS=(-m $M/MiniCPM-V-4.7-35B-A3B/MiniCPM-V-4_7-35B-A3B-IQ3_M.gguf -c 32768 --fit on
        --mmproj $M/MiniCPM-V-4.7-35B-A3B/mmproj-model-f16.gguf --temp 0.7 --top-p 0.8 --top-k 20) ;;
gemma26)  # ESTIMATE, bigger than the card: --fit moves some experts to main memory; 32K F16
  ARGS=(-m $M/Gemma4-26B-A4B/gemma-4-26B-A4B-it-UD-Q3_K_XL.gguf -c 32768 --fit on
        --temp 1.0 --top-p 0.95 --top-k 64) ;;
*) echo "models: inkling mellum gemma12 gemma-e4b lfm ornith bonsai minicpm5 qwen3-vl qwen38 qwen36 minicpm-v gemma26"; exit 1 ;;
esac
if [ "${HELPER:-1}" = 0 ]; then
  for i in "${!ARGS[@]}"; do [ "${ARGS[i]}" = -md ] && { ARGS=("${ARGS[@]:0:i}" "${ARGS[@]:i+8}"); break; }; done
fi
# models that fit on the card get every layer there; --fit decides for the bigger ones
[[ " ${ARGS[*]} " == *" --fit on "* ]] || ARGS+=(-ngl 99)
exec env "${ENVS[@]}" "$BIN/llama-server" "${ARGS[@]}" -fa on --jinja --host 127.0.0.1 --port 8080 "$@"
