#!/bin/bash
# The page finals, one at a time, as finals1.sh does: .part_ name first, nice -n 5 (render.py lowers its own group too). Stops if the disk drops under 2.2 GB (the coordinator planned the rest in).
# Each shot starts only once its opening has passed the tempo check (a file named after it in go/).
# First waits for a render already running (pid, its id, its frame count) and keeps it if it is whole.
cd /home/user/cines-engine/claude-youtube/521-days-missing; P=$WORK/gfxenv/bin/python
frames(){ ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$1" 2>/dev/null; }
want(){ $P -c "import json;print({s['id']:s for s in json.load(open('design/edit/EDL_v2.json'))['shots']}['$1']['frames'])"; }
r(){ free=$(df --output=avail -B1M / | tail -1); if [ "$free" -lt 2253 ]; then echo "STOP disk ${free}M before $1"; exit 1; fi
     echo "START $1 $(date +%T)"; nice -n 5 $P gfx3/render.py $1 --sub 6 --out out/gfx3/.part_$1.mp4 2>&1 | grep -v Fontc | tail -2
     n=$(frames out/gfx3/.part_$1.mp4); if [ "$n" = "$(want $1)" ]; then mv out/gfx3/.part_$1.mp4 out/gfx3/$1.mp4 && echo "DONE $1 $(date +%T) $n frames"; else echo "FAIL $1 ($n frames)"; fi; }
if [ "$1" = "--after" ]; then pid=$2; id=$3; shift 3
  while kill -0 $pid 2>/dev/null; do sleep 10; done; sleep 3
  n=$(frames out/gfx3/.part_$id.mp4); if [ "$n" = "$(want $id)" ]; then mv out/gfx3/.part_$id.mp4 out/gfx3/$id.mp4 && echo "DONE $id $(date +%T) $n frames"; else echo "FAIL $id ($n frames)"; fi
fi
for s in "$@"; do while [ ! -e $WORK/go/$s ]; do sleep 15; done; r $s; done; echo ALLDONE
