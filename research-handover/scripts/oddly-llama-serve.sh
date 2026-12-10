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
    done
} > "$PRESET"

echo "Found $(grep -c '^model = ' "$PRESET") models (list: $PRESET)"
echo "Server: http://localhost:$PORT   API: http://localhost:$PORT/v1"
exec "$BIN/llama-server" --models-preset "$PRESET" --models-max 1 --port "$PORT" "$@"
