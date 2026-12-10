#!/usr/bin/env bash
# Start the Oddly llama server with every model found under the Models folder.
# llama-server --models-dir only looks one folder deep; our models sit two or three deep,
# so this script lists them in a preset file and passes that instead.
# Usage: oddly-llama-serve.sh [extra llama-server options]
MODELS_ROOT="${MODELS_ROOT:-/mnt/Data/Projects/Models}"
PORT="${PORT:-8080}"
PRESET="${XDG_CONFIG_HOME:-$HOME/.config}/oddly-llama/models.ini"

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)/runtime-env.sh" >/dev/null
set -euo pipefail

mkdir -p "$(dirname "$PRESET")"
{
    echo "version = 1"
    echo
    echo "[*]"
    echo "n-gpu-layers = 99"
    echo "jinja = true"
    echo "ctx-size = ${CTX:-32768}"
    find "$MODELS_ROOT" -type f -name '*.gguf' | sort | while read -r f; do
        name="$(basename "$f" .gguf)"
        case "$name" in
            mmproj*|mtp-*|*-DSpark-*) continue ;;   # helper files, not models
            *-00001-of-*) name="${name%-00001-of-*}" ;;  # first part of a split model
            *-of-0*) continue ;;                    # later parts of a split model
        esac
        echo
        echo "[$name]"
        echo "model = $f"
        mmproj="$(find "$(dirname "$f")" -maxdepth 1 -type f -name 'mmproj*.gguf' | head -n1)"
        if [ -n "$mmproj" ]; then echo "mmproj = $mmproj"; fi
        # Models bigger than the card (measured 10 Dec 2026 at 32K, Q8_0 memory, image reader loaded where the
        # folder has one; Oddsoul selected 32K for every big model): some layers' experts stay in main memory and
        # the expert cache keeps the most-used ones on the card. Card peak 10.5-10.8 GB each.
        big=""
        case "$name" in
            gemma-4-26B-A4B-it-UD-Q3_K_XL) big="22 2000" ;;   # 27 tokens/s with the image reader
            Qwen4-35B-A3B-UD-IQ1_M)        big="16 3000" ;;   # 34 tokens/s
            Qwen4-35B-A3B-UD-IQ2_M)        big="26 3250" ;;   # 30 tokens/s
            Qwen3.6-35B-A3B-UD-IQ3_S)      big="24 2250" ;;   # 31 tokens/s with the image reader
            MiniCPM-V-4_7-35B-A3B-IQ3_M)   big="24 1750" ;;   # 27 tokens/s with the image reader
        esac
        if [ -n "$big" ]; then
            echo "n-cpu-moe = ${big% *}"
            echo "moe-cache-mib = ${big#* }"
            echo "cache-type-k = q8_0"
            echo "cache-type-v = q8_0"
            echo "ctx-size = 32768"
        fi
    done
} > "$PRESET"

echo "Found $(grep -c '^model = ' "$PRESET") models (list: $PRESET)"
echo "Server: http://localhost:$PORT   API: http://localhost:$PORT/v1"
exec "$BIN/llama-server" --models-preset "$PRESET" --models-max 1 --port "$PORT" "$@"
