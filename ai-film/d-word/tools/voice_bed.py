"""Take an old line out of a take's sound, keeping the take's background, ready for the new line to be laid in.

Uses the split from tools/separate_dialogue.py (out/voice/K0N_voice.wav + K0N_bg.wav == the take's sound at 48 kHz)
and the line spans of edit/voice/lines.json. For a line spoken over start-end:

    bed = voice * (1 - w) + bg + fill * w

w is 1 over start-end with 30 ms raised-cosine ramps just outside each edge, so outside the line nothing changes
(sample for sample the take's own sound) and inside it only the voice stem goes.

`fill` is the room tone the line's window loses with the voice stem. While someone speaks, Demucs hands the room's
steady sound under the words (the hiss and hum that come with the CapCut voices, a corridor's air) to the voice stem
along with the words, so the background stem alone is 13-26 dB quieter under a line than the room beside it (K09,
K11). The fill is the take's own room tone: grains of the steadiest 0.2 s of the take's sound (voice + bg) within
1.5 s of the line (outside every line, in the line's own shot where there is such a stretch), laid end to end with
sine crossfades, then shaped band by band so that it only adds what the background stem lacks under the line (the
room's spectrum minus the background stem's median spectrum in the window; nothing where the background stem already
holds the room). Effects in the background stem under the line (keys, thumps, chimes) stay as they are.

`cap` holds down what is left of the old voice in the background stem (30-46 dB under it on K11, but 19-22 dB on a
few short loud words such as K06's "No."): in the window, in the time-frequency bins where the old voice is 10 dB or
more over the room, the background stem may be no louder than the room's own spectrum there. Bins away from the voice
are untouched.

The new line is then added on top of the bed over start-end. Several lines in one take: pass all their ids at once.

Usage: voice_bed.py K11 L50[,L51...] OUT.wav [--no-fill] [--no-cap]
(writes the whole take's sound, 48 kHz float WAV, with those lines taken out)
"""
import argparse
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import istft, stft

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
NFFT, HOP = 2048, 512


def load(take, d=os.path.join(ROOT, "out/voice")):
    v, sr = sf.read(os.path.join(d, f"{take}_voice.wav"), dtype="float64")
    b, _ = sf.read(os.path.join(d, f"{take}_bg.wav"), dtype="float64")
    assert sr == SR
    return v, b


TAKE_VIDEO = {f"K{n:02d}": f"out/takes/K{n:02d}_cel.mp4" for n in range(1, 15)}
TAKE_VIDEO["K13_raw"] = "out/takes/K13_quickclean.mp4"


def cuts_of(take, thr=23.0):
    """The take's picture cuts (s): frames whose 64x36 grey thumbnail changes by more than thr on average."""
    import cv2
    cap = cv2.VideoCapture(os.path.join(ROOT, TAKE_VIDEO[take]))
    fps = cap.get(cv2.CAP_PROP_FPS)
    prev, i, cuts = None, 0, []
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (64, 36), interpolation=cv2.INTER_AREA).astype(float)
        if prev is not None and np.mean(np.abs(g - prev)) > thr:
            cuts.append(i / fps)
        prev, i = g, i + 1
    return cuts


def lines_of(take):
    tk = take.split("_")[0]
    return [ln for ln in json.load(open(os.path.join(ROOT, "edit/voice/lines.json"))) if ln["take"] == tk]


def ramp_window(n, s0, s1, r=0.03):
    t = np.arange(n) / SR
    w = np.zeros(n)
    w[(t >= s0) & (t <= s1)] = 1
    a = (t > s0 - r) & (t < s0)
    w[a] = 0.5 - 0.5 * np.cos(np.pi * (t[a] - (s0 - r)) / r)
    c = (t > s1) & (t < s1 + r)
    w[c] = 0.5 + 0.5 * np.cos(np.pi * (t[c] - s1) / r)
    return w


def unsteadiness(x):
    """The spread (std, dB) of x's 20 ms levels: about 2 dB for room tone, far more for speech, breaths, knocks."""
    n = int(0.02 * SR)
    lv = [10 * np.log10(np.mean(x[i:i + n] ** 2) + 1e-20) for i in range(0, len(x) - n + 1, n)]
    return float(np.std(lv))


def fill_span(mix, lines, s0, s1, cuts=(), reach=1.5, length=0.2, max_std=3.5):
    """The steadiest `length` s of the take's sound within `reach` s of the line (wider, up to 4 s, if none),
    outside every line padded by 0.1 s, at least 10 dB under the line, in the line's own shot (between the cuts
    around its middle) if there is one there; None if nothing is steady enough."""
    free = np.ones(len(mix), bool)
    for ln in lines:
        free[max(0, int((ln["start"] - 0.1) * SR)):int((ln["end"] + 0.1) * SR)] = False
    mid = (s0 + s1) / 2
    a = max([0.0] + [c for c in cuts if c <= mid])
    z = min([len(mix) / SR] + [c for c in cuts if c > mid])
    shot = np.zeros(len(mix), bool)
    shot[int(a * SR):int(z * SR)] = True
    for f in (free & shot, free):
        span = _steadiest(mix, f, s0, s1, reach, length, max_std)
        if span is not None:
            return span
    return None


def _steadiest(mix, free, s0, s1, reach, length, max_std):
    """The steadiest `length` s inside `free` near s0-s1 (see fill_span)."""
    n, step = int(length * SR), int(0.025 * SR)
    seg_line = mix[int(s0 * SR):int(s1 * SR)]
    cap = 10 * np.log10(np.mean(seg_line ** 2) + 1e-20) - 10
    for r in (reach, 3.0, 4.0):
        best = None
        for i in range(max(0, int((s0 - r) * SR)), min(len(mix) - n, int((s1 + r) * SR)), step):
            if not free[i:i + n].all():
                continue
            seg = mix[i:i + n]
            if 10 * np.log10(np.mean(seg ** 2) + 1e-20) > cap:
                continue
            u = unsteadiness(seg)
            if u <= max_std and (best is None or u < best[0]):
                best = (u, i)
        if best is not None:
            return best[1] / SR, (best[1] + n) / SR
    return None


def room_fill(src, n, seed=0, grain=0.1):
    """n samples of src's texture: grains of `grain` s from random places in src, sine windows at 50 % overlap
    (power kept for noise-like sound)."""
    rng = np.random.default_rng(seed)
    g = min(int(grain * SR), len(src)) // 2 * 2
    h = g // 2
    win = np.sin(np.pi * (np.arange(g) + 0.5) / g)[:, None]
    out = np.zeros((n + 2 * g, src.shape[1]))
    for k in range(0, n + h, h):
        j = rng.integers(0, len(src) - g + 1)
        out[k:k + g] += src[j:j + g] * win
    return out[h:h + n]


def shaped_fill(src, bg_win, n, seed=0):
    """room_fill(src, n), filtered band by band to what bg_win lacks of src's spectrum."""
    tex = room_fill(src, n, seed=seed)
    out = np.zeros_like(tex)
    for c in range(tex.shape[1]):
        _, _, S = stft(src[:, c], fs=SR, nperseg=NFFT, noverlap=NFFT - HOP)
        _, _, B = stft(bg_win[:, c], fs=SR, nperseg=NFFT, noverlap=NFFT - HOP)
        ps = np.mean(np.abs(S) ** 2, axis=1)
        pb = np.median(np.abs(B) ** 2, axis=1)
        g = np.sqrt(np.clip(ps - pb, 0, None) / (ps + 1e-20))
        g = np.convolve(g, np.ones(5) / 5, mode="same")
        _, _, T = stft(tex[:, c], fs=SR, nperseg=NFFT, noverlap=NFFT - HOP)
        _, y = istft(T * g[:, None], fs=SR, nperseg=NFFT, noverlap=NFFT - HOP)
        out[:, c] = y[:n] if len(y) >= n else np.pad(y, (0, n - len(y)))
    return out


def cap_leak(bg_seg, v_seg, src, over=10.0):
    """bg_seg with the old voice's leak held down: in the STFT bins where the voice stem is `over` times (10 dB) or
    more above the room's spectrum (src's), the background stem may be no louder than the room there."""
    out = np.zeros_like(bg_seg)
    for c in range(bg_seg.shape[1]):
        _, _, S = stft(src[:, c], fs=SR, nperseg=NFFT, noverlap=NFFT - HOP)
        ps = np.mean(np.abs(S) ** 2, axis=1)[:, None] + 1e-20
        _, _, B = stft(bg_seg[:, c], fs=SR, nperseg=NFFT, noverlap=NFFT - HOP)
        _, _, V = stft(v_seg[:, c], fs=SR, nperseg=NFFT, noverlap=NFFT - HOP)
        pb = np.abs(B) ** 2
        g = np.where((np.abs(V) ** 2 > over * ps) & (pb > ps), np.sqrt(ps / (pb + 1e-20)), 1.0)
        _, y = istft(B * g, fs=SR, nperseg=NFFT, noverlap=NFFT - HOP)
        n = len(bg_seg)
        out[:, c] = y[:n] if len(y) >= n else np.pad(y, (0, n - len(y)))
    return out


def make_bed(v, b, lines, ids, fill=True, cuts=(), cap=True):
    """The take's sound (voice + bg) with the lines `ids` taken out of the voice stem and, with fill, the room tone
    the background stem lacks laid in under each (from the line's own shot where it can: cuts = cuts_of(take));
    with cap, what is left of the old voice in the background stem held down to the room (cap_leak).
    Returns (bed, [(id, s0, s1, room-tone span or None)])."""
    mix = v + b
    keep_v = v.copy()
    bg = b.copy()
    fills = np.zeros_like(v)
    info = []
    for k, lid in enumerate(ids):
        ln = next(x for x in lines if x["id"] == lid)
        s0, s1 = ln["start"], ln["end"]
        w = ramp_window(len(b), s0, s1)[:, None]
        keep_v = keep_v * (1 - w)
        span = fill_span(mix, lines, s0, s1, cuts) if (fill or cap) else None
        if span is not None:
            src = mix[int(round(span[0] * SR)):int(round(span[1] * SR))]
            nz = np.flatnonzero(w[:, 0] > 0)
            i0, i1 = nz[0], nz[-1] + 1
            if cap:
                j0, j1 = max(0, i0 - NFFT), min(len(b), i1 + NFFT)
                capped = cap_leak(bg[j0:j1], v[j0:j1], src)
                bg[j0:j1] = bg[j0:j1] * (1 - w[j0:j1]) + capped * w[j0:j1]
            if fill:
                fills = fills * (1 - w)
                fills[i0:i1] += shaped_fill(src, bg[int(s0 * SR):int(s1 * SR)], i1 - i0, seed=k) * w[i0:i1]
        info.append((lid, s0, s1, span))
    return keep_v + bg + fills, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("take")
    ap.add_argument("ids")
    ap.add_argument("out")
    ap.add_argument("--no-fill", action="store_true")
    ap.add_argument("--no-cap", action="store_true")
    a = ap.parse_args()
    v, b = load(a.take)
    bed, info = make_bed(v, b, lines_of(a.take), a.ids.split(","), fill=not a.no_fill, cuts=cuts_of(a.take),
                         cap=not a.no_cap)
    for lid, s0, s1, span in info:
        print(f"{lid} {s0:.2f}-{s1:.2f}: old line out" + (f", room tone from the take at {span[0]:.2f}-"
                                                           f"{span[1]:.2f} s" if span else ", no fill"))
    sf.write(a.out, bed.astype(np.float32), SR, subtype="FLOAT")


if __name__ == "__main__":
    sys.exit(main())
