#!/bin/bash
# hold.sh tag cmdfile : takes ONE place at the gate and runs the lines of cmdfile one after another; log $S/y/<tag>.log
. $WORK/lt2/env.sh
t=$1; f=$2; cd $S/y; date > $t.log
$GATE bash -c "cd $S/y; date; . $f; date" >> $t.log 2>&1
echo ALLDONE >> $t.log
