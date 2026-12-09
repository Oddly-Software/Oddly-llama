#!/bin/bash
# Head-to-head on Inkling 2 Mini (owner decision, 9 Dec 2026): our fused-gemm routes (build-b580-sync-20261209,
# main) against upstream's XMX enablement 2/4 rewrite (worktree ../llama-xmx-compare, build-b580-xmx-compare,
# branch upstream-xmx-compare-20261209). Two settings on each build: "rel" = the release profile (our NVFP4,
# Q2_0 and MXFP4 grouped switches off) and "grp" = those three switches on, which on the comparison build selects
# upstream's decoders for the same formats.
# Steps: A backend tests on the comparison build (MUL_MAT, MUL_MAT_ID, both settings); B route trace of one
# 512-token prompt, both builds and settings; C KL against the CPU-only reference: comparison build rel b512 and
# ub1, both builds grp b512; D timing rel, eight alternating sessions; E timing grp, eight alternating sessions.
# Run with plain bash. Finished runs are skipped on a rerun.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
OURS_BIN="$PROJECT_ROOT/build-b580-sync-20261209/bin"
UP_BIN="$(cd "$PROJECT_ROOT/.." && pwd)/llama-xmx-compare/build-b580-xmx-compare/bin"
INKLING="$MODEL"
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
OUT=${OUT:-Testing/logs/xmx-compare-20261209}
STEPS=${STEPS:-"A B C D E"}
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
INK_REF=Testing/logs/v041-cpu-reference-20261203
WRAP=research-handover/scripts/v04-monitored-run.py
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; git -C "$(dirname "$UP_BIN")/.." rev-parse HEAD; echo "STEPS=$STEPS"
  sha256sum "$INKLING" "$OURS_BIN"/{llama-bench,llama-perplexity} "$UP_BIN"/{llama-bench,llama-perplexity,test-backend-ops}; } > "$OUT/preflight-$(date +%H%M%S).txt"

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
setting() { # rel | grp
  export GGML_SYCL_DYNAMIC_PRECISION=F32 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F32 GGML_SYCL_MMID_SCHED=1 \
         GGML_SYCL_Q5_0_GROUPED_GEMM=0 GGML_SYCL_Q5_1_GROUPED_GEMM=0
  local v=0; [ "$1" = grp ] && v=1
  export GGML_SYCL_NVFP4_GROUPED_GEMM=$v GGML_SYCL_Q2_0_GROUPED_GEMM=$v GGML_SYCL_MXFP4_GROUPED_GEMM=$v
}
bin_of() { [ "$1" = ours ] && echo "$OURS_BIN" || echo "$UP_BIN"; }

if step A; then
  for s in rel grp; do
    setting $s
    for op in MUL_MAT MUL_MAT_ID; do run A-ops-up-$s-$op "$UP_BIN/test-backend-ops" test -o $op -b SYCL0; done
  done
fi

if step B; then
  for b in ours up; do for s in rel grp; do
    setting $s
    GGML_SYCL_TRACE_MMID=1 run B-trace-$b-$s "$(bin_of $b)/llama-bench" -m "$INKLING" -ngl 99 -p 512 -n 0 -b 512 -ub 512 -fa 1 -r 1
  done; done
fi

if step C; then
  kl() { # build setting mode
    local extra chunks=()
    if [ $3 = b512 ]; then extra=(-b 512 -ub 512); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
    setting $2
    run C-kl-$1-$2-$3 "$(bin_of $1)/llama-perplexity" -m "$INKLING" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$INK_REF/cpu-ref-$3.kld" --kl-divergence || exit 1
  }
  kl up rel b512; kl up rel ub1; kl up grp b512; kl ours grp b512
fi

perf() { # step setting
  setting $2
  local s=0 b
  for b in ours up up ours up ours ours up; do
    s=$((s+1))
    run $1-perf-$2-s$s-$b "$(bin_of $b)/llama-bench" -m "$INKLING" -ngl 99 -p 512 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 2 -o jsonl
    sleep 20
  done
}
step D && perf D rel
step E && perf E grp
echo XMXCOMPARE_DONE
