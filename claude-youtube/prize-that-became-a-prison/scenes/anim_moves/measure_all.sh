#!/usr/bin/env bash
# What a final frame of each camera-move shot costs on this machine's CPU, the basis of the GPU estimate
# (scenes/anim_tests/measure_cpu.py: 480x270 at the final settings; the per-frame overhead at 1 sample, then the
# sampling alone at 128 samples, scaled x16 to 1920x1080). One shot at a time under the render lock.
#   scenes/anim_moves/measure_all.sh [M1 M2 ...]
cd "$(dirname "$0")/../.."
BPY=${BPY:-/tmp/claude-0/-home-user-cines-engine/73593c7c-6dfc-5879-82bf-97979958b8ab/scratchpad/bpyenv/bin/python}
declare -A MID=([M1]=106 [M2]=94 [M3]=70 [M4]=130 [M5]=106 [M6]=130 [M7]=70 [M8]=70 [M6U]=82)
mkdir -p out/anim_moves/logs
ids=("$@"); [ ${#ids[@]} -eq 0 ] && ids=(M1 M2 M3 M4 M5 M6 M7 M8)
for id in "${ids[@]}"; do
  flock /tmp/cines_render.lock "$BPY" -I scenes/anim_tests/measure_cpu.py --blend "out/anim_moves/blend/$id.blend" \
    --frame "${MID[$id]}" > "out/anim_moves/logs/measure_$id.log" 2>&1
  grep "MEASURE" "out/anim_moves/logs/measure_$id.log"
done
