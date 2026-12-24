#!/bin/bash
# usage: check_take.sh URL OUT.mp4  -> probe, cut list, a frame every 0.5 s, loudness
set -e
SP=/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad
curl -sS -o "$2" "$1"
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,nb_frames,duration -of compact "$2"
python3 $SP/tools/cuts.py "$2" 2>/dev/null | tail -15 || true
d=$(dirname "$2"); b=$(basename "$2" .mp4); mkdir -p $SP/$b
ffmpeg -v error -y -i "$2" -vf "fps=2,scale=588:252,tile=4x5" -frames:v 1 $SP/$b/sheet.jpg
ffmpeg -v error -i "$2" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 || true
~/leonxlnx/earshot/.venv/bin/earshot measure "$2" 2>/dev/null | head -20 || true
