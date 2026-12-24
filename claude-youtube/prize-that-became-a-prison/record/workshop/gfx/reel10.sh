#!/bin/bash
set -e
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
P=$WORK/gfxenv/bin/python
export NODE_PATH=$(npm root -g)
C=/home/user/cines-engine/.claude/skills/cines-engine/scripts/canvas_render.js
R=out/gfx/r10; rm -rf $R; mkdir -p $R
# the textures first, so no composite can use a stale one
node $C gfx/scale.html seq display 0 5 out/gfx/scale/display.mp4 --size 900x384 | tail -1
node $C gfx/screen.html seq email 0 7.5 out/gfx/screen/email.mp4 --size 1500x1000 | tail -1
node $C gfx/screen.html seq search 0 5.5 out/gfx/screen/search.mp4 --size 1500x1000 | tail -1
$P gfx/doc_composite.py --shot gfx/shots/scale_overweight.json --out $R/01_scale.mp4 | tail -1
$P gfx/plate_type.py place_2014 4 frames/raw/checkin_hall/wide.png $R/02_place.mp4 | tail -1
$P gfx/plate_type.py yes 7 frames/raw/inspection_room/match.png $R/03_yes.mp4 | tail -1
node gfx/type_render.js seq flash 1.0 $R/04_flash.mp4 --page gfx/seam.html --bg frames/graded/evidence_table/purses.jpg | tail -1
$P gfx/plate_type.py death_2017 4.5 frames/raw/void_stage/dawn_high.png $R/05_death.mp4 | tail -1
(cd gfx && $P montage.py --out ../$R/06_montage.mp4 | tail -1)
$P gfx/plate_type.py title 5 frames/raw/void_stage/bags.png $R/07_title.mp4 | tail -1
$P gfx/plate_type.py chapter 5 frames/raw/chicago_night/wide.png $R/08_chapter.mp4 --push 1.0 1.03 --hash "n=01&title=The+winner&out=4.0" | tail -1
$P gfx/doc_composite.py --shot gfx/shots/screen_email.json --out $R/09_email.mp4 | tail -1
$P gfx/doc_composite.py --shot gfx/shots/screen_search.json --out $R/10_search.mp4 | tail -1
for m in "leg1 6.5" "mainland 7.5" "split 5"; do set -- $m; node $C gfx/route.html seq $1 0 $2 $R/11_route_$1.mp4 | tail -1; done
node gfx/type_render.js seq trace 3.5 $R/12_trace.mp4 --page gfx/seam.html --bg frames/graded/evidence_table/purses.jpg | tail -1
node gfx/type_render.js seq cutaway 5 $R/13_cutaway.mp4 --page gfx/seam.html | tail -1
$P gfx/doc_composite.py --shot gfx/shots/s1_yes.json --out $R/14_doc.mp4 | tail -1
$P gfx/split.py --out $R/15_splitframe.mp4 | tail -1
$P gfx/plate_type.py calendar 7.5 frames/raw/void_stage/bags.png $R/16_calendar.mp4 | tail -1
$P gfx/plate_type.py sentence_life 6.5 frames/raw/void_stage/dawn.png $R/17_life.mp4 | tail -1
$P gfx/plate_type.py counter 14 frames/raw/void_stage/cell_far.png $R/18_counter.mp4 --push 1.6 0.7 | tail -1
$P gfx/doc_composite.py --shot gfx/shots/s1_father.json --out $R/19_father.mp4 | tail -1
$P gfx/plate_type.py date_gene 4 frames/raw/home/chair.png $R/20_gene.mp4 | tail -1
$P gfx/plate_type.py yes_when 3.5 frames/raw/void_stage/bags.png $R/21_when.mp4 | tail -1
ls $R/*.mp4 > $R/list.txt
N=$(wc -l < $R/list.txt)
ARGS=""; FILT=""; i=0
for f in $(cat $R/list.txt); do ARGS="$ARGS -i $f"; FILT="$FILT[$i:v]fps=24,scale=1920:1080,setsar=1,format=yuv420p[v$i];"; i=$((i+1)); done
CAT=""; for j in $(seq 0 $((N-1))); do CAT="$CAT[v$j]"; done
ffmpeg -loglevel error -y $ARGS -filter_complex "$FILT${CAT}concat=n=$N:v=1:a=0[v]" -map "[v]" -c:v libx264 -crf 19 -preset medium -movflags +faststart out/gfx/graphics_preview_10.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 out/gfx/graphics_preview_10.mp4
echo REEL10_DONE
