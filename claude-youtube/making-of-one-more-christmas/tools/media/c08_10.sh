#!/usr/bin/env bash
# Stills and sound pictures for C08 (the score), C09 (what we'd keep) and C10 (the end card), into out/media/omc/c08_10/
# (git-ignored). Run from the production folder: bash tools/media/c08_10.sh
# Sources, all local: the 90 s film (out/media/film/OMC_full_90s.mp4: beat 1 is 0-45.125 s, beat 2 starts at 45.125 s), the
# film's score as rendered (out/media/film/score_beat1.wav, score_beat2.wav: tools/score_beat1.py / score_beat2.py in
# ai-film/one-more-christmas) and beat 2's first CapCut clip with its own sound (out/media/film/B2_clip1_raw.mp4, B2_clip2_raw.mp4).
# Nothing is generated or downloaded. Needs ffmpeg, ImageMagick convert and python3 with numpy.
set -euo pipefail
cd "$(dirname "$0")/../.."
FULL=out/media/film/OMC_full_90s.mp4
O=out/media/omc/c08_10
mkdir -p "$O"
shot() { ffmpeg -v error -y -ss "$1" -i "$FULL" -frames:v 1 -vf "scale=${3:-1280}:-2:flags=lanczos" -q:v 2 "$O/$2.jpg"; }

# C08 "Every cue is pinned to the picture": beat 1 as a film strip, ten frames at the middle of each tenth of its 45.125 s
T=$(mktemp -d)
for k in 0 1 2 3 4 5 6 7 8 9; do
  ffmpeg -v error -y -ss "$(python3 -c "print(round(($k+0.5)*4.5125,3))")" -i "$FULL" -frames:v 1 -vf scale=320:180 -q:v 2 "$T/s$k.jpg"
done
convert "$T"/s{0,1,2,3,4,5,6,7,8,9}.jpg +append -quality 90 "$O/d_strip_b1.jpg"
rm -rf "$T"
# C08, in the 2 s pause: the gate, the chase stopping dead and the gift falling (the gift slips at 30.25 s and lands at 30.5 s).
# Posters for the clip's two entries (picture only from about 28.4 s, with its own sound from 29.62 s) and its last frame
shot 28.41 d_gift_a 1280
shot 29.62 d_gift_b 1280
shot 31.07 d_gift_end 1280
# C08: beat 2 at the chair's scrape (17.08 s of beat 2: the wide of the hall as the child reaches the small chair)
shot 62.60 d_scrape
# C08: the theme comes back: beat 1, he hands the gift back (35.6 s); beat 2, he has taken his seat beside the child (75.0 s)
shot 35.60 d_giveback
shot 75.00 d_seated
# C09: the tall officer (beat 1, clip 1, 6.95 s: a full-size reindeer beside the cart, the line-up's officer is small and round)
shot 6.95 d_officer 1600
# C09 "He was wanted as a cookie": the platter under its dome and the picture card (beat 1, 18.0 s)
shot 18.00 d_platter
# C09, the film's last image: the golden window (beat 2's last shot, 82.08 s on), posters for the clip's two entries, and the
# painted snow that fills the frame at the end (its last frame as played)
shot 83.02 d_win_a 1280
shot 84.90 d_win_b 1280
shot 89.67 d_win_snow 1280

# Loudness envelopes (RMS dBFS in windows, -60..-5 dB mapped to 0..1, one character each: chr(48 + round(v * 61)), the encoding
# MKC.envAt reads). b1: score_beat1.wav 0-45.1 s at 10 Hz; b1z: 24-36 s at 25 Hz; b2m: score_beat2.wav 10-24 s at 25 Hz;
# b2t: beat 2's own sound (clip 1 raw 10-22.08 s, then clip 2 raw 0-1.92 s) at 25 Hz. Written to env.json for C08 to embed.
python3 - "$O/env.json" <<'EOF'
import sys, json, subprocess, numpy as np
def load(path, ss, t, sr=16000):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', path, '-t', str(t), '-ac', '1', '-ar', str(sr), '-f', 's16le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype='<i2').astype(float) / 32768
def env(a, hz, sr=16000):
    n = sr // hz; m = len(a) // n
    db = 20 * np.log10(np.sqrt(np.mean(a[:m * n].reshape(m, n) ** 2, axis=1)) + 1e-9)
    v = np.clip((db + 60) / 55, 0, 1)
    return ''.join(chr(48 + int(round(x * 61))) for x in v)
F = 'out/media/film/'
out = {
  'b1': {'hz': 10, 't0': 0.0, 'e': env(load(F + 'score_beat1.wav', 0, 45.1), 10)},
  'b1z': {'hz': 25, 't0': 24.0, 'e': env(load(F + 'score_beat1.wav', 24, 12), 25)},
  'b2m': {'hz': 25, 't0': 10.0, 'e': env(load(F + 'score_beat2.wav', 10, 14), 25)},
  'b2t': {'hz': 25, 't0': 10.0, 'e': env(np.concatenate([load(F + 'B2_clip1_raw.mp4', 10, 12.08), load(F + 'B2_clip2_raw.mp4', 0, 1.92)]), 25)},
}
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':'))
print('env', {k: len(v['e']) for k, v in out.items()})
EOF
ls -la "$O"
