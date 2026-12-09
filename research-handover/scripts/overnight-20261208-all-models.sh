#!/bin/bash
# Overnight 8-9 Dec 2026 (owner decisions, 8 Dec): test every model not yet worked on, in the owner's order,
# even if it fails. Targets first: Gemma 4 12B (v0.6, QAT and UD files), Gemma 4 26B-A4B (v0.7, split between
# card and main memory, no download), Qwen 3.8 27B (v0.8), LFM2.5 24B-A2B, Ternary Bonsai 2.5 27B,
# MiniCPM5 15B-A2.5B; then the untested models: Qwen 4 35B-A3B (UD-IQ1_M and UD-IQ2_M), Qwen 3.6 35B-A3B,
# MiniCPM-V 4.7 35B-A3B, Gemma 4 E4B, Ornith 1.5 9B, Qwen3-VL 8B. Last: Gemma 4 12B with its MTP helper.
#
# Per model, the 6 Dec first-look method: dispatch (graph splits, attention kernel), timing F32 against F16
# precision in alternating sessions, CPU-only references and the card against them (only when the file fits
# in main memory), context fit. Split models get a sweep of how many expert layers stay in main memory
# (-ncmoe) instead of the plain full-card timing. Any failure (out of memory, crash, unsupported model) is
# recorded and the batch goes on; a GPU reset signature or a lost kernel monitor stops everything.
# Completed runs are skipped on a rerun. MODELS="..." and STEPS="dispatch perf ref kl fit split helper" select.
cd "$(dirname "$0")/../.." || exit 1
source research-handover/runtime-env.sh >/dev/null 2>&1 || exit 1
MON=${MON:-Testing/logs/sync-20261206-kernel-monitor.log}
BASE=${BASE:-Testing/logs/overnight-20261208}
CORPUS=Testing/validation/validation-v03b4/evaluation.txt
WRAP=research-handover/scripts/v04-monitored-run.py
OLDREF=Testing/logs/baseline-new-models-20261206
M=/mnt/Data/Projects/Models
MODELS=${MODELS:-"gemma12-qat gemma12-ud gemma26 qwen38 lfm bonsai minicpm5 qwen4-iq1m qwen4-iq2m qwen36 minicpmv gemma-e4b ornith qwen3vl gemma12-helper"}
STEPS=${STEPS:-"dispatch perf ref kl fit split helper"}
declare -A FILE=(
  [gemma12-qat]=$M/Google/Gemma-4-12B-it-QAT/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf
  [gemma12-ud]=$M/Google/Gemma-4-12B-it-UD/gemma-4-12b-it-UD-Q5_K_XL.gguf
  [gemma26]=$M/Google/Gemma-4-26B-A4B/gemma-4-26B-A4B-it-UD-Q3_K_XL.gguf
  [qwen38]=$M/Qwen/Qwen3.8-27B/Qwen3.8-27B-UD-Q2_K_XL.gguf
  [lfm]=$M/LiquidAI/LFM2.5-24B-A2B/LFM2.5-24B-A2B-UD-Q2_K_XL.gguf
  [bonsai]=$M/PrismML/Ternary-Bonsai-2.5-27B/Ternary-Bonsai-2.5-27B-Q2_0.gguf
  [minicpm5]=$M/OpenBMB/MiniCPM5-15B-A2.5B/MiniCPM5-15B-A2.5B-Q4_K_M.gguf
  [qwen4-iq1m]=$M/Qwen/Qwen4-35B-A3B/UD-IQ1_M/Qwen4-35B-A3B-UD-IQ1_M-00001-of-00002.gguf
  [qwen4-iq2m]=$M/Qwen/Qwen4-35B-A3B/UD-IQ2_M/Qwen4-35B-A3B-UD-IQ2_M-00001-of-00002.gguf
  [qwen36]=$M/Qwen/Qwen3.6-35B-A3B/Qwen3.6-35B-A3B-UD-IQ3_S.gguf
  [minicpmv]=$M/OpenBMB/MiniCPM-V-4.7-35B-A3B/MiniCPM-V-4_7-35B-A3B-IQ3_M.gguf
  [gemma-e4b]=$M/Google/Gemma-4-E4B/gemma-4-E4B-it-UD-Q4_K_XL.gguf
  [ornith]=$M/Ornith-AI/Ornith-1.5-9B/Ornith-1.5-9B-Q6_K.gguf
  [qwen3vl]=$M/Qwen/Qwen3-VL-8B/Qwen3-VL-8B-Instruct-UD-Q4_K_XL.gguf
)
# split models: expert layers kept in main memory to try (the file does not fit the 12 GB card);
# the middle value is used for dispatch, accuracy is not possible (no CPU reference fits 15 GB main memory)
declare -A SPLIT=(
  [gemma26]="4 8 12"
  [qwen4-iq1m]="0 6 12"
  [qwen4-iq2m]="10 16 22"
  [qwen36]="8 12 16"
  [minicpmv]="12 16 20"
)
# context depths for the fit sweep (F16 memory at each; Q8_0 memory at the last three, so the guard has two points before the deepest)
declare -A DEPTHS=(
  [gemma12-qat]="0 32768 65536 131072 262144"
  [gemma12-ud]="0 32768 65536 131072 262144"
  [gemma26]="0 32768 65536"
  [qwen38]="0 16384 32768 65536"
  [lfm]="0 65536 130000"
  [bonsai]="0 32768 65536"
  [minicpm5]="0 65536 131072"
  [qwen4-iq1m]="0 32768 65536"
  [qwen4-iq2m]="0 32768"
  [qwen36]="0 32768 65536"
  [minicpmv]="0 32768 65536"
  [gemma-e4b]="0 32768 65536 131072"
  [ornith]="0 32768 65536 131072"
  [qwen3vl]="0 16384 32768 65536"
)
# CPU-only reference only where the file fits main memory with room to spare (about 11 GB)
NOREF="gemma26 qwen4-iq1m qwen4-iq2m qwen36 minicpmv"
mkdir -p "$BASE"

run() { # prefix cmd...; returns the command's status, stops the batch on a reset or lost monitor
  local prefix=$1; shift
  [ -e "$OUT/$prefix-summary.json" ] && { echo "skip $prefix"; return 0; }
  for f in "$OUT/$prefix".* "$OUT/$prefix"-*; do
    [ -e "$f" ] && { mkdir -p "$OUT/interrupted"; mv "$f" "$OUT/interrupted/"; }
  done
  python3 "$WRAP" --prefix "$OUT/$prefix" --monitor-log "$MON" --interval 1 -- "$@"
  local rc=$?; echo "$(date +%H:%M) $m $prefix rc=$rc"
  if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP: kernel reset signature or monitor lost"; exit $rc; fi
  sleep 10
  return $rc
}

SAFE_MIB=${SAFE_MIB:-11300}
peak() { # card peak (MiB, integer) of a finished run that exited 0, else empty
  python3 -c "import json,sys
d=json.load(open(sys.argv[1]))
print(int(d['vram_resident_peak_mib'])) if d.get('exit_code')==0 and d.get('vram_resident_peak_mib') else None" "$1" 2>/dev/null | grep -v None
}

for m in $MODELS; do
  OUT=$BASE/$m
  mkdir -p "$OUT"
  if [ $m = gemma12-helper ]; then
    # Gemma 4 12B QAT with and without its MTP helper, greedy, nine showcase prompts, 32K window
    if [[ " $STEPS " == *" helper "* ]]; then
      for sess in none:0 mtp-n1:1 mtp-n2:2 mtp-n3:3 none-rev:0; do
        name=${sess%%:*}; n=${sess##*:}; draft=(); rev=()
        [ $n != 0 ] && draft=(--draft $M/Google/Gemma-4-12B-it-QAT/mtp-gemma-4-12B-it.gguf --n-max $n)
        [ $name = none-rev ] && rev=(--reverse)
        python3 research-handover/scripts/v055-mtp-session.py --model-key gemma-4-12b --out "$OUT/$name" \
          --monitor-log "$MON" --port 8094 "${draft[@]}" "${rev[@]}"
        rc=$?; echo "$(date +%H:%M) $m $name rc=$rc"
        if [ $rc -eq 3 ] || [ $rc -eq 4 ]; then echo "STOP"; exit $rc; fi
        sleep 10
      done
    fi
    echo "MODEL_DONE $m"; continue
  fi
  MODEL=${FILE[$m]}
  { date -Is; git rev-parse HEAD; echo "BIN=$BIN MODEL=$MODEL"; ls -l "$MODEL"
    env | grep -E '^(GGML_|ONEAPI_|SYCL_|UR_)' | sort; free -m; df -h /mnt/Data | tail -1
  } > "$OUT/preflight-$(date +%H%M%S).txt" 2>&1
  # placement: full card, or the middle split value
  place=(-ngl 99); split=${SPLIT[$m]:-}
  if [ -n "$split" ]; then mid=$(echo $split | awk '{print $2}'); place=(-ngl 99 -ncmoe $mid); fi
  for step in $STEPS; do case $step in
  dispatch)
    GGML_SCHED_DEBUG=2 run dispatch-p512 "$BIN/llama-bench" -m "$MODEL" "${place[@]}" -p 512 -n 0 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1 -v
    GGML_SCHED_DEBUG=2 run dispatch-tg "$BIN/llama-bench" -m "$MODEL" "${place[@]}" -p 0 -n 4 -fa 1 -ctk f16 -ctv f16 -r 1 -v
    GGML_SYCL_MKL_FA_DEBUG=1 run fa-trace "$BIN/llama-bench" -m "$MODEL" "${place[@]}" -p 512 -n 2 -d 0,4096 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 1
    ;;
  perf)
    [ -n "$split" ] && continue
    # release profile (F32) and the F16 setting, alternating, two sessions each
    for s in 1 2 3 4; do
      if [ $((s % 2)) = 1 ]; then p=F32; else p=F16; fi
      GGML_SYCL_DYNAMIC_PRECISION=$p GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=$p \
        run perf-s$s-$p "$BIN/llama-bench" -m "$MODEL" -ngl 99 -p 512,2048 -n 128 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 3 -o jsonl
    done
    ;;
  split)
    [ -z "$split" ] && continue
    # how many expert layers in main memory: one session per value at each precision, alternating
    # largest value first (most in main memory, least card memory); stop before a tighter value when the
    # card peak is already above SAFE_MIB less 600 MiB (each step moves several hundred MiB onto the card)
    for p in F32 F16; do
      for k in $(echo $split | tr ' ' '\n' | sort -rn); do
        GGML_SYCL_DYNAMIC_PRECISION=$p GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=$p \
          run split-ncmoe$k-$p "$BIN/llama-bench" -m "$MODEL" -ngl 99 -ncmoe $k -p 512,2048 -n 128 -b 512 -ub 512 -fa 1 -ctk f16 -ctv f16 -r 2 -o jsonl
        pk=$(peak "$OUT/split-ncmoe$k-$p-summary.json")
        if [ -z "$pk" ] || [ $pk -gt $((SAFE_MIB - 600)) ]; then
          echo "$(date +%H:%M) $m split stops after ncmoe $k ($p): peak ${pk:-failed} MiB" | tee -a "$OUT/skipped.txt"; break
        fi
      done
    done
    ;;
  ref)
    [[ " $NOREF " == *" $m "* ]] && { echo "no CPU reference for $m: the file does not fit main memory" > "$OUT/no-reference.txt"; continue; }
    for mode in b512 ub1; do
      if [ -e "$OLDREF/$m/cpu-ref-$mode.kld" ]; then ln -sf "$PWD/$OLDREF/$m/cpu-ref-$mode.kld" "$OUT/cpu-ref-$mode.kld"; continue; fi
      if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
      run cpu-ref-$mode "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -dev none -ngl 0 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-$mode.kld"
    done
    ;;
  kl)
    for mode in b512 ub1; do
      [ -e "$OUT/cpu-ref-$mode.kld" ] || continue
      if [ $mode = b512 ]; then extra=(-b 512 -ub 512); chunks=(); else extra=(-b 512 -ub 1); chunks=(--chunks 2); fi
      run kl-$mode-f32 "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" "${chunks[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-$mode.kld" --kl-divergence
      [ $mode = b512 ] && GGML_SYCL_DYNAMIC_PRECISION=F16 GGML_SYCL_DYNAMIC_REQUIRED_PRECISION=F16 \
        run kl-$mode-f16 "$BIN/llama-perplexity" -m "$MODEL" -f "$CORPUS" -c 512 "${extra[@]}" -ngl 99 -fa on -ctk f16 -ctv f16 --kl-divergence-base "$OUT/cpu-ref-$mode.kld" --kl-divergence
    done
    ;;
  fit)
    ds=(${DEPTHS[$m]}); n=${#ds[@]}
    for kv in f16 q8_0; do
      if [ $kv = f16 ]; then list=("${ds[@]}"); else list=("${ds[@]:$((n > 3 ? n - 3 : 0))}"); fi
      d1=""; p1=""; d2=""; p2=""   # last two finished depths and their card peaks (MiB)
      for d in "${list[@]}"; do
        # guard (after the 01:02 engine reset): the driver hands out more card memory than exists and then
        # hangs, so predict this depth's peak by a straight line through the last two and skip if too high
        if [ -n "$p2" ]; then
          if [ -n "$p1" ]; then pred=$(( p2 + (p2 - p1) * (d - d2) / (d2 - d1) )); else pred=$p2; fi
          if [ $p2 -gt $SAFE_MIB ] || [ $pred -gt $SAFE_MIB ]; then
            echo "$(date +%H:%M) $m fit-$kv-d$d skipped: peak $p2 MiB at depth $d2, predicted $pred MiB, limit $SAFE_MIB" | tee -a "$OUT/skipped.txt"
            break
          fi
        fi
        run fit-$kv-d$d "$BIN/llama-bench" -m "$MODEL" "${place[@]}" -p 512 -n 32 -d $d -b 512 -ub 512 -fa 1 -ctk $kv -ctv $kv -r 1 -o jsonl
        pk=$(peak "$OUT/fit-$kv-d$d-summary.json")
        [ -z "$pk" ] && break   # failed to start or out of memory: deeper is pointless
        d1=$d2; p1=$p2; d2=$d; p2=$pk
      done
    done
    ;;
  helper) ;;
  esac; done
  echo "MODEL_DONE $m"
done
echo OVERNIGHT_DONE
