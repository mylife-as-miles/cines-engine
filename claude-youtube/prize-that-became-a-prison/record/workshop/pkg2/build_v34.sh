#!/usr/bin/env bash
# render the changed shots, mix, join animatic v3.4 (one after another)
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison || exit 1
G=$WORK/gfxenv/bin/python
L=$WORK/pkg2
$G tools/assemble.py render --cut design/edit/cut_v3_4.json --jobs 3 > $L/render_v34.log 2>&1 || { echo RENDER_FAILED; exit 1; }
$G audio/tools/mix_v3.py --cut design/edit/cut_v3_4.json > $L/mix_v34.log 2>&1 || { echo MIX_FAILED; exit 1; }
$G tools/assemble.py join --cut design/edit/cut_v3_4.json > $L/join_v34.log 2>&1 || { echo JOIN_FAILED; exit 1; }
tail -2 $L/render_v34.log; tail -1 $L/mix_v34.log; tail -2 $L/join_v34.log; echo BUILD_DONE
