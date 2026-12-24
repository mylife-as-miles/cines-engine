#!/bin/bash
# one batch of V2 shots under the shared lock: run_batch.sh <name> <comma-separated ids>
cd /home/user/cines-engine/claude-youtube/521-days-missing
S=$WORK
[ "$(df --output=avail -k / | tail -1)" -ge 3145728 ] || { echo "STOP: disk under 3 GB"; exit 3; }
export NODE_PATH=$(npm root -g)
echo "$1 waiting $(date +%T)"
flock /tmp/cines_render.lock nice -n 10 bash -c 'echo "got lock $(date +%T)"; exec timeout 900 '$S'/gfxenv/bin/python tools/assemble.py render --cut design/edit/cut_v2.json --only "$0" --jobs 2' "$2" > $S/batch_$1.log 2>&1
echo "$1 exit $? $(date +%T)"; grep -E "got lock|render:|FAILED|Error|Traceback" $S/batch_$1.log | head; df -h / | tail -1
