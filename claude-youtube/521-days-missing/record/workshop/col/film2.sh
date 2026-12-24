#!/bin/bash
# film the given shots now, one after another (ID! = again although nothing changed); needs 3000 MB free for each
echo -17 > /proc/self/autogroup
cd /home/user/cines-engine/claude-youtube/521-days-missing
S=$WORK
export NODE_PATH=$(npm root -g) NUMBA_NUM_THREADS=2
exec 9>/tmp/cines_film2.lock; flock 9
for i in "$@"; do
  f=""; case $i in *!) f="--force"; i=${i%!};; esac
  while [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -lt 2500 ]; do sleep 3; done
  echo "$(date -u +%H:%M) $($S/gfxenv/bin/python tools/assemble.py render --cut design/edit/cut_v2.json --only $i --jobs 1 $f 2>&1 | grep -E "$i|Error|error" | tail -1)"
done
