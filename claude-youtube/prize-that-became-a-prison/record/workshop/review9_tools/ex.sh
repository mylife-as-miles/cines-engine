#!/bin/bash
# ex.sh prefix start end  -> fbf/prefix_NNNN.jpg (q 1)
R=$WORK/review9
V=/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/gfx/graphics_preview_9.mp4
cd $R
ffmpeg -v error -i $V -vf "select='between(n,$2,$3)'" -vsync 0 -frame_pts 1 -q:v 1 -qmin 1 fbf/$1_%04d.jpg
