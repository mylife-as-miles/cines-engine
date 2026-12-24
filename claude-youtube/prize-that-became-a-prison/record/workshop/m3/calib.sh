#!/usr/bin/env bash
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
BPY=$WORK/bpyenv/bin/python
mkdir -p out/anim_moves3/calib
for spec in M8:1,70,140 M4:1,130,260 M5:1,106,212 M7:1,70,140 M3:1,70,140 M2:1,94,188 M6:1,130,260 M1:1,106,212; do
  id=${spec%%:*}; fr=${spec#*:}
  flock /tmp/cines_render.lock "$BPY" -I scenes/anim_moves3/check3.py -- out/anim_moves/blend/$id.blend --cam-free $id \
    --frames $fr --spp 12 --out out/anim_moves3/calib > out/anim_moves3/calib/calib_$id.log 2>&1
  grep "CHECK $id" out/anim_moves3/calib/calib_$id.log
done
