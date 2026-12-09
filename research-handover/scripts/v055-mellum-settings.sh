#!/bin/bash
# v0.5.5 Mellum 2.1 best-settings sweep (7 Dec 2026), on Mellum's recommended setting (F16, unbounded schedule,
# Q5_0 grouped switch), F16 KV (settled in v0.5.4), never --swa-full. Build build-b580-sync-20261206.
#   A  batch/ubatch screen at depth 0: PP512, PP4096 and TG128, one session per pair, r=3
#   B  the same pairs at 64K depth (the everyday window): fit (card peak) and speed, r=1
#   C  threads screen: PP512 and TG128 at -t 1,2,3,4,6,12, one session per count, r=3
#   D  confirm: candidate (CAND_B/CAND_UB/CAND_T) against the llama default (b 2048, ub 512, t default),
#      eight alternating sessions at depth 0 and four at 64K
#   E  accuracy for the candidate when its ubatch is not 512: 8K KL against the v0.5.4 CPU-only reference
#   F  (added after D) four alternating sessions each at 16K and 32K depth, to find where the gain turns
# Steps D, E and F need CAND_B, CAND_UB and CAND_T, chosen from A-C. Run with plain bash (oneAPI setvars.sh
# aborts under set -u). Completed runs are skipped on a rerun; a half-written run is moved to
# interrupted-attempts/ first, because the monitored-run wrapper refuses to overwrite a log.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
export BIN=$PROJECT_ROOT/build-b580-sync-20261206/bin
export GGML_SYCL_DYNAMIC_PRECISION=F16 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F16 GGML_SYCL_MMID_SCHED=3 GGML_SYCL_Q5_0_GROUPED_GEMM=1
MODEL=/mnt/Data/Projects/Models/JetBrains/Mellum-2.1-12B-A2.5B/Mellum2.1-12B-A2.5B-Instruct-Q4_K_M.gguf
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
OUT=${OUT:-Testing/logs/v055-mellum-settings-20261207}
REF8K=Testing/logs/v054-mellum-long-20261204/cpu-ref-c8k.kld
LONG=Testing/validation/v054-long/corpus.txt
WRAP=research-handover/scripts/v04-monitored-run.py
STEPS=${STEPS:-"A B C"}
PAIRS=${PAIRS:-"512/256 512/512 1024/512 2048/512 1024/1024 2048/1024 2048/2048 4096/1024 4096/2048"}
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; echo "BIN=$BIN STEPS=$STEPS CAND=${CAND_B:-}/${CAND_UB:-}/${CAND_T:-}"; env | grep '^GGML_SYCL' | sort
  sha256sum "$BIN"/{llama-bench,llama-perplexity}; } > "$OUT/preflight-$(date +%H%M%S).txt"

stop_on() { if [ "$1" -eq 3 ] || [ "$1" -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit "$1"; fi; }
run() { # prefix cmd...; a failed run (for example out of memory) is recorded and the batch goes on
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  if compgen -G "$OUT/$prefix*" >/dev/null; then
    local dest="$OUT/interrupted-attempts/$(date +%Y%m%d-%H%M%S)"; mkdir -p "$dest"
    mv "$OUT/$prefix".log "$OUT/$prefix"-*.jsonl "$dest/" 2>/dev/null; echo "moved partial $prefix to $dest"
  fi
  python3 "$WRAP" --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$prefix rc=$rc"; stop_on $rc; sleep 10
}
BENCH=("$BIN/llama-bench" -m "$MODEL" -ngl 99 -fa 1 -ctk f16 -ctv f16 -o jsonl)

for step in $STEPS; do case $step in
A)
  for p in $PAIRS; do b=${p%/*}; ub=${p#*/}
    run screen-b$b-ub$ub "${BENCH[@]}" -p 512,4096 -n 128 -b $b -ub $ub -r 3
  done
  ;;
B)
  for p in $PAIRS; do b=${p%/*}; ub=${p#*/}
    run d64k-b$b-ub$ub "${BENCH[@]}" -p 4096 -n 32 -d 65536 -b $b -ub $ub -r 1
  done
  ;;
C)
  for t in 1 2 3 4 6 12; do
    run threads-t$t "${BENCH[@]}" -p 512 -n 128 -t $t -r 3
  done
  ;;
D)
  : "${CAND_B:?set CAND_B}" "${CAND_UB:?set CAND_UB}" "${CAND_T:?set CAND_T}"
  s=0
  for c in 0 1 1 0 1 0 0 1; do s=$((s+1))
    if [ $c = 1 ]; then run alt-s$s-cand "${BENCH[@]}" -p 512,4096 -n 128 -b $CAND_B -ub $CAND_UB -t $CAND_T -r 2
    else run alt-s$s-default "${BENCH[@]}" -p 512,4096 -n 128 -b 2048 -ub 512 -r 2; fi
  done
  s=0
  for c in 0 1 1 0; do s=$((s+1))
    if [ $c = 1 ]; then run alt64k-s$s-cand "${BENCH[@]}" -p 4096 -n 128 -d 65536 -b $CAND_B -ub $CAND_UB -t $CAND_T -r 1
    else run alt64k-s$s-default "${BENCH[@]}" -p 4096 -n 128 -d 65536 -b 2048 -ub 512 -r 1; fi
  done
  ;;
E)
  : "${CAND_B:?set CAND_B}" "${CAND_UB:?set CAND_UB}" "${CAND_T:?set CAND_T}"
  run kl-c8k-cand "$BIN/llama-perplexity" -m "$MODEL" -ngl 99 -fa on -f "$LONG" -c 8192 -b $CAND_B -ub $CAND_UB -t $CAND_T \
    --chunks 2 -ctk f16 -ctv f16 --kl-divergence-base "$REF8K" --kl-divergence
  ;;
F)
  : "${CAND_B:?set CAND_B}" "${CAND_UB:?set CAND_UB}" "${CAND_T:?set CAND_T}"
  for d in 16384 32768; do s=0
    for c in 0 1 1 0; do s=$((s+1))
      if [ $c = 1 ]; then run alt$((d/1024))k-s$s-cand "${BENCH[@]}" -p 4096 -n 32 -d $d -b $CAND_B -ub $CAND_UB -t $CAND_T -r 1
      else run alt$((d/1024))k-s$s-default "${BENCH[@]}" -p 4096 -n 32 -d $d -b 2048 -ub 512 -r 1; fi
    done
  done
  ;;
esac; done
echo V055_DONE
