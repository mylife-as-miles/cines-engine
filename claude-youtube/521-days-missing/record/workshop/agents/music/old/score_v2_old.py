#!/usr/bin/env python3
"""The V2 score of 521 Days Missing: two pieces for piano, cello and strings, written here as notes and played by
fluidsynth on MuseScore_General (free samples: MIT, parts CC0 and public domain; /usr/share/sounds/sf3). Nothing paid.

    <python with numpy> audio/tools/score_v2.py [--only one|two]      -> audio/score/v2_one.flac, v2_two.flac

The author's music rules: a piece plays straight through, with no rests, stops or fades aimed at picture; the pieces
change only at the film's one major turn. The mix (audio/tools/mix.py) carries the music down under the voice.

one   79 bars at 71 bpm, 0:00 to 4:27. C minor. The motif is C E-flat G F: reaching out, not quite arriving. It moves
      through seven stretches (still, piano, cello, dark, moving, suspended, bright) and comes back to the cello with
      the pulse, then opens onto E-flat major as the narrator says she was found.
two   12 bars, A-flat major, then one last A-flat chord with a high C, left to ring. It starts under 08.04 and its last
      chord falls as the picture goes to black.
"""
import argparse
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np

HERE = "/home/user/cines-engine/claude-youtube/521-days-missing/audio/tools"
sys.path.insert(0, HERE)
import score_synth as syn      # room_ir, m() note names, write()

SR = 48000
SF = "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"
RNG = np.random.default_rng(5212)
INST = {  # bank, program, pan (-1..1), wet, loudness target, low cut, high cut
    "pf":   (8, 0, -0.10, 0.30, -23.0, 45, 6500),
    "vc":   (0, 42, 0.22, 0.38, -27.0, 60, 7000),
    "cb":   (0, 43, 0.10, 0.30, -36.0, 36, 3000),
    "low":  (0, 49, 0.12, 0.42, -29.0, 50, 4500),
    "vla":  (30, 49, 0.18, 0.42, -31.0, 90, 6000),
    "vln":  (20, 49, -0.28, 0.48, -33.0, 160, 8000),
    "pz":   (40, 45, 0.30, 0.34, -32.0, 60, 5000),
    "hp":   (0, 46, -0.36, 0.45, -33.0, 80, 7500),
}


def P(name):
    return syn.m(name) if isinstance(name, str) else name


class Part:
    def __init__(self):
        self.notes, self.cc = [], []

    def note(self, t, d, p, v):
        self.notes.append((float(t), float(max(0.08, d)), int(P(p)), int(np.clip(round(v), 1, 127))))

    def curve(self, pts, cc=11):
        """A smooth controller line through (seconds, 0..1) points."""
        t = np.arange(pts[0][0], pts[-1][0] + 0.05, 0.06)
        y = np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
        last = -1
        for a, b in zip(t, y):
            v = int(np.clip(round(127 * b), 0, 127))
            if v != last:
                self.cc.append((float(a), cc, v))
                last = v


def smf(part, bank, prog, path, tpq=960):
    """A one-track MIDI file whose tick is 1/960 s (60 bpm at 960 per quarter): times here are seconds."""
    ev = [(0, 0, bytes([0xB0, 0, bank])), (0, 1, bytes([0xC0, prog]))]
    by = {}
    for t, d, p, v in sorted(part.notes):
        by.setdefault(p, []).append([t, d, v])
    for p, ns in by.items():                # a repeated note ends the one before it, or its note-off would cut the new one
        for i, (t, d, v) in enumerate(ns):
            if i + 1 < len(ns) and t + d > ns[i + 1][0] - 0.03:
                ns[i][1] = max(0.05, ns[i + 1][0] - 0.03 - t)
    for t, d, p, v in ((t, d, p, v) for p, ns in by.items() for t, d, v in ns):
        ev.append((round(t * tpq), 3, bytes([0x90, p, v])))
        ev.append((round((t + d) * tpq), 2, bytes([0x80, p, 0])))
    for t, c, v in part.cc:
        ev.append((round(t * tpq), 1, bytes([0xB0, c, v])))
    ev.sort(key=lambda e: (e[0], e[1]))
    out, last = bytearray(b"\x00\xff\x51\x03" + (1000000).to_bytes(3, "big")), 0
    for t, _, b in ev:
        t = max(0, t)
        d, last = t - last, t
        var = [d & 0x7F]
        while d := d >> 7:
            var.append((d & 0x7F) | 0x80)
        out += bytes(reversed(var)) + b
    out += b"\x00\xff\x2f\x00"
    open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, tpq) + b"MTrk" + struct.pack(">I", len(out)) + bytes(out))


def play(part, bank, prog, dur):
    with tempfile.TemporaryDirectory() as d:
        mid, wav = os.path.join(d, "a.mid"), os.path.join(d, "a.wav")
        smf(part, bank, prog, mid)
        subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.6", "-r", str(SR), "-O", "s24", "-T", "wav",
                        "-F", wav, SF, mid], check=True, capture_output=True)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = int(dur * SR)
    return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]


def loud(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                        "ebur128=framelog=quiet", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    e = r.stderr.decode(errors="ignore")
    return float(e[e.rfind("I:") + 2:].split()[0])


def band(x, lo, hi):
    n = len(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    g = (1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 4)) * (1 / np.sqrt(1 + (f / hi) ** 4))
    return np.fft.irfft(np.fft.rfft(x, axis=0) * g[:, None], n, axis=0)


def mixdown(parts, dur, trims=None):
    ir = np.asarray(syn.room_ir(rt=2.9, pre=0.028))
    if ir.ndim == 1:
        ir = np.stack([ir, np.roll(ir, 211)], 1)
    if ir.shape[0] == 2:
        ir = ir.T
    ir = ir / np.sqrt((ir ** 2).sum(0))
    n = int(dur * SR)
    dry, wet = np.zeros((n, 2)), np.zeros((n, 2))
    for k, part in parts.items():
        if not part.notes:
            continue
        bank, prog, pan, w, lufs, lo, hi = INST[k]
        x = band(play(part, bank, prog, dur), lo, hi)
        x *= 10 ** ((lufs + (trims or {}).get(k, 0) - loud(x)) / 20)
        mono, a = x.mean(1), (pan + 1) * np.pi / 4
        x = 0.45 * x + 0.55 * np.sqrt(2) * np.stack([mono * np.cos(a), mono * np.sin(a)], 1)
        dry += x * (1 - 0.5 * w)
        wet += x * w
        print(f"  {k}: {len(part.notes)} notes", flush=True)
    m = 1 << int(np.ceil(np.log2(n + len(ir))))
    rev = np.stack([np.fft.irfft(np.fft.rfft(wet[:, c], m) * np.fft.rfft(ir[:, c], m), m)[:n] for c in (0, 1)], 1)
    return dry + band(rev, 140, 5000)


# ---------------------------------------------------------------------------------------------------- playing styles
def broken(p, t0, bar, chord, bass, v, steps=8, order=(0, 2, 1, 3, 2, 1, 3, 2), ped=1.0, hold=1.15):
    """A broken chord in the right hand over one bass note: soft, a little uneven, the first note of the bar leaning."""
    s = bar / steps
    p.note(t0 + RNG.normal(0, 0.008), bar * hold, bass, v + 6)
    for i in range(steps):
        if i == 0:
            continue
        n = chord[order[i % len(order)] % len(chord)]
        acc = 3 if i % 4 == 0 else (0 if i % 2 == 0 else -3)
        p.note(t0 + i * s + RNG.normal(0, 0.011), min(bar - i * s + 0.5, 2.4) * ped, n, v + acc + RNG.normal(0, 2.2))


def held(p, t0, d, notes, v, stagger=0.0):
    for i, n in enumerate(notes):
        p.note(t0 + i * stagger + RNG.normal(0, 0.012), d, n, v + RNG.normal(0, 1.5))


def line(p, t0, beat, seq, v, legato=1.04):
    """seq: (beat position, length in beats, note[, velocity change])."""
    for b, d, n, *dv in seq:
        p.note(t0 + b * beat + RNG.normal(0, 0.012), d * beat * legato, n, v + (dv[0] if dv else 0))


# ---------------------------------------------------------------------------------------------------- piece one
CH = {  # chord: right-hand notes, bass, string voicing
    "Cm":  (["G3", "C4", "Eb4", "G4"], "C2", ["C3", "G3", "Eb4"]),
    "Cm9": (["G3", "D4", "Eb4", "G4"], "C2", ["C3", "G3", "Eb4"]),
    "CmB": (["G3", "C4", "Eb4", "G4"], "Bb1", ["Bb2", "G3", "Eb4"]),
    "Ab":  (["Ab3", "C4", "Eb4", "G4"], "Ab1", ["Ab2", "Eb3", "C4"]),
    "AbC": (["Ab3", "C4", "Eb4", "Ab4"], "C2", ["C3", "Ab3", "Eb4"]),
    "Fm":  (["Ab3", "C4", "F4", "G4"], "F2", ["F2", "C3", "Ab3"]),
    "Fm9": (["Ab3", "C4", "Eb4", "G4"], "F1", ["F2", "C3", "Ab3"]),
    "Gs":  (["G3", "C4", "D4", "G4"], "G1", ["G2", "D3", "C4"]),
    "Gm":  (["G3", "Bb3", "D4", "G4"], "G1", ["G2", "D3", "Bb3"]),
    "Eb":  (["G3", "Bb3", "Eb4", "G4"], "Eb2", ["Eb3", "Bb3", "G4"]),
    "EbG": (["G3", "Bb3", "Eb4", "F4"], "G1", ["G2", "Eb3", "Bb3"]),
    "EbB": (["G3", "Bb3", "Eb4", "F4"], "Bb1", ["Bb2", "Eb3", "G3"]),
    "Bb":  (["F3", "Bb3", "D4", "F4"], "Bb1", ["Bb2", "F3", "D4"]),
    "Bbs": (["F3", "Bb3", "Eb4", "F4"], "Bb1", ["Bb2", "F3", "Eb4"]),
    "Db":  (["Ab3", "Db4", "F4", "Ab4"], "Db2", ["Db3", "Ab3", "F4"]),
}
MOTIF = [(0, 1.5, "C4"), (1.5, 0.5, "Eb4"), (2, 2, "G4", 3), (4, 3.5, "F4", -4)]


def piece_one():
    bars, end = 79, 267.29
    bar = end / bars
    beat = bar / 4
    T = lambda b: b * bar
    q = {k: Part() for k in INST}
    prog = {}

    def lay(b0, names):
        for i, c in enumerate(names.split()):
            prog[b0 + i] = c

    # 0-7   still: a low open fifth and a few piano notes
    lay(0, "Cm Cm Cm Cm Ab Ab Cm Cm")
    # 8-15  piano: the slow broken chords
    lay(8, "Cm9 Cm9 CmB CmB Ab Ab Fm Gs")
    # 16-22 cello over the piano
    lay(16, "Cm Cm EbB Eb Ab Fm9 Gs")
    # 23-33 dark: low strings, the piano reduced to single notes; the last four bars barely move
    lay(23, "Cm Cm Ab Ab Fm9 Fm9 Cm Cm Cm Cm Cm")
    # 34-42 moving: plucked celli under a sparse piano
    lay(34, "Cm Cm Ab Ab EbG EbG Fm Fm Gs")
    # 43-54 suspended: high violins, harp and piano far apart
    lay(43, "Ab Ab EbG EbG Fm9 Fm9 Bbs Bbs Ab Ab EbB Bbs")
    # 55-65 bright, careful
    lay(55, "Eb Eb Bb Bb Ab Ab EbG Fm9 Eb Bbs Bb")
    # 66-78 the pulse and the cello come back and open out
    lay(66, "Cm Cm Ab Ab EbG EbG Fm Gs Cm CmB Ab Fm9 Bbs")

    pf, vc, cb, low, vla, vln, pz, hp = (q[k] for k in ("pf", "vc", "cb", "low", "vla", "vln", "pz", "hp"))

    # the basses and low strings hold the harmony all the way through, so the music never stops
    b = 0
    while b < bars:
        n = 1
        while b + n < bars and prog[b + n] == prog[b] and n < 4:
            n += 1
        R, bass, V = CH[prog[b]]
        bn = P(bass)
        cb.note(T(b), n * bar + 0.25, bn if bn >= 28 else bn + 12, 62)
        held(low, T(b), n * bar + 0.35, V[:2], 58)
        if b >= 16:
            held(vla, T(b) + 0.05, n * bar + 0.35, [V[2]], 56)
        b += n
    cb.curve([(0, .30), (T(8), .45), (T(23), .55), (T(29), .5), (T(34), .5), (T(43), .35), (T(55), .5), (T(66), .55), (T(75), .7), (T(79), .5)])
    low.curve([(0, .10), (T(2), .38), (T(8), .42), (T(16), .5), (T(23), .62), (T(27), .66), (T(30), .5), (T(34), .46), (T(43), .34),
               (T(55), .5), (T(66), .55), (T(72), .72), (T(76), .8), (T(79), .55)])
    vla.curve([(0, .1), (T(16), .12), (T(18), .4), (T(23), .34), (T(29), .25), (T(34), .35), (T(43), .42), (T(55), .5), (T(66), .5), (T(75), .75), (T(79), .5)])

    # still
    for t, d, n, v in [(0.35, 7, "C3", 44), (0.35, 7, "G3", 38)]:
        pf.note(t, d, n, v)
    line(pf, T(1), beat, [(2, 2, "Eb4", 0), (4, 5, "G4", -2)], 44, 1.3)
    line(pf, T(3), beat, [(0, 3, "C2", 4), (1, 3, "C4", -2), (2.5, 1.5, "Eb4"), (4, 5, "G4", 2)], 42, 1.3)
    line(pf, T(5), beat, [(0, 4, "Ab1", 2), (2, 2, "C4"), (4, 4, "F4", 2), (8, 4, "Eb4", -4)], 44, 1.3)

    # piano, cello, moving, bright and return: the broken chords, each stretch with its own density
    def chords(b0, b1, v, steps, order=(0, 2, 1, 3, 2, 1, 3, 2), rise=0):
        for bb in range(b0, b1):
            R, bass, V = CH[prog[bb]]
            broken(pf, T(bb), bar, [P(x) for x in R], P(bass), v + rise * (bb - b0) / max(1, b1 - b0), steps, order)
    chords(8, 16, 45, 8)
    chords(16, 23, 47, 8, rise=3)
    line(pf, T(10), beat, [(0, 3, "G4", 6), (4, 2.5, "F4", 3), (6.5, 1.5, "Eb4"), (8, 3, "Eb4", 6), (12, 3, "C5", 4)], 48, 1.2)

    # dark: one low octave every two bars, and a single high note answering
    for i, bb in enumerate(range(23, 33, 2)):
        R, bass, V = CH[prog[bb]]
        bn = P(bass)
        pf.note(T(bb), bar * 1.9, bn, 46 - i)
        pf.note(T(bb) + 0.02, bar * 1.9, bn + 12, 40 - i)
        if i < 3:
            pf.note(T(bb) + 2.5 * beat, bar * 1.2, ["G4", "Eb4", "C4"][i], 40)

    # moving: plucked celli in eighths (accents uneven, so it is no clock), a thin piano line above
    def plucks(b0, b1, v, rise=0):
        pat = [(0, 0, 6), (1.5, 1, 0), (2, 0, -3), (3, 1, 2), (3.5, 0, -4)]
        for bb in range(b0, b1):
            R, bass, V = CH[prog[bb]]
            root = P(V[0])
            up = P(V[1])
            g = v + rise * (bb - b0) / max(1, b1 - b0)
            for bt, k, a in pat:
                pz.note(T(bb) + bt * beat + RNG.normal(0, 0.009), 0.5, (root, up)[k], g + a + RNG.normal(0, 2))
    plucks(34, 43, 58, 6)
    for bb in range(34, 43):
        R, bass, V = CH[prog[bb]]
        pf.note(T(bb), bar * 1.1, P(bass) + 12, 44)
        n = [P(x) for x in R]
        pf.note(T(bb) + 1 * beat + RNG.normal(0, .01), bar, n[1], 40)
        pf.note(T(bb) + 2.5 * beat + RNG.normal(0, .01), bar * .7, n[3], 43)
    line(vc, T(38), beat, [(0, 3, "Bb3"), (3, 1, "C4"), (4, 4, "G3"), (8, 3, "Ab3", 3), (11, 1, "G3"), (12, 4, "F3"), (16, 4, "G3", -3)], 66)

    # suspended
    for i, (n1, n2) in enumerate([("G5", "Eb5"), ("G5", "Bb4"), ("G5", "C5"), ("F5", "Bb4"), ("Eb5", "C5"), ("F5", "Bb4")]):
        held(vln, T(43 + 2 * i), 2 * bar + 0.4, [n1, n2], 52)
    vln.curve([(0, .0), (T(43) - .1, .0), (T(45), .40), (T(49), .5), (T(53), .52), (T(55), .42), (T(60), .5), (T(66), .4), (T(72), .62), (T(76), .8), (T(79), .55)])
    for bb in range(43, 55):
        R, bass, V = CH[prog[bb]]
        n = [P(x) for x in R]
        pf.note(T(bb), bar * 1.3, P(bass) + (12 if P(bass) < 30 else 0), 42)
        if bb % 2 == 0:
            pf.note(T(bb) + 2 * beat, bar, n[3] + 12, 40)
            hp.note(T(bb) + 3 * beat, bar, n[1] + 12, 50)
        else:
            hp.note(T(bb) + 0.5 * beat, bar, n[2] + 12, 52)
            hp.note(T(bb) + 1.5 * beat, bar, n[3] + 12, 48)
            pf.note(T(bb) + 2.5 * beat, bar, n[2], 38)

    # bright: the motif in E-flat on the piano, over moving inner notes
    chords(55, 66, 46, 8, (0, 1, 2, 3, 2, 3, 1, 2), rise=4)
    line(pf, T(55), beat, [(0, 1.5, "Eb5", 4), (1.5, .5, "G5"), (2, 2, "Bb5", 5), (4, 3.5, "Ab5", -2), (8, 3, "F5", 2), (12, 3, "D5"),
                           (16, 1.5, "C5", 3), (17.5, .5, "Eb5"), (18, 2, "G5", 5), (20, 3.5, "F5", -2), (24, 3, "Eb5"), (28, 3, "C5")], 46, 1.15)
    for i, ns in enumerate([("G4", "Bb4"), ("F4", "Bb4"), ("Eb4", "C5"), ("Eb4", "Bb4"), ("Eb4", "G4"), ("F4", "Bb4")]):
        held(vln, T(55 + 2 * i), 2 * bar + .3 if i < 5 else bar + .3, ns, 50)
    line(vc, T(62), beat, [(0, 4, "Ab3"), (4, 3, "G3", 2), (7, 1, "Bb3"), (8, 4, "Bb3", 2), (12, 4, "D4", 3)], 64)

    # the return
    plucks(66, 78, 60, 12)
    chords(66, 78, 48, 8, (0, 2, 1, 3, 2, 1, 3, 2), rise=8)
    for i, ns in enumerate([("Eb4", "G4"), ("Eb4", "C5"), ("Eb4", "Bb4"), ("F4", "C5"), ("Eb4", "C5"), ("Eb4", "C5"), ("F4", "Bb4")]):
        b0 = 66 + 2 * i
        held(vln, T(b0), (min(2, 79 - b0)) * bar + .3, ns, 54)
    line(vc, T(66), beat, MOTIF_VC := [(0, 1.5, "C4"), (1.5, .5, "Eb4"), (2, 2, "G4", 4), (4, 3, "F4", -2), (7, 1, "Eb4"),
         (8, 3, "C4"), (11, 1, "Eb4"), (12, 4, "Ab3", -3), (16, 1.5, "Bb3"), (17.5, .5, "Eb4"), (18, 2, "G4", 5), (20, 4, "F4"),
         (24, 3, "Ab4", 6), (27, 1, "G4"), (28, 3, "D4"), (31, 1, "F4"), (32, 4, "G4", 4), (36, 3, "Eb4"), (39, 1, "F4"),
         (40, 4, "Ab4", 6), (44, 4, "C4"), (48, 4, "D4", 2)], 70)
    line(vc, T(16), beat, [(0, 1.5, "C3"), (1.5, .5, "Eb3"), (2, 2, "G3", 4), (4, 3.5, "F3", -2), (8, 3, "G3", 2), (11, 1, "Bb3"),
                           (12, 4, "G3"), (16, 1.5, "C4", 4), (17.5, .5, "Bb3"), (18, 2, "Ab3"), (20, 3, "G3"), (23, 1, "F3"), (24, 5, "G3", -3)], 66)
    line(vc, T(24), beat, [(0, 4, "G2"), (4, 4, "Ab2", 2), (8, 4, "C3"), (12, 8, "Ab2", -2)], 58)
    vc.curve([(0, .3), (T(16), .45), (T(17), .66), (T(20), .72), (T(22.5), .4), (T(24), .45), (T(29), .4), (T(38), .4), (T(39.5), .6),
              (T(42), .5), (T(62), .4), (T(64), .62), (T(66), .55), (T(68), .7), (T(72), .8), (T(75), .84), (T(78.5), .6), (T(80), .4)])

    # the landing: E-flat, open and quiet, left to ring
    for t, n, v in [(0, "Eb2", 52), (.02, "Bb2", 44), (.05, "G3", 46), (.09, "Bb3", 42), (.14, "Eb4", 46), (beat * 1.5, "G4", 46), (beat * 3, "Bb4", 42)]:
        pf.note(end + t, 9, n, v)
    held(low, end, 3.0, ["Eb3", "Bb3"], 56)
    held(vla, end, 3.0, ["G4"], 54)
    held(vln, end, 3.0, ["Bb4", "Eb5"], 50)
    vc.note(end, 3.2, "Eb3", 60)
    cb.note(end, 3.0, "Eb2", 56)
    return q, end + 9.0


# ---------------------------------------------------------------------------------------------------- piece two
CH2 = {
    "Ab":  (["Eb4", "Ab4", "C5"], "Ab2", ["Ab2", "Eb3", "C4"]),
    "EbG": (["Eb4", "G4", "Bb4"], "G2", ["G2", "Eb3", "Bb3"]),
    "Fm":  (["F4", "Ab4", "C5"], "F2", ["F2", "C3", "Ab3"]),
    "Db":  (["F4", "Ab4", "Db5"], "Db2", ["Db3", "Ab3", "F4"]),
    "DbM": (["F4", "Ab4", "C5"], "Db2", ["Db3", "Ab3", "F4"]),
    "AbC": (["Eb4", "Ab4", "C5"], "C2", ["C3", "Ab3", "Eb4"]),
    "Bbm": (["F4", "Ab4", "Db5"], "Bb1", ["Bb2", "F3", "Db4"]),
    "Es":  (["Eb4", "Ab4", "Bb4"], "Eb2", ["Eb3", "Bb3", "Ab3"]),
    "E7":  (["Eb4", "G4", "Bb4"], "Eb2", ["Eb3", "Bb3", "G3"]),
}


def piece_two(end=45.6):
    """12 bars, then the last chord at `end` seconds."""
    bars = 12
    bar = end / bars
    beat = bar / 4
    T = lambda b: b * bar
    q = {k: Part() for k in INST}
    pf, vc, cb, low, vla, vln, pz, hp = (q[k] for k in ("pf", "vc", "cb", "low", "vla", "vln", "pz", "hp"))
    prog = "Ab EbG Fm DbM AbC Bbm Es Ab EbG Fm Db E7".split()
    for b, c in enumerate(prog):
        R, bass, V = CH2[c]
        n = [P(x) for x in R]
        v = 44 + min(b, 9) * 0.9
        pf.note(T(b) + RNG.normal(0, .008), bar * 1.1, bass, v + 5)
        pf.note(T(b) + beat + RNG.normal(0, .01), bar * .8, P(V[1]), v - 5)
        for i, k in enumerate([0, 1, 2, 1]):
            pf.note(T(b) + (1.5 + i * .5) * beat + RNG.normal(0, .012), beat * 2.2, n[k] - (12 if b < 4 else 0), v - 4 + RNG.normal(0, 2))
        if b >= 2:
            held(low, T(b), bar + .35, V[:2], 56)
            held(vla, T(b) + .04, bar + .35, [V[2]], 54)
        if b >= 4:
            bn = P(bass)
            cb.note(T(b), bar + .2, bn if bn >= 28 else bn + 12, 58)
    line(pf, 0, beat, [(2, 2, "C5", 2), (4, 1.5, "Bb4"), (5.5, .5, "C5"), (6, 2, "Eb5", 4), (8, 3.5, "C5", -2), (12, 1.5, "Ab4"), (13.5, .5, "C5"),
                       (14, 2, "F5", 4), (16, 3.5, "Eb5"), (20, 1.5, "Db5"), (21.5, .5, "C5"), (22, 2, "Ab4"), (24, 4, "Bb4", 2)], 52, 1.2)
    line(vc, T(4), beat, [(0, 3, "Eb3"), (3, 1, "Ab3"), (4, 3, "Ab3", 2), (7, 1, "Bb3"), (8, 4, "Bb3"), (12, 1.5, "C4", 4), (13.5, .5, "Bb3"),
                          (14, 2, "Ab3"), (16, 3, "Bb3", 2), (19, 1, "C4"), (20, 3, "C4", 4), (23, 1, "Db4"), (24, 3, "F4", 6), (27, 1, "Eb4"), (28, 4, "Db4", 1)], 68)
    for b, ns in [(7, ("Eb4", "C5")), (8, ("Eb4", "Bb4")), (9, ("F4", "C5")), (10, ("Ab4", "Db5")), (11, ("G4", "Bb4"))]:
        held(vln, T(b), bar + .35, ns, 52)
    low.curve([(0, .0), (T(2) - .05, .05), (T(4), .4), (T(8), .55), (T(11), .72), (T(12), .55), (end + 2.5, .12), (end + 4, 0)])
    vla.curve([(0, .0), (T(2), .08), (T(4), .4), (T(8), .55), (T(11), .72), (T(12), .55), (end + 2.5, .12), (end + 4, 0)])
    vln.curve([(0, .0), (T(7) - .05, .02), (T(8), .38), (T(11), .72), (T(12), .5), (end + 2.5, .1), (end + 4, 0)])
    vc.curve([(0, .3), (T(4), .35), (T(5), .62), (T(8), .72), (T(11), .82), (T(12), .55), (end + 2.5, .15), (end + 4, 0)])
    cb.curve([(0, .3), (T(4), .4), (T(11), .65), (T(12), .5), (end + 2.5, .12), (end + 4, 0)])
    for t, n, v in [(0, "Ab1", 54), (.015, "Ab2", 48), (.04, "Eb3", 46), (.07, "C4", 48), (.11, "Ab4", 46), (.16, "C5", 50), (1.55, "C6", 44)]:
        pf.note(end + t, 9, n, v)
    held(low, end, 4, ["Ab2", "Eb3"], 54)
    held(vla, end, 4, ["C4"], 52)
    held(vln, end, 4, ["Ab4", "C5"], 48)
    vc.note(end, 4, "Ab3", 58)
    cb.note(end, 4, "Ab2", 52)
    return q, end + 9.0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", choices=["one", "two"])
    a = ap.parse_args()
    for name, fn in (("one", piece_one), ("two", piece_two)):
        if a.only and a.only != name:
            continue
        print(name, flush=True)
        parts, dur = fn()
        x = mixdown(parts, dur)
        tail = int(1.5 * SR)
        x[-tail:] *= (np.linspace(1, 0, tail) ** 2)[:, None]
        p = os.path.join(syn.OUT, f"v2_{name}.flac")
        syn.write(x, p)
        print(f"  {len(x) / SR:.1f} s -> {os.path.relpath(p, syn.ROOT)}", flush=True)


if __name__ == "__main__":
    main()
