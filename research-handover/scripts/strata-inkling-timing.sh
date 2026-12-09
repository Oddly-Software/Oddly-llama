#!/bin/bash
# Strata comparison (7 Dec 2026): eight alternating sessions, Inkling 2 Mini UD-Q2_K_XL, prompt 512 and 128 answer tokens.
# 0 = ours (llama-bench, everyday build build-b580-sync-20261206, release profile), 1 = Strata strata-inkling --bench
# (Level Zero V1, 4K window, 1 GiB held back; Strata's kernels already compiled and cached by earlier runs).
# Usage: strata-inkling-timing.sh [build-ink-cmake|build-ink-mkl]. Run with plain bash.
cd "$(dirname "$0")/../.." || exit 1
VARIANT=${1:-build-ink-cmake}
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
OURS="$PROJECT_ROOT/build-b580-sync-20261206/bin/llama-bench"
STRATA="/mnt/Data/Projects/Oddly Software/Oddly llama/Strata/$VARIANT/strata-inkling"
INKLING=/mnt/Data/Projects/Models/ThinkingMachines/Inkling-2-Mini/Inkling-2-Mini-UD-Q2_K_XL.gguf
OUT=Testing/logs/strata-inkling-20261207/timing-$VARIANT
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
WRAP=research-handover/scripts/v04-monitored-run.py
mkdir -p "$OUT"
export GGML_SYCL_DYNAMIC_PRECISION=F32 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F32 GGML_SYCL_MMID_SCHED=1 \
       GGML_SYCL_Q5_0_GROUPED_GEMM=0 GGML_SYCL_Q5_1_GROUPED_GEMM=0
s=0
for e in 0 1 1 0 1 0 0 1; do
  s=$((s+1)); prefix="$OUT/s$s-engine$e"
  [ -e "$prefix-summary.json" ] && { echo "skip s$s"; continue; }
  if [ $e = 0 ]; then
    python3 "$WRAP" --prefix "$prefix" --monitor-log "$MON" --interval 1 -- \
      "$OURS" -m "$INKLING" -ngl 99 -p 512 -n 128 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 2 -o jsonl
  else
    env ONEAPI_DEVICE_SELECTOR=level_zero:gpu UR_LOADER_USE_LEVEL_ZERO_V2=0 \
      python3 "$WRAP" --prefix "$prefix" --monitor-log "$MON" --interval 1 -- \
      "$STRATA" --bench --native "$INKLING" --prompt-len 512 --gen 128 --max-context 4096 --vram-reserve-mib 1024
  fi
  rc=$?; echo "s$s engine$e rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
  sleep 20
done
python3 - "$OUT" <<'EOF'
import glob, json, re, statistics as st, sys
res = {0: {'pp': [], 'tg': []}, 1: {'pp': [], 'tg': []}}
for p in sorted(glob.glob(sys.argv[1] + '/s*-engine*.log')):
    e = int(re.search(r'engine(\d)', p)[1]); t = open(p).read()
    if e == 1:
        m = re.search(r'prefill=([0-9.]+) ppts.*decode=([0-9.]+) tps', t)
        if m: res[1]['pp'].append(float(m[1])); res[1]['tg'].append(float(m[2]))
    else:
        for line in t.splitlines():
            if line.startswith('{') and '"avg_ts"' in line:
                d = json.loads(line)
                res[0]['pp' if d['n_prompt'] else 'tg'].append(d['avg_ts'])
for e, name in ((0, 'ours'), (1, 'strata')):
    for k in ('pp', 'tg'):
        v = res[e][k]
        if v: print(f'{name} {k}: mean {st.mean(v):.2f} sd {st.pstdev(v):.2f} n={len(v)} {[round(x, 1) for x in v]}')
EOF
