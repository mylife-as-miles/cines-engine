#!/bin/bash
cd /home/user/cines-engine/claude-youtube/521-days-missing
S=$WORK; G=$S/title/girl
echo -9 > /proc/self/autogroup
exec 9>/tmp/cines_render.lock; flock 9
for j in "girl_room goodnight" "girl_room doorway_night"; do set -- $j; $S/bpyenv/bin/python -I scenes/hair_layer.py -- $1 $2 --spp 96 --out $G/$2.hair.png > $G/hair_$2.log 2>&1 9>&-; done
echo done >> $G/hair_doorway_night.log
