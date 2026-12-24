#!/bin/bash
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
$WORK/bpyenv/bin/python -I scenes/anim_tests/render.py --blend out/anim_tests/blend/A_typing.blend --out out/anim_tests/preview_frames/A2 --frames 35-82 --samples 12 --res 640x360 --fast --threads 2 --lock /tmp/cines_render.lock --lock-frames 3 > out/anim_tests/logs/preview_A2.log 2>&1
python3 scenes/anim_tests/check_frames.py out/anim_tests/preview_frames/A2 --first 35 --last 82
nice python3 scenes/anim_tests/encode.py --frames out/anim_tests/preview_frames/A2 --out out/anim_tests/preview_A.mp4 --first 35 --last 82 --crf 18 --threads 2
echo CHAIN4 DONE
