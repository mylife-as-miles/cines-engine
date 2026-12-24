#!/bin/bash
# the shots of the current cut that changed since they were rendered, one after another beside the others
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; echo -8 > /proc/self/autogroup
export NODE_PATH=$(npm root -g) PREVIEWS=1 DRAFT=1 NUMBA_NUM_THREADS=2 LP_NUM_THREADS=2
$S/gfxenv/bin/python tools/assemble.py time --cut out/preview/cut_now.json > $S/now/time.log 2>&1 || echo "time FAILED"
$S/gfxenv/bin/python tools/assemble.py render --cut out/preview/cut_now.json --only v2-04-08,v2-05-03,v2-05-04,v2-06-05,v2-06-11,v2-09-01,v2-09-02,v2-09-03,v2-09-04,v2-09-05,v2-02-04,v2-02-05,v2-02-10,v2-03-08,v2-06-03,v2-06-07,v2-06-08,v2-06-09,v2-06-10,v2-01-03,v2-02-01 --jobs 1
echo "EXTRA done"
