#!/bin/bash
# second.sh: when the second line has filmed 03-01, it goes on with 02-13 and 03-08
S=$WORK
n=$(grep -c "v2-03-01:" $S/col/shots_auto.log)
while [ $(grep -c "v2-03-01:" $S/col/shots_auto.log) -le $n ]; do sleep 5; done
for p in $(pgrep -f "[s]hots_b.sh v2-03-07"); do kill $p; done
PRI=-6 exec bash $S/col/shots_b.sh v2-02-13 v2-03-08 >> $S/col/shots_auto.log 2>&1
