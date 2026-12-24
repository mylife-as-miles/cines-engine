#!/bin/bash
# shoot.sh <stage> <cams> <out.png> <layers dir> <args...>
S=$WORK
cd /home/user/cines-engine/claude-youtube/521-days-missing
echo -8 > /proc/self/autogroup 2>/dev/null
export LAYERS_DIR=$4
exec $S/bpyenv/bin/python -I scenes/shoot.py -- "$1" "$2" "$3" "${@:5}"
