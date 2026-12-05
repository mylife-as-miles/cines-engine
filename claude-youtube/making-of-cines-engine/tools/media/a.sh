#!/usr/bin/env bash
# Team member A's media for C00-C04 (cold open, hook, overview, the engine, the recipe): stills and sheets from the
# films and from origin/main, into out/media/a/ (git-ignored). Run from anywhere: bash tools/media/a.sh
# (bash tools/media/a.sh c02 makes only C02's four new prints, at the end of this file.)
# Needs ffmpeg, ImageMagick convert, python3, and git (origin/main fetched); the C02 route map also needs the prize branch
# fetched and node with playwright and its Chromium.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=out/media/a; mkdir -p "$O"

# C02 what you'll get (re-voiced 4 December): one print for each newly named kind of work, landing on its word. All of it the
# author's own, drawn in code, read from git (nothing checked out, nothing generated, no paid service), and none of it a picture
# another chapter already shows (F01, Y01, M01 and V01 show other frames of the same works):
c02() {
  local R; R=$(cd ../.. && pwd); local T; T=$(mktemp -d)
  # "shorts drawn in code": One Too Many's style frame 04, the party, with the style frame's label band cropped off (1920x1038,
  # 1.85:1: the full width, so its moving type is not cut). Not frames 09-12 (violent), nothing of Autopilot (a child's death)
  # or of Long Distance (its twist)
  git -C "$R" show origin/main:claude-film/one-too-many/frames/F04_the_party.jpg | convert - -crop 1920x1038+0+42 +repage \
    -resize 1280x -quality 88 "$O/c02_shorts.jpg"
  # "a story series": You've Changed's second thumbnail (the series' four thumb_a.jpg are on screen in C03, C04 and C18)
  git -C "$R" show origin/main:claude-youtube/youve-changed/thumbs/thumb_b.jpg | convert - -resize 1280x -quality 88 "$O/c02_series.jpg"
  # "motion graphics": the studio's only use so far, the prize documentary's route map (its own page gfx/route.html, its fonts and
  # relief, on the unmerged branch), leg1 at 5 s, drawn by the handbook's renderer (scripts/canvas_render.js). Nothing else of
  # that film: it is about a real person (no name, photograph, footage or document)
  local P=claude-youtube/prize-that-became-a-prison
  git -C "$R" archive origin/main .claude/skills/cines-engine/scripts/canvas_render.js | tar -x -C "$T"
  git -C "$R" archive origin/ccr-1ecbd2a4-3qp65v "$P/gfx/route.html" "$P/design/gfx" "$P/gfx/fonts" | tar -x -C "$T"
  if [ -z "${NODE_PATH:-}" ]; then for d in /opt/node-tools/node_modules /usr/local/lib/node_modules_global; do [ -d "$d/playwright" ] && NODE_PATH=$d && break; done; fi
  export NODE_PATH; mkdir -p "$T/route"
  (cd "$T/$P" && nice -n 10 node "$T/.claude/skills/cines-engine/scripts/canvas_render.js" gfx/route.html stills "$T/route" leg1:5 > /dev/null 2>&1 || true)
  [ -f "$T/route/leg1_5.png" ] || { echo "missing route leg1_5.png" >&2; rm -rf "$T"; exit 1; }
  convert "$T/route/leg1_5.png" -resize 1280x -quality 90 "$O/c02_route.jpg"
  # "a style from a video": Seven Days of No's living room, the set its look was rebuilt into in code from the reference animatic
  # (the animatic and the twelve reference stills are never shown), and five of its flat colours, sampled at points (x,y) of the
  # 1920x1080 frame: the lamp shade, a cushion, the sofa, a leaf, the plant pot. C02 draws them as the palette beside the print
  # (copied into film/seq/C02_overview.js as SWATCHES; read 4 December 2026: FFE293 DA9855 A9684C 5F7357 8085A7)
  git -C "$R" show origin/main:claude-youtube/seven-days-of-no/frames/SET_living.png > "$T/living.png"
  convert "$T/living.png" -resize 1280x -quality 88 "$O/c02_look.jpg"
  echo "c02 swatches: $(for p in 120,330 380,640 660,600 1250,600 1272,796; do convert "$T/living.png" -format "%[hex:u.p{$p}] " info:; done)"
  rm -rf "$T"
}
if [ "${1:-}" = c02 ]; then c02; ls -la "$O"/c02_*; exit 0; fi
DW=../../ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4
WOH=../../ai-film/the-weight-of-heaven/out/review/film_v32a_full.mp4
TK=../../ai-film/the-weight-of-heaven/out/takes
# one frame of a video at time t, scaled to width w: still SRC T OUT W
still() { ffmpeg -v error -y -ss "$2" -i "$1" -frames:v 1 -vf "scale=$4:-2:flags=lanczos" -q:v 3 "$O/$3"; }

# C00 cold open: the first frame of each clip (drawn under the real video, so a strip shows what plays there)
still "$DW" 82.45 c00_finger.jpg 1920         # Stan, just before the finger (D-Word final v4, 1:22.45; the video opens here)
still "$WOH" 13.10 c00_bell.jpg 1920          # the cathedral: the tilt up past the raised arms to the bell (WoH cut v32, 0:13.1)
still "$DW" 263.38 c00_depress.jpg 1920       # Karen, "Jesus Christ. That's depressing." (4:23.38)
still "$WOH" 289.20 c00_fleet.jpg 1920        # the fleet over the plain (WoH 4:49.2)
still "$DW" 440.05 c00_dontknow.jpg 1920      # Stan's close-up, "I don't know." (7:20.05)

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
# THE MIX card's three lanes, from the D-Word's own mix (pasted into C01_hook.js as MIX): the dialogue bus's speech blocks
# (quarter-second RMS over -24 dBFS, gaps under 0.75 s closed, blocks under 0.25 s dropped; the bus also carries the
# intro's Lyria theme, 0:00-0:30, so speech is counted from take 1 at 0:30); the music bus as cut (the intro's theme to
# 0:30, then from K08 +26 s to K13, and from K14 +18.4 s to the end: edit/cut_final.json); the stings
# where audio/stings/placements.json lays them (take starts 30 s + 30.0417 s a take, +0.0383 s from K08)
DWD=../../ai-film/d-word
ffmpeg -v error -i "$DWD/out/cuts/parts/dlg_bus_v4.wav" -ac 1 -ar 8000 -f s16le - | python3 -c "
import sys, array, json, math
a = array.array('h'); a.frombytes(sys.stdin.buffer.read()); SR = 8000; hop = SR // 4
db = [10 * math.log10(sum(v * v for v in a[i:i + hop]) / hop / 1073741824 + 1e-12) for i in range(0, len(a) - hop, hop)]
on = [d > -24 for d in db]; spans = []; i = 0
while i < len(on):
    if on[i]:
        j = i
        while j < len(on) and on[j]: j += 1
        spans.append([i / 4, j / 4]); i = j
    else: i += 1
m = []
for s in spans:
    if m and s[0] - m[-1][1] < 0.75: m[-1][1] = s[1]
    else: m.append(s)
m = [s for s in m if s[1] - s[0] >= 0.25 and s[0] >= 30]
pl = json.load(open('$DWD/audio/stings/placements.json'))
start = {'K%02d' % k: 30.0 + (k - 1) * 30.0417 + (0.0383 if k > 7 else 0) for k in range(1, 15)}
st = [[round(start[p['take']] + p['at'], 2), round(start[p['take']] + p['at'] + p['play_s'], 2)] for p in pl]
mus = [[0, 30.0], [round(start['K08'] + 26.0, 2), round(start['K13'], 2)], [round(start['K14'] + 18.4, 2), 524.4]]
print(json.dumps({'total': 524.4, 'dialogue': [[round(x, 2), round(y, 2)] for x, y in m], 'music': mus, 'stings': st}))
" > "$O/c01_mix.json"

# C03 the engine: from origin/main (the merged films)
git show origin/main:claude-film/one-too-many/frames/S01_cast.jpg > "$O/c03_otm_cast_full.jpg"
convert "$O/c03_otm_cast_full.jpg" -resize 1280x -quality 88 "$O/c03_otm_cast.jpg"; rm "$O/c03_otm_cast_full.jpg"
for p in seven-days-of-no firstborn youve-changed i-told-one-person; do
  git show "origin/main:claude-youtube/$p/thumbs/thumb_a.jpg" | convert - -resize 640x -quality 88 "$O/c03_thumb_$p.jpg"
done
git show origin/main:claude-film/long-distance/frames/THUMB_youtube_a.jpg | convert - -resize 640x -quality 88 "$O/c03_thumb_long-distance.jpg"

# C04 the recipe: the Autopilot look board (origin/main)
# (only the first two columns, the counter and the mirror: the third column is the door, the film's hardest moment, kept off screen)
git show origin/main:claude-film/autopilot/frames/BOARD_looks.jpg | convert - -crop 1905x2160+0+0 +repage -resize 1060x -quality 88 "$O/c04_autopilot_looks.jpg"
# step 6's scrub: three of Autopilot's own frames (two looks of the counter, one of the mirror) (origin/main), the label band at the top cropped off, back to 16:9
for f in A1_counter A2_mirror B1_counter; do   # (never the door frames: the film's hardest moment stays off screen)
  git show "origin/main:claude-film/autopilot/frames/$f.jpg" | convert - -crop 1920x1020+0+60 +repage -gravity center -crop 1813x1020+0+0 +repage -resize '1280x720!' -quality 88 "$O/c04_ap_$f.jpg"
done
# C02's four new prints (the function above)
c02
ls -la "$O"
