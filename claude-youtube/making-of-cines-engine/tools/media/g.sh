#!/usr/bin/env bash
# Owner G's media (F01, "Animated shorts made in code": One Too Many, Autopilot, Long Distance; design/SCRIPT_C24.md).
# Everything is read from git (origin/main, never checked out) or rendered here from the films' own code, into out/media/g/
# (git-ignored). Run from anywhere:  bash tools/media/g.sh
# Needs git (origin/main fetched), node with playwright and its Chromium, ffmpeg, ImageMagick (convert), python3.
# Nothing here generates anything with a model or calls a paid service: a headless browser draws the films' canvases, ffmpeg and
# ImageMagick convert. Renders run at low priority (nice), one worker: the machine is shared.
# Measured here (4 cores shared), 4 December 2026: the whole script about 5 min, of that the One Too Many clip about 3.5 min.
# NOT made here, on purpose (research/07 §6.3, SCRIPT_C24.md): One Too Many's frames 09 to 12 and SHEET_negative_space.jpg
# (violent); Autopilot's door frames (A3, B3, C3), BOARD_looks.jpg (its third column is the door), anything from Q11 and Q12;
# Long Distance's source prose, its README's first paragraph, its DECISIONS cast row, the third column of its BOARD_looks.jpg,
# the text of its reviews and of audition.json's note. Audio is only ever drawn as a waveform's shape: none of it is heard.
set -euo pipefail
cd "$(dirname "$0")/../.."
R=../..                                                   # the repository root, from the production folder
REF=origin/main                                           # tip 44ad09fb (1 Dec 2026)
mkdir -p out/media/g; O=$(cd out/media/g && pwd)          # absolute: the films' own tools run from their folders
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FF="ffmpeg -hide_banner -v error -y"
N="nice -n 15"
t_all=$(date +%s)
show() { git -C "$R" show "$REF:claude-film/$1"; }        # one committed file: show <path under claude-film/>

# ---- committed stills (C24_01, 04, 05, 06, 09, 19, 21)
show one-too-many/frames/BOARD_three_looks.jpg | convert - -resize 2400x -quality 90 "$O/g_otm_board.jpg"   # 3200x2080 -> 2400x1560
show one-too-many/frames/F05_seven_hands.jpg > "$O/g_otm_hands.jpg"             # the top-down card table, "Who's that for?"
show autopilot/frames/C1_counter.jpg > "$O/g_ap_counter.jpg"                     # Through Glass: the phone and the kettle

# ---- stills rendered from the films' own code (each film's tools/frame.js: sequence-local seconds)
git -C "$R" archive "$REF" claude-film/one-too-many claude-film/autopilot claude-film/long-distance | tar -x -C "$T"
F="$T/claude-film"
frame() { (cd "$F/$1" && $N node tools/frame.js "$2" "$3" "$T/f.png" > /dev/null) && convert "$T/f.png" -quality 92 "$O/$4"; }
frame autopilot Q05 40.4 g_ap_mirror.jpg        # The mirror: the rear-view mirror in the strip of sun (no subtitle on screen)
frame long-distance Q01 9 g_ld_pillow.jpg       # The pillow: he lies by the glowing phone (research/07 §6.2)

# ---- a few seconds of One Too Many's real picture, silent (C24_09): Q05 "Seven hands" from 33.62 s to 37.5 s in the sequence
# (the sequence starts at 191.085 s in the film: FILM.seqs), the friends' lines as moving type: 'Angelo.' in red, 'What?' in
# blue, "Who's that for?" in red with its pointer. The film's own tools/export.js draws each frame (no soundtrack for a range).
t0=$(date +%s)
mkdir -p "$T/otm"
(cd "$F/one-too-many" && $N node tools/export.js "$T/otm/c.mp4" --workers 1 --from 224.705 --to 228.585 > /dev/null)
$FF -i "$T/otm/c.mp4" -an -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -movflags +faststart "$O/g_otm_type.mp4"
$FF -ss 0 -i "$O/g_otm_type.mp4" -frames:v 1 -q:v 2 "$O/g_otm_type_in.jpg"      # its first frame, drawn under the clip
echo "  g_otm_type.mp4: $(( $(date +%s) - t0 )) s"

# ---- waveform pictures (ink on nothing; the sequence tints them). wave <src> <out.png> <WxH> [ffmpeg input options]
# Each source is brought to a -1 dBFS peak first: the picture is the sound's shape, not its level.
wave() { local src=$1 out=$2 size=$3 pre=${4:-} m
  # shellcheck disable=SC2086
  m=$($FF -v info $pre -i "$src" -af volumedetect -f null - 2>&1 | sed -n 's/.*max_volume: \(-\?[0-9.]*\) dB.*/\1/p')
  # shellcheck disable=SC2086
  $FF $pre -i "$src" -ac 1 -af "volume=$(python3 -c "print(-1 - ($m))")dB" "$T/w.wav"
  $FF -i "$T/w.wav" -filter_complex "showwavespic=s=$size:colors=#1c1c1c:filter=peak:scale=lin" -frames:v 1 "$O/$out"; }
get() { show "$1" > "$T/$2"; echo "$T/$2"; }
# Long Distance's audition: five reels for him, five for her (reels 1-4 Gemini, reel 5 ElevenLabs; reel 3 chosen for both)
for r in him her; do for i in 1 2 3 4 5; do wave "$(get long-distance/audio/audition/${r}_$i.mp3 a.mp3)" "g_wf_${r}_$i.png" 600x110; done; done
# Long Distance's first five takes, as the voice-first timeline's blocks (C24_07: their lengths, not their words)
for l in L001 L002 L003 L004 L005; do wave "$(get long-distance/audio/vo/$l.wav a.wav)" "g_wf_ld_$l.png" 600x120; done
# One Too Many's dispatcher, the film's only spoken voice: the nine phone takes end to end (C24_09)
for l in L001 L003 L237 L238 L240 L242 L244 L246 L247; do show one-too-many/audio/voice/phone/$l.wav > "$T/d_$l.wav"; echo "file '$T/d_$l.wav'" >> "$T/disp.txt"; done
$FF -f concat -safe 0 -i "$T/disp.txt" -ac 1 -ar 24000 "$T/disp.wav"
wave "$T/disp.wav" g_wf_dispatcher.png 1500x150
# Autopilot: the father's first line (V01) and the morning radio (R01); the child has no take (C24_10, C24_13)
wave "$(get autopilot/audio/vo/V01.wav a.wav)" g_wf_ap_father.png 1000x140
wave "$(get autopilot/audio/radio/R01.wav a.wav)" g_wf_ap_radio.png 1000x140
# Long Distance: his take of L007, the one the mouth follows in C24_14 (the film's own voice_env.js holds its 12-a-second steps)
wave "$(get long-distance/audio/vo/L007.wav a.wav)" g_wf_ld_L007.png 1400x170
show long-distance/audio/voice_env.js | grep -o '"L007":\[[^]]*\]' > "$O/g_env_L007.txt"     # pasted into film/seq/F01_film.js
# Long Distance's score: Lyria take T2, from which both cues are cut (score_plan.json: M01 from 1.0 s, M02 from 46.22 s)
wave "$(get long-distance/audio/score/T2.mp3 a.mp3)" g_wf_ld_T2.png 1600x150

# ---- the lengths the sequence draws (seconds), for the record
for p in long-distance/audio/vo/L001.wav long-distance/audio/vo/L002.wav long-distance/audio/vo/L003.wav long-distance/audio/vo/L004.wav \
         long-distance/audio/vo/L005.wav long-distance/audio/vo/L007.wav autopilot/audio/vo/V01.wav long-distance/audio/score/T2.mp3; do
  printf '%s %s\n' "$p" "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F/$p")"; done > "$O/g_lengths.txt"

echo "out/media/g: $(ls "$O" | wc -l) files, $(du -sh "$O" | cut -f1), in $(( $(date +%s) - t_all )) s"
