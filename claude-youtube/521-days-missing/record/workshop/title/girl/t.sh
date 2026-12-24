#!/bin/bash
# t.sh <stage> <cams> <name> <res> <spp> <nt>
cd /home/user/cines-engine/claude-youtube/521-days-missing
S=$WORK
echo -9 > /proc/self/autogroup
export LAYERS_DIR=$S/title/girl/lay LAYERS_TMP=$S/title/girl
$S/bpyenv/bin/python -I scenes/shoot.py -- $1 $2 $S/title/girl/$3.png --res $4 --spp $5 --noise-threshold $6 > $S/title/girl/$3.log 2>&1
echo "exit $?" >> $S/title/girl/$3.log
