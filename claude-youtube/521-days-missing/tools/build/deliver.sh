#!/bin/bash
# join | check | phone | full   (in that order, after every shot is filmed and the mix is made)
# The app that receives the file takes at most 400 MiB: "full" makes a two-pass full-HD copy of about 370 MB for a 7-minute film.
source "$(dirname "$0")/env.sh"
M=out/film/521_Days_Missing_1080p.mp4; H=out/film/521_Days_Missing_phone.mp4; F=out/film/521_Days_Missing_fullHD.mp4
two_pass() {   # two_pass OUT PASSLOG "audio options" video options...
  local out=$1 log=$2 au=$3; shift 3
  ffmpeg -nostdin -v error -y -i $M "$@" -pass 1 -passlogfile "$log" -an -f null /dev/null &&
  ffmpeg -nostdin -v error -y -i $M "$@" -pass 2 -passlogfile "$log" $au -movflags +faststart $out; }
COL="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
case "$1" in
join) "$GFXPY" tools/segments.py fill --jobs 2 && "$GFXPY" tools/segments.py join $M --audio out/audio/mix_v2.m4a || exit 1
      ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size -of default=nw=1 $M ;;
check) "$GFXPY" tools/build/film_check.py $M "$WORK/film_check.jpg" design/edit/EDL_v2.json
      ffmpeg -nostats -v error -i $M -map 0:v -f null - 2>&1 | tail -3; echo "decoded; any lines above are errors"
      ffmpeg -nostats -hide_banner -i $M -map 0:a -af ebur128=framelog=quiet:peak=true -f null - 2>&1 | grep -E "I:|LRA:|Peak:" ;;
phone) two_pass $H "$WORK/pl_phone" "-c:a aac -b:a 160k" -vf "scale=1280:720:flags=lanczos,format=yuv420p" -c:v libx264 -preset medium -b:v 1600k -maxrate 4000k -bufsize 8000k $COL && ls -la $H ;;
full)  two_pass $F "$WORK/pl_full" "-c:a copy" -c:v libx264 -preset medium -pix_fmt yuv420p -b:v 6900k -maxrate 16000k -bufsize 24000k $COL && ls -la $F ;;
*) echo "usage: deliver.sh join|check|phone|full"; exit 2 ;;
esac
