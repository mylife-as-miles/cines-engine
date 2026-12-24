#!/usr/bin/env bash
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
L=/tmp/cines_render.lock
time flock $L env NOLOCK=1 BLEND=out/ab_hk/blend/AB_HK.blend SPEC=3-116:4 SPP=5 LAST=116 scenes/anim_beats/preview.sh B4_hk_rain > out/anim_beats/logs/preview_B4b.log 2>&1; echo "B4b done $?"
time flock $L env NOLOCK=1 SPEC=1,64,127 scenes/anim_beats/preview.sh B5_belt > out/anim_beats/logs/preview_B5_belt.log 2>&1; echo "B5belt done $?"
echo CHAIN3 DONE
