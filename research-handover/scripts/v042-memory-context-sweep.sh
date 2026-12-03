#!/bin/bash
# v0.4.2 memory/context sweep: conservative profile, KV depth x KV type, one process per point.
# Run with plain bash (oneAPI setvars.sh aborts under set -u).
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
STAMP=${STAMP:-20261203}
OUT=Testing/logs/v042-sweep-$STAMP
MON=${MON:-Testing/logs/v04-kernel-monitor-20261203.log}
mkdir -p "$OUT"
DEPTHS=${DEPTHS:-"0 4096 8192 16384 32768 65536"}
KVTYPES=${KVTYPES:-"f16 q8_0"}
for kv in $KVTYPES; do
  for d in $DEPTHS; do
    prefix="$OUT/kv-$kv-d$d"
    [ -e "$prefix-summary.json" ] && continue
    python3 Testing/scripts/v04-monitored-run.py --prefix "$prefix" --monitor-log "$MON" --interval 0.25 -- \
      "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 32 -d "$d" -b 512 -ub 512 -fa 1 -ctk "$kv" -ctv "$kv" -r 1 -o jsonl -v
    rc=$?
    echo "kv=$kv d=$d rc=$rc"
    if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
    sleep 10
  done
done
echo SWEEP_DONE
