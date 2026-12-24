#!/bin/bash
# one clip after another, one thread, low priority; my own lock keeps it at one at a time
echo -12 > /proc/self/autogroup
export NUMBA_NUM_THREADS=1 FOOTAGE_SRC=$WORK/footage/in1:$WORK/footage/in2
cd /home/user/cines-engine/claude-youtube/521-days-missing
for i in "$@"; do
  t=$(date +%s)
  flock $WORK/agents/footage/mine.lock nice -n 10 $WORK/gfxenv/bin/python tools/footage.py make $i >> $WORK/agents/footage/make.log 2>&1
  $WORK/gfxenv/bin/python tools/footage.py check $i >> $WORK/agents/footage/make.log 2>&1
  echo "  $i took $(( $(date +%s) - t )) s, done $(date -u +%H:%M:%S)" >> $WORK/agents/footage/make.log
done
