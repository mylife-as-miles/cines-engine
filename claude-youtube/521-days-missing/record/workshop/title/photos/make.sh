#!/bin/bash
# make.sh <what> <out.mp4> [more args]
S=$WORK
cd /home/user/cines-engine/claude-youtube/521-days-missing; echo -8 > /proc/self/autogroup 2>/dev/null
NUMBA_NUM_THREADS=3 $S/gfxenv/bin/python tools/photo_clips.py $1 $2 --layers $S/title/photos/L --news $S/footage/in2/d.mp4 ${@:3}
echo "MAKE done $?"
