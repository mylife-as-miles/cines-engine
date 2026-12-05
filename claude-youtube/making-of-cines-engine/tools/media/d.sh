#!/usr/bin/env bash
# Team member D's media (chapters 17-21): waveforms drawn from real audio, stills from the films' real takes, and the
# merged films' thumbnails from origin/main. Run from the production folder:  bash tools/media/d.sh
# Everything lands in out/media/d/ (git-ignored). Nothing here generates or calls a paid service.
set -euo pipefail
cd "$(dirname "$0")/../.."
R=../..                                   # the repository root, from the production folder
O=out/media/d; mkdir -p "$O"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
FF="ffmpeg -hide_banner -v error -y"

# A waveform as a transparent PNG, ink on nothing: wave <src> <out.png> <WxH> [ffmpeg input options before -i] [scale]
# The picture is of the sound's shape: each source is brought to a -1 dBFS peak first (peak <src> <out.wav> [extra dB]).
peak() { local src=$1 out=$2 extra=${3:-0} pre=${4:-} m
  # shellcheck disable=SC2086
  m=$($FF -v info $pre -i "$src" -af volumedetect -f null - 2>&1 | sed -n 's/.*max_volume: \(-\?[0-9.]*\) dB.*/\1/p')
  # shellcheck disable=SC2086
  $FF $pre -i "$src" -ac 1 -af "volume=$(python3 -c "print(-1 - ($m) + ($extra))")dB" "$out"; }
wave() { local src=$1 out=$2 size=$3 pre=${4:-} sc=${5:-lin}
  peak "$src" "$T/w.wav" 0 "$pre"
  $FF -i "$T/w.wav" -filter_complex "showwavespic=s=$size:colors=#1c1c1c:filter=peak:scale=$sc" -frames:v 1 "$O/$out"; }

# ---- C17: how Claude listens and makes sound
# the Stable Audio take earshot heard as "a car door closing", strong (Autopilot, gen_plan.json car_door_close, seed 7)
wave $R/claude-film/autopilot/audio/kit/car_door_close.flac d_wf_cardoor.png 1600x300 "-ss 0.9 -t 1.8"
# the take earshot ranked first of four against "a frightened man speaking fast and out of breath, gasping" (V10c, 6.7)
wave $R/claude-film/autopilot/audio/vo/V10c.wav d_wf_v10c.png 1200x200
# a long Lyria take and the window earshot found in it (One Too Many M06b, 62 s; window 11.0 s for 25.5 s, z 4.88)
wave $R/claude-film/one-too-many/audio/score/M06b.mp3 d_wf_m06b.png 1600x220
# House Ealdholt's sixth bell, the take that passed as "a church bell" (sfx_sa/L10_bell.wav, seed 5520)
wave $R/claude-game/crownfall-ealdholt-opening/audio/sfx_sa/L10_bell.wav d_wf_bell.png 1200x200
# the CC0 latch that replaced a Stable Audio click earshot did not hear as one (One Too Many sfx/latch2.flac)
wave $R/claude-film/one-too-many/audio/sfx/latch2.flac d_wf_latch2.png 800x200
# the series' Lyria take T2: asked for E-flat, came back in C major, moved up 3 semitones (audio/score_plan_series.json)
wave audio/score/T2.mp3 d_wf_lyria_t2.png 1600x220 "-t 60"
# three narrators: Kokoro am_michael (this video's first sample), ElevenLabs George (Crownfall intro, lines 1-4)
wave out/sample_narration_ch1-3.mp3 d_wf_kokoro.png 1400x180 "-ss 0.4 -t 9"
$FF -i $R/claude-game/crownfall-intro/narration/final/L01.mp3 -i $R/claude-game/crownfall-intro/narration/final/L02.mp3 \
    -i $R/claude-game/crownfall-intro/narration/final/L04.mp3 -filter_complex "[0:a][1:a][2:a]concat=n=3:v=0:a=1" "$T/eleven.wav"
wave "$T/eleven.wav" d_wf_eleven.png 1400x180
# the D-Word's take 5 split by Demucs (htdemucs_ft) into voice and background; the take is their sum
$FF -i $R/ai-film/d-word/out/voice/K05_voice.wav -i $R/ai-film/d-word/out/voice/K05_bg.wav \
    -filter_complex "[0:a][1:a]amix=inputs=2:normalize=0" "$T/k05.wav"
# (square-root scale, so the quiet room in the background stem shows; the stems keep their level against the take)
$FF -v info -i "$T/k05.wav" -af volumedetect -f null - 2>&1 | sed -n 's/.*max_volume: \(-\?[0-9.]*\) dB.*/\1/p' > "$T/k05.max"
for s in mix voice bg; do src="$T/k05.wav"; [ $s = mix ] || src=$R/ai-film/d-word/out/voice/K05_$s.wav
  $FF -i "$src" -ac 1 -af "volume=$(python3 -c "print(-1 - ($(cat "$T/k05.max")))")dB" "$T/k05_$s.wav"
  $FF -i "$T/k05_$s.wav" -filter_complex "showwavespic=s=1600x200:colors=#1c1c1c:filter=peak:scale=sqrt" -frames:v 1 "$O/d_wf_k05_$s.png"; done
# quiet music under loud sound: a loud bed (Autopilot's car interior, peak -1 dBFS) and a piano 24 dB under it (One Too Many M12)
wave $R/claude-film/autopilot/audio/kit/bed_car_drive.flac d_wf_bed_loud.png 1600x260 "-t 12"
peak $R/claude-film/one-too-many/audio/score/M12.mp3 "$T/piano.wav" -24 "-ss 22 -t 12"
$FF -i "$T/piano.wav" -filter_complex "showwavespic=s=1600x260:colors=#1c1c1c:filter=peak" -frames:v 1 "$O/d_wf_piano_quiet.png"

# ---- C19: where it falls short
# the D-Word's final mix, a flat waveform (what Claude gets instead of hearing it). The chapter's recaps reuse the owners' own
# media (A's cold-open clip and contact sheet, B's Q08 clips and Q15 still), so nothing else is made here.
wave $R/ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4 d_wf_dw_final.png 1600x200 "-t 450"

# ---- C18: the series' merged explainers (thumbnails on origin/main)
for p in seven-days-of-no firstborn youve-changed i-told-one-person; do
  git -C $R show "origin/main:claude-youtube/$p/thumbs/thumb_a.jpg" > "$T/$p.jpg"
  $FF -i "$T/$p.jpg" -vf "scale=640:-2" -q:v 3 "$O/d_thumb_$p.jpg"; done
# a contact sheet of Seven Days of No, the film whose round-one scores C18's rubric shows: the film is code on origin/main, so
# its own engine renders 24 of its frames (6 x 4, evenly through it), locally, nothing generated
mkdir -p "$T/sdon"; git -C $R archive origin/main claude-youtube/seven-days-of-no | tar -x -C "$T/sdon"
cat > "$T/sdon_sheet.js" <<'EOF'
const path = require('path'), fs = require('fs'); const [dir, out] = process.argv.slice(2);
const { open } = require(path.join(path.resolve(dir), 'tools/film.js'));
(async () => { const { browser, page } = await open();
  const url = await page.evaluate(() => { const C = 6, R = 4, tw = 320, th = 180, pad = 6, n = C * R, a = 4, b = FILM.total - 12;
    const sh = document.createElement('canvas'); sh.width = C * tw + (C + 1) * pad; sh.height = R * th + (R + 1) * pad;
    const g = sh.getContext('2d'); g.fillStyle = '#1c1c1c'; g.fillRect(0, 0, sh.width, sh.height); const src = document.querySelector('canvas');
    for (let i = 0; i < n; i++) { FILM.renderAt(a + (b - a) * (i + 0.5) / n); src.getContext('2d').getImageData(0, 0, 1, 1);
      g.drawImage(src, pad + (i % C) * (tw + pad), pad + Math.floor(i / C) * (th + pad), tw, th); }
    return sh.toDataURL('image/jpeg', 0.9); });
  fs.writeFileSync(out, Buffer.from(url.split(',')[1], 'base64')); await browser.close(); })();
EOF
NODE_PATH=${NODE_PATH:-/opt/node-tools/node_modules} node "$T/sdon_sheet.js" "$T/sdon/claude-youtube/seven-days-of-no" "$O/d_sdon_contact.jpg"

ls -la "$O"

# (not media) MKD.lessons in film/mk_d.js holds the 274 lesson titles of The Weight of Heaven's LESSONS.md, cut to about 60
# characters, taken with:
#   python3 -c "import re,json; print(json.dumps([m.group(2) for l in open('../../ai-film/the-weight-of-heaven/LESSONS.md')
#     for m in [re.match(r'\|\s*(\d+)\s*\|\s*\*\*(.+?)\*\*', l)] if m], ensure_ascii=False))"
