#!/usr/bin/env bash
# Free local preview of one camera-move shot: every 3rd frame at 640x360 (low samples, denoised, --fast), graded with
# grade A into a 24 fps MP4 (each frame held 3x), start / middle / end stills, and the film's speed measurement.
#   scenes/anim_moves/preview_shot.sh M5 [spp]          (run from the project folder; takes the render lock itself)
set -euo pipefail
cd "$(dirname "$0")/../.."
ID=$1; SPP=${2:-12}
BPY=${BPY:-/tmp/claude-0/-home-user-cines-engine/73593c7c-6dfc-5879-82bf-97979958b8ab/scratchpad/bpyenv/bin/python}
OUT=out/anim_moves/preview; FR=$OUT/frames/$ID
mkdir -p "$OUT" "$FR"
read -r F1 C0 C1 < <(python3 - "$ID" <<'PY'
import sys
sys.path.insert(0, "scenes/anim_moves")
secs = {"M6U": 6, "M1": 8, "M2": 7, "M3": 5, "M4": 10, "M5": 8, "M6": 10, "M7": 5, "M8": 5}[sys.argv[1]]
body = round(secs * 24)
print(body + 20, 11, 10 + body)
PY
)
t0=$(date +%s)
flock /tmp/cines_render.lock "$BPY" -I scenes/anim_tests/render.py --blend "out/anim_moves/blend/$ID.blend" --out "$FR" \
  --frames "1-$F1:3" --res 640x360 --samples "$SPP" --fast > "$OUT/${ID}_render.log" 2>&1
t1=$(date +%s)
grep "RENDER done" "$OUT/${ID}_render.log"
echo "PREVIEW $ID render wall $((t1 - t0)) s"
python3 scenes/anim_moves/preview.py video "$FR" "$OUT/${ID}_preview.mp4" --step 3 --cut0 "$C0" --cut1 "$C1" --measure
mkdir -p "$OUT/stills"
G=$(python3 -c "import sys; sys.path.insert(0,'scenes/anim_tests'); import encode as E; print(E.grade_from_shoot('scenes/shoot.py'))")
MID=$(( ( (C0 + C1) / 2 - 1) / 3 * 3 + 1 )); LAST=$(( (C1 - 1) / 3 * 3 + 1 )); FIRST=$(( (C0 + 1) / 3 * 3 + 1 ))
for f in $FIRST $MID $LAST; do
  ffmpeg -loglevel error -y -i "$FR/$(printf %04d $f).png" -vf "$G" -q:v 3 "$OUT/stills/${ID}_$(printf %04d $f).jpg"
done
echo "PREVIEW $ID stills $FIRST $MID $LAST"
