#!/bin/bash
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; echo -8 > /proc/self/autogroup
export NODE_PATH=$(npm root -g) PREVIEWS=1 DRAFT=1 NUMBA_NUM_THREADS=2 LP_NUM_THREADS=2
$S/gfxenv/bin/python tools/assemble.py render --cut out/preview/cut_now.json --only "$(cat ${1:-$S/now/ids.txt})" --jobs 3
echo "SHOTS END"
