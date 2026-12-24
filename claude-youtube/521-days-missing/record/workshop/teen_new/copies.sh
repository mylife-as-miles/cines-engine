#!/bin/bash
# phone copy first, then the full-HD copy under the app's 400 MiB limit (two passes from the joined master)
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK
bash $S/deliver.sh phone && echo PHONE-DONE || { echo PHONE-FAILED; exit 1; }
F=out/film/521_Days_Missing_1080p.mp4; H=out/film/521_Days_Missing_fullHD.mp4
for p in 1 2; do
  [ $p = 1 ] && o="-an -f null /dev/null" || o="-c:a copy -movflags +faststart $H"
  nice -n 5 ffmpeg -nostdin -v error -y -i $F -c:v libx264 -preset medium -pix_fmt yuv420p -b:v 6900k -maxrate 16000k -bufsize 24000k -pass $p -passlogfile $S/pl_full \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv $o || { echo FULL-FAILED; exit 1; }
done
echo FULL-DONE
