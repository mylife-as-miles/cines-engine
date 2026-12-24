#!/bin/bash
# shots_line.sh id,id,...   film shots at full size, one after another, behind the room pictures; a shot that is up to date is skipped
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK
export NODE_PATH=$(npm root -g) NUMBA_NUM_THREADS=2; echo ${PRI:-4} > /proc/self/autogroup
for i in ${1//,/ }; do [ "$(df --output=avail -m /home/user | tail -1)" -ge 2400 ] || { echo "STOP: little disk"; exit 3; }
  $S/gfxenv/bin/python tools/assemble.py render --cut design/edit/cut_v2.json --only $i --jobs 1 2>&1 | grep -E "FAILED|Error|Traceback| f\)" | cut -c1-300 | sed "s/^/$(date +%H:%M) /"; done; echo "SHOTS END $(date +%H:%M)"
