#!/bin/bash
# old clip: frames 0-11 | new: frames 12-47 | old clip: frames 48-98. Nothing is encoded again.
set -e
S=$WORK/lines; P=/home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3
D=$S/join13; rm -rf $D; mkdir -p $D; OLD=$S/v2-05-13_before.mp4; NEW=$P/.part_v2-05-13_12-47.mp4
echo "key frames of the old clip:"; ffprobe -v error -select_streams v -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 $OLD | tr '\n' ' '; echo
ffmpeg -v error -y -i $OLD -c copy -f segment -segment_frames 12,48 -reset_timestamps 1 $D/%d.mp4
for f in $D/0.mp4 $D/1.mp4 $D/2.mp4 $NEW; do echo "$(basename $f) $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames,width,height -of csv=p=0 $f)"; done
printf "file '%s'\n" $D/0.mp4 $NEW $D/2.mp4 > $D/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/list.txt -c copy $D/joined.mp4
ffprobe -v error -count_frames -select_streams v -show_entries stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_read_frames,duration,color_space,color_primaries,color_transfer -of csv=p=0 $OLD $D/joined.mp4 2>/dev/null || true
for f in $OLD $D/joined.mp4; do ffprobe -v error -count_frames -select_streams v -show_entries stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_read_frames,duration,color_space,color_primaries,color_transfer -of csv=p=0 $f; ffprobe -v error -select_streams v -show_entries packet=pts_time -of csv=p=0 $f | sort -n | awk 'NR>1{d=$1-p; if(d<.0410||d>.0423) print "uneven step at",$1,d} {p=$1} END{print NR" packets, last at",p}'; done
