#!/bin/bash
S=$WORK/hx
until grep -q "FINALS DONE\|DISK under" $S/finals.log; do sleep 20; done
cd /home/user/cines-engine/claude-youtube/521-days-missing
O=out/stages/house_exterior
free=$(df --output=avail -k / | tail -1); [ "$free" -gt 1048576 ] || { echo "DISK under 1 GB: stop"; exit 3; }
TIME=night AMBER=1 $WORK/bpyenv/bin/python -I scenes/shoot.py -- house_exterior road_far $O/final_rf1.png --res 1280x720 --spp 64 --nocast 2>&1 | grep -E "SHOOT|RENDER|HOUSE|Error|Traceback"
[ -f $O/final_rf1.png ] && mv $O/final_rf1.png $O/final_road_far_amber1.png && mv $O/final_rf1_graded.png $O/final_road_far_amber1_graded.png
echo RF1 DONE
