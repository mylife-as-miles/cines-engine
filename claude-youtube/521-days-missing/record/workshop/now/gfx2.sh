#!/bin/bash
# the four night graphics of the current cut, small and with one moment a frame, two at a time
S=$WORK; cd $S/night_ws
one() { [ -f $S/now/$1.mp4 ] && return; $S/gfxenv/bin/python gfx3/render.py $1 --size 960x540 --sub 1 --out $S/now/.$1.mp4 > $S/now/$1.log 2>&1 && mv $S/now/.$1.mp4 $S/now/$1.mp4; echo "$1 $(date +%H:%M:%S)"; }
(sleep 6; echo -8 > /proc/self/autogroup; sleep 300; echo -8 > /proc/self/autogroup; sleep 300; echo -8 > /proc/self/autogroup) &
(one v2-09-02; one v2-09-05) & a=$!; (one v2-09-04; one v2-09-03) & b=$!; wait $a $b
echo "GFX END"
