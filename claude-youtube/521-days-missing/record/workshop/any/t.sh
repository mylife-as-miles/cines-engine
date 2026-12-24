#!/bin/bash
# bash t.sh STAGE CAM [WIDTH] [SPP]
S=$WORK
bash $S/gate.sh $S/bpyenv/bin/python -I $S/any/any.py $1 $2 ${3:-480} ${4:-8} > $S/any/$1_$2.log 2>&1
grep -vE "^(Fra|Saved|Time)|EGL|^$|Saved:" $S/any/$1_$2.log | tail -5 | cut -c1-260
