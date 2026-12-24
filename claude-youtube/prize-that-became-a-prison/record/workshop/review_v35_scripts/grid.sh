#!/bin/bash
# usage: grid.sh out.png cols width t1 t2 ...
out=$1; cols=$2; w=$3; shift 3
F=/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/film/animatic_v3_5_review_720p.mp4
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
D=$(mktemp -d -p $WORK/review_v35)
i=0
for t in "$@"; do
  lab=$(echo $t | awk '{m=int($1/60); s=$1-m*60; printf "%dm%04.1fs", m, s}')
  nice ffmpeg -nostdin -hide_banner -v error -ss $t -i $F -frames:v 1 -vf "scale=$w:-2,drawtext=fontfile=$FONT:text='$lab':x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.7" $D/f_$(printf %03d $i).png
  i=$((i+1))
done
n=$i; rows=$(( (n+cols-1)/cols ))
nice ffmpeg -nostdin -hide_banner -v error -framerate 1 -i $D/f_%03d.png -vf "tile=${cols}x${rows}:padding=3:color=gray" -frames:v 1 -y $out
rm -rf $D
