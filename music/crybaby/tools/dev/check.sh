#!/bin/bash
set -e
cd /tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/crybaby
[ "$1" = "norender" ] || /root/leonxlnx/earshot/.venv/bin/python /home/user/cines-engine/music/crybaby/tools/render.py 2>&1 | tail -4
ST=134.12
ffmpeg -y -loglevel error -ss $ST -t 30 -i /home/user/cines-engine/music/crybaby/out/crybaby.wav -ar 44100 mine.wav
echo "ref : sub -21.6 low -4.9 lowmid -2.0 mid -13.8 presence -33.1 air -48.7 top -55.4 | 961 Hz"
/root/leonxlnx/earshot/.venv/bin/earshot measure mine.wav | sed 's/.*LUFS/LUFS/'
/root/leonxlnx/earshot/.venv/bin/python cmp.py
