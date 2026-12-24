#!/bin/bash
# the new news clips one after another (own lock, 2 threads)
echo -8 > /proc/self/autogroup
S=$WORK
export NUMBA_NUM_THREADS=2 FOOTAGE_SRC=$S/footage/in1:$S/footage/in2:$S/footage/in4
cd /home/user/cines-engine/claude-youtube/521-days-missing
for i in "$@"; do
  t=$(date +%s)
  flock $S/title/clips/mine.lock $S/gfxenv/bin/python tools/footage.py make $i >> $S/title/clips/make.log 2>&1
  $S/gfxenv/bin/python tools/footage.py check $i >> $S/title/clips/make.log 2>&1
  echo "  $i took $(( $(date +%s) - t )) s, done $(date -u +%H:%M:%S)" >> $S/title/clips/make.log
done
