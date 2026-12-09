#!/bin/bash
# Reorganise /mnt/Data/Projects/Models as <maker>/<model variant>/ (owner decision, 9 December 2026).
# Same disk, so every move is a rename (no copying). Writes the old-to-new list to MOVED-20261209.txt there.
# Refuses to run if any target already exists or a source is missing.
set -eu
M=/mnt/Data/Projects/Models
cd "$M"
MAP="bartowski-Mellum            JetBrains/Mellum-2.1-12B-A2.5B-bartowski
Caveling                    caveman-so/Caveling-2-Mini
Gemma-4-12B-it-qat          Google/Gemma-4-12B-it-QAT
Gemma-4-12b-it-UD           Google/Gemma-4-12B-it-UD
Gemma4-26B-A4B              Google/Gemma-4-26B-A4B
Gemma-4-E4B                 Google/Gemma-4-E4B
Inkling                     ThinkingMachines/Inkling-2-Mini
JetBrains                   JetBrains/Mellum-2.1-12B-A2.5B
LFM2.5-24B-A2B              LiquidAI/LFM2.5-24B-A2B
LFM2.5-8B-A1B               LiquidAI/LFM2.5-8B-A1B
LFM3-1.7B                   LiquidAI/LFM3-1.7B
MiniCPM5-15B-A2.5B          OpenBMB/MiniCPM5-15B-A2.5B
MiniCPM5-2B                 OpenBMB/MiniCPM5-2B
MiniCPM-V-4.7-35B-A3B       OpenBMB/MiniCPM-V-4.7-35B-A3B
Ornith-1.5-9B               Ornith-AI/Ornith-1.5-9B
Qwen3.5-4B                  Qwen/Qwen3.5-4B
Qwen3.6-35B-A3B             Qwen/Qwen3.6-35B-A3B
Qwen3.8-27B                 Qwen/Qwen3.8-27B
Qwen3-VL-8B                 Qwen/Qwen3-VL-8B
Qwen4-35B-A3B               Qwen/Qwen4-35B-A3B
Ternary-Bonsai-2.5-27B      PrismML/Ternary-Bonsai-2.5-27B
Ternary-Bonsai-2-9B         PrismML/Ternary-Bonsai-2-9B"

while read -r old new; do
  [ -d "$old" ] || { echo "missing source: $old"; exit 1; }
  [ "$old" = JetBrains ] && continue   # becomes its own parent; checked below
  [ ! -e "$new" ] || { echo "target exists: $new"; exit 1; }
done <<< "$MAP"

# JetBrains first: the old folder becomes the parent of its own content.
mv JetBrains .JetBrains-moving
mkdir -p JetBrains
mv .JetBrains-moving JetBrains/Mellum-2.1-12B-A2.5B

while read -r old new; do
  [ "$old" = JetBrains ] && continue
  mkdir -p "$(dirname "$new")"
  mv "$old" "$new"
done <<< "$MAP"

# checksum list from 6 December: rewrite its relative paths
if [ -f new-candidates-2026-12-06.sha256 ]; then
  while read -r old new; do
    sed -i "s#  $old/#  $new/#" new-candidates-2026-12-06.sha256
  done <<< "$MAP"
fi

{ echo "Models folder reorganised on 9 December 2026 as <maker>/<model variant>/ (owner decision)."
  echo "Dated records and logs before this date use the old paths on the left."
  echo
  echo "$MAP"; } > MOVED-20261209.txt
echo MOVE_DONE
