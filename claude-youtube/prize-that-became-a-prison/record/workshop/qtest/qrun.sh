#!/bin/bash
# local dry run of render_queue.py, one Blender process at a time: worker 0 with frame 3 of M8 already claimed
# (as if a second worker held it), then worker 1 picks up what is left (the claimed frame stays skipped until the
# claim is cleared, as run_gpu.sh does at start)
cd "$(dirname "$0")"
S=$WORK
mkdir -p frames/M8/.claim/0003
$S/bpyenv/bin/python -I render_queue.py -- --worker 0 --device CPU --res 128x72 --samples 1 > w0.log 2>&1
rm -rf frames/M8/.claim/0003
$S/bpyenv/bin/python -I render_queue.py -- --worker 1 --device CPU --res 128x72 --samples 1 > w1.log 2>&1
grep -h "QUEUE\|FRAME\|rror" w0.log w1.log
ls frames/M8 frames/M5
