"""Take an old line out of a take's sound, keeping the take's background, ready for the new line to be laid in.

Uses the split from tools/separate_dialogue.py (out/voice/K0N_voice.wav + K0N_bg.wav == the take's sound at 48 kHz)
and the line spans of edit/voice/lines.json. For a line spoken over start-end:

    bed = voice * (1 - w) + bg + fill * w

w is 1 over start-end with 30 ms raised-cosine ramps just outside each edge, so outside the line nothing changes
(sample for sample the take's own sound) and inside it only the voice stem goes.

`fill` is the room tone the line's window loses with the voice stem. While someone speaks, Demucs hands the room's
steady sound under the words (the hiss and hum that come with the CapCut voices, a corridor's air) to the voice stem
along with the words, so the background stem alone is 13-26 dB quieter under a line than the room beside it (K09,
K11). The fill is the take's own room tone: grains of the quietest steady 0.2 s of the take's sound (voice + bg)
within 1.5 s before the line and of the same after it (outside every line, in the line's own shot where there is such
a stretch; see fill_span), each laid end to end with sine crossfades, the one crossfading into the other across the
line, then shaped band by band so that it only adds what the background stem lacks
under the line (the room's spectrum minus the background stem's median spectrum in the window; nothing where the
background stem already holds the room). Effects in the background stem under the line (keys, thumps, chimes) stay
as they are.

`cap` holds down what is left of the old voice in the background stem (30-46 dB under it on K11, but 19-22 dB on a
few short loud words such as K06's "No."): in the window, in the time-frequency bins where the old voice is 10 dB or
more over the room, the background stem may be no louder than the room's own spectrum there. Bins away from the voice
are untouched.

The new line is then added on top of the bed over start-end. Several lines in one take: pass all their ids at once.

Usage: voice_bed.py K11 L50[,L51...] OUT.wav [--no-fill] [--no-cap] [--fill-from L50=21.49-21.69,...]
                   [--span L39=5.84-6.56,...]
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


def fill_span(mix, lines, s0, s1, side, cuts=(), reach=1.5, length=0.2, max_std=3.5):
    """The room tone on one side of the line (side "before" or "after"): the quietest steady `length` s of the take's
    sound (20 ms levels within max_std dB) within `reach` s of the line on that side (wider, up to 4 s, if none),
    outside every line padded by 0.1 s, at least 10 dB under the line, in the line's own shot (between the cuts
    around its middle) if there is one there, unless one outside the shot is 6 dB quieter; None if nothing is steady
    enough. The quietest, not the nearest: the room is what is left when nothing else sounds (a breath or a laugh's
    tail can be steady too: K06's L28, where the only steady sound left before "Classic." in Stan's close-up is
    Piper's breath, 10 dB over the room)."""
    free = np.ones(len(mix), bool)
    for ln in lines:
        free[max(0, int((ln["start"] - 0.1) * SR)):int((ln["end"] + 0.1) * SR)] = False
    mid = (s0 + s1) / 2
    a = max([0.0] + [c for c in cuts if c <= mid])
    z = min([len(mix) / SR] + [c for c in cuts if c > mid])
    shot = np.zeros(len(mix), bool)
    shot[int(a * SR):int(z * SR)] = True
    inside = _quietest_steady(mix, free & shot, s0, s1, side, reach, length, max_std)
    anywhere = _quietest_steady(mix, free, s0, s1, side, reach, length, max_std)
    if inside is None or anywhere is None:
        return inside or anywhere
    lev = lambda sp: 10 * np.log10(np.mean(mix[int(sp[0] * SR):int(sp[1] * SR)] ** 2) + 1e-20)  # noqa: E731
    return anywhere if lev(anywhere) < lev(inside) - 6 else inside


def fill_spans(mix, lines, s0, s1, cuts=()):
    """(room tone before the line, room tone after it); either may be None."""
    return fill_span(mix, lines, s0, s1, "before", cuts), fill_span(mix, lines, s0, s1, "after", cuts)


def _quietest_steady(mix, free, s0, s1, side, reach, length, max_std):
    """See fill_span."""
    n, step = int(length * SR), int(0.025 * SR)
    seg_line = mix[int(s0 * SR):int(s1 * SR)]
    cap = 10 * np.log10(np.mean(seg_line ** 2) + 1e-20) - 10
    for r in (reach, 3.0, 4.0):
        if side == "before":
            lo, hi = max(0, int((s0 - r) * SR)), int(s0 * SR) - n
        else:
            lo, hi = int(s1 * SR), min(len(mix), int((s1 + r) * SR)) - n
        best = None
        for i in range(lo, hi + 1, step):
            if not free[i:i + n].all():
                continue
            seg = mix[i:i + n]
            lev = 10 * np.log10(np.mean(seg ** 2) + 1e-20)
            if lev > cap or unsteadiness(seg) > max_std:
                continue
            if best is None or lev < best[0]:
                best = (lev, i)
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


def spectrum(src):
    """Mean power spectrum of src per channel, (freqs, channels)."""
    return np.stack([np.mean(np.abs(stft(src[:, c], fs=SR, nperseg=NFFT, noverlap=NFFT - HOP)[2]) ** 2, axis=1)
                     for c in range(src.shape[1])], axis=1)


def room_spectrum(spans_src, n_frames, x0, x1):
    """The room's power spectrum per STFT frame of a segment, (freqs, frames, channels): the room before the line
    crossfading (in power) into the room after it between frames x0 and x1; one room if only one is known."""
    sb, sa = [spectrum(s) if s is not None else None for s in spans_src]
    sb = sa if sb is None else sb
    sa = sb if sa is None else sa
    x = np.clip((np.arange(n_frames) - x0) / max(x1 - x0, 1), 0, 1)[None, :, None]
    return sb[:, None, :] * (1 - x) + sa[:, None, :] * x


def cap_leak(bg_seg, v_seg, spans_src, i0, i1, over=10.0):
    """bg_seg with the old voice's leak held down: in the STFT bins where the voice stem is `over` times (10 dB) or
    more above the room's spectrum (room_spectrum; the line runs from sample i0 to i1 of the segment), the background
    stem may be no louder than the room there."""
    out = np.zeros_like(bg_seg)
    for c in range(bg_seg.shape[1]):
        _, _, B = stft(bg_seg[:, c], fs=SR, nperseg=NFFT, noverlap=NFFT - HOP)
        _, _, V = stft(v_seg[:, c], fs=SR, nperseg=NFFT, noverlap=NFFT - HOP)
        ps = room_spectrum(spans_src, B.shape[1], i0 / HOP, i1 / HOP)[:, :, c] + 1e-20
        pb = np.abs(B) ** 2
        g = np.where((np.abs(V) ** 2 > over * ps) & (pb > ps), np.sqrt(ps / (pb + 1e-20)), 1.0)
        _, y = istft(B * g, fs=SR, nperseg=NFFT, noverlap=NFFT - HOP)
        n = len(bg_seg)
        out[:, c] = y[:n] if len(y) >= n else np.pad(y, (0, n - len(y)))
    return out


def make_bed(v, b, lines, ids, fill=True, cuts=(), cap=True, fill_from=None, span_of=None):
    """The take's sound (voice + bg) with the lines `ids` taken out of the voice stem; with cap, what is left of the
    old voice in the background stem held down to the room (cap_leak); with fill, the room tone the background stem
    lacks laid in under each line, crossfading from the room just before the line to the room just after it (from the
    line's own shot where it can: cuts = cuts_of(take)), so a room that changes across the line (K04's cheer fading
    to silence under L17) changes in the bed too. fill_from: {line id: (t0, t1)} to take a line's room tone from one
    span chosen by ear instead. span_of: {line id: (s0, s1)} to take a line out over other times than lines.json's
    (e.g. L39 to 6.56 s, where the "s" of "updates" runs on past the measured end).
    Returns (bed, [(id, s0, s1, (span before, span after))])."""
    mix = v + b
    keep_v = v.copy()
    bg = b.copy()
    fills = np.zeros_like(v)
    info = []
    cut = lambda sp: mix[int(round(sp[0] * SR)):int(round(sp[1] * SR))]  # noqa: E731
    for k, lid in enumerate(ids):
        ln = next(x for x in lines if x["id"] == lid)
        s0, s1 = span_of[lid] if span_of and lid in span_of else (ln["start"], ln["end"])
        w = ramp_window(len(b), s0, s1)[:, None]
        keep_v = keep_v * (1 - w)
        if fill_from and lid in fill_from:
            spans = (tuple(fill_from[lid]), tuple(fill_from[lid]))
        elif fill or cap:
            spans = fill_spans(mix, lines, s0, s1, cuts)
        else:
            spans = (None, None)
        have = [sp for sp in spans if sp is not None]
        if have:
            nz = np.flatnonzero(w[:, 0] > 0)
            i0, i1 = nz[0], nz[-1] + 1
            if cap:
                j0, j1 = max(0, i0 - NFFT), min(len(b), i1 + NFFT)
                srcs = [cut(sp) if sp is not None else None for sp in spans]
                capped = cap_leak(bg[j0:j1], v[j0:j1], srcs, i0 - j0, i1 - j0)
                bg[j0:j1] = bg[j0:j1] * (1 - w[j0:j1]) + capped * w[j0:j1]
            if fill:
                bw = bg[int(s0 * SR):int(s1 * SR)]
                parts = [shaped_fill(cut(sp), bw, i1 - i0, seed=2 * k + j) if sp is not None else None
                         for j, sp in enumerate(spans)]
                x = np.linspace(0, 1, i1 - i0)[:, None]
                if parts[0] is None:
                    f = parts[1]
                elif parts[1] is None:
                    f = parts[0]
                else:
                    f = parts[0] * np.sqrt(1 - x) + parts[1] * np.sqrt(x)
                fills = fills * (1 - w)
                fills[i0:i1] += f * w[i0:i1]
        info.append((lid, s0, s1, spans))
    return keep_v + bg + fills, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("take")
    ap.add_argument("ids")
    ap.add_argument("out")
    ap.add_argument("--no-fill", action="store_true")
    ap.add_argument("--no-cap", action="store_true")
    ap.add_argument("--fill-from", default="", help="room tone spans chosen by ear: L28=13.16-13.36[,L30=...]")
    ap.add_argument("--span", default="", help="other spans to take out: L39=5.84-6.56[,L21=17.77-18.22]")
    a = ap.parse_args()

    def spans_arg(arg):
        return {k: tuple(map(float, x.split("-"))) for k, x in (e.split("=") for e in arg.split(",") if e)}

    ff, so = spans_arg(a.fill_from), spans_arg(a.span)
    v, b = load(a.take)
    bed, info = make_bed(v, b, lines_of(a.take), a.ids.split(","), fill=not a.no_fill, cuts=cuts_of(a.take),
                         cap=not a.no_cap, fill_from=ff, span_of=so)
    for lid, s0, s1, spans in info:
        rt = " and ".join(f"{sp[0]:.2f}-{sp[1]:.2f} s" for sp in spans if sp is not None) or "none found"
        print(f"{lid} {s0:.2f}-{s1:.2f}: old line out; room tone from the take at {rt}")
    sf.write(a.out, bed.astype(np.float32), SR, subtype="FLOAT")


if __name__ == "__main__":
    sys.exit(main())
