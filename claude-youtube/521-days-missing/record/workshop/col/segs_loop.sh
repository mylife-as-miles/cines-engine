#!/bin/bash
# keeps the finished pieces of the film (out/film/segs) up to date while shots are filmed; stop: touch $S/col/stop_segs
S=$WORK; cd /home/user/cines-engine/claude-youtube/521-days-missing; echo ${SEGW:--7} > /proc/self/autogroup; export NUMBA_NUM_THREADS=1
while [ ! -e $S/col/stop_segs ]; do
  [ "$(df --output=avail -m /home/user | tail -1)" -ge 900 ] || { echo "STOP: little disk"; exit 3; }
  $S/gfxenv/bin/python tools/segments.py fill --jobs 2 2>&1 | tail -3 | cut -c1-400; date -u +%H:%M:%S; sleep 60
done
