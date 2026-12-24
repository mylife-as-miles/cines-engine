#!/bin/bash
# raw.sh tag cam W spp [key=value...]: a test without the gate, for use inside hold.sh
. $WORK/lt2/env.sh
t=$1; cam=$2; W=$3; spp=$4; shift 4; cd $S/y; rm -f $t.png ${t}_g.png
timeout 900 $BPY $S/ytest.py $cam $S/y/$t.png $W $spp "$@" 2>&1 | grep -v "^Fra\|^$" | grep "Error\|Traceback\|^  File\|YTEST\|BUILD\|LAPSE\|NOTE\|line"
[ -f $t.png ] && python3 $S/ygrade.py $t.png
