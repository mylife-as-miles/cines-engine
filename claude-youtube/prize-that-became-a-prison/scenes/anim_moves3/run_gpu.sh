#!/usr/bin/env bash
# Render the plate shots' real camera moves on the GPU box, then grade and encode each shot. Render and encode only:
# this script never uploads anything (copy results home yourself; upload links expire within 1-2 h).
# Run from the unpacked package folder (see RUN_ON_GPU.md).
#
#   ./run_gpu.sh check       the OptiX card(s), Blender, ffmpeg, every listed blend and texture, the frame totals
#   ./run_gpu.sh probe       one middle frame of every shot (probe.list), to measure real per-frame times
#   ./run_gpu.sh forecast    per-shot box seconds per frame from the probe (or run) logs, and the credits to finish
#   ./run_gpu.sh run         every shot in moves3.list; each shot is encoded as soon as its frames are complete
#   ./run_gpu.sh status      frames on disk per shot, and which MP4s exist
#   ./run_gpu.sh encode      (re)encode every complete shot whose MP4 is missing or older than its frames
#
# Settings (environment):
#   SPP=32 DENOISER=OPTIX   the quality: 32 samples with the OptiX denoiser (option B, approved). SPP=128
#                           DENOISER=OIDN is package 2's quality. Each setting writes to its own folder OUT=out_<SPP>_<DENOISER>
#                           so the two never mix; a probe and a run at the same setting share frames (the probe's
#                           frames are not rendered again).
#   CEILING=<credits>       stop the render workers when this run's box time reaches it (RATE credits per GPU-hour,
#                           default 98; SPENT=<credits> already spent on this box, e.g. setup and probe, counts toward it).
#                           Shots render in list order, so what a ceiling cuts is the end of moves3.list.
#   BLENDER (default /workspace/blender/blender-5.3.0-linux-x64/blender), PER_GPU (2), NGPU (all cards),
#   ONLY / SKIP (comma-separated shot ids), CRF (14), LIST (moves3.list for run, probe.list for probe).
#
# Resumable: frames on disk are never rendered again; run the same command after a stop and it carries on.
set -eu
cd "$(dirname "$0")"
BLENDER=${BLENDER:-/workspace/blender/blender-5.3.0-linux-x64/blender}
PER_GPU=${PER_GPU:-2}
CRF=${CRF:-14}
ONLY=${ONLY:-}
SKIP=${SKIP:-}
CEILING=${CEILING:-}
SPENT=${SPENT:-0}
RATE=${RATE:-98}
SPP=${SPP:-32}
DENOISER=${DENOISER:-OPTIX}
OUT=${OUT:-out_${SPP}_${DENOISER}}
mkdir -p "$OUT/logs" "$OUT/frames" "$OUT/mp4"

# id blend first last, one per line (comments and blank lines skipped), filtered by ONLY and SKIP
shots() {
  local list=${1:-moves3.list} id blend first last
  sed 's/#.*//' "$list" | awk 'NF == 4' | while read -r id blend first last; do
    if [ -n "$ONLY" ] && ! echo ",$ONLY," | grep -q ",$id,"; then continue; fi
    if [ -n "$SKIP" ] && echo ",$SKIP," | grep -q ",$id,"; then continue; fi
    echo "$id $blend $first $last"
  done
}

complete() {   # id first last -> exit 0 when every frame is on disk
  local id=$1 f
  for f in $(seq "$2" "$3"); do [ -s "$OUT/frames/$id/$(printf %04d "$f").png" ] || return 1; done
}

stale() {   # id -> exit 0 when the MP4 is missing or some frame is newer than it (no pipe: nothing to SIGPIPE)
  local id=$1
  [ -s "$OUT/mp4/$id.mp4" ] || return 0
  [ -n "$(find "$OUT/frames/$id" -maxdepth 1 -name '*.png' -newer "$OUT/mp4/$id.mp4" -print -quit)" ]
}

encode_ready() {   # encode each complete shot whose MP4 is missing or stale; never fails the caller
  local id blend first last
  while read -r id blend first last; do
    complete "$id" "$first" "$last" || continue
    stale "$id" || continue
    # stdin from /dev/null: ffmpeg would otherwise read the rest of the shot list
    if nice -n 10 python3 encode.py --frames "$OUT/frames/$id" --out "$OUT/mp4/$id.part.mp4" --grade grade_A.txt \
        --first "$first" --last "$last" --crf "$CRF" --threads 2 < /dev/null >> "$OUT/logs/encode.log" 2>&1; then
      mv "$OUT/mp4/$id.part.mp4" "$OUT/mp4/$id.mp4" && echo "ENCODED $id -> $OUT/mp4/$id.mp4 (frames $first-$last)"
    else
      echo "ENCODE FAILED $id: see $OUT/logs/encode.log"
    fi
  done < <(shots moves3.list)
  return 0
}

render_list() {   # list -> render it with NGPU x PER_GPU workers; exit 3 on a failed worker
  local list=$1 n t0 i L fail p
  command -v ffmpeg > /dev/null || { echo "ffmpeg missing: apt-get install -y ffmpeg"; exit 2; }
  NGPU=${NGPU:-$(nvidia-smi -L | wc -l)}
  [ "$NGPU" -ge 1 ] || { echo "no GPU"; exit 3; }
  find "$OUT/frames" -type d -name .claim -prune -exec rm -rf {} + 2>/dev/null || true   # no worker alive: stale claims
  n=$((NGPU * PER_GPU)); t0=$(date +%s); pids=(); L=$OUT/logs/$(basename "$list" .list)_$(date +%Y%m%d_%H%M%S)
  mkdir -p "$L"
  echo "RUN $list: $(shots "$list" | wc -l) shots, $(shots "$list" | awk '{n += $4 - $3 + 1} END {print n}') frames," \
       "$SPP spp $DENOISER, $NGPU GPU(s) x $PER_GPU workers -> $OUT"
  for i in $(seq 0 $((n - 1))); do
    CUDA_VISIBLE_DEVICES=$((i / PER_GPU)) "$BLENDER" -b --factory-startup -P render_queue3.py -- --worker "$i" \
      --device OPTIX --lists "$list" --out "$OUT" --spp "$SPP" --denoiser "$DENOISER" \
      ${ONLY:+--only "$ONLY"} ${SKIP:+--skip "$SKIP"} > "$L/worker_$i.log" 2>&1 &
    pids+=($!)
    sleep 15      # stagger the starts: each worker's first frame loads kernels and builds the scene
  done
  alive() { local q; for q in "${pids[@]}"; do kill -0 "$q" 2> /dev/null && return 0; done; return 1; }
  stopped=0
  while alive; do
    [ "$list" = moves3.list ] && encode_ready
    if [ -n "$CEILING" ]; then
      spent=$(awk -v s="$SPENT" -v t="$(( $(date +%s) - t0 ))" -v n="$NGPU" -v r="$RATE" 'BEGIN {printf "%.1f", s + t * n * r / 3600}')
      echo "SPENT about $spent of $CEILING credits"
      if awk -v a="$spent" -v c="$CEILING" 'BEGIN {exit !(a >= c)}'; then
        echo "CEILING reached: stopping the workers (frames on disk are kept; run again to resume)"
        kill "${pids[@]}" 2> /dev/null || true
        stopped=1
        break
      fi
    fi
    sleep 60
  done
  if [ "$stopped" = 1 ]; then
    for p in "${pids[@]}"; do wait "$p" 2> /dev/null || true; done
    find "$OUT/frames" -name '.*.part.png' -delete 2> /dev/null || true
    [ "$list" = moves3.list ] && encode_ready
    "$0" status
    exit 0
  fi
  fail=0; for p in "${pids[@]}"; do wait "$p" || fail=1; done
  if [ "$fail" = 1 ] || grep -l "RENDER error\|Traceback" "$L"/worker_*.log; then echo "FAILED: see $L/worker_*.log"; exit 3; fi
  echo "WALL $(( $(date +%s) - t0 )) s for $list on $NGPU GPU(s) x $PER_GPU workers"
}

case "${1:-}" in
  check)
    nvidia-smi -L
    "$BLENDER" -b --factory-startup -P check_gpu.py
    command -v ffmpeg > /dev/null && echo "ffmpeg OK" || echo "ffmpeg MISSING: apt-get install -y ffmpeg"
    [ -d tex ] && echo "tex/: $(ls tex | wc -l) textures" || { echo "tex/ MISSING"; exit 2; }
    for l in probe_mini.list probe.list moves3.list; do
      shots "$l" | awk -v l="$l" '{n += $4 - $3 + 1; b[$2] = 1} END {print l ":", NR, "shots,", length(b), "blends,", n, "frames"}'
    done
    shots moves3.list | awk '{print $2}' | sort -u | while read -r b; do [ -s "$b" ] || echo "MISSING $b"; done ;;
  probe)
    render_list "${LIST:-probe.list}"
    "$0" forecast ;;
  run)
    render_list "${LIST:-moves3.list}"
    encode_ready
    "$0" status ;;
  forecast)
    python3 forecast.py --out "$OUT" --list moves3.list --per-gpu "$PER_GPU" ;;
  status)
    shots moves3.list | while read -r id blend first last; do
      n=$(find "$OUT/frames/$id" -maxdepth 1 -name '[0-9][0-9][0-9][0-9].png' 2>/dev/null | wc -l)
      echo "$id: $n / $((last - first + 1)) frames$( [ -s "$OUT/mp4/$id.mp4" ] && echo ", $OUT/mp4/$id.mp4" || true)"
    done ;;
  encode)
    encode_ready ;;
  *)
    echo "usage: $0 check|probe|forecast|run|status|encode"; exit 2 ;;
esac
