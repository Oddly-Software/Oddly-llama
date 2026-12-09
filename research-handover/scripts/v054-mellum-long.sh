#!/bin/bash
# v0.5.4 Mellum 2.1 long conversations (4 Dec 2026), on Mellum's recommended setting (F16, unbounded schedule,
# Q5_0 grouped switch), F16 and Q8_0 KV, never --swa-full. Owner chose the 64K processor-only compare.
#   A  short KL with Q8_0 KV (and a same-day F16 control) against the v0.5.1 CPU-only references
#   B  8K KL: new CPU-only reference on the code corpus, then F16 and Q8_0 KV on the card
#   C  64K and 128K greedy compare runs on the card (llama-server), F16 and Q8_0 KV
#   D  fit and speed at depth 0 / 16K / 32K / 64K / 128K, both KV types, one session each
#   E  F16 against Q8_0 KV at 64K depth, eight alternating sessions
#   F  64K processor-only compare run (about an hour), the reference for C
#   G  decode KL over all nine chunks, F16 and Q8_0 KV (added after the first batch)
# Run with plain bash (oneAPI setvars.sh aborts under set -u). Completed steps are skipped on a rerun.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
export BIN=$PROJECT_ROOT/build-b580-v053/bin
export GGML_SYCL_DYNAMIC_PRECISION=F16 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F16 GGML_SYCL_MMID_SCHED=3 GGML_SYCL_Q5_0_GROUPED_GEMM=1
MODEL=/mnt/Data/Projects/Models/JetBrains/Mellum-2.1-12B-A2.5B/Mellum2.1-12B-A2.5B-Instruct-Q4_K_M.gguf
MON=${MON:-Testing/logs/v04-kernel-monitor-20261203.log}
OUT=${OUT:-Testing/logs/v054-mellum-long-20261204}
REF=Testing/logs/v051-mellum-baseline-20261204
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
LONG=Testing/validation/v054-long/corpus.txt
WRAP=research-handover/scripts/v04-monitored-run.py
CMP=research-handover/scripts/v054-long-compare.py
STEPS=${STEPS:-"A B C D E F"}
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; echo "BIN=$BIN"; env | grep '^GGML_SYCL' | sort; sha256sum "$BIN"/{llama-bench,llama-perplexity,llama-server} "$LONG"; } > "$OUT/preflight-$(date +%H%M%S).txt"

stop_on() { if [ "$1" -eq 3 ] || [ "$1" -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit "$1"; fi; }
run() { # prefix cmd...; a failed run (for example out of memory) is recorded and the batch goes on
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  python3 "$WRAP" --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$prefix rc=$rc"; stop_on $rc; sleep 10
}
cmp() { # label ctx prompt_tokens kv [--cpu]
  python3 "$CMP" --out "$OUT/compare" --label "$1" --corpus "$LONG" --ctx "$2" --prompt-tokens "$3" --kv "$4" \
    --monitor-log "$MON" "${@:5}"
  local rc=$?; echo "compare $1 rc=$rc"; stop_on $rc; sleep 10
}
PPL=("$BIN/llama-perplexity" -m "$MODEL" -ngl 99 -fa on)

for step in $STEPS; do case $step in
A)
  for kv in q8_0 f16; do for r in a b; do
    [ $kv = f16 ] && [ $r = b ] && continue
    run kl-b512-$kv-$r "${PPL[@]}" -f "$CORPUS" -c 512 -b 512 -ub 512 -ctk $kv -ctv $kv --kl-divergence-base "$REF/cpu-ref-b512.kld" --kl-divergence
  done; done
  run kl-ub1-q8_0 "${PPL[@]}" -f "$CORPUS" -c 512 -b 512 -ub 1 --chunks 2 -ctk q8_0 -ctv q8_0 --kl-divergence-base "$REF/cpu-ref-ub1.kld" --kl-divergence
  ;;
B)
  run cpu-ref-c8k "$BIN/llama-perplexity" -m "$MODEL" -f "$LONG" -c 8192 -b 512 -ub 512 --chunks 2 -dev none -ngl 0 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-c8k.kld"
  for kv in f16 q8_0; do
    run kl-c8k-$kv "${PPL[@]}" -f "$LONG" -c 8192 -b 512 -ub 512 --chunks 2 -ctk $kv -ctv $kv --kl-divergence-base "$OUT/cpu-ref-c8k.kld" --kl-divergence
  done
  ;;
C)
  cmp gpu-64k-f16 65536 65000 f16
  cmp gpu-64k-q8_0 65536 65000 q8_0
  cmp gpu-128k-q8_0 131072 130000 q8_0
  cmp gpu-128k-f16 131072 130000 f16
  ;;
D)
  for kv in q8_0 f16; do for d in 0 16384 32768 65536 130528; do
    run depth-$kv-d$d "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 32 -d $d -b 512 -ub 512 -fa 1 -ctk $kv -ctv $kv -r 1 -o jsonl
  done; done
  ;;
E)
  s=0
  for c in 0 1 1 0 1 0 0 1; do
    s=$((s+1)); kv=f16; [ $c = 1 ] && kv=q8_0
    run alt64k-s$s-$kv "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512 -n 128 -d 65536 -b 512 -ub 512 -fa 1 -ctk $kv -ctv $kv -r 2 -o jsonl
  done
  ;;
F)
  cmp cpu-64k-f16 65536 65000 f16 --cpu
  ;;
esac; done

# G (added after the first batch): the two-chunk decode check put Q8_0 KV at PPL ratio 1.0136 +/- 0.0088, so repeat
# decode over all nine chunks with a new CPU-only reference, F16 and Q8_0 KV. Run with STEPS=G.
if [[ " $STEPS " == *" G "* ]]; then
  run cpu-ref-ub1-all "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 -b 512 -ub 1 -dev none -ngl 0 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-ub1-all.kld"
  for kv in f16 q8_0; do
    run kl-ub1all-$kv "${PPL[@]}" -f "$CORPUS" -c 512 -b 512 -ub 1 -ctk $kv -ctv $kv --kl-divergence-base "$OUT/cpu-ref-ub1-all.kld" --kl-divergence
  done
fi
echo V054_DONE
