#!/usr/bin/env bash
# Team member A's media for C00-C04 (cold open, hook, overview, the engine, the recipe): stills and sheets from the
# films and from origin/main, into out/media/a/ (git-ignored). Run from anywhere: bash tools/media/a.sh
# Needs ffmpeg, ImageMagick convert, python3, and git (origin/main fetched).
set -euo pipefail
cd "$(dirname "$0")/../.."
O=out/media/a; mkdir -p "$O"
DW=../../ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4
WOH=../../ai-film/the-weight-of-heaven/out/review/film_v32a_full.mp4
TK=../../ai-film/the-weight-of-heaven/out/takes
# one frame of a video at time t, scaled to width w: still SRC T OUT W
still() { ffmpeg -v error -y -ss "$2" -i "$1" -frames:v 1 -vf "scale=$4:-2:flags=lanczos" -q:v 3 "$O/$3"; }

# C00 cold open: the first frame of each clip (drawn under the real video, so a strip shows what plays there)
still "$WOH" 5.60 c00_cathedral.jpg 1920      # the cathedral and the bell (WoH cut v32, 0:05.6)
still "$DW" 82.70 c00_finger.jpg 1920         # Stan, just before the finger (D-Word final v4, 1:22.7)
still "$WOH" 289.20 c00_fleet.jpg 1920        # the fleet over the plain (WoH 4:49.2)
still "$DW" 263.33 c00_depress.jpg 1920       # Karen, "Jesus Christ. That's depressing." (4:23.3)
still "$DW" 439.35 c00_dontknow.jpg 1920      # Stan's close-up, "I don't know." (7:19.35)

# C01 hook
still "$TK/Q05_t1.mp4" 6.20 c01_council_a.jpg 1380   # the council take (picture only): the elder, first frame played
still "$TK/Q05_t1.mp4" 7.80 c01_council.jpg 1380     # the frame the pause settles on
still "$DW" 446.0 c01_stan_typing.jpg 1920           # the last hold, Stan typing (7:26)
still "$DW" 58.0 c01_dw_058.jpg 1280                 # Stan's first line at his corner (0:58), on the laptop
# the poster art, at poster size: the cathedral cropped to 16:9 round its bell; the D-Word title art as it is
convert ../../ai-film/the-weight-of-heaven/refs/ENV_E01_cathedral.jpg -gravity center -crop 2496x1404+0+0 +repage -resize 1280x720 -quality 90 "$O/c01_poster_woh.jpg"
convert ../../ai-film/d-word/refs/X01_title-art.png -resize 1280x720 -quality 90 "$O/c01_poster_dw.jpg"
# "eyes": a real contact sheet of the D-Word, made with the skill's own script (12 frames, evenly spaced, 4 columns)
python3 ../../.claude/skills/cines-engine/scripts/contact_sheet.py "$DW" "$O/c01_dw_sheet.jpg" --n 12 --cols 4 --width 480
# a real waveform of the frame shown on the laptop (0:56-1:00, Stan's first line): 160 peak values, for the flat waveform
ffmpeg -v error -ss 56 -i "$DW" -t 4 -ac 1 -ar 8000 -f s16le - | python3 -c "
import sys, array
a = array.array('h'); a.frombytes(sys.stdin.buffer.read()); n = len(a) // 160
print(','.join(str(round(max(abs(v) for v in a[i*n:(i+1)*n]) / 32768, 3)) for i in range(160)))" > "$O/c01_wave.txt"

# C03 the engine: from origin/main (the merged films)
git show origin/main:claude-film/one-too-many/frames/S01_cast.jpg > "$O/c03_otm_cast_full.jpg"
convert "$O/c03_otm_cast_full.jpg" -resize 1280x -quality 88 "$O/c03_otm_cast.jpg"; rm "$O/c03_otm_cast_full.jpg"
for p in seven-days-of-no firstborn youve-changed i-told-one-person; do
  git show "origin/main:claude-youtube/$p/thumbs/thumb_a.jpg" | convert - -resize 640x -quality 88 "$O/c03_thumb_$p.jpg"
done
git show origin/main:claude-film/long-distance/frames/THUMB_youtube_a.jpg | convert - -resize 640x -quality 88 "$O/c03_thumb_long-distance.jpg"

# C04 the recipe: the Autopilot look board (origin/main)
git show origin/main:claude-film/autopilot/frames/BOARD_looks.jpg | convert - -resize 1600x -quality 88 "$O/c04_autopilot_looks.jpg"
ls -la "$O"
