#!/bin/bash
cd $WORK/bsmt
s=$1; l=$2; shift 2; nice -n 10 ../bpyenv/bin/python $s.py "$@" > $l.log 2>&1; echo "exit $?" >> $l.log
