#!/bin/bash
# g.sh cid pose : grow and save, no lock
S=$WORK
cd /home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast
nice -n 15 $S/bpyenv/bin/python -I hair_test.py -- $1 $2 grow $S/hairwork/r > $S/hairwork/r/$1-$2-grow.log 2>&1; grep -v "^Fra\|blend" $S/hairwork/r/$1-$2-grow.log | tail -${3:-15}
