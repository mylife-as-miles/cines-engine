#!/usr/bin/env python3
"""The instruments, the room and the measuring tools of the score. The music itself is in music.py.

Two kinds of players, both free and local:
  recorded notes   real recordings under CC0 (audio/tools/fetch_samples.sh: VSCO-2-CE, VCSL, Karoryfer x bigcat cello), played
                   by the small sampler below: each note is tuned, evened out, given a slow bow and joined to the next
  SoundFont        MuseScore_General through fluidsynth, only for what is heard from far away (accordion, cimbalom)
Times are seconds, pitches are MIDI numbers or names ("F#4"), levels are dB. Everything is seeded: same input, same sound.
"""
import functools
import json
import os
import re
import struct
import subprocess
import tempfile

os.environ.setdefault("NUMBA_CACHE_DIR", os.path.expanduser("~/.cache/false-floor-numba"))
import numpy as np
from numba import njit
from scipy import ndimage as ndi
from scipy import signal as sg
from scipy.fft import next_fast_len

SR = 48000
SAMPLES = os.environ.get("NF_SAMPLES", "/home/user/samples")
SF = os.environ.get("NF_SOUNDFONT", "/usr/share/sounds/sf3/MuseScore_General.sf3")
NAMES = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9,
         "A#": 10, "Bb": 10, "B": 11}
# folder, file-name pattern (note, octave, layer, take), octaves to add to the name to get the sounding pitch, kind
BANKS = {
    "violin": ("vsco2/Strings/Solo Violin/Arco Vib", r"ArcoVib_(?P<n>[A-G]#?)(?P<o>\d)_(?P<l>p|f)", 0, "bow"),
    "cello": ("kbcello/Samples/sus", r"^(?P<n>[A-G]b?)(?P<o>\d)_(?P<l>p|mp|mf|f)_(?P<r>[dg])", 1, "bow"),
    "celli": ("vsco2/Strings/Cello Section/susvib", r"susvib_(?P<n>[A-G]#?)(?P<o>\d)_(?P<l>v1|v3)_(?P<r>\d)", 1, "bow"),
    "viole": ("vsco2/Strings/Viola Section/susvib", r"susvib_(?P<n>[A-G]#?)(?P<o>\d)_(?P<l>v1|v2)_(?P<r>\d)", 1, "bow"),
    "violini": ("vsco2/Strings/Violin Section/susVib", r"susVib_(?P<n>[A-G]#?)(?P<o>\d)_(?P<l>v1|v2)", 1, "bow"),
    "bass": ("vsco2/Strings/Solo Contrabass/SusVib", r"SusVib_(?P<n>[A-G]#?)(?P<o>\d)_(?P<l>v1|v3)", 1, "bow"),
    "metal": ("vcsl/Idiophones/Struck Idiophones/Vibraphone/Bowed", r"bowed_(?P<n>[A-G]#?)(?P<o>\d)_", 1, "bow"),
    "piano": ("vcsl/Chordophones/Zithers/Upright Piano, Knight/Sustains",
              r"(?P<l>vl1|vl2)_rr1_(?P<n>[A-G]#?)(?P<o>-?\d)", 1, "key"),
}
MATCH = {"violin": 0.8, "cello": 0.85, "celli": 0.5, "viole": 0.5, "violini": 0.5, "bass": 0.0, "metal": 0.0, "piano": 0.0}


def m(p):
    """'F#4' -> 66; numbers pass through."""
    if not isinstance(p, str):
        return p
    k = re.match(r"([A-G][#b]?)(-?\d)$", p)
    return NAMES[k.group(1)] + 12 * (int(k.group(2)) + 1)


def hz(p):
    return 440.0 * 2 ** ((m(p) - 69) / 12)


def amp(db):
    return 10 ** (np.asarray(db, dtype=np.float64) / 20)


def db(a):
    return 20 * np.log10(np.maximum(1e-12, a))


def read(path, filt=None):
    af = ["-af", filt] if filt else []
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", path, *af, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()


def write(path, x, codec=None):
    """24-bit WAV or FLAC by the file's ending, written next to its final name and moved into place."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ext = os.path.splitext(path)[1]
    codec = codec or {".wav": ["-c:a", "pcm_s24le"], ".flac": ["-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24",
                                                              "-compression_level", "6"]}[ext]
    tmp = path[:-len(ext)] + ".part" + ext
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", *codec, tmp],
                   input=np.asarray(x, np.float32).tobytes(), check=True)
    os.replace(tmp, path)


# ---------------------------------------------------------------------------------------------------- the sampler
HALF, PHASES = 16, 512


@functools.lru_cache(None)
def sinc_table():
    k = np.arange(2 * HALF) - HALF + 1
    f = np.arange(PHASES + 2)[:, None] / PHASES
    u = k[None, :] - f
    w = np.where(np.abs(u) < HALF, np.i0(8.0 * np.sqrt(np.maximum(0, 1 - (u / HALF) ** 2))) / np.i0(8.0), 0)
    return (np.sinc(u) * w).astype(np.float64)


@njit(cache=True, fastmath=True)
def _warp(x, pos, tab):
    n, size = len(pos), len(x)
    y = np.zeros((n, 2), np.float32)
    for i in range(n):
        p = pos[i]
        k = int(np.floor(p))
        a = (p - k) * 512
        j = int(a)
        w = a - j
        s0 = 0.0
        s1 = 0.0
        for t in range(32):
            q = k - 15 + t
            if 0 <= q < size:
                c = tab[j, t] * (1 - w) + tab[j + 1, t] * w
                s0 += c * x[q, 0]
                s1 += c * x[q, 1]
        y[i, 0] = s0
        y[i, 1] = s1
    return y


def warp(x, pos):
    """x read at the (fractional) sample positions pos."""
    return _warp(x, np.asarray(pos, np.float64), sinc_table())


def kweight(x):
    """The loudness filter of ITU-R BS.1770 at 48 kHz."""
    y = sg.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0)
    return sg.lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], y, axis=0)


def fir_gain(x, freqs, gains_db):
    """A smooth, zero-phase tone curve through (Hz, dB) points."""
    n = next_fast_len(len(x) + SR // 4)
    f = np.fft.rfftfreq(n, 1 / SR)
    g = np.interp(np.log2(np.maximum(f, 20)), np.log2(freqs), gains_db)
    return np.fft.irfft(np.fft.rfft(x, n, axis=0) * amp(g)[:, None], n, axis=0)[:len(x)].astype(np.float32)


# how wide each recording stays (0: one microphone, the nearer one; the room gives the width back)
WIDTH = {"violin": 0.0, "cello": 0.0, "bass": 0.0, "celli": 0.75, "viole": 0.8, "violini": 0.8, "metal": 0.7, "piano": 0.65}
HOP = 48                                                                    # envelopes run at 1 kHz


def envelope(mono, sigma):
    """RMS over a soft window of `sigma` seconds, one value per HOP samples."""
    n = len(mono) // HOP
    return np.sqrt(ndi.gaussian_filter1d((mono[:n * HOP] ** 2).reshape(n, HOP).mean(1), sigma * SR / HOP, mode="nearest")) + 1e-9


@functools.lru_cache(None)
def raw(path, width):
    """A recording from the moment it starts to sound, made narrower before it is measured."""
    x = read(path)
    if width == 0:
        x = np.repeat(x[:, [int(np.argmax((x.astype(np.float64) ** 2).sum(0)))]], 2, 1)
    else:
        mid, side = x.mean(1), (x[:, 0] - x[:, 1]) / 2 * width
        x = np.stack([mid + side, mid - side], 1)
    e = envelope(x.mean(1).astype(np.float64), 0.006)
    return x[max(0, int(np.argmax(e > 0.03 * e.max())) * HOP - int(0.012 * SR)):]


class Sample:
    """One recorded note, tuned, evened out and measured."""

    def __init__(self, path, pitch, kind, width):
        x = raw(path, width).astype(np.float64)
        mono = x.mean(1)
        self.pitch, self.kind, self.path = pitch, kind, path
        f0 = hz(pitch)
        seg = mono[int(0.15 * SR):int((2.6 if kind == "key" else 9) * SR)]
        self.cents = self._tune(seg, f0)
        if kind == "bow":
            e = envelope(mono, 0.11)
            body = np.flatnonzero(e > 0.45 * np.percentile(e, 75))
            a, z = body[0], body[-1]
            g = np.clip(np.median(e[a:z]) / e, 0.3, 3.2) ** 0.85
            g[:a + 50] = g[min(len(g) - 1, a + 50)]
            g[z:] = g[z]
            g = np.interp(np.arange(len(x)), np.arange(len(g)) * HOP, ndi.gaussian_filter1d(g, 50, mode="nearest"))
            x = x * g[:, None]
            a, z = a * HOP, z * HOP
            self.a = a                                         # where the note has spoken
            self.z = z                                         # where the bow leaves the string
            core = x[a + int(0.1 * SR):z]
        else:
            self.a, self.z = int(0.01 * SR), len(x)
            core = x[int(0.03 * SR):int(0.9 * SR)]
        self.x = (x / loudness_of(x, self.a, self.z, kind) * 0.1).astype(np.float32)   # every note equally loud: -20 dB, K-weighted
        self.tilt = tilt(core)

    @staticmethod
    def _tune(x, f0):
        """Cents away from f0, from the strongest of the first harmonics."""
        n = 1 << 19
        S = np.abs(np.fft.rfft(x[:n] * np.hanning(len(x[:n])), n))
        top, tot = 0.0, 0.0
        for h in (1, 2, 3, 4):
            lo, hi = (int(f0 * h * 2 ** (c / 1200) * n / SR) for c in (-55, 55))
            if hi > len(S) - 2 or hi - lo < 3:
                continue
            i = lo + int(np.argmax(S[lo:hi]))
            a, b, c = np.log(S[i - 1:i + 2] + 1e-12)
            f = (i + 0.5 * (a - c) / (a - 2 * b + c)) * SR / n
            w = S[i] ** 2
            top += w * 1200 * np.log2(f / (f0 * h))
            tot += w
        return float(top / tot) if tot else 0.0


def loudness_of(x, a, z, kind):
    """K-weighted RMS of the part of a note that is really played: its first seconds (a bowed note), its first second (a key)."""
    k = kweight(x[:min(len(x), a + 4 * SR)].astype(np.float64))
    k = k[a + int(0.12 * SR):min(z, a + int(2.6 * SR))] if kind == "bow" else k[int(0.03 * SR):int(0.9 * SR)]
    return np.sqrt((k ** 2).mean()) + 1e-12


def tilt(x):
    """How much of a note lies in the octaves from 1, 2, 4 and 8 kHz (dB of the whole)."""
    f, P = sg.welch(x.mean(1), SR, nperseg=8192)
    t = P[(f > 60) & (f < 16000)].sum()
    return np.array([10 * np.log10(P[(f >= a) & (f < 2 * a)].sum() / t + 1e-9) for a in (1000, 2000, 4000, 8000)])


@functools.lru_cache(None)
def raw_tilt(path, width):
    x = raw(path, width)
    return tilt(x[int(0.5 * SR):max(SR, len(x) - SR)].astype(np.float64))


@functools.lru_cache(None)
def bank(name):
    folder, rx, octv, kind = BANKS[name]
    root = os.path.join(SAMPLES, folder)
    out = []
    for f in sorted(os.listdir(root)):
        k = re.search(rx, f)
        if k and f.lower().endswith(".wav"):
            d = k.groupdict()
            out.append(dict(path=os.path.join(root, f), pitch=NAMES[d["n"]] + 12 * (int(d["o"]) + 1 + octv), layer=d.get("l") or "",
                            take=d.get("r") or "1", kind=kind, bank=name))
    if not out:
        raise SystemExit(f"no recordings for {name} in {root}: run audio/tools/fetch_samples.sh")
    return out


@functools.lru_cache(None)
def sample(name, path):
    """The sample, with its upper tone pulled towards the middle of its neighbours so that no note of a tune stands out."""
    b = bank(name)
    me = next(s for s in b if s["path"] == path)
    s = Sample(path, me["pitch"], me["kind"], WIDTH[name])
    if MATCH[name]:
        near = [raw_tilt(o["path"], WIDTH[name]) for o in b if o["layer"] == me["layer"] and abs(o["pitch"] - me["pitch"]) <= 7]
        want = np.median(np.array(near), 0) - raw_tilt(path, WIDTH[name])
        g = np.clip(want * MATCH[name], -6, 6)
        y = fir_gain(s.x, [20, 900, 1400, 2800, 5600, 11000, 20000], [0, 0, *g, g[-1]])
        s.x = (y / loudness_of(y, s.a, s.z, s.kind) * 0.1).astype(np.float32)
    return s


def pick(name, p, layer=None, take=0):
    """The recording nearest to pitch p (a shift down is a little better than a shift up)."""
    b = [s for s in bank(name) if layer is None or s["layer"] == layer or not s["layer"]]
    best = min(abs(s["pitch"] - p + 0.1) for s in b)
    near = sorted((s for s in b if abs(s["pitch"] - p + 0.1) <= best + 1e-6), key=lambda s: s["path"])
    return sample(name, near[take % len(near)]["path"])


def ease(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def fades(n, a, r, power=True):
    """An envelope of n samples: in over a seconds, out over r seconds."""
    e = np.ones(n)
    ka, kr = min(n, max(2, int(a * SR))), min(n, max(2, int(r * SR)))
    ramp = (lambda u: np.sin(u * np.pi / 2)) if power else ease
    e[:ka] *= ramp(np.linspace(0, 1, ka))
    e[n - kr:] *= ramp(np.linspace(1, 0, kr))
    return e


def voice(name, p0, t_len, cents=None, layer=None, take=0, start=None, a=0.05, r=0.1, rng=None):
    """One note of t_len seconds. cents: pitch curve against p0. start: seconds into the sample after the note has spoken
    (None: from its own beginning, with the recorded attack)."""
    s = pick(name, p0, layer, take)
    n = int(round(t_len * SR))
    c = (p0 - s.pitch) * 100 - s.cents + (0 if cents is None else cents)
    rate = 2 ** (np.broadcast_to(c, (n,)) / 1200)
    p = 0 if start is None else s.a + int(start * SR)
    pos = p + np.concatenate([[0], np.cumsum(rate)[:-1]])
    last = s.z - int(0.05 * SR)
    if s.kind == "bow" and pos[-1] > last and start is not None:          # too short: begin earlier in the sample
        pos -= min(pos[-1] - last, max(0, pos[0] - s.a))
    if s.kind == "bow" and pos[-1] > last:                                # still too short: turn round inside the sustained part
        lo, hi = s.a + int(0.35 * SR), last
        over = pos > hi
        span = max(1, hi - lo)
        u = (pos[over] - hi) % (2 * span)
        pos = pos.copy()
        pos[over] = np.where(u < span, hi - u, lo + u - span)
    return warp(s.x, pos) * fades(n, a, r)[:, None].astype(np.float32)


def vibrato(n, rate, depth, delay, rng, grow=0.5):
    """Cents over n samples: starts after `delay` s, grows in, is never quite regular."""
    t = np.arange(n) / SR
    wander = ndi.gaussian_filter1d(rng.standard_normal(n // 480 + 9), 18)
    wander = np.interp(t, np.arange(len(wander)) * 0.01, wander / (np.abs(wander).max() + 1e-9))
    ph = 2 * np.pi * np.cumsum(rate * (1 + 0.05 * wander)) / SR + rng.uniform(0, 6.28)
    return depth * ease((t - delay) / grow) * (1 + 0.25 * wander) * np.sin(ph), ph


def line(name, notes, level, dur, rng, layer=None, vib=None, slide=0.0, dark=(-14, 0), lp=2200):
    """A solo line: notes [(t, d, pitch, how)], how = "bow" (new bow, its own attack), "leg" (slurred to the one before) or
    "soft" (new bow without the bite). level [(t, dB)]: one curve for the whole line, which is also how bright it is.
    vib (rate, depth cents, delay): added to the recorded one. Returns (start second, stereo)."""
    t0 = min(n[0] for n in notes) - 0.3
    end = max(n[0] + n[1] for n in notes) + 0.9
    out = np.zeros((int((end - t0) * SR), 2), np.float32)
    for i, (t, d, p, how) in enumerate(notes):
        p = m(p)
        nxt = notes[i + 1] if i + 1 < len(notes) else None
        joined = bool(nxt and nxt[3] == "leg" and nxt[0] - (t + d) < 0.05)
        prev = notes[i - 1] if i and how == "leg" else None
        gap_in = trans(m(prev[2]), p, slide) if prev else 0
        gap_out = trans(p, m(nxt[2]), slide) if joined else 0
        beg = t - gap_in * 0.62 if prev else t - (0.03 if how == "bow" else 0.05)
        fin = t + d + gap_out * 0.38 if joined else t + d + 0.10
        n = int((fin - beg) * SR)
        tt = np.arange(n) / SR
        c = np.zeros(n)
        if prev:                                                          # both notes follow one path through the change
            c += (m(prev[2]) - p) * 100 * (1 - ease(tt / gap_in))
        elif how != "bow":
            c += -14 * np.exp(-tt / 0.05)
        if joined:
            c += (m(nxt[2]) - p) * 100 * ease((tt - (n / SR - gap_out)) / gap_out)
        slow = np.interp(tt, np.linspace(0, n / SR, 9), rng.normal(0, 1.6, 9))
        c += slow
        if vib:
            v, ph = vibrato(n, vib[0], vib[1], vib[2] if not prev else vib[2] * 0.5, rng)
            c += v * min(1.0, 0.35 + d / 2.2)
        a = gap_in if prev else (0.07 if how == "bow" else 0.16)
        r = gap_out if joined else min(0.34, 0.12 + 0.1 * d)
        y = voice(name, p, n / SR, c, layer, take=int(rng.integers(0, 4)), start=(rng.uniform(0.05, 0.5) if prev else (None if how == "bow" else 0.0)),
                  a=a, r=r)
        if vib:
            y *= (1 + 0.045 * np.sin(ph + 0.6))[:, None].astype(np.float32)
        k = int((beg - t0) * SR)
        out[k:k + len(y)] += y[:len(out) - k]
    tt = np.arange(len(out)) / SR + t0
    lev = ndi.gaussian_filter1d(np.interp(tt[::480], [q[0] for q in level], [q[1] for q in level]), 9)
    lev = np.interp(tt, tt[::480], lev)
    b = np.clip((lev - dark[0]) / (dark[1] - dark[0]), 0, 1)[:, None]
    soft = sg.sosfilt(sg.butter(1, lp, fs=SR, output="sos"), out, axis=0)
    return t0, ((soft + (out - soft) * (0.25 + 0.75 * b)) * amp(lev)[:, None]).astype(np.float32)


def trans(p, q, slide):
    """How long the hand takes between two slurred notes."""
    return 0.055 + 0.006 * min(7, abs(q - p)) + slide * (0.05 + 0.01 * min(7, abs(q - p)))


def held(name, notes, rng, layer=None, a=1.2, r=1.6, turn=6.0, over=1.3):
    """Held notes [(t, d, pitch, dB)] of a section: long ones change bow every `turn` s, one desk after another, unheard."""
    t0 = min(n[0] for n in notes)
    end = max(n[0] + n[1] for n in notes)
    out = np.zeros((int((end - t0 + 0.05) * SR), 2), np.float32)
    for t, d, p, lv in notes:
        p = m(p)
        s = pick(name, p, layer)
        room = (s.z - s.a) / SR / 2 ** ((p - s.pitch) / 12) - 0.3
        step = max(1.6, min(turn * rng.uniform(0.85, 1.15), room - over))
        k, first = t, True
        while True:
            last = k + step + over >= t + d
            ln = t + d - k if last else step + over
            y = voice(name, p, ln, rng.normal(0, 1.2), layer, take=int(rng.integers(0, 4)), start=rng.uniform(0, max(0.01, room - ln)) if ln < room else 0,
                      a=min(a, ln * 0.5) if first else over, r=min(r, ln * 0.6) if last else over)
            i = int((k - t0) * SR)
            out[i:i + len(y)] += y[:len(out) - i] * np.float32(amp(lv))
            if last:
                break
            k, first = k + step, False
    return t0, out


def keys(notes, rng, soft=1.0, damp=0.16):
    """The upright piano with the felt down: notes [(t, d, pitch, dB)]; d is how long the damper stays up."""
    t0 = min(n[0] for n in notes)
    end = max(n[0] + n[1] for n in notes) + 1.2
    out = np.zeros((int((end - t0) * SR), 2), np.float32)
    for t, d, p, lv in notes:
        p = m(p)
        s = pick("piano", p, "vl1")
        n = min(int((d + 5 * damp) * SR), int((len(s.x) - 8) / 2 ** ((p - s.pitch) / 12)))
        c = (p - s.pitch) * 100 - s.cents * 0.8
        y = warp(s.x, np.arange(n) * 2 ** (c / 1200))
        i = int(d * SR)
        if i < n:
            y[i:] *= np.exp(-np.arange(n - i) / (damp * SR))[:, None].astype(np.float32)
        y[-480:] *= np.linspace(1, 0, 480, dtype=np.float32)[:, None]
        k = int(0.004 * SR)
        y[:k] *= ease(np.linspace(0, 1, k))[:, None].astype(np.float32)
        fc = np.clip(1500 * soft * 2 ** ((lv + 6) / 9) + 1.2 * hz(p), 700, 9000)    # the softer the darker: felt on the strings
        y = sg.sosfilt(sg.butter(1, fc, fs=SR, output="sos"), y, axis=0)
        k = int((t - t0) * SR)
        y = y[:len(out) - k]
        out[k:k + len(y)] += (y * amp(lv)).astype(np.float32)
    return t0, out


# ---------------------------------------------------------------------------------------------------- SoundFont parts
def _smf(notes, cc, bnk, prog, path, tpq=960):
    """A one-track MIDI file whose tick is 1/960 s, so times stay seconds."""
    ev = [(0, 0, bytes([0xB0, 0, bnk])), (0, 1, bytes([0xC0, prog]))]
    for t, d, p, v in notes:
        ev.append((round(t * tpq), 3, bytes([0x90, int(p), int(np.clip(v, 1, 127))])))
        ev.append((round((t + d) * tpq), 2, bytes([0x80, int(p), 0])))
    last = -1
    for t, v in cc:
        v = int(np.clip(round(v), 0, 127))
        if v != last:
            ev.append((round(t * tpq), 1, bytes([0xB0, 11, v])))
            last = v
    ev.sort(key=lambda e: (e[0], e[1]))
    out, now = bytearray(b"\x00\xff\x51\x03" + (1000000).to_bytes(3, "big")), 0
    for t, _, b in ev:
        d, now = max(0, t) - now, max(0, t)
        var = [d & 0x7F]
        while d := d >> 7:
            var.append((d & 0x7F) | 0x80)
        out += bytes(reversed(var)) + b
    out += b"\x00\xff\x2f\x00"
    with open(path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, tpq) + b"MTrk" + struct.pack(">I", len(out)) + bytes(out))


def font(bnk, prog, notes, cc=()):
    """notes [(t, d, pitch, velocity)], cc [(t, 0..127)] expression; returns (start second, stereo)."""
    t0 = min(n[0] for n in notes)
    with tempfile.TemporaryDirectory() as d:
        mid, wav = os.path.join(d, "a.mid"), os.path.join(d, "a.wav")
        _smf([(t - t0, dd, m(p), v) for t, dd, p, v in notes], [(t - t0, v) for t, v in cc], bnk, prog, mid)
        subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.6", "-r", str(SR), "-O", "s24", "-T", "wav", "-o",
                        "synth.dynamic-sample-loading=1", "-F", wav, SF, mid], check=True, capture_output=True)
        x = read(wav)
    k = np.sqrt((kweight(x.astype(np.float64)) ** 2).mean(1))
    w = np.sqrt(np.maximum(0, ndi.uniform_filter1d(k ** 2, SR // 2)))
    return t0, (x / (np.percentile(w[w > w.max() * 0.1], 80) + 1e-9) * 0.1).astype(np.float32)


# ---------------------------------------------------------------------------------------------------- the room
@functools.lru_cache(None)
def room(seed=21, size=1.0):
    """A small stone church with wooden pews: early reflections, then a tail that loses its top first."""
    rng = np.random.default_rng(seed)
    bands = [(0, 180, 2.5), (180, 360, 2.5), (360, 720, 2.35), (720, 1440, 2.1), (1440, 2880, 1.75), (2880, 5760, 1.25), (5760, 20000, 0.75)]
    n = int(3.4 * size * SR)
    t = np.arange(n) / SR
    f = np.fft.rfftfreq(n, 1 / SR)
    late = np.zeros((n, 2))
    for lo, hi, rt in bands:
        w = rng.standard_normal((n, 3))                                   # the two ears share the low notes of the tail
        c2 = {0: 0.95, 180: 0.8, 360: 0.5, 720: 0.3, 1440: 0.2, 2880: 0.15, 5760: 0.15}[lo]
        w = w[:, :2] * np.sqrt(1 - c2) + w[:, 2:] * np.sqrt(c2)
        W = np.fft.rfft(w, axis=0)
        c = np.sqrt(max(lo, 40) * hi)
        mask = np.exp(-0.5 * (np.log2(np.maximum(f, 1) / c) / 0.55) ** 2) if lo else 1 / (1 + (f / hi) ** 6)
        y = np.fft.irfft(W * mask[:, None], n, axis=0)
        y /= np.sqrt((y ** 2).mean())
        late += y * (10 ** (-3 * t / (rt * size)))[:, None] * {0: 0.55, 180: 0.8, 360: 1.0, 720: 1.0, 1440: 0.8, 2880: 0.5, 5760: 0.22}[lo]
    late *= (ease((t - 0.012) / 0.05))[:, None]
    late /= np.sqrt((late ** 2).sum() / 2)
    early = np.zeros((n, 2))
    for k in range(22):
        at = 0.011 + 0.075 * (k / 21) ** 1.25 * size + rng.uniform(-0.0015, 0.0015)
        g = 0.62 * np.exp(-at / 0.035) * rng.choice([-1, 1]) * rng.uniform(0.7, 1.1)
        a = rng.uniform(0.15, 0.85) * np.pi / 2
        early[int(at * SR)] += g * np.array([np.cos(a), np.sin(a)])
    early = sg.sosfilt(sg.butter(1, 5200, fs=SR, output="sos"), early, axis=0)
    early /= np.sqrt((early ** 2).sum() / 2)
    ir = 0.5 * early + 0.87 * late
    u = np.log2(np.maximum(f, 20) / 20)                                    # no note of the scale may ring louder than its neighbours:
    grid = np.arange(0, 10, 1 / 120)                                       # the energy is evened out to a twelfth of an octave, twice
    for _ in range(3):
        H = np.fft.rfft(ir, axis=0)
        e = np.interp(grid, u[1:], ndi.gaussian_filter1d((np.abs(H[1:]) ** 2).sum(1), 3))
        e = np.log(ndi.gaussian_filter1d(e, 4, mode="nearest") + 1e-12)
        want = ndi.gaussian_filter1d(e, 80, mode="nearest")
        ir = np.fft.irfft(H * np.exp(0.5 * np.interp(u, grid, np.clip(want - e, -2.3, 2.3)))[:, None], n, axis=0)
        ir *= ease((3.35 * size - t) / 0.2)[:, None]
    H = np.abs(np.fft.rfft(ir, axis=0)) ** 2                               # a held note in the middle comes back as loud as it went in
    return (ir / np.sqrt(H[(f > 150) & (f < 2000)].mean())).astype(np.float32)


def reverb(x, ir):
    return np.stack([sg.oaconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1).astype(np.float32)


class Bus:
    """One stem: what is played into it, near and far, and the room around it."""

    def __init__(self, dur):
        self.n = int(dur * SR)
        self.dry = np.zeros((self.n, 2), np.float32)
        self.wet = np.zeros((self.n, 2), np.float32)

    def add(self, part, gain=0.0, pan=0.0, wet=0.35, lo=None, hi=None, width=1.0):
        t0, x = part
        x = x.astype(np.float32)
        if lo:
            x = sg.sosfilt(sg.butter(4, lo, "high", fs=SR, output="sos"), x, axis=0)
        if hi:
            x = sg.sosfilt(sg.butter(2, hi, fs=SR, output="sos"), x, axis=0)
        mid, side = x.mean(1), (x[:, 0] - x[:, 1]) / 2 * width
        a = (pan + 1) * np.pi / 4
        y = np.stack([mid * np.cos(a) * 1.414 + side, mid * np.sin(a) * 1.414 - side], 1) * amp(gain)
        i = int(round(t0 * SR))
        if i < 0:
            y, i = y[-i:], 0
        y = y[:max(0, self.n - i)]
        self.dry[i:i + len(y)] += (y * np.sqrt(1 - wet)).astype(np.float32)
        self.wet[i:i + len(y)] += (y * np.sqrt(wet)).astype(np.float32)

    def render(self, ir):
        return self.dry + reverb(self.wet, ir)


# ---------------------------------------------------------------------------------------------------- measuring
def lufs(x):
    """Integrated loudness (BS.1770-4 gating), and the 0.4 s and 3 s curves (every 0.1 s)."""
    k = kweight(x.astype(np.float64))
    e = np.concatenate([[0], np.cumsum((k ** 2).sum(1))])
    hop = SR // 10

    def curve(w):
        i = np.arange(0, max(1, len(x) - w), hop)
        return -0.691 + 10 * np.log10((e[np.minimum(i + w, len(x))] - e[i]) / w + 1e-12)
    mom, short = curve(int(0.4 * SR)), curve(3 * SR)
    g = mom[mom > -70]
    if not len(g):
        return -99.0, mom, short
    p = 10 ** ((g + 0.691) / 10)
    g2 = g[g > -0.691 + 10 * np.log10(p.mean()) - 10]
    return float(-0.691 + 10 * np.log10((10 ** ((g2 + 0.691) / 10)).mean())), mom, short


def true_peak(x):
    return float(db(max(np.abs(sg.resample_poly(x[i:i + SR * 10], 4, 1, axis=0)).max() for i in range(0, len(x), SR * 10))))


def limiter(x, ceiling=-1.5, look=0.004, release=0.12):
    """Look-ahead peak limiter on the 4x signal; it only moves when something passes the ceiling."""
    pk = np.abs(sg.resample_poly(x, 4, 1, axis=0)).max(1)
    pk = pk[:len(x) * 4].reshape(-1, 4).max(1)
    need = np.minimum(1, amp(ceiling) / np.maximum(pk, 1e-9))
    w = int(look * SR)
    g = ndi.minimum_filter1d(need, 2 * w + 1)
    g = _release(g, float(np.exp(-1 / (release * SR))))
    return (x * ndi.uniform_filter1d(g, w)[:, None]).astype(np.float32), float(db(g.min()))


@njit(cache=True)
def _release(g, c):
    y = np.empty_like(g)
    s = 1.0
    for i in range(len(g)):
        s = g[i] if g[i] < s else g[i] + (s - g[i]) * c
        y[i] = s
    return y


def jumps(x):
    """The steepest rises: dB between one 0.1 s and the loudest of the second before it, for what is not near silence."""
    k = kweight(x.astype(np.float64))
    h = SR // 10
    n = len(k) // h
    e = 10 * np.log10((k[:n * h] ** 2).sum(1).reshape(n, h).mean(1) + 1e-10)
    r = np.array([e[i] - e[max(0, i - 10):i].max() if i else 0 for i in range(n)])
    r[e < np.percentile(e, 95) - 24] = 0
    i = np.argsort(-r)[:3]
    return [(round(float(j) / 10, 1), round(float(r[j]), 1)) for j in i]


def clicks(x):
    """Single samples that stand out of their surroundings in the top octave (a cut, a wrong joint)."""
    y = np.abs(sg.sosfilt(sg.butter(4, 9000, "high", fs=SR, output="sos"), x.mean(1)))
    med = ndi.uniform_filter1d(y, 2400) + 1e-7
    i = np.flatnonzero((y > 14 * med) & (y > amp(-62)))
    out = []
    for j in i:
        if not out or j - out[-1] > SR // 10:
            out.append(int(j))
    return [round(j / SR, 3) for j in out]


def report(x, name=""):
    i, mom, short = lufs(x)
    s = short[short > i - 25]
    return dict(name=name, seconds=round(len(x) / SR, 2), lufs=round(i, 1), true_peak=round(true_peak(x), 2), peak=round(float(db(np.abs(x).max())), 2),
                range_lu=round(float(np.percentile(s, 95) - np.percentile(s, 10)), 1), loudest_3s=round(float(short.max()), 1),
                steepest_rises=jumps(x), clicks=clicks(x)[:8], dc=round(float(np.abs(x.mean(0)).max()), 6))


if __name__ == "__main__":
    print(json.dumps({k: len(bank(k)) for k in BANKS}, indent=1))
