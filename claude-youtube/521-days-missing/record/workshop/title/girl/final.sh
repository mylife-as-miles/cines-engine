#!/bin/bash
# final.sh <stage> <plate cam> <all cams> <spp> <nt> : one turn at the lock: the final pictures of all its states, the depth, the hair's layer
cd /home/user/cines-engine/claude-youtube/521-days-missing
S=$WORK
echo -9 > /proc/self/autogroup
L=$S/title/girl/final_$1_$2.log
echo "waiting $(date -u +%H:%M:%S)" > $L
exec 9>/tmp/cines_render.lock
flock 9
echo "turn $(date -u +%H:%M:%S)" >> $L
mkdir -p $S/title/girl/lay_final
OUT=out/stages/$1/color.png
case "$3" in *,*) ;; *) OUT=out/stages/$1/color_$3.png;; esac
LAYERS_DIR=$S/title/girl/lay_final LAYERS_TMP=$S/title/girl $S/bpyenv/bin/python -I $S/title/girl/shoot_held.py -- $1 $3 $OUT --res 1600x900 --spp $4 --noise-threshold $5 --deliver 1920x1080 >> $L 2>&1 9>&-
echo "picture exit $? $(date -u +%H:%M:%S)" >> $L
GFXPY=$S/gfxenv/bin/python $S/bpyenv/bin/python -I scenes/depth.py -- $1 $2 --moves $S/title/girl/moves.json >> $L 2>&1 9>&-
echo "depth exit $? $(date -u +%H:%M:%S)" >> $L
[ -n "$6" ] && $S/bpyenv/bin/python -I scenes/hair_layer.py -- $1 $2 $6 $7 >> $L 2>&1 9>&-
echo "hair exit $? $(date -u +%H:%M:%S)" >> $L
echo "all done" >> $L
