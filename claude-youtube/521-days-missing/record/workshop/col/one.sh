#!/bin/bash
# rebuild the edit list, then film the given shots at once: one.sh ID ID ...
echo -12 > /proc/self/autogroup
cd /home/user/cines-engine/claude-youtube/521-days-missing
S=$WORK
export NODE_PATH=$(npm root -g) NUMBA_NUM_THREADS=3
$S/gfxenv/bin/python tools/make_cut.py --plan design/shotplan_v2.json --overrides design/edit/overrides_v2.json --out design/edit/cut_v2.json --slates 2>&1 | tail -4
$S/gfxenv/bin/python tools/assemble.py time --cut design/edit/cut_v2.json 2>&1 | tail -4
for i in "$@"; do
  f=""; case $i in *!) f="--force"; i=${i%!};; esac
  $S/gfxenv/bin/python tools/assemble.py render --cut design/edit/cut_v2.json --only $i --jobs 1 $f 2>&1 | tail -1
done
date -u +%H:%M:%S
