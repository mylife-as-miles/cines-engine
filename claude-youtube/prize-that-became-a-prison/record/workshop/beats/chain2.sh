#!/usr/bin/env bash
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
L=/tmp/cines_render.lock
time flock $L env NOLOCK=1 scenes/anim_beats/preview.sh B6_tote > out/anim_beats/logs/preview_B6.log 2>&1; echo "B6 done $?"
time flock $L env NOLOCK=1 LAST=140 scenes/anim_beats/preview.sh B5_overhead > out/anim_beats/logs/preview_B5_overhead.log 2>&1; echo "B5o done $?"
time flock $L env NOLOCK=1 scenes/anim_beats/preview.sh B5_curtain > out/anim_beats/logs/preview_B5_curtain.log 2>&1; echo "B5c done $?"
time flock $L env NOLOCK=1 BLEND=out/ab_hk/blend/AB_HK.blend SPEC=21-116:4 SPP=5 LAST=116 scenes/anim_beats/preview.sh B4_hk_rain > out/anim_beats/logs/preview_B4.log 2>&1; echo "B4 done $?"
echo CHAIN2 DONE
