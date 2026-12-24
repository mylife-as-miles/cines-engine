#!/bin/bash
# when the shots and the small graphics are done: the last clips into the cut, then the 720p copy with the new mix
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; echo -8 > /proc/self/autogroup
export NODE_PATH=$(npm root -g) PREVIEWS=1 DRAFT=1 NUMBA_NUM_THREADS=2 LP_NUM_THREADS=2; PY=$S/gfxenv/bin/python
until grep -q "SHOTS END" $S/now/shots.log && grep -q "GFX END" $S/now/gfx.log; do sleep 3; done
$PY tools/make_cut.py --plan design/shotplan_v2.json --overrides $S/now/overrides.json --out out/preview/cut_now.json --slates > $S/now/cut.log 2>&1
$PY $S/now/cut.py && $PY tools/assemble.py time --cut out/preview/cut_now.json > $S/now/time.log 2>&1; grep WARNING $S/now/time.log | cut -c1-160
$PY tools/assemble.py render --cut out/preview/cut_now.json --jobs 3 && $PY tools/assemble.py review --cut out/preview/cut_now.json --audio out/audio/mix_v2_now.m4a
echo "FILM END $(date +%H:%M:%S)"
