#!/bin/bash
# v0.4.4 stability soak: release profile, repeated llama-bench passes for SOAK_MINUTES under the kernel monitor.
# Each pass is a separate monitored process. Stops on a reset signature, lost monitor or failed pass.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
MON=${MON:-Testing/logs/v04-kernel-monitor-20261203.log}
OUT=${OUT:-Testing/logs/v044-soak-20261203}
SOAK_MINUTES=${SOAK_MINUTES:-60}
mkdir -p "$OUT"
end=$(( $(date +%s) + SOAK_MINUTES*60 ))
i=0
while [ "$(date +%s)" -lt "$end" ]; do
  i=$((i+1))
  python3 Testing/scripts/v04-monitored-run.py --prefix "$OUT/pass$i" --monitor-log "$MON" --interval 2 -- \
    "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 128 -d 0,8192 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1 -o jsonl
  rc=$?
  echo "pass=$i rc=$rc $(date -Is)"
  if [ $rc -ne 0 ]; then echo "STOP pass=$i rc=$rc"; exit $rc; fi
done
echo "SOAK_DONE passes=$i"
