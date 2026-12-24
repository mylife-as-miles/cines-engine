#!/bin/bash
# V2 rough cut, carried on after the first script hit the background time limit:
# one hold of the shared lock re-makes and re-times the cut, renders every shot not already cached, and joins.
cd /home/user/cines-engine/claude-youtube/521-days-missing
S=$WORK
export GFX_PY=$S/gfxenv/bin/python NODE_PATH=$(npm root -g) S
[ "$(df --output=avail -k / | tail -1)" -ge 3145728 ] || { echo "STOP: disk under 3 GB"; exit 3; }
echo "waiting for the lock $(date +%T)"
flock /tmp/cines_render.lock nice -n 10 bash -c '
  diskok() { [ "$(df --output=avail -k / | tail -1)" -ge 3145728 ] || { echo "STOP: disk under 3 GB"; exit 3; }; }
  echo "got the lock $(date +%T)"
  $GFX_PY tools/make_cut.py --plan design/shotplan_v2.json --out design/edit/cut_v2.json --slates > $S/retime2.log 2>&1 || { echo "make_cut failed"; exit 4; }
  $GFX_PY tools/assemble.py time --cut design/edit/cut_v2.json >> $S/retime2.log 2>&1 || { echo "time failed"; exit 4; }
  python3 -c "
import json
e=json.load(open(\"design/edit/EDL_v2.json\"))
print(\"real\", sum(1 for s in e[\"shots\"] if \"missing\" not in s[\"source\"]), \"of\", len(e[\"shots\"]))
"
  diskok
  echo "render start $(date +%T)"
  $GFX_PY tools/assemble.py render --cut design/edit/cut_v2.json --jobs 2 > $S/render2.log 2>&1; echo "render exit $? $(date +%T)"
  grep -E "FAILED|render:|Error|Traceback" $S/render2.log | head -20
  diskok
  echo "join start $(date +%T)"
  $GFX_PY tools/assemble.py join --cut design/edit/cut_v2.json > $S/join2.log 2>&1; echo "join exit $? $(date +%T)"
  tail -3 $S/join2.log
'
echo "ALL DONE $(date +%T)"
