#!/bin/bash
# t.sh cid pose looks shots...  (background render through the lock); a first word OLD renders the old hair, NEW the finished file
S=$WORK
P=/home/user/BeyondEngine/Projects/521-cast
cd /home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast
OUT=$S/hairwork/r; E="HAIR_BUILT=1 SHEET_SAMPLES=110 HAIR_SIZE=660"; T=
case $1 in OLD) shift; T=-old; E="HAIR_OLD=1 SHEET_SAMPLES=64 HAIR_SIZE=660 HAIR_FROM=$P/hair/test/old/$1-$2.blend";; NEW) shift; T=-new; OUT=$S/hairwork/rn; E="HAIR_OLD=1 HAIR_FROM=$P/$1-$2.blend";; esac
L=$S/hairwork/r/$1-$2$T.log
flock /tmp/cines_render.lock nice -n 10 env HAIR_TIME=140 $E $S/bpyenv/bin/python -I hair_test.py -- $1 $2 $3 $OUT "${@:4}" > $L 2>&1
echo EXIT $? >> $L
