#!/usr/bin/env bash
# Team member F's media (G01, "A game trailer in code"): frames, the kit's sheet and two silent clips of Crownfall's opening
# film, all rendered here from its own code in git (origin/main, plus one frame of the cut the game ships, commit
# e0b131f4); the House Ealdholt opening's title layer (its tools/title.html needs no game file); and waveform pictures of
# committed takes and sounds (pictures of the sound's shape: none of that audio is ever played in this video).
# Run from anywhere:  bash tools/media/f.sh      Everything lands in out/media/f/ (git-ignored).
# Nothing here generates anything with a model or calls a paid service: a headless browser draws the canvas, ffmpeg and
# ImageMagick convert. Needs git (origin/main fetched), node with playwright and its Chromium, ffmpeg, convert.
# Measured here (4 cores, no graphics card), 4 December 2026: the whole script 68 s; of that the two clips 30 s
#   title, 4 s (96 frames, 2 workers): 8 s        First-Born, 6 s (144 frames, 2 workers): 22 s
# NOT made here, on purpose: any frame of the opening film's Scene 2 on main (it carries the author's painted world map),
# the map traced from the author's map (tools/map_demo.js: the chapter promised no map from the game), the prologue, the
# credits cards, any picture of the game's village, and any still of the House Ealdholt trailer (none exists in the
# repository, and none is re-created).
set -euo pipefail
cd "$(dirname "$0")/../.."
R=../..                                                  # the repository root, from the production folder
mkdir -p out/media/f; O=$(cd out/media/f && pwd)         # absolute: the films' own tools run from their folders
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FF="ffmpeg -hide_banner -v error -y"
t_all=$(date +%s)

# ---- the opening film's code, from git (research/06 §6.2; design/SCRIPT_C23.md note 10)
git -C "$R" archive origin/main claude-game/crownfall-intro | tar -x -C "$T"
I="$T/claude-game/crownfall-intro"

# one frame of the film at <seconds>, as a JPEG:  frame <seconds> <out.jpg>   (the film's own tools/frame.js)
frame() { (cd "$I" && node tools/frame.js "$1" "$T/frame.png" > /dev/null) && convert "$T/frame.png" -quality 92 "$O/$2"; }
frame 233.5 f_title.jpg        # the title: CROWNFALL / AETHELGARD and the tagline (C23_19)
frame 14.0  f_triptych.jpg     # Scene 1: the Hollow King in a gold triptych (C23_09)
frame 79.5  f_tapestry.jpg     # Scene 3: the tapestry, seven crowned figures in house colours, made of the kit's figures
                               # and shields (C23_13: the scene the web canvas draws)
frame 147.0 f_chess.jpg        # Scene 6: the living chess board (C23_09, 19): node tools/frame.js 147 out/a.png
frame 92.0  f_burn.jpg         # Scene 4: line L19's picture (90.7 to 93.4 s in the final timeline): a First-Born over a
                               # burning village in snow (C23_13, 15, 20)
frame 229.2 f_title_in.jpg     # the title clip's first frame as played (srcIn 1.2: CROWN building), drawn under it
frame 231.1 f_title_hold.jpg   # its last frame as played (the whole title, before the tagline): the next shot opens on it
frame 88.0  f_firstborn_in.jpg # the first frame of the First-Born clip below

# the kit's pieces (its own demo tool; C23_13), cropped to the figures, the rider, the shields and the banners that Scene 3
# is made of (the sheet's left part, a seeded coast lettered AETHELGARD, is left out so nothing on screen reads as a map)
(cd "$I" && node tools/kit_demo.js "$T/kit.png" > /dev/null) && convert "$T/kit.png" -crop 988x880+932+190 +repage -quality 92 "$O/f_kit.jpg"
# the look before the render: a contact sheet of Scene 6, sixteen frames, all drawn in code (C23_19)
(cd "$I" && node tools/strip.js 140 185 3 "$T/s6.png" 4 --scene 6 > /dev/null) && convert "$T/s6.png" -quality 90 "$O/f_s6_strip.jpg"

# ---- two clips, picture only (the film's own tools/export.js: a windowless browser draws each frame, ffmpeg joins them)
# clip <from s> <to s> <out.mp4> <crf>: rendered at the film's 1080p, 24 fps (its CRF 17 master setting, with grain), then
# re-encoded smaller for the insert
clip() { local t0; t0=$(date +%s)
  (cd "$I" && node tools/export.js "$T/clip/c.mp4" --workers 2 --from "$1" --to "$2" --no-audio > /dev/null)
  $FF -i "$T/clip/c.mp4" -an -c:v libx264 -preset medium -crf "$4" -pix_fmt yuv420p -movflags +faststart "$O/$3"
  echo "  $3: $(( $(date +%s) - t0 )) s"; }
clip 228 232 f_title.mp4 20        # the title arriving: the crown, then the letters of CROWNFALL (C23_02 plays 1.2 s on)
clip 88 94 f_firstborn.mp4 24      # Scene 4: the convoy, the shadow, the First-Born, the burning village (C23_09)

# ---- the cut the game ships (commit e0b131f4, when the folder was films/): its Scene 2 draws four roundels in code where
# main has the painted world map. One frame of it, for "the game ships the earlier cut" (C23_18; SCRIPT_C23.md note 8)
mkdir -p "$T/shipped" && git -C "$R" archive e0b131f4 films/crownfall-intro | tar -x -C "$T/shipped"
(cd "$T/shipped/films/crownfall-intro" && node tools/frame.js 41.5 "$T/shipped.png" > /dev/null) && convert "$T/shipped.png" -quality 92 "$O/f_shipped_roundels.jpg"

# ---- the House Ealdholt opening's own title layer (only its title tool and fonts are taken from git; no game file)
git -C "$R" archive origin/main claude-game/crownfall-ealdholt-opening/tools/title.mjs claude-game/crownfall-ealdholt-opening/tools/title.html \
    claude-game/crownfall-ealdholt-opening/fonts | tar -x -C "$T"
E="$T/claude-game/crownfall-ealdholt-opening"
PW=$(node -e "console.log(require.resolve('playwright/package.json'))")
# (env -u TMPDIR: this tool launches full Chromium, whose profile socket fails under a long temporary-folder path)
(cd "$E" && env -u TMPDIR PLAYWRIGHT_FROM="$PW" node tools/title.mjs --out "$T/etitle" --times 25.6,26.8,27.4,28.2 > /dev/null)
# the layer has a clear ground (the film lays it over the village's last shot); here it sits on a plain dark ground
for t in 25.6 26.8 27.4 28.2; do convert -size 1920x1080 xc:'#0E100F' "$T/etitle/title-$t.png" -composite -quality 92 "$O/f_etitle_$t.jpg"; done

# ---- waveform pictures (ink on nothing; the film tints them). wave <src> <out.png> <WxH> [ffmpeg options before -i]
wave() { local src=$1 out=$2 size=$3 pre=${4:-} m
  # shellcheck disable=SC2086
  m=$($FF -v info $pre -i "$src" -af volumedetect -f null - 2>&1 | sed -n 's/.*max_volume: \(-\?[0-9.]*\) dB.*/\1/p')
  # shellcheck disable=SC2086
  $FF $pre -i "$src" -ac 1 -af "volume=$(python3 -c "print(-1 - ($m))")dB" "$T/w.wav"      # to a -1 dBFS peak: the shape, not the level
  $FF -i "$T/w.wav" -filter_complex "showwavespic=s=$size:colors=#1c1c1c:filter=peak:scale=lin" -frames:v 1 "$O/$out"; }
# George's final takes of lines L17 to L20 (narration/final/*.mp3): L19 goes out with its neighbours (C23_14)
for l in L17 L18 L19 L20; do wave "$I/narration/final/$l.mp3" "f_wf_$l.png" 900x160; done
# the two music tracks, as shapes only (C23_16): never heard here
wave "$I/audio/cyning-slieht.mp3" f_wf_music1.png 1400x120
wave "$I/audio/la-felure-demure.mp3" f_wf_music2.png 1400x120
# the thirty-three designed effects (audio/sfx_sa/E01..E33) and the eight written in code (audio/sfx/*.wav) (C23_17, 18)
for f in "$I"/audio/sfx_sa/E*.wav; do n=$(basename "$f" .wav); wave "$f" "f_wf_${n%%_*}.png" 240x120; done
for n in pen tear crack shatter boom wind fire swell; do wave "$I/audio/sfx/$n.wav" "f_wf_code_$n.png" 300x120; done

echo "out/media/f: $(ls "$O" | wc -l) files, $(du -sh "$O" | cut -f1), in $(( $(date +%s) - t_all )) s"
