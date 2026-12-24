#!/bin/bash
# go.sh SHOT times cols sub [size]
cd $WORK/year/work; S=$WORK
nice -n 10 $S/gfxenv/bin/python gfx3/render.py $1 --still $2 --size ${5:-960x540} --sub ${4:-2} 2>&1 | grep -v -i fontconfig | sed 's/.*still_//'
f=(); for t in ${2//,/ }; do f+=(out/gfx3/still_$1_$t.png); done
$S/gfxenv/bin/python $S/year/sheet.py $S/year/$1.png $3 "${f[@]}"; rm -f "${f[@]}"
