#!/bin/bash
# the first 12 frames of v2-04-04 with finer motion blur, set before the rest of the finished clip (which has a key frame at frame 12)
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; o=out/gfx3
[ -f $o/.done_rib ] && { echo "rib already done"; exit; }
[ -f $o/.rib_head.mp4 ] || { $S/gfxenv/bin/python gfx3/render.py v2-04-04 --sub 6 --from 0 --to 12 --out $o/.rib_tmp.mp4 2>&1 | grep -v Fontc && mv $o/.rib_tmp.mp4 $o/.rib_head.mp4; } || exit 1
cp $o/v2-04-04.mp4 $S/col/v2-04-04.before_rib.mp4
ffmpeg -v error -y -ss 0.5 -i $o/v2-04-04.mp4 -c copy -avoid_negative_ts make_zero $o/.rib_tail.mp4 && printf "file '%s'\nfile '%s'\n" $PWD/$o/.rib_head.mp4 $PWD/$o/.rib_tail.mp4 > $o/.rib.txt
ffmpeg -v error -y -f concat -safe 0 -i $o/.rib.txt -c copy $o/.rib_join.mp4
n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $o/.rib_join.mp4); [ "$n" = 49 ] && mv $o/.rib_join.mp4 $o/v2-04-04.mp4 && touch $o/.done_rib && echo "DONE rib $(date +%H:%M)" || echo "FAIL rib: $n frames"
