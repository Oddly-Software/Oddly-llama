#!/bin/bash
# Mellum 2.1 MTP draft test (7 Dec 2026), after the v0.5.5 settings sweep. llama-server with Mellum's
# recommended setting (models.json: F16, unbounded schedule, Q5_0 grouped switch, 64K, -ub 1024), the nine
# showcase prompts, 768 answer tokens each, no prompt cache. Build build-b580-sync-20261206.
# Draft files: JetBrains' BF16 MTP draft and local F16 and Q8_0 copies made from it with llama-quantize.
#   A  screen, greedy, one session each: no draft, BF16/F16/Q8_0 drafting 1 word, BF16 and Q8_0 drafting 2 and 3
#   B  confirm, greedy: candidate (CAND_DRAFT, CAND_N) against no draft, eight alternating sessions, each with
#      one extra long request (90,000 bytes of the v0.5.4 code corpus, about 32K tokens)
#   C  sampled: Mellum's recommended sampling, candidate against no draft, four alternating sessions
# Run with plain bash (oneAPI setvars.sh aborts under set -u).
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
export BIN=$PROJECT_ROOT/build-b580-sync-20261206/bin
D=/mnt/Data/Projects/Models/JetBrains/Mellum-2.1-12B-A2.5B/mtp-Mellum2.1-12B-A2.5B-Instruct
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
OUT=${OUT:-Testing/logs/v055-mellum-mtp-20261207}
STEPS=${STEPS:-"A"}
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; echo "BIN=$BIN STEPS=$STEPS CAND=${CAND_DRAFT:-}/${CAND_N:-}"
  sha256sum "$BIN/llama-server" "$D"-*.gguf; } > "$OUT/preflight-$(date +%H%M%S).txt"

run() { # name [session options]
  local name=$1; shift
  python3 research-handover/scripts/v055-mtp-session.py --out "$OUT/$name" --monitor-log "$MON" "$@"
  local rc=$?; echo "$name rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
  sleep 10
}

for step in $STEPS; do case $step in
A)
  run screen-off
  for t in BF16 F16 Q8_0; do run screen-$t-n1 --draft "$D-$t.gguf" --n-max 1; done
  for t in BF16 Q8_0; do for n in 2 3; do run screen-$t-n$n --draft "$D-$t.gguf" --n-max $n; done; done
  run screen-off2
  ;;
B)
  : "${CAND_DRAFT:?set CAND_DRAFT (BF16, F16 or Q8_0)}" "${CAND_N:?set CAND_N}"
  s=0
  for c in 0 1 1 0 1 0 0 1; do s=$((s+1))
    if [ $c = 1 ]; then run alt-s$s-mtp --draft "$D-$CAND_DRAFT.gguf" --n-max $CAND_N --long-bytes 90000
    else run alt-s$s-off --long-bytes 90000; fi
  done
  ;;
C)
  : "${CAND_DRAFT:?set CAND_DRAFT}" "${CAND_N:?set CAND_N}"
  s=0
  for c in 1 0 0 1; do s=$((s+1))
    if [ $c = 1 ]; then run sampled-s$s-mtp --sampled --draft "$D-$CAND_DRAFT.gguf" --n-max $CAND_N
    else run sampled-s$s-off --sampled; fi
  done
  ;;
D)
  # The draft makes the model check 2 (n=1), 3 (n=2) or 4 (n=3) words at once; measure the card's accuracy at
  # those micro-batch sizes against the all-chunks CPU-only decode reference from v0.5.4 (ub 1 as control).
  export $(python3 -c "import json;print(' '.join(f'{k}={v}' for k,v in json.load(open('benches/oddly-bench/models.json'))['mellum-2.1']['env'].items()))")
  REF=Testing/logs/v054-mellum-long-20261204/cpu-ref-ub1-all.kld
  for ub in 1 2 3 4; do
    prefix=kl-ub$ub
    if [ ! -e "$OUT/$prefix-summary.json" ]; then
      compgen -G "$OUT/$prefix*" >/dev/null && { d="$OUT/interrupted-attempts/$(date +%Y%m%d-%H%M%S)"; mkdir -p "$d"; mv "$OUT/$prefix"* "$d/"; }
      python3 research-handover/scripts/v04-monitored-run.py --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- \
        "$BIN/llama-perplexity" -m /mnt/Data/Projects/Models/JetBrains/Mellum-2.1-12B-A2.5B/Mellum2.1-12B-A2.5B-Instruct-Q4_K_M.gguf \
        -f Testing/validation/validation-v03b4/evaluation.txt -c 512 -b 512 -ub $ub -ngl 99 -fa on -ctk f16 -ctv f16 \
        --kl-divergence-base "$REF" --kl-divergence
      rc=$?; echo "$prefix rc=$rc"; if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then exit $rc; fi; sleep 10
    fi
  done
  ;;
esac; done
echo MTP_DONE
