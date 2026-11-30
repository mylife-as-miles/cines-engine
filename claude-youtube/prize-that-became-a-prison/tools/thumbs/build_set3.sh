#!/bin/bash
# Thumbnails set 3 (Dawn's own photographs). Everything it writes is under out/ (git-ignored): the photos are the
# family's and are not published until they agree. Needs the BiRefNet lite model (onnx-community/BiRefNet_lite-ONNX,
# MIT) at $MODEL; the photos never leave the machine.
set -e
cd "$(dirname "$0")/../.."
MODEL=${MODEL:?path to BiRefNet_lite onnx/model.onnx}
P=archive/media/photos; O=out/thumbs/src; T=$(mktemp -d)
python3 -I tools/thumbs/cutout.py $MODEL $P/01_dawn_candid_portrait.jpg $T/01.png
python3 -I tools/thumbs/dechair.py $T/01.png $O/dawn01_cut.png
python3 -I tools/thumbs/cutout.py $MODEL $P/03_dawn_outdoor_portrait_rfa.jpg $O/dawn03_cut.png
python3 -I tools/thumbs/cutout.py $MODEL $P/04_dawn_flight_attendant_uniform.jpg $O/dawn04_cut.png
for n in 01 03 04; do python3 -I tools/thumbs/tighten.py $O/dawn${n}_cut.png $O/dawn${n}_cut.png; done
[ -f $O/m7_cell.png ] || ffmpeg -v error -y -ss 3.4 -i out/gpu_pkg2_results/mp4/M7.mp4 -frames:v 1 $O/m7_cell.png
node ../../.claude/skills/cines-engine/scripts/canvas_render.js gfx/thumb_youtube3.html stills out/thumbs3 a:0 b:0 c:0
for v in a b c; do
  ffmpeg -v error -y -i out/thumbs3/${v}_0.png -vf "scale=1280:720:flags=lanczos" -q:v 2 out/thumbs3/thumb_$v.jpg
  ffmpeg -v error -y -i out/thumbs3/${v}_0.png -vf "scale=160:90:flags=area" out/thumbs3/${v}_160.png
done
rm -rf $T
