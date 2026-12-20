#!/bin/bash
# Join the film so far: part 1 (takes A and B) then part 2 take A2, from the takes as Kling made them (the author rejected
# the AI upscale: "Remove the upscaler it's messing up"; on_twos.py only resizes to 1920x1080 by Lanczos), timed on ones and twos at
# 24 fps in one pass (so part 1 is timed exactly as in join_part1.sh, bar its last few frames, which now see the cut
# into A2), with the takes' own sound and the quiet wind (build_mix.py original_wind_film), in two versions from one
# pass: subtitled (English, burnt in) and clean, plus the .srt.
# A2 gets the author's free fixes (below).
# Usage: join_film.sh TAKE_A.mp4 TAKE_B.mp4 TAKE_A2.mp4 FILM.wav OUTDIR
set -euo pipefail
A=$1; B=$2; A2=$3; WAV=$4; OUT=$5
HERE=$(cd "$(dirname "$0")" && pwd)
PY=${PY:-python3}
mkdir -p "$OUT"
SUBS=$($PY -I "$HERE/subtitles.py" "$OUT/subs" 2 --film)
FILTER=$(printf '%s' "$SUBS" | $PY -I -c 'import json,sys; print(json.load(sys.stdin)["filter"])')
NSUB=$(printf '%s' "$SUBS" | $PY -I -c 'import json,sys; print(len(json.load(sys.stdin)["lines"]))')
PNGS=()
for i in $(seq 1 "$NSUB"); do PNGS+=(-i "$OUT/subs/sub_$i.png"); done
# The author's free fixes to A2 (20 December, "Yes, do both free fixes"), in A2's own frame numbers:
# - each impact flash cut to the one monochrome frame A2's prompt asked for, at the middle of Kling's three, with the
#   contact held before it and the colour recoil after it: 325 holds the contact 324, 326 (black on white, shot 07)
#   stays, 327 shows the recoil 328; 918 holds the contact 917, 919 shows 918 (white on black, shot 14), 920 shows 921;
# - the frame before the double Gaku (484) held over 485-488, where two solid Gakus stand by the tram, and 489, where
#   the second still shows through.
FIX=(--swap 3:325=324 --swap 3:327=328 --swap 3:918=917 --swap 3:919=918 --swap 3:920=921 --swap 3:485-489=484)
ENC=(-c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -movflags +faststart)
$PY -I "$HERE/on_twos.py" "$A" "$B" "$A2" "${FIX[@]}" --size 1920x1080 --out - --timing "$OUT/MW_film_timing.tsv" |
ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 24 -i - -i "$WAV" "${PNGS[@]}" \
  -filter_complex "[0:v]split[clean_raw][sub_in];${FILTER};[clean_raw]format=yuv420p[clean];[subbed]format=yuv420p[subout]" \
  -map "[subout]" -map 1:a "${ENC[@]}" "$OUT/MW_part1_part2A_subtitled.mp4" \
  -map "[clean]" -map 1:a "${ENC[@]}" "$OUT/MW_part1_part2A_clean.mp4"
cp "$OUT/subs/MW_film_en.srt" "$OUT/MW_part1_part2A_en.srt"
echo "wrote $OUT/MW_part1_part2A_subtitled.mp4, MW_part1_part2A_clean.mp4, MW_part1_part2A_en.srt"
