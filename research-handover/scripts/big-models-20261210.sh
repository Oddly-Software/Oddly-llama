#!/usr/bin/env bash
# Models bigger than the card, step 1 (owner decision, 10 December 2026): how many layers' experts
# can stay on the card. Starts with most experts in main memory and moves layers onto the card
# while the card peak stays below the 8 December safety limit. No expert cache yet (step 2).
# Each run goes through the kernel-monitor wrapper, which stops it at the first card error line.
# Usage (from llama-master): research-handover/scripts/big-models-20261210.sh [model-key]
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null
M=/mnt/Data/Projects/Models
declare -A FILE=(
  [qwen4-iq1m]=$M/Qwen/Qwen4-35B-A3B/UD-IQ1_M/Qwen4-35B-A3B-UD-IQ1_M-00001-of-00002.gguf
  [qwen4-iq2m]=$M/Qwen/Qwen4-35B-A3B/UD-IQ2_M/Qwen4-35B-A3B-UD-IQ2_M-00001-of-00002.gguf
)
declare -A SPLITS=(        # -ncmoe values, most in main memory first
  [qwen4-iq1m]="${SPLIT_LIST:-32 28 24 20 16 12 8 4}"
  [qwen4-iq2m]="34 30 26 22"
)
KEY=${1:-qwen4-iq1m}
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
SAFE_MIB=${SAFE_MIB:-11300}
STEP_MIB=${STEP_MIB:-1200}   # stop moving layers on when the next step could pass the limit
OUT=Testing/logs/big-models-20261210/$KEY
mkdir -p "$OUT"
pgrep -f "journalctl -kf" >/dev/null || { echo "kernel monitor not running"; exit 4; }

for k in ${SPLITS[$KEY]}; do
  run=$OUT/ncmoe$k
  echo "$(date +%H:%M) $KEY ncmoe $k"
  python3 research-handover/scripts/v04-monitored-run.py --prefix "$run" --monitor-log "$MON" -- \
    python3 research-handover/scripts/big-models-session.py --out "$run" -- \
      "$BIN/llama-server" -m "${FILE[$KEY]}" -ngl 99 -ncmoe $k -c 4096 -fa on -ctk f16 -ctv f16
  rc=$?
  peak=$(python3 -c "import json;print(int(json.load(open('$run/session.json')).get('card_peak_mib') or 0))" 2>/dev/null)   # the server's own card memory
  echo "$(date +%H:%M) $KEY ncmoe $k exit $rc card peak ${peak:-?} MiB" | tee -a "$OUT/progress.txt"
  [ $rc -eq 3 ] && { echo "card error line seen: stopping everything" | tee -a "$OUT/progress.txt"; exit 3; }
  [ $rc -ne 0 ] && break
  [ -n "$peak" ] && [ $((peak + STEP_MIB)) -gt $SAFE_MIB ] && { echo "next step could pass $SAFE_MIB MiB: stop" | tee -a "$OUT/progress.txt"; break; }
done
