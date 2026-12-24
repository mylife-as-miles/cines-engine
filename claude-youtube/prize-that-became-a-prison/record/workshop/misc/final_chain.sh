#!/bin/bash
# The last re-previews, one after another (each Blender step takes the render lock): M2, M1, M4 (moves rebuilt), then
# M6 and M6U (stage and moves rebuilt for the 8 m crane). Writes one line per result to final_chain.out.
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
S=$WORK
P=out/anim_moves/preview
keep() {   # keep the previous preview as _r<n>
  local id=$1 n=2
  while [ -e "$P/frames/${id}_r$n" ]; do n=$((n + 1)); done
  [ -d "$P/frames/$id" ] && mv "$P/frames/$id" "$P/frames/${id}_r$n"
  [ -f "$P/${id}_preview.mp4" ] && mv "$P/${id}_preview.mp4" "$P/${id}_preview_r$n.mp4"
  [ -f "$P/${id}_preview.motion.json" ] && mv "$P/${id}_preview.motion.json" "$P/${id}_preview_r$n.motion.json"
}
for a in "M2 move 10" "M1 move 8" "M4 move 12" "M6 all 8" "M6U move 8"; do
  set -- $a
  flock /tmp/cines_render.lock $S/bpyenv/bin/python -I scenes/anim_moves/build.py -- $1 $2 > out/anim_moves/logs/final_build_$1.log 2>&1
  grep -hE "RAIN|predicted|Traceback" out/anim_moves/logs/final_build_$1.log | cut -c1-150
  keep $1
  scenes/anim_moves/preview_shot.sh $1 $3 2>&1 | grep -E "PREVIEW|MEASURE|rror"
done
echo "FINAL CHAIN DONE"
