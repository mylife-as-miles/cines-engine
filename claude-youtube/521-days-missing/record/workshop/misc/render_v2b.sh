#!/bin/bash
# V2 rough cut: re-make and re-time the cut once the stages queued ahead have rendered, then render in batches and join,
# each heavy step under the shared lock.
cd /home/user/cines-engine/claude-youtube/521-days-missing
export GFX_PY=$WORK/gfxenv/bin/python NODE_PATH=$(npm root -g)
diskok() { [ "$(df --output=avail -k / | tail -1)" -ge 3145728 ] || { echo "STOP: disk under 3 GB"; exit 3; }; }
diskok
echo "waiting for the lock $(date +%T)"
flock /tmp/cines_render.lock nice -n 10 bash -c '
  $GFX_PY tools/make_cut.py --plan design/shotplan_v2.json --out design/edit/cut_v2.json --slates > $WORK/retime.log 2>&1
  $GFX_PY tools/assemble.py time --cut design/edit/cut_v2.json >> $WORK/retime.log 2>&1
  python3 -c "
import json
e=json.load(open(\"design/edit/EDL_v2.json\"))
ids=[s[\"id\"] for s in e[\"shots\"]]
open(\"$WORK/batches.txt\",\"w\").write(\"\n\".join(\",\".join(ids[i:i+16]) for i in range(0,len(ids),16))+\"\n\")
print(\"real\", sum(1 for s in e[\"shots\"] if \"missing\" not in s[\"source\"]), \"of\", len(ids))
"' || { echo "retime failed"; exit 4; }
n=0
while read -r ids; do
  n=$((n+1)); diskok
  echo "batch $n start $(date +%T)"
  flock /tmp/cines_render.lock nice -n 10 $GFX_PY tools/assemble.py render --cut design/edit/cut_v2.json --only "$ids" --jobs 1 2>&1 | grep -E "FAILED|render:|Error" ; echo "batch $n end $(date +%T)"
done < $WORK/batches.txt
diskok
echo "join start $(date +%T)"
flock /tmp/cines_render.lock nice -n 10 $GFX_PY tools/assemble.py join --cut design/edit/cut_v2.json 2>&1 | tail -3
echo "ALL DONE $(date +%T)"
