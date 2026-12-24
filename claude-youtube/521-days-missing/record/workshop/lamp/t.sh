#!/bin/bash
# bash t.sh CAM [WIDTH] [SPP] : one small test of a lamp camera
S=$WORK
bash $S/gate.sh $S/bpyenv/bin/python -I $S/lamp/chk.py $1 ${2:-640} ${3:-24} > $S/lamp/t_$1.log 2>&1
grep -vE "^(Fra|Saved|Time)|^$" $S/lamp/t_$1.log | tail -${4:-6} | cut -c1-330
