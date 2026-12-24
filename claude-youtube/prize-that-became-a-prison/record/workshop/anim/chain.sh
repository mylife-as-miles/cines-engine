#!/bin/bash
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
until grep -q "RENDER done\|Error\|Traceback" out/anim_tests/logs/preview_B.log; do sleep 30; done
python3 scenes/anim_tests/check_frames.py out/anim_tests/preview_frames/B
python3 scenes/anim_tests/encode.py --frames out/anim_tests/preview_frames/B --out out/anim_tests/preview_B.mp4 --first 1 --last 116 --crf 18
$WORK/bpyenv/bin/python -I scenes/anim_tests/render.py --blend out/anim_tests/blend/B_walk.blend --out out/anim_tests/clay --prefix B_walk_clay_ --frames 58 --samples 16 --res 640x360 --clay --lock /tmp/cines_render.lock 2>&1 | grep FRAME
$WORK/bpyenv/bin/python -I scenes/anim_tests/render.py --blend out/anim_tests/blend/A_typing.blend --out out/anim_tests/preview_frames/A --samples 12 --res 640x360 --fast --lock /tmp/cines_render.lock >> out/anim_tests/logs/preview_A.log 2>&1
python3 scenes/anim_tests/check_frames.py out/anim_tests/preview_frames/A
python3 scenes/anim_tests/encode.py --frames out/anim_tests/preview_frames/A --out out/anim_tests/preview_A.mp4 --first 1 --last 116 --crf 18
echo CHAIN DONE
