#!/usr/bin/env python3
"""The V2 score of 521 Days Missing: two pieces for piano, cello and strings, written here as notes and played by
fluidsynth on MuseScore_General (free samples: MIT, parts CC0 and public domain; /usr/share/sounds/sf3). Nothing paid.

    <python with numpy> audio/tools/score_v2.py [--only one|two]      -> audio/score/v2_one.flac, v2_two.flac
    <python with numpy> audio/tools/score_v2.py --plan [--json FILE]  the bars against the story and the harmony check; no sound
    --edl FILE         the edit list to fit (design/edit/EDL_v2.json)
    --later 06.05t=16  as if everything after that line came 16 s later (to look at a change before the edit list has it)
    --bars bright=+2   that stretch gets so many bars more than the count gives it (almost never needed)

The author's music rules: a piece plays straight through, with no rests, stops or fades aimed at picture; the pieces
change only at the film's one major turn. The mix (audio/tools/mix.py) carries the music down under the voice.

Both pieces fit themselves to the edit list: after a change of timing run this again, no number needs a hand. FORM (below)
says which line each stretch of piece one belongs to. The bars between two such lines are counted at about 71 bpm; a stretch
that needs more than the piece was first written with takes them from its own MORE (written music, not a repeat of what was
there); then the tempo moves by a hair so that the landing falls 0.15 s into "They found her alive" (08.03). Piece two runs
from 08.03r (his mother: "the most amazing feeling") to the last word of 09.04 in the same way. Every instrument has a fixed gain (GAIN), so more bars never change
the balance or the level of the bars that were there before.

one   79 bars as first written, 91 with the real voices in (23 Dec 2026), 71 bpm. C minor. The motif is C E-flat G F:
      reaching out, not quite arriving. Eight stretches: still, piano, cello, dark, moving, suspended, bright; then the
      cello comes back with the pulse and it opens onto E-flat major as the narrator says she was found. The new bars:
      - the girl's mother (02.07r): the motif four times slower, one long low cello note to a bar over A-flat, A-flat/C,
        F minor, G sus; the piano gives up its eighths for a low octave and one answering note;
      - the player and his mother (06.04r, 06.05r): the bass walks down C, B-flat, A-flat, G, F and arrives on E-flat; the
        cello goes down with it and then up C, E-flat, G, B-flat: the motif again, and this time it does not step back;
      - his mother before the landing (08.01r, 08.02r): the pulse thins out bar by bar, the bass climbs F, G, A-flat,
        B-flat, the cello comes down to meet it on E-flat, and the strings alone carry the last bar.
      While a real person speaks (marked "real" in the takes' list, or an id with "r") the added bars have no eighths and no melody of the piano.
two   12 bars as first written, 14 now, A-flat major, then one last A-flat chord with a high C, left to ring. It starts
      under 08.04; the last chord falls with the last word, just before the picture goes to black. The first new bar stands
      under the player's voice (08.04r): A-flat over E-flat, the one step that was missing in the bass (A-flat, G, F, E-flat,
      D-flat, C, B-flat), and the piano leans over the bar line instead of beginning again. The second lets the suspended
      bar before the cello's high line resolve first.
"""
import argparse
import json
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score_synth as syn      # room_ir, m() note names

SR = 48000
SF = "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"
EDL = os.path.join(syn.ROOT, "design/edit/EDL_v2.json")
RNG = np.random.default_rng(5212)
INST = {  # bank, program, pan (-1..1), wet, loudness in the piece as first written, low cut, high cut
    "pf":   (8, 0, -0.10, 0.30, -23.0, 45, 6500),
    "vc":   (0, 42, 0.22, 0.38, -27.0, 60, 7000),
    "cb":   (0, 43, 0.10, 0.30, -36.0, 36, 3000),
    "low":  (0, 49, 0.12, 0.42, -29.0, 50, 4500),
    "vla":  (30, 49, 0.18, 0.42, -31.0, 90, 6000),
    "vln":  (20, 49, -0.28, 0.48, -33.0, 160, 8000),
    "pz":   (40, 45, 0.30, 0.34, -32.0, 60, 5000),
    "hp":   (0, 46, -0.36, 0.45, -33.0, 80, 7500),
}
# dB that bring each instrument to that loudness in the piece as first written (79 and 12 bars, 22 Dec 2026); None: measure
GAIN = {"one": {"pf": 17.7, "vc": 7.7, "cb": 9.7, "low": 12.1, "vla": 16.7, "vln": 5.9, "pz": 8.4, "hp": 10.3},
        "two": {"pf": 17.1, "vc": 6.9, "cb": 8.1, "low": 12.0, "vla": 16.1, "vln": 5.7}}


def P(name):
    return syn.m(name) if isinstance(name, str) else name


class Part:
    def __init__(self):
        self.notes, self.cc = [], []

    def note(self, t, d, p, v):
        self.notes.append((float(t), float(max(0.08, d)), int(P(p)), int(np.clip(round(v), 1, 127))))

    def curve(self, pts, cc=11):
        """A smooth controller line through (seconds, 0..1) points."""
        pts = sorted(pts, key=lambda p: p[0])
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
                        "-o", "synth.dynamic-sample-loading=1", "-F", wav, SF, mid], check=True, capture_output=True)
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


def fast_len(n):
    """The next length made of 2, 3 and 5 only: the same filter in a quarter of the time and memory."""
    best = 1 << int(np.ceil(np.log2(n)))
    p5 = 1
    while p5 < best:
        p35 = p5
        while p35 < best:
            k = p35 << max(0, int(np.ceil(np.log2(n / p35))))
            if n <= k < best:
                best = k
            p35 *= 3
        p5 *= 5
    return best


def band(x, lo, hi):
    n = len(x)
    m = fast_len(n + SR // 2)
    f = np.fft.rfftfreq(m, 1 / SR)
    g = (1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 4)) * (1 / np.sqrt(1 + (f / hi) ** 4))
    return np.stack([np.fft.irfft(np.fft.rfft(x[:, c], m) * g, m)[:n].astype(np.float32) for c in (0, 1)], 1)


def mixdown(parts, dur, gains=None):
    """All instruments in one room. gains: dB per instrument (GAIN); without it each is set to its loudness in INST."""
    syn.RNG = np.random.default_rng(521)                    # the same room every time
    ir = np.asarray(syn.room_ir(rt=2.9, pre=0.028))
    ir = ir / np.sqrt((ir ** 2).sum(0))
    n = int(dur * SR)
    dry, wet, used = np.zeros((n, 2), np.float32), np.zeros((n, 2), np.float32), {}
    for k, part in parts.items():
        if not part.notes:
            continue
        bank, prog, pan, w, lufs, lo, hi = INST[k]
        x = band(play(part, bank, prog, dur), lo, hi)
        used[k] = gains[k] if gains and k in gains else lufs - loud(x)
        x *= 10 ** (used[k] / 20)
        mono, a = x.mean(1), (pan + 1) * np.pi / 4
        x = 0.45 * x + 0.55 * np.sqrt(2) * np.stack([mono * np.cos(a), mono * np.sin(a)], 1)
        dry += (x * (1 - 0.5 * w)).astype(np.float32)
        wet += (x * w).astype(np.float32)
        print(f"  {k}: {len(part.notes)} notes, {used[k]:+.2f} dB", flush=True)
    m = fast_len(n + len(ir))
    rev = np.stack([np.fft.irfft(np.fft.rfft(wet[:, c], m) * np.fft.rfft(ir[:, c], m), m)[:n].astype(np.float32) for c in (0, 1)], 1)
    return dry + band(rev, 140, 5000), used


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


# ---------------------------------------------------------------------------------------------------- the form
BAR = 3.383                    # seconds in a bar as first written, 71 bpm
LANDING = ("08.03", 0.15)      # the first piece lands this far into this line
FORM = [  # stretch, the line it belongs to, seconds from that line to its first bar, its bars as first written, and at which
          # of them (counted from 0) more bars come in when the story needs them
    ("still",     None,     0.00,  8, 6),
    ("piano",     "02.01", -6.78,  8, 6),   # with the film's title: its two bars are this stretch's first two
    ("cello",     "02.05", -0.06,  7, 6),
    ("dark",      "03.01", -0.58, 11, 6),
    ("moving",    "04.01", -0.92,  9, 8),
    ("suspended", "05.01", -2.70, 12, 8),
    ("bright",    "06.01", -0.70, 11, 8),
    ("return",    "07.01",  1.22, 13, 12),
]
MORE = {  # what those bars are, in order; any number of them leads on into the bar after them
    "still":     "Fm9 Fm9 Ab Ab",
    "piano":     "AbC Fm9 EbG Ab",
    "cello":     {1: "Ab", 2: "Ab AbC", 3: "Ab AbC FmE", 4: "Ab AbC EbG Fm", 5: "Ab AbC EbG Fm Fm9", 6: "Ab Ab AbC EbG Fm Fm9"},
    "dark":      "Db Db Ab Ab",
    "moving":    "Ab AbC Fm Fm9",
    "suspended": "Fm9 Fm9 EbG EbG",
    "bright":    {4: "Cm CmB Ab Bbs", 10: "Cm CmB Ab EbG Fm9 Ab Bbs Cm AbC Fm9"},     # any other number: the first so many of the last list
    "return":    {1: "EbG", 2: "EbG Ab", 3: "Cm EbG Ab", 4: "Cm Fm9 EbG Ab", 5: "Cm AbC Fm9 EbG Ab", 6: "Cm AbC Db Fm9 EbG Ab"},
}


class Lines(dict):
    """{line: (start, end)}, and in .real the lines that real people speak."""
    real = frozenset()


def clock(path, later=None):
    """Where each line starts and ends in the edit list. later: {line: seconds}, all that follows this line comes so much later."""
    from mix import real_voices
    voice = json.load(open(path))["voice"]
    ck = Lines({x["id"]: (x["start"], x["start"] + x["speech"]) for x in voice})
    for ln, d in (later or {}).items():
        t0 = ck[ln][0]
        ck = Lines({k: (a + d, b + d) if a > t0 else (a, b) for k, (a, b) in ck.items()})
    ck.real = real_voices(voice)
    return ck


class Form:
    """Piece one laid against the story: how many bars each stretch has, and where a bar of the first version is now."""

    def __init__(self, ck, extra=None):
        self.end = ck[LANDING[0]][0] + LANDING[1]
        base = [f[3] for f in FORM]
        self.old = [sum(base[:i]) for i in range(len(base) + 1)]
        N = max(self.old[-1], round(self.end / BAR)) + sum((extra or {}).values())
        bar = self.end / N
        at = [0] + [round((ck[ln][0] + off) / bar) for _, ln, off, _, _ in FORM[1:]] + [N]
        for i, (name, *_) in enumerate(FORM):                   # bars asked for by hand come on top of the count
            if (extra or {}).get(name):
                at[i + 1:-1] = [a + extra[name] for a in at[i + 1:-1]]
        for i in range(1, len(at) - 1):                         # never fewer bars than a stretch is written with
            at[i] = max(at[i], at[i - 1] + base[i - 1])
        for i in range(len(at) - 2, 0, -1):
            at[i] = min(at[i], at[i + 1] - base[i])
        self.bars, self.bar, self.at = N, bar, at
        self.start = {f[0]: at[i] for i, f in enumerate(FORM)}
        self.n = {f[0]: at[i + 1] - at[i] for i, f in enumerate(FORM)}
        self.more = {f[0]: self.n[f[0]] - f[3] for f in FORM}
        self.ins = {f[0]: at[i] + f[4] for i, f in enumerate(FORM)}      # the first of the added bars
        self.real = [v for k, v in ck.items() if k in ck.real]                 # where a real person speaks
        self.off = [(f[0], f[1], round(at[i] * bar - (ck[f[1]][0] if f[1] else 0), 2)) for i, f in enumerate(FORM)]

    def new(self, b):
        """The bar of the first version (0..79, fractions too) in the present count."""
        if b >= self.old[-1]:
            return self.bars + b - self.old[-1]
        i = max(k for k in range(len(FORM)) if b >= self.old[k])
        x = b - self.old[i]
        return self.at[i] + x + (self.more[FORM[i][0]] if x >= FORM[i][4] else 0)

    def spoken(self, b):
        """How much of a bar lies under a real person's voice (0..1)."""
        a, z = b * self.bar, (b + 1) * self.bar
        return sum(max(0.0, min(z, v[1]) - max(a, v[0])) for v in self.real) / self.bar

    def chords(self, name, written):
        """The stretch's chords with the added bars in their place: [(bar, chord)], and the added ones alone."""
        w, k, i = written.split(), self.more[name], self.ins[name] - self.start[name]
        m = MORE[name]
        m = m.get(k, m[max(m)]) if isinstance(m, dict) else m           # (more than the longest list: it goes round)
        m = m.split()
        add = [m[j % len(m)] for j in range(k)]
        return w[:i] + add + w[i:], [(self.ins[name] + j, c) for j, c in enumerate(add)]


# ---------------------------------------------------------------------------------------------------- piece one
CH = {  # chord: right-hand notes, bass, string voicing
    "Cm":  (["G3", "C4", "Eb4", "G4"], "C2", ["C3", "G3", "Eb4"]),
    "Cm9": (["G3", "D4", "Eb4", "G4"], "C2", ["C3", "G3", "Eb4"]),
    "CmB": (["G3", "C4", "Eb4", "G4"], "Bb1", ["Bb2", "G3", "Eb4"]),
    "Ab":  (["Ab3", "C4", "Eb4", "G4"], "Ab1", ["Ab2", "Eb3", "C4"]),
    "AbC": (["Ab3", "C4", "Eb4", "Ab4"], "C2", ["C3", "Ab3", "Eb4"]),
    "Fm":  (["Ab3", "C4", "F4", "G4"], "F2", ["F2", "C3", "Ab3"]),
    "Fm9": (["Ab3", "C4", "Eb4", "G4"], "F1", ["F2", "C3", "Ab3"]),
    "FmE": (["Ab3", "C4", "Eb4", "G4"], "F1", ["F2", "C3", "Eb4"]),          # the same without its third in the strings
    "Gs":  (["G3", "C4", "D4", "G4"], "G1", ["G2", "D3", "C4"]),
    "Gm":  (["G3", "Bb3", "D4", "G4"], "G1", ["G2", "D3", "Bb3"]),
    "Eb":  (["G3", "Bb3", "Eb4", "G4"], "Eb2", ["Eb3", "Bb3", "G4"]),
    "EbG": (["G3", "Bb3", "Eb4", "F4"], "G1", ["G2", "Eb3", "Bb3"]),
    "EbB": (["G3", "Bb3", "Eb4", "F4"], "Bb1", ["Bb2", "Eb3", "G3"]),
    "Bb":  (["F3", "Bb3", "D4", "F4"], "Bb1", ["Bb2", "F3", "D4"]),
    "Bbs": (["F3", "Bb3", "Eb4", "F4"], "Bb1", ["Bb2", "F3", "Eb4"]),
    "Db":  (["Ab3", "Db4", "F4", "Ab4"], "Db2", ["Db3", "Ab3", "F4"]),
}
VP = {"Cm": ("Eb4", "G4"), "CmB": ("Eb4", "G4"), "Ab": ("Eb4", "C5"), "AbC": ("Eb4", "C5"), "EbG": ("Eb4", "Bb4"),       # two violins
      "Db": ("F4", "Ab4"), "Eb": ("G4", "Bb4"), "Bb": ("F4", "Bb4"), "Bbs": ("F4", "Bb4"), "Fm": ("F4", "C5"), "Fm9": ("Eb4", "C5"), "FmE": ("Eb4", "C5")}


def piece_one(F):
    bars, end, bar = F.bars, F.end, F.bar
    beat = bar / 4
    T = lambda b: b * bar                   # a bar as it is counted now
    O = lambda b: F.new(b) * bar            # a bar of the first version (0..79), wherever it stands now
    q = {k: Part() for k in INST}
    prog, new = [], {}
    for name, written in (
            ("still", "Cm Cm Cm Cm Ab Ab Cm Cm"),                         # a low open fifth and a few piano notes
            ("piano", "Cm9 Cm9 CmB CmB Ab Ab Fm Gs"),                     # the slow broken chords
            ("cello", "Cm Cm EbB Eb Ab Fm9 Gs"),                          # the cello over the piano
            ("dark", "Cm Cm Ab Ab Fm9 Fm9 Cm Cm Cm Cm Cm"),               # low strings, single piano notes; the end barely moves
            ("moving", "Cm Cm Ab Ab EbG EbG Fm Fm Gs"),                   # plucked celli under a sparse piano
            ("suspended", "Ab Ab EbG EbG Fm9 Fm9 Bbs Bbs Ab Ab EbB Bbs"),  # high violins, harp and piano far apart
            ("bright", "Eb Eb Bb Bb Ab Ab EbG Fm9 Eb Bbs Bb"),            # bright, careful
            ("return", "Cm Cm Ab Ab EbG EbG Fm Gs Cm CmB Ab Fm9 Bbs")):   # the pulse and the cello come back and open out
        c, add = F.chords(name, written)
        prog += c
        new[name] = add
    pf, vc, cb, low, vla, vln, pz, hp = (q[k] for k in ("pf", "vc", "cb", "low", "vla", "vln", "pz", "hp"))
    kc, kb, kr = F.more["cello"], F.more["bright"], F.more["return"]
    c0, b0_, r0 = F.ins["cello"], F.ins["bright"], F.ins["return"]              # the first added bar of each
    calm = {bb: F.spoken(bb) > 0.3 for v in new.values() for bb, _ in v}        # added bars in which a real person speaks...
    calm.update({bb: True for bb in calm if calm.get(bb - 1) and calm.get(bb + 1)})   # ...and a single bar between two such bars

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
        if b >= F.start["cello"]:
            held(vla, T(b) + 0.05, n * bar + 0.35, [V[2]], 56)
        b += n
    cb.curve([(0, .30), (O(8), .45), (O(23), .55), (O(29), .5), (O(34), .5), (O(43), .35), (O(55), .5), (O(66), .55), (O(75), .7), (O(79), .5)])
    low.curve([(0, .10), (O(2), .38), (O(8), .42), (O(16), .5), (O(23), .62), (O(27), .66), (O(30), .5), (O(34), .46), (O(43), .34),
               (O(55), .5), (O(66), .55), (O(72), .72), (O(76), .8), (O(79), .55)] + ([(T(r0 + kr), .74)] if kr else []))
    vla.curve([(0, .1), (O(16), .12), (O(18), .4), (O(23), .34), (O(29), .25), (O(34), .35), (O(43), .42), (O(55), .5), (O(66), .5), (O(75), .75), (O(79), .5)]
              + ([(T(r0 + kr), .66)] if kr else []))

    # still
    for t, d, n, v in [(0.35, 7, "C3", 44), (0.35, 7, "G3", 38)]:
        pf.note(t, d, n, v)
    line(pf, O(1), beat, [(2, 2, "Eb4", 0), (4, 5, "G4", -2)], 44, 1.3)
    line(pf, O(3), beat, [(0, 3, "C2", 4), (1, 3, "C4", -2), (2.5, 1.5, "Eb4"), (4, 5, "G4", 2)], 42, 1.3)
    line(pf, O(5), beat, [(0, 4, "Ab1", 2), (2, 2, "C4"), (4, 4, "F4", 2)], 44, 1.3)
    line(pf, O(7), beat, [(0, 4, "Eb4", -4)], 44, 1.3)
    for j, (bb, c) in enumerate(new["still"]):
        pf.note(T(bb) + (0 if j % 2 == 0 else 2 * beat), bar, CH[c][0][1 + j % 2], 41)

    # piano, cello, moving, bright and return: the broken chords, each stretch with its own density
    def chords(bb, v, steps, order=(0, 2, 1, 3, 2, 1, 3, 2)):
        R, bass, V = CH[prog[bb]]
        broken(pf, T(bb), bar, [P(x) for x in R], P(bass), v, steps, order)

    def octave(bb, v, d=1.05):
        """One low octave, let ring."""
        bn = P(CH[prog[bb]][1])
        pf.note(T(bb) + RNG.normal(0, 0.008), bar * d, bn, v)
        pf.note(T(bb) + 0.02, bar * d, bn + 12, v - 6)

    for bb in range(F.start["piano"], F.start["cello"]):
        chords(bb, 45, 8)
    line(pf, O(10), beat, [(0, 3, "G4", 6), (4, 2.5, "F4", 3), (6.5, 1.5, "Eb4"), (8, 3, "Eb4", 6), (12, 3, "C5", 4)], 48, 1.2)

    # the cello stretch. With a real voice in it the piano leaves its eighths one bar before the voice and then only touches
    # a low octave and one answering note above the cello's long notes
    for i in range(7):
        bb = F.new(16 + i)
        if kc and i == 5:
            chords(bb, 48, 4, (0, 2, 1, 2))
        elif kc and i == 6:
            octave(bb, 44)
            pf.note(T(bb) + 2 * beat, 2.2 * beat, "D4", 37)
        else:
            chords(bb, 47 + 3 * i / 7, 8)
    for bb, c in new["cello"]:
        octave(bb, 43)
        pf.note(T(bb) + 2 * beat + RNG.normal(0, .01), 2.1 * beat, {"Ab": "Eb3", "AbC": "Ab3", "FmE": "C4", "EbG": "Bb3", "Fm": "Ab3", "Fm9": "G3"}[c], 38)

    # dark: one low octave every two bars, and a single high note answering
    for i, b9 in enumerate(range(23, 33, 2)):
        bb = F.new(b9)
        bn = P(CH[prog[bb]][1])
        pf.note(T(bb), bar * 1.9, bn, 46 - i)
        pf.note(T(bb) + 0.02, bar * 1.9, bn + 12, 40 - i)
        if i < 3:
            pf.note(T(bb) + 2.5 * beat, bar * 1.2, ["G4", "Eb4", "C4"][i], 40)
    for bb, c in new["dark"][::2]:
        octave(bb, 44, 1.9)

    # moving: plucked celli in eighths (accents uneven, so it is no clock), a thin piano line above
    PAT = [(0, 0, 6), (1.5, 1, 0), (2, 0, -3), (3, 1, 2), (3.5, 0, -4)]

    def plucks(bb, g, pat=PAT):
        V = CH[prog[bb]][2]
        for bt, k, a in pat:
            pz.note(T(bb) + bt * beat + RNG.normal(0, 0.009), 0.5, P(V[k]), g + a + RNG.normal(0, 2))
    m0, m1 = F.start["moving"], F.start["suspended"]
    for bb in range(m0, m1):
        plucks(bb, 58 + 6 * (bb - m0) / (m1 - m0))
        R, bass, V = CH[prog[bb]]
        pf.note(T(bb), bar * 1.1, P(bass) + 12, 44)
        n = [P(x) for x in R]
        pf.note(T(bb) + 1 * beat + RNG.normal(0, .01), bar, n[1], 40)
        pf.note(T(bb) + 2.5 * beat + RNG.normal(0, .01), bar * .7, n[3], 43)
    line(vc, O(38), beat, [(0, 3, "Bb3"), (3, 1, "C4"), (4, 4, "G3"), (8, 3, "Ab3", 3), (11, 1, "G3"), (12, 4, "F3")], 66)
    line(vc, O(42), beat, [(0, 4, "G3", -3)], 66)
    for j, (bb, c) in enumerate(new["moving"]):
        vc.note(T(bb), bar * 1.04, {"Ab": "Eb3", "AbC": "C3", "Fm": "F3", "Fm9": "Ab3"}[c], 63)

    # suspended
    for i, (n1, n2) in enumerate([("G5", "Eb5"), ("G5", "Bb4"), ("G5", "C5"), ("F5", "Bb4"), ("Eb5", "C5"), ("F5", "Bb4")]):
        held(vln, O(43 + 2 * i), 2 * bar + 0.4, [n1, n2], 52)
    for bb, c in new["suspended"]:
        held(vln, T(bb), bar + 0.4, ["G5", {"Fm9": "C5", "EbG": "Bb4"}[c]], 52)
    vln.curve([(0, .0), (O(43) - .1, .0), (O(45), .40), (O(49), .5), (O(53), .52), (O(55), .42), (O(60), .5), (O(66), .4), (O(72), .62), (O(76), .8), (O(79), .55)]
              + ([(T(b0_), .42), (T(b0_ + kb) - beat, .36), (T(b0_ + kb + 1), .47)] if kb else []) + ([(T(r0 + kr), .70)] if kr else []))
    for bb in range(F.start["suspended"], F.start["bright"]):
        R, bass, V = CH[prog[bb]]
        n = [P(x) for x in R]
        pf.note(T(bb), bar * 1.3, P(bass) + (12 if P(bass) < 30 else 0), 42)
        if (bb - F.start["suspended"]) % 2 == 1:
            pf.note(T(bb) + 2 * beat, bar, n[3] + 12, 40)
            hp.note(T(bb) + 3 * beat, bar, n[1] + 12, 50)
        else:
            hp.note(T(bb) + 0.5 * beat, bar, n[2] + 12, 52)
            hp.note(T(bb) + 1.5 * beat, bar, n[3] + 12, 48)
            pf.note(T(bb) + 2.5 * beat, bar, n[2], 38)

    # bright: the motif in E-flat on the piano, over moving inner notes
    for i in range(11):
        chords(F.new(55 + i), 46 + 4 * i / 11, 8, (0, 1, 2, 3, 2, 3, 1, 2))
    line(pf, O(55), beat, [(0, 1.5, "Eb5", 4), (1.5, .5, "G5"), (2, 2, "Bb5", 5), (4, 3.5, "Ab5", -2), (8, 3, "F5", 2), (12, 3, "D5"),
                           (16, 1.5, "C5", 3), (17.5, .5, "Eb5"), (18, 2, "G5", 5), (20, 3.5, "F5", -2), (24, 3, "Eb5"), (28, 3, "C5")], 46, 1.15)
    for i, ns in enumerate([("G4", "Bb4"), ("F4", "Bb4"), ("Eb4", "C5"), ("Eb4", "Bb4"), ("Eb4", "G4"), ("F4", "Bb4")]):
        held(vln, O(55 + 2 * i), 2 * bar + .3 if i < 5 else bar + .3, ns, 50)
    line(vc, O(62), beat, [(0, 4, "Ab3")], 64)
    line(vc, O(63), beat, [(0, 3, "G3", 2), (3, 1, "Bb3"), (4, 4, "Bb3", 2), (8, 4, "D4", 3)], 64)
    # the player and his mother: while they speak the piano only touches the chord; bars added under the narrator keep the eighths
    for j, (bb, c) in enumerate(new["bright"]):
        R, bass, V = CH[c]
        if calm[bb]:
            pf.note(T(bb) + RNG.normal(0, .008), bar * 1.1, P(bass), 47)
            pf.note(T(bb) + 1 * beat + RNG.normal(0, .01), 2.2 * beat, R[0], 38)
            pf.note(T(bb) + 3 * beat + RNG.normal(0, .01), 1.6 * beat, R[1], 39)
        else:
            chords(bb, 47, 8, (0, 1, 2, 3, 2, 3, 1, 2))
        held(vln, T(bb), bar + .3, VP[c], 48)
        down = [[(0, 4, "G3")], [(0, 4, "Eb3")], [(0, 2, "C3"), (2, 2, "Eb3", 1)], [(0, 3, "G3", 1), (3, 1, "Bb3")], [(0, 4, "Ab3")],
                [(0, 3, "C4", 2), (3, 1, "Bb3")], [(0, 2, "F3"), (2, 2, "Bb3", 1)], [(0, 4, "C4", 1)], [(0, 3, "Ab3"), (3, 1, "Eb3")], [(0, 2, "F3"), (2, 2, "Ab3")]]
        line(vc, T(bb), beat, [(0, 4, "D4", 1)] if kb == 4 and j == 3 else down[j % 10], 63)

    # the return
    for i in range(12):
        bb = F.new(66 + i)
        plucks(bb, 60 + 12 * i / 12)
        chords(bb, 48 + 8 * i / 12, 8)
    thin = False
    for j, (bb, c) in enumerate(new["return"]):
        thin = thin or calm[bb] or kr - j <= 2          # once the piano has gone down to quarters it stays there
        if not thin:
            plucks(bb, 66)
            chords(bb, 52, 8)
        elif kr - j > 2:                                # the pulse thins out, bar by bar...
            plucks(bb, 62, [(0, 0, 4), (2, 0, -3), (3, 1, 0)])
            chords(bb, 47, 4, (0, 1, 2, 1))
        else:                                           # ...until only its first and third beat are left
            plucks(bb, 57, [(0, 0, 2), (2, 0, -3)])
            chords(bb, 45, 4, (0, 1, 2, 1))
        held(vln, T(bb), bar + .3, VP[c], 54)
        vc.note(T(bb) + RNG.normal(0, .012), bar * 1.04, {"Cm": "G3", "AbC": "Eb3", "Db": "F3", "Fm9": "Ab3", "EbG": "Bb3", "Ab": "Ab3"}[c], 70 - j)
    if kr:
        octave(F.new(78), 42)
    for i, ns in enumerate([("Eb4", "G4"), ("Eb4", "C5"), ("Eb4", "Bb4"), ("F4", "C5"), ("Eb4", "C5"), ("Eb4", "C5"), ("F4", "Bb4")]):
        held(vln, O(66 + 2 * i), (2 if i < 6 else 1) * bar + .3, ns, 54)
    line(vc, O(66), beat, [(0, 1.5, "C4"), (1.5, .5, "Eb4"), (2, 2, "G4", 4), (4, 3, "F4", -2), (7, 1, "Eb4"),
         (8, 3, "C4"), (11, 1, "Eb4"), (12, 4, "Ab3", -3), (16, 1.5, "Bb3"), (17.5, .5, "Eb4"), (18, 2, "G4", 5), (20, 4, "F4"),
         (24, 3, "Ab4", 6), (27, 1, "G4"), (28, 3, "D4"), (31, 1, "F4"), (32, 4, "G4", 4), (36, 3, "Eb4"), (39, 1, "F4"),
         (40, 4, "Ab4", 6), (44, 4, "C4")], 70)
    line(vc, O(78), beat, [(0, 4, "F3" if kr else "D4", 2)], 70)            # down to the E-flat, against the climbing bass
    line(vc, O(16), beat, [(0, 1.5, "C3"), (1.5, .5, "Eb3"), (2, 2, "G3", 4), (4, 3.5, "F3", -2), (8, 3, "G3", 2), (11, 1, "Bb3"),
                           (12, 4, "G3"), (16, 1.5, "C4", 4), (17.5, .5, "Bb3"), (18, 2, "Ab3"), (20, 3, "G3"), (23, 1, "F3")], 66)
    # the girl's mother: the motif, one note to a bar
    slow = {1: ["C3"], 2: ["C3", "Eb3"], 3: ["C3", "Eb3", "G3"], 4: ["C3", "Eb3", "G3", "F3"], 5: ["C3", "Eb3", "G3", "F3", "Eb3"], 6: ["C3", "C3", "Eb3", "G3", "F3", "Eb3"]}
    for (bb, c), n in zip(new["cello"], slow.get(min(kc, 6), [])):
        vc.note(T(bb) + RNG.normal(0, .012), bar * 1.05, n, 64)
    if kc == 0:
        vc.note(O(22), 5 * beat * 1.04, "G3", 63)
    else:                                               # its last note hangs over the G sus and falls into the dark
        a, z = ("F3", "Eb3") if kc == 3 else ("D3", "C3")
        vc.note(O(22), bar * 1.05, a, 63)
        vc.note(O(23), 3.6 * beat, z, 57)
    line(vc, O(24), beat, [(0, 4, "G2"), (4, 4, "Ab2", 2), (8, 4, "C3"), (12, 8, "Ab2", -2)], 58)
    vc.curve([(0, .3), (O(16), .45), (O(17), .66), (O(20), .72), (O(22.5), .4), (O(24), .45), (O(29), .4), (O(38), .4), (O(39.5), .6),
              (O(42), .5), (O(62), .4), (O(64), .62), (O(66), .55), (O(68), .7), (O(72), .8), (O(75), .84), (O(78.5), .6), (O(80), .4)]
             + ([(T(c0), .52), (T(c0 + .6 * kc), .60), (O(22), .54)] if kc else [])
             + ([(T(b0_), .46), (T(b0_ + min(kb - 1, 2)) + .1, .42), (T(b0_ + kb), .52)] if kb else [])
             + ([(T(r0 + kr), .64)] if kr else []))

    # the landing: E-flat, open and quiet, left to ring
    for t, n, v in [(0, "Eb2", 52), (.02, "Bb2", 44), (.05, "G3", 46), (.09, "Bb3", 42), (.14, "Eb4", 46), (beat * 1.5, "G4", 46), (beat * 3, "Bb4", 42)]:
        pf.note(end + t, 9, n, v)
    held(low, end, 3.0, ["Eb3", "Bb3"], 56)
    held(vla, end, 3.0, ["G4"], 54)
    held(vln, end, 3.0, ["Bb4", "Eb5"], 50)
    vc.note(end, 3.2, "Eb3", 60)
    cb.note(end, 3.0, "Eb2", 56)
    return q, end + 9.0, prog, sorted(x[0] for v in new.values() for x in v)


# ---------------------------------------------------------------------------------------------------- piece two
CH2 = {
    "Ab":  (["Eb4", "Ab4", "C5"], "Ab2", ["Ab2", "Eb3", "C4"]),
    "EbG": (["Eb4", "G4", "Bb4"], "G2", ["G2", "Eb3", "Bb3"]),
    "Fm":  (["F4", "Ab4", "C5"], "F2", ["F2", "C3", "Ab3"]),
    "AbE": (["Eb4", "Ab4", "C5"], "Eb2", ["Eb3", "Ab3", "C4"]),
    "Db":  (["F4", "Ab4", "Db5"], "Db2", ["Db3", "Ab3", "F4"]),
    "DbM": (["F4", "Ab4", "C5"], "Db2", ["Db3", "Ab3", "F4"]),
    "AbC": (["Eb4", "Ab4", "C5"], "C2", ["C3", "Ab3", "Eb4"]),
    "Bbm": (["F4", "Ab4", "Db5"], "Bb1", ["Bb2", "F3", "Db4"]),
    "Es":  (["Eb4", "Ab4", "Bb4"], "Eb2", ["Eb3", "Bb3", "Ab3"]),
    "E7":  (["Eb4", "G4", "Bb4"], "Eb2", ["Eb3", "Bb3", "G3"]),
}
TWO = "Ab EbG Fm DbM AbC Bbm Es Ab EbG Fm Db E7".split()
BAR2 = 3.8                                                   # seconds, 63 bpm
SECOND = "08.03r"                                            # the line the second piece begins under
MORE2 = [(3, "AbE"), (7, "E7"), (10, "AbE"), (11, "Es"), (0, "Ab")]     # the 13th to 17th bar: before which bar of the first version; the
                                                             # 17th is one bar of the accompaniment alone, under a real voice
MEL2 = {  # the piano's melody and the cello's, bar by bar of the first version; "3+" is the bar that comes in before bar 3
    "pf": {0: [(2, 2, "C5", 2)], 1: [(0, 1.5, "Bb4"), (1.5, .5, "C5"), (2, 2, "Eb5", 4)], 2: [(0, 3.5, "C5", -2)],
           3: [(0, 1.5, "Ab4"), (1.5, .5, "C5"), (2, 2, "F5", 4)], 4: [(0, 3.5, "Eb5")], 5: [(0, 1.5, "Db5"), (1.5, .5, "C5"), (2, 2, "Ab4")],
           6: [(0, 4, "Bb4", 2)], "3+": [(0, 2, "Bb4", -3), (2, 3.2, "Ab4", -3)], "7+": [(0, 3, "G4", -2)]},
    "vc": {4: [(0, 3, "Eb3"), (3, 1, "Ab3")], 5: [(0, 3, "Ab3", 2), (3, 1, "Bb3")], 6: [(0, 4, "Bb3")], 7: [(0, 1.5, "C4", 4), (1.5, .5, "Bb3"), (2, 2, "Ab3")],
           8: [(0, 3, "Bb3", 2), (3, 1, "C4")], 9: [(0, 3, "C4", 4), (3, 1, "Db4")], 10: [(0, 3, "F4", 6), (3, 1, "Eb4")], 11: [(0, 4, "Db4", 1)],
           "7+": [(0, 3, "Bb3", -1), (3, 1, "Db4")], "10+": [(0, 3, "C4", 3), (3, 1, "Eb4")], "11+": [(0, 4, "Eb4", 3)]},
    "vln": {7: ("Eb4", "C5"), 8: ("Eb4", "Bb4"), 9: ("F4", "C5"), 10: ("Ab4", "Db5"), 11: ("G4", "Bb4"), "10+": ("Ab4", "C5"), "11+": ("Ab4", "Bb4")},
}


def piece_two(end):
    """12 bars or more, then the last chord at `end` seconds."""
    k = int(np.clip(round(end / BAR2) - len(TWO), 0, len(MORE2)))
    names = [(i, c) for i, c in enumerate(TWO)]
    for i, c in sorted(MORE2[:k], reverse=True):
        names.insert(i, (f"{i}+", c))
    bars = len(names)
    at = {i: b for b, (i, _) in enumerate(names)}                  # where a bar of the first version stands now
    bar = end / bars
    beat = bar / 4
    T = lambda b: b * bar
    O = lambda b: (at[b] if b < len(TWO) else bars) * bar
    q = {k_: Part() for k_ in INST}
    pf, vc, cb, low, vla, vln, pz, hp = (q[k_] for k_ in ("pf", "vc", "cb", "low", "vla", "vln", "pz", "hp"))
    was = 0
    for b, (i, c) in enumerate(names):
        was = i if isinstance(i, int) else was
        R, bass, V = CH2[c]
        n = [P(x) for x in R]
        v = 44 + min(was, 9) * 0.9
        pf.note(T(b) + RNG.normal(0, .008), bar * 1.1, bass, v + 5)
        pf.note(T(b) + beat + RNG.normal(0, .01), bar * .8, P(V[1]), v - 5)
        for j, m in enumerate([0, 1, 2, 1]):
            pf.note(T(b) + (1.5 + j * .5) * beat + RNG.normal(0, .012), beat * 2.2, n[m] - (12 if b < at[4] else 0), v - 4 + RNG.normal(0, 2))
        if b >= 2:
            held(low, T(b), bar + .35, V[:2], 56)
            held(vla, T(b) + .04, bar + .35, [V[2]], 54)
        if b >= at[4]:
            bn = P(bass)
            cb.note(T(b), bar + .2, bn if bn >= 28 else bn + 12, 58)
        mel = MEL2["pf"].get(i, [])
        if i == 3 and "3+" in at:
            mel = mel[1:]                                          # its first note is already held over from the bar before
        line(pf, T(b), beat, mel, 52, 1.2)
        line(vc, T(b), beat, MEL2["vc"].get(i, []), 68)
        if i in MEL2["vln"]:
            held(vln, T(b), bar + .35, MEL2["vln"][i], 52)
    low.curve([(0, .0), (O(2) - .05, .05), (O(4), .4), (O(8), .55), (O(11), .72), (end, .55), (end + 2.5, .12), (end + 4, 0)])
    vla.curve([(0, .0), (O(2), .08), (O(4), .4), (O(8), .55), (O(11), .72), (end, .55), (end + 2.5, .12), (end + 4, 0)])
    vln.curve([(0, .0), (O(7) - .05, .02), (O(8), .38), (O(11), .72), (end, .5), (end + 2.5, .1), (end + 4, 0)])
    vc.curve([(0, .3), (O(4), .35), (O(5), .62), (O(8), .72), (O(11), .82), (end, .55), (end + 2.5, .15), (end + 4, 0)])
    cb.curve([(0, .3), (O(4), .4), (O(11), .65), (end, .5), (end + 2.5, .12), (end + 4, 0)])
    for t, n, v in [(0, "Ab1", 54), (.015, "Ab2", 48), (.04, "Eb3", 46), (.07, "C4", 48), (.11, "Ab4", 46), (.16, "C5", 50), (1.55, "C6", 44)]:
        pf.note(end + t, 9, n, v)
    held(low, end, 4, ["Ab2", "Eb3"], 54)
    held(vla, end, 4, ["C4"], 52)
    held(vln, end, 4, ["Ab4", "C5"], 48)
    vc.note(end, 4, "Ab3", 58)
    cb.note(end, 4, "Ab2", 52)
    return q, end + 9.0, [c for _, c in names], [b for b, (i, _) in enumerate(names) if not isinstance(i, int)]


# ---------------------------------------------------------------------------------------------------- the check on paper
NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]


def nm(p):
    return f"{NAMES[p % 12]}{p // 12 - 1}"


def clashes(parts, bar, t0, t1, least=0.30):
    """Pairs of notes a semitone or a minor ninth apart that sound together for `least` seconds or more, and low thirds under C3."""
    notes = [(t, t + d, p, k) for k, part in parts.items() for t, d, p, v in part.notes if t < t1 and t + d > t0]
    out = []
    for i, (a0, a1, p, k) in enumerate(notes):
        for b0, b1, r, l in notes[i + 1:]:
            o0, o1 = max(a0, b0, t0), min(a1, b1, t1)
            if o1 - o0 < least:
                continue
            gap = abs(p - r)
            if gap in (1, 13) or (gap in (3, 4) and max(p, r) < 48):
                out.append((round(o0, 2), round(o1 - o0, 2), f"{k} {nm(p)}", f"{l} {nm(r)}", {1: "semitone", 13: "minor ninth"}.get(gap, "low third")))
    return sorted(set(out))


def sheet(parts, bar, bars):
    """What sounds on each beat of the given bars."""
    for b in bars:
        print(f"  bar {b:3d}  {b * bar:7.2f} s")
        for q_ in range(4):
            t = (b + q_ / 4) * bar + 0.06
            row = {}
            for k, part in parts.items():
                on = sorted({p for a, d, p, v in part.notes if a <= t < a + d})
                if on:
                    row[k] = " ".join(nm(p) + ("'" if any(abs(a - t + .06) < .08 and p2 == p for a, d, p2, v in part.notes) else "") for p in on)
            print("    " + str(q_ + 1) + "  " + "   ".join(f"{k}: {v}" for k, v in row.items()))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", choices=["one", "two"])
    ap.add_argument("--edl", default=EDL)
    ap.add_argument("--plan", action="store_true", help="print the form and the harmony check, make no sound")
    ap.add_argument("--json", help="with --plan: the form as data")
    ap.add_argument("--later", action="append", default=[], help="LINE=SECONDS: as if all after that line came so much later")
    ap.add_argument("--bars", action="append", default=[], help="stretch=+N: bars on top of the count")
    ap.add_argument("--out", default=syn.OUT)
    a = ap.parse_args()
    ck = clock(a.edl, {k: float(v) for k, v in (x.split("=") for x in a.later)})
    F = Form(ck, {k: int(v) for k, v in (x.split("=") for x in a.bars)})
    end2 = ck["09.04"][1] - (ck[SECOND][0] - 0.04)
    data = {"edl": os.path.relpath(a.edl, syn.ROOT), "one": {"bars": F.bars, "bar_s": round(F.bar, 5), "bpm": round(240 / F.bar, 2), "landing_s": round(F.end, 3),
            "stretches": {n: {"first_bar": F.start[n], "bars": F.n[n], "added": F.more[n], "from_s": round(F.start[n] * F.bar, 2), "line": ln, "after_line_s": off} for n, ln, off in F.off}}}
    for name in ("one", "two"):
        if a.only and a.only != name:
            continue
        parts, dur, prog, added = piece_one(F) if name == "one" else piece_two(end2)
        bar = F.bar if name == "one" else end2 / len(prog)
        if name == "two":
            data["two"] = {"bars": len(prog), "bar_s": round(bar, 5), "bpm": round(240 / bar, 2), "last_chord_s": round(end2, 3), "added": added}
        print(f"{name}: {len(prog)} bars of {bar:.4f} s ({240 / bar:.1f} bpm), last chord at {len(prog) * bar:.2f} s; added bars {added}")
        if name == "one":
            for n, ln, off in F.off:
                print(f"  {n:10s} bar {F.start[n]:2d}, {F.n[n]:2d} bars ({F.more[n]:+d})  {F.start[n] * F.bar:7.2f} s" + (f"  {off:+.2f} s from line {ln}" if ln else ""))
        print("  " + " ".join(("[" + c + "]" if b in added else c) for b, c in enumerate(prog)))
        if a.plan:
            lo = {b for x in added for b in (x - 1, x, x + 1) if 0 <= b < len(prog)}
            sheet(parts, bar, sorted(lo))
            c = clashes(parts, bar, 0, dur)
            data[name]["clashes"] = c
            print(f"  close notes that sound together (all bars): {len(c)}")
            for t, d, x, y, w in c:
                print(f"    {t:7.2f} s bar {t / bar:5.1f}{' NEW' if int(t / bar) in added else ''}  {d:.2f} s  {x} + {y}  {w}")
            continue
        x, used = mixdown(parts, dur, GAIN[name])
        tail = int(1.5 * SR)
        x[-tail:] *= ((np.linspace(1, 0, tail) ** 2)[:, None]).astype(np.float32)
        p = os.path.join(a.out, f"v2_{name}.flac")
        pk = float(np.abs(x).max())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "flac",
                        "-sample_fmt", "s32", "-bits_per_raw_sample", "24", p], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)
        data[name].update(file=os.path.relpath(p, syn.ROOT), seconds=round(len(x) / SR, 2), lufs=loud(x), peak_db=round(20 * np.log10(pk + 1e-9), 2),
                          gains={k: round(v, 2) for k, v in used.items()})
        print(f"  {len(x) / SR:.1f} s, {data[name]['lufs']} LUFS, peak {data[name]['peak_db']} dB -> {os.path.relpath(p, syn.ROOT)}", flush=True)
    out = a.json or (None if a.plan or a.only else os.path.join(a.out, "v2_form.json"))
    if out:
        json.dump(data, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
