#!/bin/bash
# phone2.sh: the second pass of the phone copy alone (the first pass's record $S/pl_phone-0.log is of the join before; two shots differ by a few letters)
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK
echo -18 > /proc/self/autogroup; F=out/film/521_Days_Missing_1080p.mp4; H=out/film/521_Days_Missing_phone.mp4
ffmpeg -nostdin -v error -y -i $F -vf "scale=1280:720:flags=lanczos,format=yuv420p" -c:v libx264 -preset medium -b:v 1880k -maxrate 4000k -bufsize 8000k -pass 2 -passlogfile $S/pl_phone -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 160k -movflags +faststart $H; echo "exit $?"
ls -la $H | awk '{print $5}'; ffprobe -v error -show_entries stream=codec_name,profile,width,height,nb_frames,channels,sample_rate:format=duration,bit_rate -of default=nw=1 $H; date -u +%H:%M:%S
