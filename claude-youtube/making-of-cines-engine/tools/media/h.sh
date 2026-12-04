#!/usr/bin/env bash
# Owner H (Y01, chapter 25 "A narrated story series"): the stills its sequence shows, into out/media/h/ (git-ignored).
# Run from anywhere:  bash tools/media/h.sh
# Everything is Osita's own series, drawn in code on origin/main: frames rendered here from each video's own engine (its
# tools/frame.js), the first style frame drawn twice (by the first video's kit and by the fourth's) for the pixel check,
# two committed style frames, three committed thumbnails, and two waveform pictures of the first video's recorded narration
# (the shape of the sound only: the recording is never played in this video, and nothing says whose voice it is).
# NOT used, on purpose: the Seven Days of No reference stills and their contact sheet (design/refs/, and the copies in the
# later folders): they carry Google generative-AI credentials, so the archive below leaves them out and the chapter shows the
# frosted "not shown" card instead. The four thumb_a.jpg files are already on screen in chapters 3, 4 and 18, so the four
# videos are shown here by frames of their own. Nothing here generates anything with a model or calls a paid service: a
# headless browser draws each canvas, ffmpeg and ImageMagick convert. Needs git (origin/main fetched), node with playwright and
# its Chromium, ffmpeg, convert, compare.
set -euo pipefail
cd "$(dirname "$0")/../.."
R=../..                                                  # the repository root, from the production folder
mkdir -p out/media/h; O=$(cd out/media/h && pwd)         # absolute: the videos' own tools run from their folders
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FF="ffmpeg -hide_banner -v error -y"
export NODE_PATH=${NODE_PATH:-/usr/local/lib/node_modules_global}
Y=claude-youtube

# ---- the four videos' code from git, without the reference stills, the music and the effects
for p in seven-days-of-no firstborn youve-changed i-told-one-person; do
  git -C "$R" archive origin/main "$Y/$p" | tar -x -C "$T" --exclude='*/design/refs/*' --exclude='*/design/refs_seven_days/*' \
    --exclude='*/audio/score/*.mp3' --exclude='*/audio/sfx/*'
done
D7="$T/$Y/seven-days-of-no"; DF="$T/$Y/firstborn"; DY="$T/$Y/youve-changed"; DI="$T/$Y/i-told-one-person"

# one frame of a video at a word of its own narration (its tools/frame.js: w:<word>[#n][+offset]), as a 960 px JPEG
frame() { (cd "$1" && nice -n 10 node tools/frame.js ALL "$2" "$T/f.png" > /dev/null) && convert "$T/f.png" -resize "${4:-960}x" -quality 90 "$O/$3"; }
# C25_02: the four videos, one frame each (the grid; also the labels of the engine and kit shots)
frame "$D7" w:you_prepared+0.8 h_7d_war.jpg       # Seven Days of No, Q02: "You prepared for war" (pot helmet, frying-pan shield)
convert "$T/f.png" -quality 90 "$O/h_7d_war_full.jpg"   # and at full size: C25_12 opens on it, full frame
frame "$DF" w:promoted+0.9     h_fb_promoted.jpg  # Firstborn, Q03: at six, the gold PROMOTED star lands on his chest
frame "$DY" w:offline+0.3      h_yc_offline.jpg   # You've Changed, Q06: the ATM flips to OUT OF SERVICE, the family queue slumps
frame "$DI" w:tracking#3+2.0   h_it_tracking.jpg  # I Told One Person, Q04: tracking update #3, DEPARTED (the running gag)
# C25_06: the shot that hangs on W('Monday') in the first video (Q02's day card, "card: W('Monday')")
frame "$D7" w:Monday+0.6       h_7d_monday.jpg

# ---- C25_03 to C25_06: the first video's recorded narration as pictures of its shape (ink on nothing, peak at -1 dBFS)
# the whole take as recorded (voice_2.mp3, 222.6 s; the slate cut came later, at 108.2 s, after these words), and the 3.6 s
# from 24.0 s that hold "Monday, five-thirty. Your boss walks over" (its audio/vo/words.json: Monday 24.28, walks 26.72)
wave() { local m; m=$($FF -v info $3 -i "$1" -af volumedetect -f null - 2>&1 | sed -n 's/.*max_volume: \(-\?[0-9.]*\) dB.*/\1/p')
  # shellcheck disable=SC2086
  $FF $3 -i "$1" -ac 1 -af "volume=$(python3 -c "print(-1 - ($m))")dB" "$T/w.wav"
  $FF -i "$T/w.wav" -filter_complex "showwavespic=s=$4:colors=#1c1c1c:filter=peak" -frames:v 1 "$O/$2"; }
wave "$D7/audio/vo/voice_2.mp3" h_wf_7d_full.png "" 1600x220
wave "$D7/audio/vo/voice_2.mp3" h_wf_7d_monday.png "-ss 24.0 -t 3.6" 1600x220

# ---- C25_07 and C25_14: two of the first video's three style frames, drawn from its kits before any sequence (committed)
git -C "$R" show "origin/main:$Y/seven-days-of-no/frames/SF2_living.png" | convert - -resize 960x -quality 90 "$O/h_sf2_living.jpg"
git -C "$R" show "origin/main:$Y/seven-days-of-no/frames/SF3_street.png" | convert - -resize 960x -quality 90 "$O/h_sf3_street.jpg"

# ---- C25_10: the pixel check, done here. The first style frame (src/SF1_office.html) drawn by the first video's own kit, then
# by the fourth video's kit (I Told One Person's kit/ copied over it), and compared colour by colour.
# Measured 4 December 2026: 0 pixels differ (of 2,073,600), and the first drawing equals the committed frames/SF1_office.png.
# (The same check on other sheets finds changes: Seven Days' SHEET_cast 7,019 px, Firstborn's SHEET_family 5,319 px, You've
# Changed's SHEET_cameos 6,249 px, the asker's phone hand among them. The chapter shows only the frame it measured.)
(cd "$D7" && nice -n 10 node tools/shoot.js src/SF1_office.html "$T/sf1_kit1.png" 1920 1080 > /dev/null)
mkdir -p "$T/kit4" && cp -r "$D7/src" "$D7/tools" "$T/kit4/" && cp -r "$DI/kit" "$T/kit4/kit"
(cd "$T/kit4" && nice -n 10 node tools/shoot.js src/SF1_office.html "$T/sf1_kit4.png" 1920 1080 > /dev/null)
echo "SF1_office, kit 1 against kit 4: $(compare -metric AE "$T/sf1_kit1.png" "$T/sf1_kit4.png" null: 2>&1) pixels differ"
# kept lossless (PNG, the same resize for both) so the canvas's own difference of the two stays black
convert "$T/sf1_kit1.png" -resize 960x "$O/h_sf1_kit1.png"; convert "$T/sf1_kit4.png" -resize 960x "$O/h_sf1_kit4.png"

# ---- C25_15: what every video shipped with: three thumbnails (I Told One Person's, committed)
for v in a b c; do git -C "$R" show "origin/main:$Y/i-told-one-person/thumbs/thumb_$v.jpg" | convert - -resize 480x -quality 88 "$O/h_it_thumb_$v.jpg"; done

ls -la "$O"

# (not media) The data the sequence draws, as measured on origin/main and written into film/seq/Y01_series.js:
#   the first line of each film/engine.js and the line lengths of I Told One Person's (346 lines; lines 1 and 8 are the only
#   ones that differ between the four copies: the title comment and TOTAL):
#     git show origin/main:claude-youtube/i-told-one-person/film/engine.js | awk '{print length($0)}' | paste -sd,
#     diff <(git show origin/main:claude-youtube/seven-days-of-no/film/engine.js) <(git show origin/main:claude-youtube/i-told-one-person/film/engine.js)
#   the commit times of each folder (UTC), first to last:
#     git log origin/main --reverse --format=%ad --date=format-local:'%m-%d %H:%M' -- claude-youtube/<folder>
#   the words around "Monday" (seconds in voice_2.mp3): git show origin/main:claude-youtube/seven-days-of-no/audio/vo/words.json
#   the kit counts (research/08 §3.5): EXPR, POSES and the set functions in each kit/pov.js and kit/sets.js
