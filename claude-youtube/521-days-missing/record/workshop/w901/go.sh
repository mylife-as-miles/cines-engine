#!/bin/bash
# go.sh A B: frames A..B of the wall of articles (v2-09-01) with the right word spaces
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK
export GFX_AG=-18; echo -18 > /proc/self/autogroup
$S/gfxenv/bin/python gfx3/render.py v2-09-01 --from $1 --to $2 --sub 6 --out $S/w901/$1.mp4; echo "exit $?"; date -u +%H:%M:%S
