#!/bin/bash
cd /home/user/cines-engine/claude-youtube/521-days-missing
export GFX_PY=$WORK/gfxenv/bin/python NODE_PATH=$(npm root -g)
n=0
while read -r ids; do
  n=$((n+1))
  free=$(df --output=avail -k / | tail -1)
  if [ "$free" -lt 3145728 ]; then echo "STOP: disk under 3 GB"; exit 3; fi
  echo "batch $n $(date +%T)"
  flock /tmp/cines_render.lock nice -n 10 $GFX_PY tools/assemble.py render --cut design/edit/cut_v2.json --only "$ids" --jobs 1 || echo "batch $n failed"
done < $WORK/batches.txt
echo "ALL DONE $(date +%T)"
