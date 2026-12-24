#!/bin/bash
# bash t.sh CAM [WIDTH] [SPP] : one small test of a ship camera
S=$WORK
bash $S/gate.sh $S/bpyenv/bin/python -I $S/ship/chk.py $1 ${2:-640} ${3:-24} > $S/ship/t_$1.log 2>&1
grep -vE "^(Fra|Saved|Time)|^$" $S/ship/t_$1.log | tail -${4:-6} | cut -c1-330
