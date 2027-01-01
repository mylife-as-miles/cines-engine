#!/usr/bin/env python3
"""The listening sketch: about 90 seconds of the piece, twice, with the two versions of Maria's tune.

    <python with numpy, scipy, numba> audio/score/sketch.py [carol|lullaby ...]
        -> out/score/sketch_A2_carol.wav/.mp3, out/score/sketch_B2_lullaby.wav/.mp3, sketch2_report.json, sketch_*.png
(the first pair, sketch_A_carol and sketch_B_lullaby, had tunes that were too near to known ones)

Everything before the full statement is the same music in both (same notes, same seeds), so the ear compares only the tune:
  bars 1-2    the title card: it comes up from nothing and settles again
  bars 3-6    the clock alone
  bar  7      the first four (or three) notes of the tune, from another room
  bar  9      the next ones, broken off before they land
  bar  10     the clock thins
  bars 11-18  the whole tune; the clock goes under it in the first half and is gone in the second; the last notes are alone
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import engine as E
import music as M

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "out/score")
NAMES = {"carol": "sketch_A2_carol", "lullaby": "sketch_B2_lullaby"}
TARGET, CEILING = -16.0, -1.5


def build(which, only=None):
    bars = [0.25] + [M.BAR] * 14 + [M.BAR * f for f in (0.985, 1.035, 1.0, 1.14, 1.0)]   # once the clock has gone the tune may breathe
    ck = M.Clock(np.cumsum(bars))
    sc = M.Score(ck.t(18) + 6.2, only=only)
    S = 10                                                                # the bar where the whole tune begins
    # --- the title: strings and metal from nothing, two strokes of the clock, and back down
    M.strings(sc, ck, [(0, 0.2, 8.6, ["D3", "A3", "D4"], -15.5), (0, 2.0, 6.0, ["A4"], -20)], "title", a=3.6, r=5.0)
    M.metal(sc, ck, [(0, 0.4, 6.4, "D5", -17, 0.35), (0, 3.4, 6.4, "A5", -22, -0.35)], "title")
    M.drone(sc, ck, M.breathing(0, 10, "D2", -17, swing=5), "ison", a=3.0, r=3.4)
    M.pulse(sc, ck, [0, 1], [-60, -6.5], tag="title", colour=False, answers=[("A2", "E4")])
    sc.add("pulse", "first", lambda r: E.keys([(ck.t(0, 2), ck.d(0, 2, 2.9), "A2", -17), (ck.t(0, 2) + 0.02, ck.d(0, 2, 2.5), "A3", -22)], r, soft=0.8),
           pan=-0.10, wet=0.36, lo=45)
    # --- the clock alone
    M.pulse(sc, ck, list(range(2, 10)), [-6, -5.5, -5, -5.5, -5.5, -5, -6, -8.5], tag="a",
            answers=[("A2", "E4"), ("Bb2", "D4"), ("A2", "E4"), ("G2", "D4")])      # the clock as it was when the sketches were made
    M.metal(sc, ck, [(1, 4.2, 7, "E6", -26, -0.4), (3, 2, 7, "A5", -20, 0.3), (5, 0.5, 6.5, "D5", -18, 0.35), (7, 1.5, 7, "E6", -25, -0.35),
                     (8, 3, 8.5, "A5", -21, 0.3)], "a")
    M.strings(sc, ck, [(1, 1, 15, ["A3", "D4"], -20), (3, 4, 14, ["A3", "E4"], -20), (5, 4, 13, ["G3", "D4"], -19.5), (7, 3, 16, ["A3", "D4"], -17.5)],
              "a", a=3.0, r=3.2)
    # --- the tune in pieces, from another room
    M.tune(sc, ck, which, [0], 6, level=-1.5, far=0.7, tag="f1", last=3.2)
    M.tune(sc, ck, which, [1], 8, level=-1.5, far=0.55, tag="f2", cut=3 if which == "carol" else 2, last=2.6 if which == "carol" else 2.2)
    # --- the whole tune
    M.pulse(sc, ck, [S, S + 1, S + 2], [-11, -10.5, -12.5], tag="b", colour=False, answers=[("A2", "E4")])
    M.tune(sc, ck, which, list(range(8)), S, tag="all", gain=2.5, enter=8.0)
    M.hands(sc, ck, which, S, level=-1.0, tag="all", bass_from=3)
    last = 3.0
    roll = [("D2", -11), ("A2", -14), ("D3", -15), ("F#3", -15), ("A3", -17)]
    for i, (p, g) in enumerate(roll):
        sc.note("hands", ck.t(S + 7, last), 8, p)
    sc.add("melody", "hands-last", lambda r: E.keys([(ck.t(S + 7, last) + 0.085 * i, 8.0, p, g) for i, (p, g) in enumerate(roll)], r, soft=1.0),
           pan=-0.08, wet=0.44, lo=42)
    M.strings(sc, ck, [(S + b, q, n, up, -17 if b < 3 else -15.5 if b == 3 else -14 if b < 6 else -20 if b < 7 else -22) for b, q, n, lo, up in M.CHORDS[which] if (b, q) != (7, 0)],
              "all", a=1.1, r=1.5)
    M.drone(sc, ck, [(S + b, q, n + 0.35, lo, -16 if b < 6 else -19) for b, q, n, lo, up in M.CHORDS[which] if (b, q) != (7, 0)], "all")
    if which == "carol":                                                  # an accordion two rooms away has the same tune in its fingers
        M.accordion(sc, ck, [(S + 4 + i, q, n, E.m(p) - 12, 62) for i in range(2) for q, n, p, _ in M.TUNE["carol"][4 + i]], "all", gain=-17)
    else:
        M.cimbalom(sc, ck, [(S + 1, 3.0, 1.9, ["D4", "G4"], 52), (S + 3, 3.0, 1.9, ["D4", "G4"], 52), (S + 5, 3.0, 1.9, ["C4", "F4"], 50)], "all", gain=-17)
    M.metal(sc, ck, [(S + 7, 3.2, 7.0, "D5", -23, 0.3), (S + 7, 4.2, 6.5, "A5", -28, -0.3)], "end")
    return ck, sc


def fade(x, a=1.8, r=3.0):
    n, k = int(a * E.SR), int(r * E.SR)
    x = x.copy()
    x[:n] *= E.ease(np.linspace(0, 1, n))[:, None]
    x[-k:] *= (np.cos(np.linspace(0, np.pi / 2, k)) ** 2)[:, None]
    return x


def master(x, target=TARGET, ceiling=CEILING):
    """To the listening loudness; the limiter only catches what would pass the ceiling."""
    lim = 0.0
    for _ in range(3):
        i, _, _ = E.lufs(x)
        x = x * E.amp(target - i)
        x, g = E.limiter(x, ceiling)
        lim = min(lim, g)
    return x, lim


def picture(x, ck, path, marks, width=1900):
    """Spectrum (log scale, 30 Hz-16 kHz), loudness (0.4 s grey, 3 s red, lines at -16, -24, -32) and waveform, one above the other."""
    from PIL import Image, ImageDraw, ImageFont
    from scipy import signal as sg
    dur = len(x) / E.SR
    f, _, S = sg.stft(x.mean(1), E.SR, nperseg=8192, noverlap=8192 - int(len(x) / width), boundary=None, padded=False)
    S = 20 * np.log10(np.abs(S[:, :width]) + 1e-9)
    rows = np.geomspace(16000, 30, 620)
    i = np.searchsorted(f, rows).clip(1, len(f) - 1)
    w = ((rows - f[i - 1]) / (f[i] - f[i - 1]))[:, None]
    Z = np.clip(((S[i - 1] * (1 - w) + S[i] * w) + 108) / 78, 0, 1)
    rgb = np.stack([np.interp(Z, [0, 0.35, 0.7, 1], c) for c in ([0, 80, 235, 255], [0, 18, 90, 250], [10, 110, 60, 200])], 2)
    im = Image.new("RGB", (width, 980), "white")
    im.paste(Image.fromarray(rgb.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(im)
    font = ImageFont.load_default(14)
    for hz in (50, 100, 200, 500, 1000, 2000, 5000, 10000):
        y = int(np.searchsorted(-rows, -hz))
        d.line([(0, y), (8, y)], fill="white")
        d.text((10, y - 8), f"{hz}", fill="white", font=font)
    _, mom, short = E.lufs(x)
    yy = lambda v: 630 + (-8 - np.clip(v, -44, -8)) / 36 * 200
    for v in (-16, -24, -32, -40):
        d.line([(0, yy(v)), (width, yy(v))], fill=(215, 215, 215))
        d.text((2, yy(v) - 15), str(v), fill=(120, 120, 120), font=font)
    d.line([((k * 0.1 + 0.2) / dur * width, yy(v)) for k, v in enumerate(mom)], fill=(150, 150, 150))
    d.line([((k * 0.1 + 1.5) / dur * width, yy(v)) for k, v in enumerate(short)], fill=(200, 30, 30), width=3)
    h = len(x) // width
    e = np.abs(x[:h * width]).reshape(width, h, 2).max((1, 2)) * 65
    for k, v in enumerate(e):
        d.line([(k, 908 - v), (k, 908 + v)], fill=(60, 60, 60))
    for b, name in marks:
        k = ck.t(b) / dur * width
        d.line([(k, 0), (k, 980)], fill=(0, 190, 200))
        d.text((k + 4, 4), name, fill="white", font=font)
    im.save(path)


def main(which):
    os.makedirs(OUT, exist_ok=True)
    rep = {}
    p = os.path.join(OUT, "sketch2_report.json")
    if os.path.exists(p):
        rep = json.load(open(p))
    for w in which:
        ck, sc = build(w)
        stems = {s: sc.render(s) for s in sc.STEMS}
        x = fade(sum(stems.values()))
        y, lim = master(x)
        name = NAMES[w]
        wav = os.path.join(OUT, name + ".wav")
        E.write(wav, y)
        mp3 = os.path.join(OUT, name + ".mp3")
        import subprocess
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "libmp3lame", "-b:a", "256k", "-id3v2_version", "3", "-metadata",
                        f"title=Score sketch {'A2, carol' if w == 'carol' else 'B2, lullaby'}", mp3], check=True)
        r = E.report(y, name)
        r["limiter_db"] = round(lim, 2)
        r["mp3_true_peak"] = round(E.true_peak(E.read(mp3)), 2)
        g = 10 ** ((E.lufs(y)[0] - E.lufs(x)[0]) / 20)
        bars = {}
        for s, z in {**stems, "all": y / g}.items():
            k = E.kweight(z.astype(np.float64)) * g
            bars[s] = [round(float(-0.691 + 10 * np.log10((k[int(ck.t(b) * E.SR):int(ck.t(b + 1) * E.SR)] ** 2).sum(1).mean() + 1e-10)), 1) for b in range(19)]
        r["loudness_by_bar"] = bars
        rep[w] = r
        picture(y, ck, os.path.join(OUT, name + ".png"), [(0, "title"), (2, "clock"), (6, "piece 1"), (8, "piece 2"), (10, "the tune, line 1"), (12, "line 2"), (14, "line 3"), (16, "line 4"), (18, "")])
        print(json.dumps({k: v for k, v in r.items() if k != "loudness_by_bar"}))
        for s, v in bars.items():
            print(f"  {s:7s}", " ".join(f"{q:6.1f}" for q in v))
    json.dump(rep, open(p, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:] or ["carol", "lullaby"])
