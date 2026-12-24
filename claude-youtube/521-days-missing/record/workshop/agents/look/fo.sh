#!/bin/bash
echo -11 > /proc/self/autogroup
S=$WORK; cd /home/user/cines-engine/claude-youtube/521-days-missing
export NUMBA_NUM_THREADS=1 FOOTAGE_SRC=$S/footage/in1:$S/footage/in2
for i in v2-05-08 v2-06-06b v2-06-07c v2-06-08 v2-08-01b v2-08-03 v2-08-03b v2-08-03c v2-03-02b v2-02-11b v2-02-11d; do
  $S/gfxenv/bin/python tools/footage.py try $i ${F:-20} $S/agents/look/fo/$i.jpg 2>&1 | tail -1; date -u +%H:%M:%S
done
echo READY
