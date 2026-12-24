#!/bin/bash
# the last missing shot of the current cut, then the 720p film with sound
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; echo -10 > /proc/self/autogroup
export NODE_PATH=$(npm root -g) PREVIEWS=1 DRAFT=1 NUMBA_NUM_THREADS=2 LP_NUM_THREADS=2; PY=$S/gfxenv/bin/python
$PY tools/assemble.py render --cut out/preview/cut_now.json --jobs 3 && $PY tools/assemble.py review --cut out/preview/cut_now.json --audio out/audio/mix_v2_now.m4a
echo "LAST END $(date +%T)"
