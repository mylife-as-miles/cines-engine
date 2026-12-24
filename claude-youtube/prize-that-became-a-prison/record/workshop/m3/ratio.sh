#!/usr/bin/env bash
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
BPY=$WORK/bpyenv/bin/python
for spec in M8:70 M4:130 M2:94 M1:106 M6:130; do
  id=${spec%%:*}; f=${spec#*:}
  flock /tmp/cines_render.lock "$BPY" -I scenes/anim_moves3/spp_ratio.py -- out/anim_moves/blend/$id.blend $f 2>&1 | grep RATIO
done
