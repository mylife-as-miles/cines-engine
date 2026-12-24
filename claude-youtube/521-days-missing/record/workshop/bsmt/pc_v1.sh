#!/bin/bash
cd $WORK/bsmt
rm -f v1.done; nice -n 10 ../bpyenv/bin/python $1.py > $1.log 2>&1; echo "exit $?" >> $1.log
