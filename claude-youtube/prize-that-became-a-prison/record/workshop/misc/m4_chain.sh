#!/bin/bash
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
S=$WORK
P=out/anim_moves/preview
until grep -q "FINAL CHAIN DONE" $S/final_chain.out; do sleep 20; done
flock /tmp/cines_render.lock $S/bpyenv/bin/python -I scenes/anim_moves/build.py -- M4 move > out/anim_moves/logs/final_build_M4b.log 2>&1
grep -h predicted out/anim_moves/logs/final_build_M4b.log
n=2; while [ -e "$P/frames/M4_r$n" ]; do n=$((n + 1)); done
mv $P/frames/M4 $P/frames/M4_r$n; mv $P/M4_preview.mp4 $P/M4_preview_r$n.mp4; mv $P/M4_preview.motion.json $P/M4_preview_r$n.motion.json
scenes/anim_moves/preview_shot.sh M4 12 2>&1 | grep -E "PREVIEW|MEASURE|rror"
echo "M4 CHAIN DONE"
