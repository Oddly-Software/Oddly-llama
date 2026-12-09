#!/bin/bash
# Strata comparison (7 Dec 2026): Strata's strata-inkling accuracy on our Inkling file against the same processor-only
# reference our card is judged by (Testing/logs/v041-cpu-reference-20261203/cpu-ref-b512.kld, c 512, 10 chunks).
# Each chunk becomes a Strata row-selected reference (strata-ref-from-kld.py), scored with --kld-eval, then deleted.
# Usage: strata-inkling-kld.sh [build-ink-cmake|build-ink-mkl]. Run with plain bash (oneAPI setvars.sh and set -u).
cd "$(dirname "$0")/../.." || exit 1
VARIANT=${1:-build-ink-cmake}
B="/mnt/Data/Projects/Oddly Software/Oddly llama/Strata/$VARIANT/strata-inkling"
MODEL=/mnt/Data/Projects/Models/ThinkingMachines/Inkling-2-Mini/Inkling-2-Mini-UD-Q2_K_XL.gguf
REF=Testing/logs/v041-cpu-reference-20261203/cpu-ref-b512.kld
OUT=Testing/logs/strata-inkling-20261207/kld-$VARIANT
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
TMP=${TMP:-/mnt/Data/Projects/Oddly Software/Oddly llama/Strata/kld-ref-tmp}
source /opt/intel/oneapi/setvars.sh >/dev/null 2>&1
export ONEAPI_DEVICE_SELECTOR=level_zero:gpu UR_LOADER_USE_LEVEL_ZERO_V2=0
mkdir -p "$OUT" "$TMP"
for c in 0 1 2 3 4 5 6 7 8 9; do
  [ -e "$OUT/chunk$c-summary.json" ] && { echo "skip chunk $c"; continue; }
  python3 -I research-handover/scripts/strata-ref-from-kld.py "$REF" $c "$TMP/ref.bin" || exit 1
  python3 research-handover/scripts/v04-monitored-run.py --prefix "$OUT/chunk$c" --monitor-log "$MON" --interval 1 -- \
    "$B" --kld-eval "$TMP/ref.bin" --native "$MODEL" --max-context 4096 --vram-reserve-mib 1024
  rc=$?; echo "chunk $c rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
done
rm -f "$TMP/ref.bin"
grep -h "\[kld-eval\]" "$OUT"/chunk*.log
python3 - "$OUT" <<'EOF'
import re, sys, glob
rows = []
for p in sorted(glob.glob(sys.argv[1] + '/chunk*.log')):
    m = re.search(r'Mean KLD=([0-9.]+) \| Top-1=([0-9.]+)%', open(p).read())
    if m: rows.append((float(m[1]), float(m[2])))
if rows:
    print(f'chunks {len(rows)} | mean KLD {sum(r[0] for r in rows)/len(rows):.6f} | top-1 {sum(r[1] for r in rows)/len(rows):.2f}% (equal rows per chunk)')
EOF
