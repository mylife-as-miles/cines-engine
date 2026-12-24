#!/bin/bash
# house_exterior finals: three builds, then rename to the names the brief asks for
set -e
cd /home/user/cines-engine/claude-youtube/521-days-missing
BPY=$WORK/bpyenv/bin/python
O=out/stages/house_exterior
free=$(df --output=avail -k / | tail -1); [ "$free" -gt 1048576 ] || { echo "DISK under 1 GB: stop"; exit 3; }
TIME=night AMBER=0 $BPY -I scenes/shoot.py -- house_exterior wide,approach,window,door,high,road_far $O/final_a0.png --res 1280x720 --spp 64 --nocast 2>&1 | grep -E "SHOOT (lock|build|wrote|total)|RENDER|Error|Traceback"
for c in wide approach window high road_far; do
  mv $O/final_a0_$c.png $O/final_${c}_amber0.png; mv $O/final_a0_${c}_graded.png $O/final_${c}_amber0_graded.png
done
mv $O/final_a0_door.png $O/final_door_night.png; mv $O/final_a0_door_graded.png $O/final_door_night_graded.png
free=$(df --output=avail -k / | tail -1); [ "$free" -gt 1048576 ] || { echo "DISK under 1 GB: stop"; exit 3; }
TIME=night AMBER=1 $BPY -I scenes/shoot.py -- house_exterior wide,approach,window,high,road_far $O/final_a1.png --res 1280x720 --spp 64 --nocast 2>&1 | grep -E "SHOOT (lock|build|wrote|total)|RENDER|Error|Traceback"
for c in wide approach window high road_far; do
  mv $O/final_a1_$c.png $O/final_${c}_amber1.png; mv $O/final_a1_${c}_graded.png $O/final_${c}_amber1_graded.png
done
free=$(df --output=avail -k / | tail -1); [ "$free" -gt 1048576 ] || { echo "DISK under 1 GB: stop"; exit 3; }
TIME=afternoon $BPY -I scenes/shoot.py -- house_exterior wide,door $O/final_pm.png --res 1280x720 --spp 64 --nocast 2>&1 | grep -E "SHOOT (lock|build|wrote|total)|RENDER|Error|Traceback"
mv $O/final_pm_wide.png $O/final_wide_afternoon.png; mv $O/final_pm_wide_graded.png $O/final_wide_afternoon_graded.png
mv $O/final_pm_door.png $O/final_door_afternoon.png; mv $O/final_pm_door_graded.png $O/final_door_afternoon_graded.png
ls -la $O; df -h / | tail -1
echo FINALS DONE
