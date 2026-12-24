#!/bin/bash
# The page finals, one at a time, as finals1.sh does: .part_ name first, nice -n 5. Stops if the disk drops under 3 GB.
cd /home/user/cines-engine/claude-youtube/521-days-missing; P=$WORK/gfxenv/bin/python
r(){ free=$(df --output=avail -B1M / | tail -1); if [ "$free" -lt 3072 ]; then echo "STOP disk ${free}M before $1"; exit 1; fi
     echo "START $1 $(date +%T)"; nice -n 5 $P gfx3/render.py $1 --sub 6 --out out/gfx3/.part_$1.mp4 2>&1 | grep -v Fontc | tail -2
     if [ -s out/gfx3/.part_$1.mp4 ]; then mv out/gfx3/.part_$1.mp4 out/gfx3/$1.mp4 && echo "DONE $1 $(date +%T)"; else echo "FAIL $1"; fi; }
for s in "$@"; do r $s; done; echo ALLDONE
