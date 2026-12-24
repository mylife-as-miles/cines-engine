#!/bin/bash
# the phone scene at full size, both shots one after the other
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK
for s in v2-05-03 v2-05-04; do
  $S/gfxenv/bin/python gfx3/render.py $s --sub 6 --out out/gfx3/.part_$s.mp4 && mv out/gfx3/.part_$s.mp4 out/gfx3/$s.mp4 && echo "DONE $s $(date +%T)" || echo "FAIL $s $(date +%T)"
done
echo "PHONE END"
