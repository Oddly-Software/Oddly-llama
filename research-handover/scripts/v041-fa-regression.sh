#!/bin/bash
# full FLASH_ATTN_EXT backend regression on SYCL0, indexed-bias opt-in off then on
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
MON=Testing/logs/v04-kernel-monitor-20261203.log
for g in 0 1; do
  GGML_SYCL_FA_INDEXED_BIAS=$g python3 Testing/scripts/v04-monitored-run.py --prefix Testing/logs/v041-fa-regression-bias$g-20261203 --monitor-log "$MON" --interval 1 -- "$BIN/test-backend-ops" test -o FLASH_ATTN_EXT -b SYCL0
  rc=$?; echo "bias=$g rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo STOP; exit $rc; fi
done
echo REGRESSION_DONE
