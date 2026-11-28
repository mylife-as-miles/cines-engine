#!/usr/bin/env bash
# Render every shot listed in this folder's *.list files on the GPU box, then grade and encode each one.
# Run from the unpacked package folder (see RUN_ON_GPU.md).
#   ./run_gpu.sh check     OptiX sees the card(s)
#   ./run_gpu.sh status    frames on disk per listed shot, and which MP4s exist
#   ./run_gpu.sh run       render all listed shots, PER_GPU workers per GPU (default 2); each shot is encoded as soon
#                          as its frames are complete. Resume-safe: run it again after a stop and it carries on.
#   ./run_gpu.sh encode    (re)encode every complete shot whose MP4 is missing or older than its frames
# Environment: BLENDER (default /workspace/blender/blender-5.3.0-linux-x64/blender), PER_GPU (2), NGPU (all cards),
# ONLY (comma-separated shot ids, default all), CRF (14).
set -euo pipefail
cd "$(dirname "$0")"
BLENDER=${BLENDER:-/workspace/blender/blender-5.3.0-linux-x64/blender}
PER_GPU=${PER_GPU:-2}
CRF=${CRF:-14}
ONLY=${ONLY:-}
mkdir -p logs frames mp4

# id blend first last, one per line, from every *.list here (comments and blank lines skipped)
shots() { cat ./*.list 2>/dev/null | sed 's/#.*//' | awk 'NF == 4' | { if [ -n "$ONLY" ]; then grep -E "^($(echo "$ONLY" | tr , '|'))[[:space:]]"; else cat; fi; }; }

complete() {   # id first last -> exit 0 when every frame is on disk
  local id=$1 f
  for f in $(seq "$2" "$3"); do [ -s "frames/$id/$(printf %04d "$f").png" ] || return 1; done
}

encode_ready() {   # encode each complete shot whose MP4 is missing or older than its newest frame
  shots | while read -r id blend first last; do
    complete "$id" "$first" "$last" || continue
    newest=$(ls -t "frames/$id"/*.png | head -1)
    if [ ! -s "mp4/$id.mp4" ] || [ "$newest" -nt "mp4/$id.mp4" ]; then
      # stdin from /dev/null: ffmpeg would otherwise read the rest of the shot list
      if nice -n 10 python3 encode.py --frames "frames/$id" --out "mp4/$id.part.mp4" --grade grade_A.txt \
          --first "$first" --last "$last" --crf "$CRF" --threads 2 < /dev/null >> logs/encode.log 2>&1; then
        mv "mp4/$id.part.mp4" "mp4/$id.mp4" && echo "ENCODED $id -> mp4/$id.mp4 (frames $first-$last, CRF $CRF)"
      else
        echo "ENCODE FAILED $id: see logs/encode.log"
      fi
    fi
  done
  return 0
}

case "${1:-}" in
  check)
    nvidia-smi -L
    "$BLENDER" -b --factory-startup -P check_gpu.py
    shots | awk '{n += $4 - $3 + 1; print "  " $1, $2, $3 "-" $4} END {print "frames listed:", n}' ;;
  status)
    shots | while read -r id blend first last; do
      n=$(ls "frames/$id" 2>/dev/null | grep -c '^[0-9]\{4\}\.png$' || true)
      echo "$id: $n / $((last - first + 1)) frames$( [ -s "mp4/$id.mp4" ] && echo ", mp4/$id.mp4" )"
    done ;;
  run)
    command -v ffmpeg > /dev/null || { echo "ffmpeg missing: apt-get install -y ffmpeg"; exit 2; }
    NGPU=${NGPU:-$(nvidia-smi -L | wc -l)}
    [ "$NGPU" -ge 1 ] || { echo "no GPU"; exit 3; }
    find frames -type d -name .claim -prune -exec rm -rf {} + 2>/dev/null || true   # no worker is alive: stale claims
    n=$((NGPU * PER_GPU)); t0=$(date +%s); pids=(); L=logs/run_$(date +%Y%m%d_%H%M%S); mkdir -p "$L"
    echo "RUN $(shots | wc -l) shots, $(shots | awk '{n += $4 - $3 + 1} END {print n}') frames, $NGPU GPU(s) x $PER_GPU workers"
    for i in $(seq 0 $((n - 1))); do
      CUDA_VISIBLE_DEVICES=$((i / PER_GPU)) "$BLENDER" -b --factory-startup -P render_queue.py -- --worker "$i" \
        --device OPTIX ${ONLY:+--only "$ONLY"} > "$L/worker_$i.log" 2>&1 &
      pids+=($!)
      sleep 20      # stagger the starts: each worker's first frame loads kernels and builds the scene
    done
    alive() { local p; for p in "${pids[@]}"; do kill -0 "$p" 2> /dev/null && return 0; done; return 1; }
    while alive; do encode_ready; sleep 60; done
    fail=0; for p in "${pids[@]}"; do wait "$p" || fail=1; done
    if [ "$fail" = 1 ] || grep -l "RENDER error\|Traceback" "$L"/worker_*.log; then echo "FAILED: see $L/worker_*.log"; exit 3; fi
    encode_ready
    echo "WALL $(( $(date +%s) - t0 )) s for the listed shots on $NGPU GPU(s) x $PER_GPU workers"
    "$0" status ;;
  encode)
    encode_ready ;;
  *)
    echo "usage: $0 check|status|run|encode"; exit 2 ;;
esac
