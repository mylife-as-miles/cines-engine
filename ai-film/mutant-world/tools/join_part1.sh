#!/bin/bash
# Join part 1 (take A then take B, both upscaled to 1920x1080) into the 1:30, timed on ones and twos at 24 fps, with the
# local soundtrack, in two versions from one pass: subtitled (English, burnt in) and clean, plus the .srt.
# Usage: join_part1.sh A_1080.mp4 B_1080.mp4 MIX.wav OUTDIR
set -euo pipefail
A=$1; B=$2; MIX=$3; OUT=$4
HERE=$(cd "$(dirname "$0")" && pwd)
PY=${PY:-python3}
mkdir -p "$OUT"
FILTER=$($PY -I "$HERE/subtitles.py" "$OUT/subs" 2 | $PY -I -c 'import json,sys; print(json.load(sys.stdin)["filter"])')
ENC=(-c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -movflags +faststart)
$PY -I "$HERE/on_twos.py" "$A" "$B" --size 1920x1080 --out - --timing "$OUT/MW_part1_timing.tsv" |
ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 24 -i - -i "$MIX" \
  -i "$OUT/subs/sub_1.png" -i "$OUT/subs/sub_2.png" \
  -filter_complex "[0:v]split[clean_raw][sub_in];${FILTER};[clean_raw]format=yuv420p[clean];[subbed]format=yuv420p[subout]" \
  -map "[subout]" -map 1:a "${ENC[@]}" "$OUT/MW_part1_subtitled.mp4" \
  -map "[clean]" -map 1:a "${ENC[@]}" "$OUT/MW_part1_clean.mp4"
cp "$OUT/subs/part1_en.srt" "$OUT/MW_part1_en.srt"
echo "wrote $OUT/MW_part1_subtitled.mp4, MW_part1_clean.mp4, MW_part1_en.srt"
