#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work out upload
if ! test -f upload/414109.mp4
then
 printf '%s\n' 'Place the original file 414109.mp4 inside upload first.' >&2
 exit 1
fi
ffmpeg -nostdin -y -v error -i upload/414109.mp4 -map 0:v:0 -fps_mode passthrough -pix_fmt yuv420p -f rawvideo work/src.yuv
test "$(stat -c%s work/src.yuv)" = 4459622400 || { printf '%s\n' 'The source is not the expected 3226-frame 1280 by 720 cut.' >&2; exit 1; }
bash build
./edit
cp work/n0.csv work/master.csv
bash release
python3 logbook.py
if [[ ${1:-} == "--review" ]]
then
 python3 review.py
 g++ -O3 selections.cpp -o selections
 bash compare -c:v libx264 -threads 6 -preset fast -crf 16 -tune animation -pix_fmt yuv420p -movflags +faststart -metadata title='FOOTHOLD   /   Before and after, one-third speed' -progress work/check.log out/Foothold_Frame_Review.mp4
fi
