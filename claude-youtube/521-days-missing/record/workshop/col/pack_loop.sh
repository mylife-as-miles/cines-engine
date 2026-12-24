#!/bin/bash
# pack_loop.sh: raw depth files become small ones, and pictures that share a camera share its depth (until stop_pack exists)
S=$WORK
while [ ! -e $S/col/stop_pack ]; do NUMBA_NUM_THREADS=1 $S/gfxenv/bin/python $S/col/pack.py; python3 $S/col/alias.py; sleep 40; done
