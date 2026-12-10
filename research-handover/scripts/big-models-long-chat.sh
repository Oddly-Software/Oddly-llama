#!/usr/bin/env bash
# Big-model plan step 4 (10 December 2026): longer chats for the models bigger than the card.
# For each model at 16K, 32K and 64K (Q8_0 chat memory, as U7): measure the card memory with no
# expert cache, give the cache what is left under TARGET_MIB, then time one long request that fills
# about 60% of the window with the code corpus. Every run goes through the kernel-monitor wrapper.
# Usage (from llama-master, BIN set to the fix build): research-handover/scripts/big-models-long-chat.sh [key ...]
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null
M=/mnt/Data/Projects/Models
declare -A FILE=(
  [gemma26]=$M/Google/Gemma-4-26B-A4B/gemma-4-26B-A4B-it-UD-Q3_K_XL.gguf
  [qwen4-iq1m]=$M/Qwen/Qwen4-35B-A3B/UD-IQ1_M/Qwen4-35B-A3B-UD-IQ1_M-00001-of-00002.gguf
  [qwen4-iq2m]=$M/Qwen/Qwen4-35B-A3B/UD-IQ2_M/Qwen4-35B-A3B-UD-IQ2_M-00001-of-00002.gguf
  [qwen36]=$M/Qwen/Qwen3.6-35B-A3B/Qwen3.6-35B-A3B-UD-IQ3_S.gguf
  [minicpmv47]=$M/OpenBMB/MiniCPM-V-4.7-35B-A3B/MiniCPM-V-4_7-35B-A3B-IQ3_M.gguf
)
declare -A K=([gemma26]=${GEMMA_K:-12} [qwen4-iq1m]=16 [qwen4-iq2m]=26 [qwen36]=24 [minicpmv47]=24)   # step 1-2 choices
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
TARGET_MIB=${TARGET_MIB:-10900}   # leaves room under the 11,300 MiB limit
LONG=Testing/validation/v054-long/corpus.txt
OUT=${OUT:-Testing/logs/big-models-20261210/long-chat}
mkdir -p "$OUT"
pgrep -f "journalctl -kf" >/dev/null || { echo "kernel monitor not running"; exit 4; }
peak() { python3 -c "import json;print(int(json.load(open('$1/session.json')).get('card_peak_mib') or 0))" 2>/dev/null; }

keys=("$@"); [ ${#keys[@]} -eq 0 ] && keys=(gemma26 qwen4-iq1m qwen4-iq2m qwen36 minicpmv47)
for key in "${keys[@]}"; do
  for ctx in 16384 32768 65536; do
    base=(-m "${FILE[$key]}" -ngl 99 -ncmoe ${K[$key]} -c $ctx -fa on -ctk q8_0 -ctv q8_0)
    run=$OUT/$key-c$ctx-nocache
    python3 research-handover/scripts/v04-monitored-run.py --prefix "$run" --monitor-log "$MON" -- \
      python3 research-handover/scripts/big-models-session.py --out "$run" --requests 1 -- "$BIN/llama-server" "${base[@]}" >/dev/null 2>&1
    rc=$?; [ $rc -eq 3 ] && { echo "card error line seen: stopping" | tee -a "$OUT/progress.txt"; exit 3; }
    p0=$(peak "$run")
    cache=$(( (TARGET_MIB - ${p0:-99999}) / 250 * 250 ))
    if [ $rc -ne 0 ] || [ $cache -lt 250 ]; then
      echo "$(date +%H:%M) $key c$ctx no-cache peak ${p0:-?} MiB exit $rc: no room for a cache" | tee -a "$OUT/progress.txt"; continue
    fi
    run=$OUT/$key-c$ctx-cache$cache
    bytes=$(( ctx * 6 / 10 * 3 ))   # about 60% of the window; the code corpus runs near 3-3.5 bytes a token
    python3 research-handover/scripts/v04-monitored-run.py --prefix "$run" --monitor-log "$MON" -- \
      python3 research-handover/scripts/big-models-session.py --out "$run" --requests 1 --corpus "$LONG" --prompt-bytes $bytes -- \
        "$BIN/llama-server" "${base[@]}" --moe-cache-mib $cache >/dev/null 2>&1
    rc=$?; [ $rc -eq 3 ] && { echo "card error line seen: stopping" | tee -a "$OUT/progress.txt"; exit 3; }
    python3 - "$run" "$key" "$ctx" "$p0" "$cache" "$rc" <<'EOF' | tee -a "$OUT/progress.txt"
import json, sys, time
run, key, ctx, p0, cache, rc = sys.argv[1:]
d = json.load(open(f'{run}/session.json')); r = (d.get('requests') or [{}])[0]
print(f"{time.strftime('%H:%M')} {key} c{ctx} no-cache peak {p0} MiB, cache {cache}: peak {d.get('card_peak_mib')} MiB, "
      f"prompt {r.get('prompt_n')} tokens at {r.get('prompt_tps', 0):.0f}/s, answers {r.get('answer_tps', 0):.1f}/s, exit {rc}, error {d.get('error')}")
EOF
  done
done
