#!/usr/bin/env bash
# Owner J (V01, chapter 27 "Teach Claude a style from a video"): the stills its sequence shows, into out/media/j/ (git-ignored).
# Run from anywhere:  bash tools/media/j.sh
# Only Osita's own film, drawn by its own code on origin/main: one frame of Seven Days of No rendered here from the video's own
# engine and kits (its tools/frame.js), at full colour and as its ink lines alone (the same frame, its fills taken out with
# ImageMagick, for "redrawn from code, layer by layer").
# NOT used, on purpose: the reference video (never in the repository), the twelve reference stills and their contact sheet
# (design/refs/: they carry Google generative-AI credentials), any frame of another film, any StillsLab or FrameThrower frame.
# The archive below leaves design/refs out, so nothing of them can reach the render. The chapter draws the contact sheet as
# blank frames with the times contact_sheet.py prints, and the measurements as numbers (written into film/seq/V01_style.js).
# Nothing here generates anything with a model or calls a paid service: a headless browser draws the canvas, ImageMagick
# converts. Needs git (origin/main fetched), node with playwright and its Chromium, ImageMagick.
set -euo pipefail
cd "$(dirname "$0")/../.."
R=../..                                                  # the repository root, from the production folder
mkdir -p out/media/j; O=$(cd out/media/j && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
export NODE_PATH=${NODE_PATH:-/usr/local/lib/node_modules_global}
Y=claude-youtube

# ---- Seven Days of No's code from git, without the reference stills, the music and the effects
git -C "$R" archive origin/main "$Y/seven-days-of-no" | tar -x -C "$T" --exclude='*/design/refs/*' --exclude='*/audio/score/*.mp3' --exclude='*/audio/sfx/*'
D7="$T/$Y/seven-days-of-no"

# ---- C27_08 and C27_09: the look rebuilt in code. Q06 (Friday, the stranger), on "photo": the hero in the teal hoodie and the
# laughing stranger on the orange street (the video's own tools/frame.js: ALL w:<word>[+offset]; 1920x1080)
(cd "$D7" && nice -n 10 node tools/frame.js ALL w:photo "$T/photo.png" > /dev/null)
convert "$T/photo.png" -resize 1280x -quality 92 "$O/j_7d_photo.jpg"
# the same frame, its ink alone: the outlines (#1c1c1c) kept black, every fill turned to paper white
convert "$T/photo.png" -colorspace gray -level 18%,30% -resize 1280x -quality 92 "$O/j_7d_photo_ink.jpg"

# ---- the hoodie's colour, read back from that frame (the kit's palette line says hoodie: '#3A8594'): a check, printed only
echo "hoodie pixel at (690, 600): $(convert "$T/photo.png" -format '%[hex:u.p{690,600}]' info:)"

ls -la "$O"

# (not media) The numbers and lines the sequence draws, as read on 4 December 2026:
#   the sheet's sixteen time labels, as contact_sheet.py prints them for a 45.0 s video, --n 16 (d * (i + 0.5) / n):
#     python3 -c "d=45.0;n=16;print(' '.join(f'{int(t//60)}:{t%60:05.2f}' for t in [d*(i+.5)/n for i in range(n)]))"
#   the script itself: git show origin/main:.claude/skills/cines-engine/scripts/contact_sheet.py
#   the kit's lines (31, 35, 620): git show origin/main:claude-youtube/seven-days-of-no/kit/pov.js | sed -n '31p;35p;620p'
#   the two references' numbers (unnamed on screen), lines 9, 10, 20, 21:
#     git show origin/ccr-1ecbd2a4-3qp65v:claude-youtube/prize-that-became-a-prison/design/REFERENCES.md
#   the study's three claims and their frames: git show origin/ccr-a1ca9fd6-0m96vq:ai-film/my-name-is-oren/design/STYLE_STUDY_environments.md
#   lesson 72: git show origin/ccr-a1ca9fd6-0m96vq:ai-film/my-name-is-oren/LESSONS.md | sed -n 81p
#   the handbook's rule ("Grammar, not content"): git show origin/main:.claude/skills/cines-engine/references/research.md | sed -n 46p
