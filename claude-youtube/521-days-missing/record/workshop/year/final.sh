#!/bin/bash
# final.sh SHOT: full size with the project's own render.py (it resumes by itself), into .part_ first.
# The file gets its real name only when every frame of the cut is there and no frame has a black block in it.
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; o=out/gfx3; P=$S/gfxenv/bin/python
nice -n 5 $P gfx3/render.py $1 --sub 4 --out $o/.part_$1.mp4 2>&1 | grep --line-buffered -vi fontconfig
n=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $o/.part_$1.mp4 | tr -d ,)
w=$($P -c "import json;print({s['id']:s['frames'] for s in json.load(open('design/edit/EDL_v2.json'))['shots']}['$1'])")
[ "$n" = "$w" ] || { echo "$1 INCOMPLETE: $n of $w (run the same command again)"; exit 1; }
k=$($P $S/year/black.py $o/.part_$1.mp4); echo "$k"; case "$k" in *"black blocks: []"*) mv $o/.part_$1.mp4 $o/$1.mp4; echo "$1 done: $n frames $(date +%T)";; *) echo "$1 HELD: look at the black blocks first"; exit 1;; esac
