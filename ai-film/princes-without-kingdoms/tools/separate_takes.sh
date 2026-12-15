#!/usr/bin/env bash
# Split each take's sound into voices and room with Demucs (htdemucs_ft, two stems) into out/stems/<TAKE>_44k/{vocals,no_vocals}.wav.
# Free and local; needs a Python with demucs (the earshot venv has it).
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-/root/leonxlnx/earshot/.venv/bin/python}
T=out/stems/tmp; mkdir -p $T
for k in KW1_1080 KW2 KO1 SO1 AE1; do ffmpeg -v error -y -i out/takes/$k.mp4 -vn -ac 2 -ar 44100 $T/${k}_44k.wav; done
$PY -m demucs --two-stems=vocals -n htdemucs_ft -o $T $T/*_44k.wav
mv $T/htdemucs_ft/* out/stems/ && rm -rf $T
