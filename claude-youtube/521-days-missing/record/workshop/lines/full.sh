#!/bin/bash
# full.sh SHOT : full-size render from the snapshot, .part_ first
R=/home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; s=$1; cd $R
nice -n 5 $S/gfxenv/bin/python -u $S/lines/snap/gfx3/render.py $s --out $R/out/gfx3/.part_$s.mp4 || exit 1
n=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames,width,height -of csv=p=0 out/gfx3/.part_$s.mp4); echo "$s $n"; mv out/gfx3/.part_$s.mp4 out/gfx3/$s.mp4
