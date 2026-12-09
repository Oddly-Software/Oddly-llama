#!/bin/bash
# v0.5.6 Mellum 2.1 higher-quality file comparison (7 Dec 2026). Owner chose bartowski's Q5_K_S and Q5_K_M
# against our JetBrains Q4_K_M, with JetBrains' Q8_0 as the near-full-quality reference (too big for the card,
# so it runs processor-only once). Mellum's recommended setting from models.json, build build-b580-sync-20261206.
#   A  Q8_0 reference: processor-only logits on the v0.5.1 corpus (c 512, all chunks)
#   B  correctness of the new files: processor-only reference per Q5 file, then the card against it
#   C  file loss: each file on the card against the Q8_0 reference
#   D  speed and fit: PP512, PP4096, TG128 at depth 0 (four sessions per file, rotating order), then
#      PP4096 and TG32 at 64K depth (one session per file)
#   E  the nine showcase prompts through llama-server per file, greedy, without and with the MTP draft
#      (64K window); a server that cannot fit is recorded and the batch goes on. Then the noise check (owner
#      decision, from 2612.01085): the Q4_K_M plain session again with the prompts in reverse order
#   F  (added after E: the draft slowed Q5_K_S down) dispatch per file: graph splits for prompt and answers, and
#      the expert route trace for a 3-token batch (what one draft check of 2 tokens sends), 512 and 1 token
#   G  (owner decision after F) the Q5 files again with the new grouped Q5_1 route (GGML_SYCL_Q5_1_GROUPED_GEMM=1):
#      route trace, accuracy against the processor and against Q8_0, four alternating switch off/on sessions,
#      and the showcase without and with the Q8_0 draft
#   H  (owner decision, after G) smaller MTP drafts: Q5_K_M and Q4_K_M copies of JetBrains' BF16 draft, made with
#      llama-quantize, on the Q5_K_M file with the new route, showcase with the draft
#   I  (added after H: Q5_K_M with any draft does not fit the free card memory at 64K) Q5_K_M with the route and
#      the Q8_0 draft at 48K and 32K windows
# Run with plain bash (oneAPI setvars.sh aborts under set -u). Completed runs are skipped on a rerun; a
# half-written run is moved to interrupted-attempts/ first, because the monitored-run wrapper refuses to overwrite.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
export BIN=$PROJECT_ROOT/build-b580-sync-20261206/bin
export $(python3 -c "import json;print(' '.join(f'{k}={v}' for k,v in json.load(open('benches/oddly-bench/models.json'))['mellum-2.1']['env'].items()))")
M=/mnt/Data/Projects/Models
declare -A FILE=(
  [q4km]=$M/JetBrains/Mellum-2.1-12B-A2.5B/Mellum2.1-12B-A2.5B-Instruct-Q4_K_M.gguf
  [q5ks]=$M/JetBrains/Mellum-2.1-12B-A2.5B-bartowski/Mellum2.1-12B-A2.5B-Instruct-Q5_K_S.gguf
  [q5km]=$M/JetBrains/Mellum-2.1-12B-A2.5B-bartowski/Mellum2.1-12B-A2.5B-Instruct-Q5_K_M.gguf
)
Q8=$M/JetBrains/Mellum-2.1-12B-A2.5B/Mellum2.1-12B-A2.5B-Instruct-Q8_0.gguf
DRAFT=$M/JetBrains/Mellum-2.1-12B-A2.5B/mtp-Mellum2.1-12B-A2.5B-Instruct-Q8_0.gguf
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
OUT=${OUT:-Testing/logs/v056-mellum-files-20261207}
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
WRAP=research-handover/scripts/v04-monitored-run.py
STEPS=${STEPS:-"A B C D E"}
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; echo "BIN=$BIN STEPS=$STEPS"; env | grep '^GGML_SYCL' | sort
  sha256sum "$BIN"/{llama-bench,llama-perplexity,llama-server} "$Q8" "${FILE[@]}" "$DRAFT"; } > "$OUT/preflight-$(date +%H%M%S).txt"

stop_on() { if [ "$1" -eq 3 ] || [ "$1" -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit "$1"; fi; }
run() { # prefix cmd...; a failed run (for example out of memory) is recorded and the batch goes on
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  if compgen -G "$OUT/$prefix*" >/dev/null; then
    local dest="$OUT/interrupted-attempts/$(date +%Y%m%d-%H%M%S)"; mkdir -p "$dest"
    mv "$OUT/$prefix"* "$dest/" 2>/dev/null; echo "moved partial $prefix to $dest"
  fi
  python3 "$WRAP" --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$prefix rc=$rc"; stop_on $rc; sleep 10
}
PPL=("$BIN/llama-perplexity" -f "$CORPUS" -c 512 -b 512 -ub 512 -fa on -ctk f16 -ctv f16)
CPU=("${PPL[@]}" -dev none -ngl 0)
CARD=("${PPL[@]}" -ngl 99)
BENCH=(-ngl 99 -fa 1 -ctk f16 -ctv f16 -ub 1024 -o jsonl)

for step in $STEPS; do case $step in
A)
  run q8-ref "${CPU[@]}" -m "$Q8" --kl-divergence-base "$OUT/q8-ref.kld"
  ;;
B)
  for f in q5ks q5km; do
    run cpu-ref-$f "${CPU[@]}" -m "${FILE[$f]}" --kl-divergence-base "$OUT/cpu-ref-$f.kld"
    run card-vs-cpu-$f "${CARD[@]}" -m "${FILE[$f]}" --kl-divergence-base "$OUT/cpu-ref-$f.kld" --kl-divergence
  done
  ;;
C)
  for f in q4km q5ks q5km; do
    run card-vs-q8-$f "${CARD[@]}" -m "${FILE[$f]}" --kl-divergence-base "$OUT/q8-ref.kld" --kl-divergence
  done
  ;;
D)
  s=0
  for order in "q4km q5ks q5km" "q5km q4km q5ks" "q5ks q5km q4km" "q4km q5km q5ks"; do s=$((s+1))
    for f in $order; do run bench-s$s-$f "$BIN/llama-bench" -m "${FILE[$f]}" "${BENCH[@]}" -p 512,4096 -n 128 -r 2; done
  done
  for f in q4km q5ks q5km; do run d64k-$f "$BIN/llama-bench" -m "${FILE[$f]}" "${BENCH[@]}" -p 4096 -n 32 -d 65536 -r 1; done
  ;;
E)
  for f in q4km q5ks q5km; do
    for d in off mtp; do
      extra=(); [ $d = mtp ] && extra=(--draft "$DRAFT" --n-max 2)
      python3 research-handover/scripts/v055-mtp-session.py --out "$OUT/show-$f-$d" --monitor-log "$MON" \
        --model "${FILE[$f]}" "${extra[@]}"
      rc=$?; echo "show-$f-$d rc=$rc"; stop_on $rc; sleep 10
    done
  done
  python3 research-handover/scripts/v055-mtp-session.py --out "$OUT/show-q4km-off-rev" --monitor-log "$MON" \
    --model "${FILE[q4km]}" --reverse
  rc=$?; echo "show-q4km-off-rev rc=$rc"; stop_on $rc
  ;;
F)
  for f in q4km q5ks q5km; do
    GGML_SCHED_DEBUG=2 run dispatch-$f "$BIN/llama-bench" -m "${FILE[$f]}" -ngl 99 -fa 1 -ctk f16 -ctv f16 -ub 1024 -p 512 -n 4 -r 1 -v
    GGML_SYCL_TRACE_MMID=1 run mmid-$f "$BIN/llama-bench" -m "${FILE[$f]}" -ngl 99 -fa 1 -ctk f16 -ctv f16 -ub 1024 -p 3,512 -n 2 -r 1
  done
  ;;
G)
  for f in q5ks q5km; do
    GGML_SYCL_Q5_1_GROUPED_GEMM=1 GGML_SYCL_TRACE_MMID=1 run mmid-$f-q51 "$BIN/llama-bench" -m "${FILE[$f]}" -ngl 99 -fa 1 -ctk f16 -ctv f16 -ub 1024 -p 3,512 -n 2 -r 1
    GGML_SYCL_Q5_1_GROUPED_GEMM=1 run card-vs-cpu-$f-q51 "${CARD[@]}" -m "${FILE[$f]}" --kl-divergence-base "$OUT/cpu-ref-$f.kld" --kl-divergence
    GGML_SYCL_Q5_1_GROUPED_GEMM=1 run card-vs-q8-$f-q51 "${CARD[@]}" -m "${FILE[$f]}" --kl-divergence-base "$OUT/q8-ref.kld" --kl-divergence
  done
  for f in q5ks q5km; do s=0
    for c in 0 1 1 0 1 0 0 1; do s=$((s+1))
      GGML_SYCL_Q5_1_GROUPED_GEMM=$c run q51alt-s$s-$f-sw$c "$BIN/llama-bench" -m "${FILE[$f]}" "${BENCH[@]}" -p 512,4096 -n 128 -r 2
    done
  done
  export GGML_SYCL_Q5_1_GROUPED_GEMM=1
  for f in q5ks q5km; do
    for d in off mtp; do
      extra=(); [ $d = mtp ] && extra=(--draft "$DRAFT" --n-max 2)
      python3 research-handover/scripts/v055-mtp-session.py --out "$OUT/show-$f-q51-$d" --monitor-log "$MON" \
        --model "${FILE[$f]}" "${extra[@]}"
      rc=$?; echo "show-$f-q51-$d rc=$rc"; stop_on $rc; sleep 10
    done
  done
  unset GGML_SYCL_Q5_1_GROUPED_GEMM
  ;;
H)
  MTP=$M/JetBrains/Mellum-2.1-12B-A2.5B/mtp-Mellum2.1-12B-A2.5B-Instruct
  for t in Q5_K_M Q4_K_M; do
    [ -e "$MTP-$t.gguf" ] || "$BIN/llama-quantize" "$MTP-BF16.gguf" "$MTP-$t.gguf" $t > "$M/JetBrains/Mellum-2.1-12B-A2.5B/quantize-mtp-$t.log" 2>&1 || exit 1
  done
  export GGML_SYCL_Q5_1_GROUPED_GEMM=1
  for t in Q5_K_M Q4_K_M; do
    python3 research-handover/scripts/v055-mtp-session.py --out "$OUT/show-q5km-q51-mtp-$t" --monitor-log "$MON" \
      --model "${FILE[q5km]}" --draft "$MTP-$t.gguf" --n-max 2
    rc=$?; echo "show-q5km-q51-mtp-$t rc=$rc"; stop_on $rc; sleep 10
  done
  unset GGML_SYCL_Q5_1_GROUPED_GEMM
  ;;
I)
  export GGML_SYCL_Q5_1_GROUPED_GEMM=1
  for c in 49152 32768; do
    python3 research-handover/scripts/v055-mtp-session.py --out "$OUT/show-q5km-q51-mtp-c$c" --monitor-log "$MON" \
      --model "${FILE[q5km]}" --draft "$DRAFT" --n-max 2 --ctx $c
    rc=$?; echo "show-q5km-q51-mtp-c$c rc=$rc"; stop_on $rc; sleep 10
  done
  unset GGML_SYCL_Q5_1_GROUPED_GEMM
  ;;
esac; done
echo V056_DONE
