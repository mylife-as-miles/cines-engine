#!/bin/bash
# rebuild the edit list from plan, overrides, tones and moves (one at a time)
cd /home/user/cines-engine/claude-youtube/521-days-missing
S=$WORK
export NODE_PATH=$(npm root -g) NUMBA_NUM_THREADS=1
exec 9>/tmp/cines_relist.lock; flock 9
$S/gfxenv/bin/python tools/make_cut.py --plan design/shotplan_v2.json --overrides design/edit/overrides_v2.json --out design/edit/cut_v2.json --slates 2>&1 | tail -4
$S/gfxenv/bin/python tools/assemble.py time --cut design/edit/cut_v2.json 2>&1 | tail -4
