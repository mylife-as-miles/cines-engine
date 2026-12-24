#!/bin/bash
# runs inside one flock hold: flock /tmp/cines_render.lock nice -n 10 bash sheet_batch.sh <listfile>
cd /home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast
S=$WORK
BPY=$S/bpyenv/bin/python
OUTD=$S/beyond/cast_sheet/renders
while read -r cid pose look shots; do
  [ -z "$cid" ] && continue
  echo "== $cid $pose $look $shots $(date +%T)"
  $BPY -I sheet.py -- $cid $pose $look $OUTD $shots 2>&1 | grep -E "RENDERED|LENS|Error|Traceback|line [0-9]+" 
done < "$1"
echo "== done $(date +%T)"
