#!/bin/bash
# yt.sh tag cam W spp [key=value...] : one gated test of the dev stage, graded; log in $S/y/<tag>.log
. $WORK/lt2/env.sh
t=$1; cam=$2; W=$3; spp=$4; shift 4
cd $S/y; rm -f $t.png ${t}_g.png
( $GATE nice -n 2 timeout 900 $BPY $S/ytest.py $cam $S/y/$t.png $W $spp "$@"; echo "EXIT $?" ) > $t.log 2>&1
[ -f $t.png ] && python3 $S/ygrade.py $t.png >> $t.log 2>&1
echo DONE >> $t.log
grep "Error\|Traceback\|^  File\|YTEST\|BUILD\|EXIT\|mean\|LAPSE" $t.log | tail -30
