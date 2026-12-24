#!/bin/bash
# waits for my running tests, then runs the given tests one after another through the gate: name|stage|cam|res|spp
S=$WORK
cd /home/user/cines-engine/claude-youtube/521-days-missing
exec 9>$S/ns/chain.lock; flock 9
for t in "$@"; do IFS='|' read -r n st cam res spp only <<<"$t"
  while pgrep -f "ns/t.py -- " >/dev/null; do sleep 2; done
  LAYERS_DIR=$S/ns ONLY=$only bash $S/gate.sh timeout 1500 $S/bpyenv/bin/python -I $S/ns/t.py -- $st $cam $S/ns/$n.png --res $res --spp $spp > $S/ns/$n.log 2>&1
done
