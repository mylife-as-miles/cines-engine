#!/usr/bin/env bash
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
set -x
time scenes/anim_beats/preview.sh B6_tote > out/anim_beats/logs/preview_B6.log 2>&1
time LAST=140 scenes/anim_beats/preview.sh B5_overhead > out/anim_beats/logs/preview_B5_overhead.log 2>&1
time scenes/anim_beats/preview.sh B5_curtain > out/anim_beats/logs/preview_B5_curtain.log 2>&1
echo CHAIN1 DONE
