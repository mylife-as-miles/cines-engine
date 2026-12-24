#!/bin/bash
# st.sh out yaws sets... teen sit_floor
S=$WORK
nice -n 12 $S/bpyenv/bin/python -I $S/hairwork/simtest.py -- teen sit_floor $S/hairwork/$1.png "${@:2}" > $S/hairwork/$1.log 2>&1
