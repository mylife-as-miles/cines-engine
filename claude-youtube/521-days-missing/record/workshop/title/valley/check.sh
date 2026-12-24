#!/bin/bash
# check.sh <mp4> <name>: twelve frames as one sheet, and close-ups of the orange light going out
cd /home/user/cines-engine/claude-youtube/521-days-missing; rm -rf $WORK/title/valley/$2; mkdir -p $WORK/title/valley/$2
ffprobe -v error -count_frames -show_entries stream=codec_name,profile,pix_fmt,color_range,color_space,color_transfer,color_primaries,width,height,r_frame_rate,time_base,nb_read_frames,bit_rate -of default=nw=1 $1 | tr '\n' ' '; echo
ffmpeg -nostdin -loglevel error -y -i $1 -vf "select='eq(n,0)+eq(n,6)+eq(n,12)+eq(n,20)+eq(n,34)+eq(n,52)+eq(n,72)+eq(n,80)+eq(n,83)+eq(n,100)+eq(n,130)+eq(n,161)',scale=in_color_matrix=bt709" -fps_mode passthrough $WORK/title/valley/$2/s%02d.png
$WORK/gfxenv/bin/python $WORK/title/valley/sheet.py $WORK/title/valley/$2_sheet.png 3 640 $WORK/title/valley/$2/s*.png
ffmpeg -nostdin -loglevel error -y -i $1 -vf "select='eq(n,40)+eq(n,72)+eq(n,73)+eq(n,80)+eq(n,81)+eq(n,82)+eq(n,83)+eq(n,84)',crop=480:270:720:560,scale=960:540:flags=neighbor:in_color_matrix=bt709" -fps_mode passthrough $WORK/title/valley/$2/o%02d.png
$WORK/gfxenv/bin/python $WORK/title/valley/sheet.py $WORK/title/valley/$2_out.png 2 800 $WORK/title/valley/$2/o*.png
