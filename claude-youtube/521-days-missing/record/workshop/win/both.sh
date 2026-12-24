#!/bin/bash
# both.sh: v2-04-03b, then v2-09-02, full size, unattended. If it was stopped, start it again: it goes on after the last whole piece of 12 frames.
# A clip gets its real name only when all its frames are there, it runs at 24 a second and no frame has a black block in it.
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; o=out/gfx3; P=$S/gfxenv/bin/python
count() { ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$1" 2>/dev/null | tr -d ,; }
rate() { ffprobe -v error -select_streams v -show_entries stream=r_frame_rate,avg_frame_rate -of csv=p=0 "$1"; }
one() {
  s=$1; n=$2; p=$o/.part_$s.mp4; k=0; [ -f $o/$s.mp4 ] && { echo "$s is there already"; return 0; }
  echo "$s START $(date '+%T %Z')"
  for try in 1 2 3 4 5 6; do
    nice -n 5 $P gfx3/render.py $s --sub 6 --out $p 2>&1 | grep --line-buffered -vi fontconfig
    k=$(count $p); [ "$k" = "$n" ] && break; echo "$s stopped before the end (try $try, $(date +%T)); going on"; sleep 20
  done
  [ "$k" = "$n" ] || { echo "$s INCOMPLETE: $k of $n"; return 1; }
  r=$(rate $p); if [ "$r" != "24/1,24/1" ]; then ffmpeg -v error -y -i $p -c copy -bsf:v "setts=pts=PTS:dts=N*512-1024:duration=512" $o/.rate_$s.mp4 && [ "$(count $o/.rate_$s.mp4)" = "$n" ] && mv $o/.rate_$s.mp4 $p; echo "$s rate was $r, is $(rate $p)"; fi
  b=$($P $S/year/black.py $p); echo "$b"; case "$b" in *"black blocks: []"*) mv $p $o/$s.mp4; echo "$s DONE: $n frames, $(rate $o/$s.mp4), $(date '+%T %Z')";; *) echo "$s HELD in $p: look at the black blocks first"; return 1;; esac
}
one v2-04-03b 96; one v2-09-02 232; echo "BOTH ENDED $(date '+%T %Z')"
