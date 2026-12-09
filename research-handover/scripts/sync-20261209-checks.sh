#!/bin/bash
# Fourth upstream update (9 Dec 2026, llama.cpp 4e79b86, branch upstream-sync-20261209): check that Inkling 2 Mini,
# Caveling 2 Mini and Mellum 2.1 still hold on the merged build. Old = build-b580-u3 (the runtime-env.sh default),
# new = build-b580-sync-20261209. Stops before upstream 6e782a1e6 (XMX enablement 2/4), compared separately.
# Steps: A backend tests on SYCL0 (new build); B Inkling dispatch, both builds; C Inkling KL against the CPU-only
# reference (release profile); D Inkling timing, eight alternating sessions; E Mellum KL (Q5_K_S, recommended
# setting) against its CPU-only reference from v0.5.6; F Mellum timing, eight alternating sessions; G a
# 15-minute Mellum soak on the new build (not run, as on 7 Dec); H Caveling KL against its CPU-only reference
# from 8 Dec; I Caveling timing, eight alternating sessions. Caveling uses the same settings as Inkling.
# Run with plain bash (oneAPI setvars.sh aborts under set -u). Finished runs are skipped on a rerun; a
# half-written run is moved to interrupted-attempts/ first (the monitored-run wrapper refuses to overwrite).
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
OLD_BIN="$PROJECT_ROOT/build-b580-u3/bin"
NEW_BIN="$PROJECT_ROOT/build-b580-sync-20261209/bin"
INKLING="$MODEL"
CAVELING=/mnt/Data/Projects/Models/caveman-so/Caveling-2-Mini/Caveling-2-Mini-GSQ-RCO-IQ2_S.gguf
MELLUM=/mnt/Data/Projects/Models/JetBrains/Mellum-2.1-12B-A2.5B-bartowski/Mellum2.1-12B-A2.5B-Instruct-Q5_K_S.gguf
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
OUT=${OUT:-Testing/logs/sync-20261209}
STEPS=${STEPS:-"A B C D"}  # Inkling only (owner decision, 9 Dec 2026); E F H I stay available, G (soak) left out
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
INK_REF=Testing/logs/v041-cpu-reference-20261203
CAV_REF=Testing/logs/cav-2-mini-20261208
MEL_REF=Testing/logs/v056-mellum-files-20261207/cpu-ref-q5ks.kld
WRAP=research-handover/scripts/v04-monitored-run.py
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; echo "STEPS=$STEPS"
  sha256sum "$INKLING" "$CAVELING" "$MELLUM" "$OLD_BIN"/{llama-bench,llama-perplexity} "$NEW_BIN"/{llama-bench,llama-perplexity,test-backend-ops}; } > "$OUT/preflight-$(date +%H%M%S).txt"

run() { # prefix cmd...
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  if compgen -G "$OUT/$prefix*" >/dev/null; then
    local dest="$OUT/interrupted-attempts/$(date +%Y%m%d-%H%M%S)"; mkdir -p "$dest"
    mv "$OUT/$prefix"* "$dest/" 2>/dev/null; echo "moved partial $prefix to $dest"
  fi
  python3 "$WRAP" --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$prefix rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
  return $rc
}
step() { [[ " $STEPS " == *" $1 "* ]]; }
inkling_env() { export GGML_SYCL_DYNAMIC_PRECISION=F32 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F32 GGML_SYCL_MMID_SCHED=1 \
                       GGML_SYCL_Q5_0_GROUPED_GEMM=0 GGML_SYCL_Q5_1_GROUPED_GEMM=0; }
mellum_env() { export $(python3 -c "import json;print(' '.join(f'{k}={v}' for k,v in json.load(open('benches/oddly-bench/models.json'))['mellum-2.1']['env'].items()))"); }

if step A; then
  inkling_env
  run A-ops-fa-bias0 env GGML_SYCL_FA_INDEXED_BIAS=0 "$NEW_BIN/test-backend-ops" test -o FLASH_ATTN_EXT -b SYCL0
  run A-ops-fa-bias1 env GGML_SYCL_FA_INDEXED_BIAS=1 "$NEW_BIN/test-backend-ops" test -o FLASH_ATTN_EXT -b SYCL0
  for op in MUL_MAT MUL_MAT_ID GET_ROWS SCALE TOP_K_MASK; do
    run A-ops-$op "$NEW_BIN/test-backend-ops" test -o $op -b SYCL0
  done
  mellum_env
  run A-ops-MUL_MAT_ID-mellum "$NEW_BIN/test-backend-ops" test -o MUL_MAT_ID -b SYCL0
fi

if step B; then
  inkling_env
  for b in old new; do
    [ $b = old ] && B="$OLD_BIN" || B="$NEW_BIN"
    GGML_SCHED_DEBUG=2 run B-dispatch-$b "$B/llama-bench" -m "$INKLING" -ngl 99 -p 64 -n 0 -fa 1 -r 1 -v
  done
fi

if step C; then
  inkling_env
  for mode in b512 ub1; do
    if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
    run C-kl-$mode "$NEW_BIN/llama-perplexity" -m "$INKLING" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$INK_REF/cpu-ref-$mode.kld" --kl-divergence || exit 1
  done
fi

if step D; then
  inkling_env
  s=0
  for b in 0 1 1 0 1 0 0 1; do
    s=$((s+1)); [ $b = 0 ] && B="$OLD_BIN" || B="$NEW_BIN"
    run D-perf-s$s-build$b "$B/llama-bench" -m "$INKLING" -ngl 99 -p 512 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 2 -o jsonl
    sleep 20
  done
fi

if step H; then
  inkling_env
  for mode in b512 ub1; do
    if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
    run H-kl-caveling-$mode "$NEW_BIN/llama-perplexity" -m "$CAVELING" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$CAV_REF/cpu-ref-$mode.kld" --kl-divergence || exit 1
  done
fi

if step I; then
  inkling_env
  s=0
  for b in 0 1 1 0 1 0 0 1; do
    s=$((s+1)); [ $b = 0 ] && B="$OLD_BIN" || B="$NEW_BIN"
    run I-perf-caveling-s$s-build$b "$B/llama-bench" -m "$CAVELING" -ngl 99 -p 512 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 2 -o jsonl
    sleep 20
  done
fi

if step E; then
  mellum_env
  run E-kl-mellum-new "$NEW_BIN/llama-perplexity" -m "$MELLUM" -f "$CORPUS" -c 512 -b 512 -ub 512 -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$MEL_REF" --kl-divergence || exit 1
fi

if step F; then
  mellum_env
  s=0
  for b in 0 1 1 0 1 0 0 1; do
    s=$((s+1)); [ $b = 0 ] && B="$OLD_BIN" || B="$NEW_BIN"
    run F-perf-s$s-build$b "$B/llama-bench" -m "$MELLUM" -ngl 99 -fa 1 -ctk f16 -ctv f16 -ub 1024 -p 512,4096 -n 128 -r 2 -o jsonl
    sleep 20
  done
fi

if step G; then
  mellum_env
  # about 15 minutes: each repetition reads 4096 tokens and writes 256 after a 32K-token start
  run G-soak-mellum "$NEW_BIN/llama-bench" -m "$MELLUM" -ngl 99 -fa 1 -ctk f16 -ctv f16 -ub 1024 -p 4096 -n 256 -d 32768 -r 25 -o jsonl
fi
echo SYNC20261209_DONE
