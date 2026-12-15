#!/bin/bash
# Lay the four period cards (tools/period_cards.py) over the finished film; the sound is copied untouched.
# Each card plays 2.5 s with 0.4 s fades, from film 0.5, 5.5, 10.4 and 14.2 s.  Usage: overlay_cards.sh in.mp4 out.mp4 cards_dir
set -e
IN="$1"; OUT="$2"; C="$3"
ffmpeg -v error -y -i "$IN" \
 -loop 1 -t 2.5 -i "$C/card1.png" -loop 1 -t 2.5 -i "$C/card2.png" -loop 1 -t 2.5 -i "$C/card3.png" -loop 1 -t 2.5 -i "$C/card4.png" \
 -filter_complex "\
[1:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st=2.1:d=0.4:alpha=1,setpts=PTS+0.5/TB[c1];\
[2:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st=2.1:d=0.4:alpha=1,setpts=PTS+5.5/TB[c2];\
[3:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st=2.1:d=0.4:alpha=1,setpts=PTS+10.4/TB[c3];\
[4:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st=2.1:d=0.4:alpha=1,setpts=PTS+14.2/TB[c4];\
[0:v][c1]overlay=eof_action=pass[v1];[v1][c2]overlay=eof_action=pass[v2];[v2][c3]overlay=eof_action=pass[v3];[v3][c4]overlay=eof_action=pass,format=yuv420p[v]" \
 -map "[v]" -map 0:a -c:v libx264 -preset veryfast -crf 18 -c:a copy -movflags +faststart "$OUT"
