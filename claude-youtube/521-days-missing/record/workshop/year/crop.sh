#!/bin/bash
# crop.sh SHOT time sub x y w h  -> year/crop.png at true size
cd $WORK/year/work; S=$WORK
nice -n 10 $S/gfxenv/bin/python gfx3/render.py $1 --still $2 --size 1920x1080 --sub $3 2>&1 | grep -v -i fontconfig | sed 's/.*still_//'
f=out/gfx3/still_$1_$2.png; ffmpeg -v error -y -i $f -vf "crop=$6:$7:$4:$5" -frames:v 1 $S/year/crop.png; rm -f $f
