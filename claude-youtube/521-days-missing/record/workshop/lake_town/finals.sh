#!/bin/bash
# one Blender process at a time: the three TIMEs in sequence
cd /home/user/cines-engine/claude-youtube/521-days-missing
BPY=$WORK/bpyenv/bin/python
LOG=$WORK/lake_town
for spec in "dusk lake_dusk,street,porch_dusk,window" "night lake_night,porch_night" "dawn lake_dawn"; do
  set -- $spec
  avail=$(df --output=avail -k / | tail -1)
  if [ "$avail" -lt 1048576 ]; then echo "DISK under 1 GB: stopping"; exit 3; fi
  TIME=$1 $BPY -I scenes/shoot.py -- lake_town $2 out/stages/lake_town/final.png --res 1280x720 --spp 64 --nocast > $LOG/final_$1.log 2>&1 || { echo "FAILED $1"; exit 1; }
  echo "DONE $1"
done
