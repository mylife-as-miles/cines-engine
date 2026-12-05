#!/usr/bin/env python3
"""TWELVE: lay our score under the cut takes. Free, made here.

    python tools/mix_takes.py <score.wav> <out_dir> [--score_lu N]

The cut (edit/JOINS.md): 2 s of black, then take 1 frames 0-720, take 2 frames 0-707, take 3 from frame 7 to 720.
The takes' own sound, with the model's music taken out (tools/remove_held_music.py; take 1 also through the far
radio, tools/radio_far.py), is the dialogue bus; each join is a straight cut with a 10 ms crossfade so it does not
click. The score (tools/score_render.py, film time) goes under it, set N LU (default 11) below the dialogue bus's
integrated loudness. The sum is brought to -20 LUFS integrated with a true peak no higher than -1 dBTP (turned down
only if it would pass).

Writes <out_dir>/dialogue.wav, score.wav (the score as laid, same gain), mix.wav, and prints the loudness.
"""
import json, re, subprocess, sys
import numpy as np, soundfile as sf

SR = 48000
FPS = 24.0
D = 'out/takes/drafts/'
CUT = [  # (sound, first frame, last frame inclusive)
    (D + 'take1_nomusic.wav', 0, 720),
    (D + 'take2_nomusic.wav', 0, 707),
    (D + 'take3_nomusic.wav', 7, 720),
]
LEAD = 2.0


def lufs(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
    tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
    return i, tp


def main():
    score_path, out = sys.argv[1], sys.argv[2]
    score_lu = 11.0
    if '--score_lu' in sys.argv:
        score_lu = float(sys.argv[sys.argv.index('--score_lu') + 1])
    parts, t = [], LEAD
    for path, a, b in CUT:
        x, sr = sf.read(path, always_2d=True)
        assert sr == SR
        if x.shape[1] == 1: x = np.repeat(x, 2, axis=1)
        s0, s1 = int(round(a / FPS * SR)), int(round((b + 1) / FPS * SR))
        seg = x[s0:s1]
        if len(seg) < s1 - s0: seg = np.vstack([seg, np.zeros((s1 - s0 - len(seg), 2))])
        parts.append((int(round(t * SR)), seg))
        t += (b + 1 - a) / FPS
    n = int(round(t * SR))
    dia = np.zeros((n, 2))
    xf = int(0.010 * SR)
    for k, (p, seg) in enumerate(parts):
        w = np.ones(len(seg))
        if k > 0: w[:xf] = np.linspace(0, 1, xf)
        if k < len(parts) - 1: w[-xf:] = np.linspace(1, 0, xf)
        dia[p:p + len(seg)] += seg * w[:, None]
    sc, sr = sf.read(score_path, always_2d=True)
    assert sr == SR
    sc = sc[:n] if len(sc) >= n else np.vstack([sc, np.zeros((n - len(sc), 2))])
    sf.write(out + '/dialogue.wav', dia, SR, subtype='PCM_24')
    sf.write(out + '/score_raw.wav', sc, SR, subtype='PCM_24')
    di, _ = lufs(out + '/dialogue.wav')
    si, _ = lufs(out + '/score_raw.wav')
    g = 10 ** ((di - score_lu - si) / 20)
    sc = sc * g
    sf.write(out + '/score.wav', sc, SR, subtype='PCM_24')
    mix = dia + sc
    sf.write(out + '/mix_raw.wav', mix, SR, subtype='PCM_24')
    mi, mtp = lufs(out + '/mix_raw.wav')
    gain = -20.0 - mi
    if mtp + gain > -1.0: gain = -1.0 - mtp
    k = 10 ** (gain / 20)
    for name, a in [('dialogue', dia), ('score', sc), ('mix', mix)]:
        sf.write('%s/%s.wav' % (out, name), a * k, SR, subtype='PCM_24')
    fi, ftp = lufs(out + '/mix.wav')
    print(json.dumps(dict(length_s=round(n / SR, 3), dialogue_lufs=di, score_lufs_before=si,
                          score_gain_db=round(20 * np.log10(g), 2), master_gain_db=round(gain, 2),
                          mix_lufs=fi, mix_true_peak=ftp,
                          joins_film_s=[round(p / SR, 3) for p, _ in parts])))


if __name__ == '__main__':
    main()
