#!/bin/bash
# batch.sh "<stage> <cams> <name> <res> <spp> <nt>" ... : several of my tests on one turn at the render lock
cd /home/user/cines-engine/claude-youtube/521-days-missing
S=$WORK
echo -9 > /proc/self/autogroup
export LAYERS_DIR=$S/title/girl/lay LAYERS_TMP=$S/title/girl
exec 9>/tmp/cines_render.lock
flock 9
for j in "$@"; do set -- $j
  $S/bpyenv/bin/python -I $S/title/girl/shoot_held.py -- $1 $2 $S/title/girl/$3.png --res $4 --spp $5 --noise-threshold $6 $7 $8 > $S/title/girl/$3.log 2>&1 9>&-
  echo "exit $?" >> $S/title/girl/$3.log
done
