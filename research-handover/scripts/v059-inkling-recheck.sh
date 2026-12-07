#!/bin/bash
# v0.5.9 (7 Dec 2026): re-check Inkling 2 Mini after Mellum's shared kernel changes. Inkling's release build
# (runtime-env.sh default, build-b580-sync-20261203) against the current main build (build-b580-sync-20261206,
# Q5_0/Q5_1 grouped routes, Q2_0 GET_ROWS, second upstream update). Release profile, all Mellum switches off.
# Steps: A backend tests, B dispatch, C KL against the CPU-only reference, D eight alternating timing sessions,
# E batched KL repeats on both builds.
# Run with plain bash (oneAPI setvars.sh aborts under set -u). Finished runs are skipped on a rerun; a
# half-written run is moved to interrupted-attempts/ first (the monitored-run wrapper refuses to overwrite).
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
OLD_BIN="$BIN"
NEW_BIN="$PROJECT_ROOT/build-b580-sync-20261206/bin"
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
OUT=${OUT:-Testing/logs/v059-inkling-recheck-20261207}
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
REF=Testing/logs/v041-cpu-reference-20261203
WRAP=research-handover/scripts/v04-monitored-run.py
export GGML_SYCL_DYNAMIC_PRECISION=F32 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F32 GGML_SYCL_MMID_SCHED=1 \
       GGML_SYCL_Q5_0_GROUPED_GEMM=0 GGML_SYCL_Q5_1_GROUPED_GEMM=0
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; env | grep -E '^GGML_' | sort; sha256sum "$MODEL" "$OLD_BIN"/{llama-bench,llama-perplexity} "$NEW_BIN"/{llama-bench,llama-perplexity,test-backend-ops}; } > "$OUT/preflight.txt"

run() { # prefix cmd...
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  if [ -e "$OUT/$prefix.log" ]; then
    local dest="$OUT/interrupted-attempts/$(date +%Y%m%d-%H%M%S)"; mkdir -p "$dest"; mv "$OUT/$prefix".* "$OUT/$prefix"-* "$dest/" 2>/dev/null
  fi
  python3 "$WRAP" --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$prefix rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
  return $rc
}

# A. backend tests on SYCL0 (new build, release profile)
run A-ops-fa-bias1 env GGML_SYCL_FA_INDEXED_BIAS=1 "$NEW_BIN/test-backend-ops" test -o FLASH_ATTN_EXT -b SYCL0
for op in MUL_MAT MUL_MAT_ID GET_ROWS; do
  run A-ops-$op "$NEW_BIN/test-backend-ops" test -o $op -b SYCL0
done

# B. dispatch and graph splits, both builds
for b in old new; do
  [ $b = old ] && B="$OLD_BIN" || B="$NEW_BIN"
  GGML_SCHED_DEBUG=2 run B-dispatch-$b "$B/llama-bench" -m "$MODEL" -ngl 99 -p 64 -n 0 -fa 1 -r 1 -v
done

# C. accuracy against the CPU-only reference, batched (all chunks) and decode (2 chunks), new build
for mode in b512 ub1; do
  if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
  run C-kl-$mode "$NEW_BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$REF/cpu-ref-$mode.kld" --kl-divergence || exit 1
done

# D. timing: eight sessions, 0 = release build, 1 = current build
s=0
for b in 0 1 1 0 1 0 0 1; do
  s=$((s+1))
  [ $b = 0 ] && B="$OLD_BIN" || B="$NEW_BIN"
  run D-perf-s$s-build$b "$B/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 2 -o jsonl
  sleep 20
done
# E. batched KL repeat: release build once, current build again (is the batched figure run-to-run noise?)
for r in old-r1 new-r2 old-r2; do
  [ "${r%-*}" = old ] && B="$OLD_BIN" || B="$NEW_BIN"
  run E-kl-b512-$r "$B/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 512 -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$REF/cpu-ref-b512.kld" --kl-divergence || exit 1
done
echo V059_DONE
