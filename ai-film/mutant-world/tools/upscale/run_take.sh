#!/bin/bash
# Upscale one take to 1920x1080, free, on the CPU: decode -> raw RGB pipe -> Real-ESRGAN realesr-animevideov3 x4
# (bf16, 2 threads) -> Lanczos to 1920x1080 -> x264 CRF 16, video only, the same frame count.
# Usage: run_take.sh SRC W H OUT LOG [frame-select filter prefix]
# The weights (realesr-animevideov3.pth, 2.5 MB, BSD-3-Clause, from the xinntao/Real-ESRGAN GitHub releases, v0.2.5.0)
# are not committed: put them at $WEIGHTS (default: weights/ next to this script).
# Measured on 4 CPU cores: 848x480 at 1.24 s a frame (22 min a take), 1280x720 at 2.36 s a frame (43 min).
set -o pipefail
D=$(cd "$(dirname "$0")" && pwd)
PY=${PY:-python3}
WEIGHTS=${WEIGHTS:-$D/weights/realesr-animevideov3.pth}
SRC=$1; W=$2; H=$3; OUT=$4; LOG=$5; PRE=${6:-}
ffmpeg -v error -nostdin -i "$SRC" -map 0:v:0 -an \
  -vf "${PRE}scale=in_color_matrix=bt709:in_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=rgb24" \
  -fps_mode passthrough -f rawvideo - \
| $PY -I "$D/srvgg.py" "$WEIGHTS" $W $H --bf16 --threads 2 --log "$LOG" \
| ffmpeg -v error -nostdin -y -f rawvideo -pix_fmt rgb24 -s $((W*4))x$((H*4)) -framerate 24 -i - \
  -vf "scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -x264-params threads=2 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart -an "$OUT"
