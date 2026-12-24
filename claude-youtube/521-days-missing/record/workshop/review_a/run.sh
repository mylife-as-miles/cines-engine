#!/bin/bash
# run.sh OUT ids
echo 8 > /proc/self/autogroup
OUT=$1; IFS='|' read -r t0 dur ex a < <(python3 $OUT/mk.py $OUT $2)
mkdir -p $OUT/last/$a
time timeout 112 ffmpeg -v info -nostats -y -skip_frame noref -skip_loop_filter all -ss $t0 -t $dur -i out/preview/now/521_chapters_1_2.mp4 -vf "select='$ex',showinfo" -fps_mode passthrough -q:v 2 $OUT/last/$a/%03d.jpg 2> $OUT/last/$a/log
grep -o 'pts_time:[0-9.]*' $OUT/last/$a/log | tr '\n' ' '; ls $OUT/last/$a | grep -c jpg
