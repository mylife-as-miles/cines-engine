#!/usr/bin/env bash
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
PY=$WORK/bpyenv/bin/python
for b in B7_door B5_overhead B5_curtain B6_tote; do
  flock /tmp/cines_render.lock $PY -I scenes/anim_tests/measure_cpu.py --blend out/anim_beats/blend/$b.blend --frame 58 > out/anim_beats/logs/measure_$b.log 2>&1
  grep MEASURE out/anim_beats/logs/measure_$b.log
done
echo MEASURE DONE
