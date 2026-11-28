#!/usr/bin/env bash
# Free local preview of one beat: every STEP-th frame at 640x360, low samples with the denoiser, through the shared
# render lock (one frame per hold), then a 24 fps graded MP4 holding each rendered frame, graded stills, and the
# frame checks (missing, black, pops).
# NOLOCK=1: no per-frame lock (when the whole run is already wrapped in flock /tmp/cines_render.lock).
#   scenes/anim_beats/preview.sh <beat name, e.g. B7_door> [STEP=3] [SPP=8] [FIRST=1] [LAST=128]
set -euo pipefail
cd "$(dirname "$0")/../.."
PY=${PY:-/tmp/claude-0/-home-user-cines-engine/73593c7c-6dfc-5879-82bf-97979958b8ab/scratchpad/bpyenv/bin/python}
NAME=$1
STEP=${STEP:-3}
SPP=${SPP:-8}
FIRST=${FIRST:-1}
LAST=${LAST:-128}
BLEND=${BLEND:-out/anim_beats/blend/$NAME.blend}
SPEC=${SPEC:-$FIRST-$LAST:$STEP}
OUTF=out/anim_beats/preview_frames/$NAME
"$PY" -I scenes/ab_hk/render.py --blend "$BLEND" --out "$OUTF" --frames "$SPEC" \
  --engine CYCLES --samples "$SPP" --res 640x360 --fast --simplify "${SIMPLIFY:-1}" $( [ -n "${NOLOCK:-}" ] || echo --lock /tmp/cines_render.lock )
python3 scenes/anim_beats/preview_encode.py --frames "$OUTF" --out "out/anim_beats/preview_$NAME.mp4" \
  --first "$FIRST" --last "$LAST"
