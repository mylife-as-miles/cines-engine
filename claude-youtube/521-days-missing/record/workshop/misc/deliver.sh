#!/bin/bash
# deliver.sh: joins the finished pieces with the sound, checks the file, then makes the copies (big: at most 200 MB at full HD; phone: under 95 MB at 720p)
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; P=$S/gfxenv/bin/python
echo -16 > /proc/self/autogroup; F=out/film/521_Days_Missing_1080p.mp4; H=out/film/521_Days_Missing_phone.mp4; export NUMBA_NUM_THREADS=2
case "$1" in
join) $P tools/segments.py join $F --audio out/audio/mix_v2.m4a || exit 1
      ffprobe -v error -show_entries stream=codec_name,profile,width,height,r_frame_rate,nb_frames,color_space,color_range,sample_rate,channels:format=duration,size,bit_rate -of default=nw=1 $F ;;
check) $P $S/now/film_check.py $F $S/col/pg/final.jpg design/edit/EDL_v2.json
      ffmpeg -nostats -v error -i $F -map 0:v -f null - 2>&1 | tail -3; echo "decoded, the lines above are errors if there are any"
      ffmpeg -nostats -hide_banner -i $F -map 0:a -af ebur128=framelog=quiet:peak=true -f null - 2>&1 | grep -E "I:|LRA:|Peak:" ;;
phone) for p in 1 2; do
        [ $p = 1 ] && o="-an -f null /dev/null" || o="-c:a aac -b:a 160k -movflags +faststart $H"
        ffmpeg -v error -y -i $F -vf "scale=1280:720:flags=lanczos,format=yuv420p" -c:v libx264 -preset medium -b:v 1600k -maxrate 4000k -bufsize 8000k -pass $p -passlogfile $S/pl_phone -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv $o || exit 1; done
      ls -la $H ;;
esac
date -u +%H:%M:%S
