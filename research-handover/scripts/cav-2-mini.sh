#!/bin/bash
# Caveling 2 Mini check (8 Dec 2026, owner decision in MODEL-CANDIDATES.md): caveman-so's Inkling 2 Mini with
# retrained attention (shorter thinking), GSQ-RCO IQ2_S file, against our Inkling UD-Q2_K_XL. Release profile.
# Steps: A processor-only reference of the Caveling file and the card against it (batched, all chunks; one-word,
# 2 chunks); B dispatch; C eight alternating llama-bench sessions, Inkling and Caveling; D showcase thinking
# sessions through llama-server, greedy, 8,192-token limit, reasoning effort 0.1 (owner's Inkling setting) and
# 0.9 (template default), plus a reverse-order Inkling repeat as the noise check; E Caveling served at 64K.
# Run with plain bash (oneAPI setvars.sh aborts under set -u). Finished runs are skipped on a rerun.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
INK="$MODEL"
CAV=/mnt/Data/Projects/Models/caveman-so/Caveling-2-Mini/Caveling-2-Mini-GSQ-RCO-IQ2_S.gguf
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
OUT=${OUT:-Testing/logs/cav-2-mini-20261208}
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
WRAP=research-handover/scripts/v04-monitored-run.py
SESSION=research-handover/scripts/cav-thinking-session.py
mkdir -p "$OUT"
{ date -Is; git rev-parse HEAD; env | grep -E '^GGML_' | sort; sha256sum "$INK" "$CAV" "$BIN"/{llama-bench,llama-perplexity,llama-server}; } > "$OUT/preflight.txt"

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
session() { # name model effort [extra...]
  local name=$1 m=$2 e=$3; shift 3
  python3 "$SESSION" --out "$OUT/D-$name" --model "$m" --effort "$e" --monitor-log "$MON" "$@"
  local rc=$?; echo "D-$name rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
  sleep 20
}

# A. accuracy: processor-only reference of the Caveling file, then the card against it
for mode in b512 ub1; do
  if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
  run A-cpu-ref-$mode "$BIN/llama-perplexity" -m "$CAV" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -dev none -ngl 0 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-$mode.kld" || exit 1
  run A-kl-$mode "$BIN/llama-perplexity" -m "$CAV" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-$mode.kld" --kl-divergence || exit 1
done

# B. dispatch and graph splits
GGML_SCHED_DEBUG=2 run B-dispatch-cav "$BIN/llama-bench" -m "$CAV" -ngl 99 -p 64 -n 0 -fa 1 -r 1 -v

# C. timing: eight alternating sessions, i = Inkling, c = Caveling
s=0
for m in i c c i c i i c; do
  s=$((s+1))
  [ $m = i ] && M="$INK" || M="$CAV"
  run C-perf-s$s-$m "$BIN/llama-bench" -m "$M" -ngl 99 -p 512 -n 128,256 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 2 -o jsonl
  sleep 20
done

# D. thinking length and time to a finished answer, 32K window
session ink-e0.1 "$INK" 0.1
session cav-e0.1 "$CAV" 0.1
session cav-e0.9 "$CAV" 0.9
session ink-e0.9 "$INK" 0.9
session ink-e0.1-rev "$INK" 0.1 --reverse

# E. Caveling at a 64K window (card memory; also a second Caveling run of the same prompts)
python3 "$SESSION" --out "$OUT/E-cav-e0.1-64k" --model "$CAV" --effort 0.1 --ctx 65536 --monitor-log "$MON"
echo "E rc=$?"
echo CAV_DONE

# F (owner decision, 9 Dec 2026): does Caveling's lighthouse thinking loop happen with the server's normal
# (default) sampling? Lighthouse only, effort 0.1, three seeds per model, alternating.
for seed in 1 2 3; do
  for m in cav ink; do
    [ $m = cav ] && M="$CAV" || M="$INK"
    python3 "$SESSION" --out "$OUT/F-$m-lighthouse-s$seed" --model "$M" --effort 0.1 --sampled --only lighthouse --seed $seed --monitor-log "$MON"
    rc=$?; echo "F-$m-s$seed rc=$rc"; [ $rc -eq 3 ] || [ $rc -eq 4 ] && exit $rc
    sleep 20
  done
done
echo CAV_F_DONE
