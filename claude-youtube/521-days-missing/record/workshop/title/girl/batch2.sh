#!/bin/bash
# batch2.sh <file of lines: name|stage|cams|res|spp|nt|border|tweak python> : several of my tests on one turn at the render lock
cd /home/user/cines-engine/claude-youtube/521-days-missing
S=$WORK
echo -9 > /proc/self/autogroup
export LAYERS_TMP=$S/title/girl
exec 9>/tmp/cines_render.lock
flock 9
while IFS='|' read -r n st cam res spp nt bo tw; do
  [ -z "$n" ] && continue
  mkdir -p $S/title/girl/lay_$n
  LAYERS_DIR=$S/title/girl/lay_$n BORDER="$bo" TWEAK="$tw" $S/bpyenv/bin/python -I $S/title/girl/shoot_held.py -- $st $cam $S/title/girl/$n.png --res $res --spp $spp --noise-threshold $nt > $S/title/girl/$n.log 2>&1 9>&- < /dev/null
  echo "exit $?" >> $S/title/girl/$n.log
done < $1
