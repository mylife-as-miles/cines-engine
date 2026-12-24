#!/bin/bash
# small versions of the graphics that are still rendering, only for the current cut
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; echo -8 > /proc/self/autogroup
for x in v2-06-11 v2-04-08 v2-09-01 v2-06-05; do [ -f $S/now/$x.mp4 ] || { $S/gfxenv/bin/python gfx3/render.py $x --size 960x540 --sub 2 --out $S/now/.$x.mp4 > $S/now/$x.log 2>&1 && mv $S/now/.$x.mp4 $S/now/$x.mp4; echo "$x $(date +%H:%M:%S)"; }; done
cd $S/now/ws
for x in v2-05-03 v2-05-04; do [ -f $S/now/$x.mp4 ] || { $S/gfxenv/bin/python gfx3/render.py $x --size 960x540 --sub 3 --out $S/now/.$x.mp4 > $S/now/$x.log 2>&1 && mv $S/now/.$x.mp4 $S/now/$x.mp4; echo "$x $(date +%H:%M:%S)"; }; done
cd $S/night_ws
for x in v2-09-02 v2-09-03 v2-09-04 v2-09-05; do [ -f $S/now/$x.mp4 ] || { $S/gfxenv/bin/python gfx3/render.py $x --size 960x540 --sub 2 --out $S/now/.$x.mp4 > $S/now/$x.log 2>&1 && mv $S/now/.$x.mp4 $S/now/$x.mp4; echo "$x $(date +%H:%M:%S)"; }; done
echo "GFX END"
