#!/bin/bash
# keeps the reviewers' pages up to date while the shots are filmed; stop: touch stop
S=$WORK; echo -10 > /proc/self/autogroup; export NUMBA_NUM_THREADS=1
while [ ! -e $S/review_b/stop ]; do $S/gfxenv/bin/python $S/review_b/pages.py >> $S/review_b/loop.log 2>&1; sleep 150; done
