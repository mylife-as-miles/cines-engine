#!/usr/bin/env bash
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
PY=$WORK/bpyenv/bin/python
mv out/anim_beats/logs/measure_B7_door.log out/anim_beats/logs/measure_B7_door_withhaze.log
for b in B7_door B5_belt; do
  flock /tmp/cines_render.lock $PY -I scenes/anim_tests/measure_cpu.py --blend out/anim_beats/blend/$b.blend --frame 58 > out/anim_beats/logs/measure_$b.log 2>&1
  grep summary out/anim_beats/logs/measure_$b.log
done
flock /tmp/cines_render.lock $PY -I scenes/anim_tests/measure_cpu.py --blend out/ab_hk/blend/AB_HK.blend --frame 58 > out/anim_beats/logs/measure_AB_HK.log 2>&1
grep -E "summary|PEAKRSS" out/anim_beats/logs/measure_AB_HK.log
echo MEASURE2 DONE
