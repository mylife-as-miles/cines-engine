#!/usr/bin/env python3
"""SISYPHUS's soundtrack, built from the effects made locally (audio/gen/) on the
cue sheet below, as design/SOUND_BIBLE.md lays it out: no music, the breath as
the film's voice, the wind continuous under every cut, the impact carried
across the ink-to-live cut.

Each cue names a take, the film time its sync point lands on (a time in the
take: its onset by default), a level (the take's active RMS, dBFS, before the
master) and optional trims, fades and filters. Clipped takes (the impact) are
repaired first by cubic interpolation over the clipped runs and then scaled,
never clipped again. The master is one linear gain to -16 LUFS plus a
lookahead true-peak limiter (4x oversampled) with a -1.5 dBTP ceiling, the
handbook's recipe.

Run with the earshot venv (it has pyloudnorm):
  ~/leonxlnx/earshot/.venv/bin/python tools/mix.py --c1 33.042 --l2 59.083 --title 88.125 \
      --end 90.125 --out out/cut/mix.wav
"""
import argparse
import glob
import os

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy import interpolate, ndimage, signal

SR = 48000
GEN = os.path.join(os.path.dirname(__file__), '..', 'audio', 'gen')
TARGET_I, MAX_TP = -16.0, -1.5
BREATH_CEIL, FX_CEIL = -15.0, -12.0   # stem ceilings before the master gain (dBTP)


def db(v):
    return 20 * np.log10(max(float(v), 1e-12))


def lin(d):
    return 10 ** (d / 20)


def declip(x, thr=0.995):
    """Rebuild clipped runs with a cubic through their unclipped neighbours."""
    y = x.copy()
    for ch in range(y.shape[1]):
        c = y[:, ch]
        bad = np.abs(c) >= thr
        if not bad.any():
            continue
        good = np.flatnonzero(~bad)
        f = interpolate.CubicSpline(good, c[good])
        idx = np.flatnonzero(bad)
        c[idx] = f(idx)
    return y


def load(name):
    path = glob.glob(os.path.join(GEN, name + '*.wav'))[0]
    x, sr = sf.read(path, always_2d=True)
    x = x.astype(np.float64)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    if np.abs(x).max() >= 0.995:
        x = declip(x)
    if sr != SR:
        x = signal.resample_poly(x, SR // 100, sr // 100, axis=0)
    return x


def env(x, win=0.05):
    m = np.sqrt(ndimage.uniform_filter1d((x ** 2).mean(1), int(win * SR)))
    return m


def onset(x):
    e = env(x)
    return float(np.argmax(e > e.max() * 0.5)) / SR


def active_rms(x):
    e = env(x)
    keep = e > e.max() * lin(-30)
    return db(np.sqrt((x[keep] ** 2).mean())) if keep.any() else -120.0


def filt(x, hp=None, lp=None):
    if hp:
        b, a = signal.butter(2, hp / (SR / 2), 'high')
        x = signal.lfilter(b, a, x, axis=0)
    if lp:
        b, a = signal.butter(2, lp / (SR / 2), 'low')
        x = signal.lfilter(b, a, x, axis=0)
    return x


def fades(x, fi=0.02, fo=0.02):
    n = len(x)
    a, b = max(1, int(fi * SR)), max(1, int(fo * SR))
    g = np.ones(n)
    g[:min(a, n)] = np.sin(np.linspace(0, np.pi / 2, min(a, n))) ** 2
    g[-min(b, n):] = np.minimum(g[-min(b, n):], np.cos(np.linspace(0, np.pi / 2, min(b, n))) ** 2)
    return x * g[:, None]


def cue(bus, name, t, lvl, sync=None, a=None, b=None, fi=0.02, fo=0.05, hp=None, lp=None):
    """Place take `name` so its sync point (default: onset) lands at film time t."""
    x = load(name)
    s = onset(x) if sync is None else sync
    x = filt(x, hp, lp)
    x = x * lin(lvl - active_rms(x))
    i0 = int((a or 0) * SR)
    i1 = int(b * SR) if b else len(x)
    seg = fades(x[i0:i1], fi, fo)
    start = int((t - s + (a or 0)) * SR)
    if start < 0:
        seg = seg[-start:]
        start = 0
    end = min(len(bus), start + len(seg))
    bus[start:end] += seg[:end - start]


def wind_bed(n, auto):
    takes = [load(f'wind_bed_s5{k}') for k in (1, 2, 3)]
    xf = int(1.5 * SR)
    out = np.zeros((0, 2))
    k = 0
    while len(out) < n + xf:
        t = takes[k % 3][int(0.3 * SR):]
        t = t * lin(-36 - active_rms(t))
        if len(out) == 0:
            out = t
        else:
            ramp = np.sin(np.linspace(0, np.pi / 2, xf))[:, None] ** 2
            out = np.concatenate([out[:-xf], out[-xf:] * (1 - ramp) + t[:xf] * ramp, t[xf:]])
        k += 1
    out = out[:n]
    tt = np.arange(n) / SR
    pts = np.array(auto)
    g = np.interp(tt, pts[:, 0], pts[:, 1])
    return out * (10 ** (g / 20))[:, None]


def limiter(x, ceiling_db, lookahead=0.005, release=0.15):
    """True-peak limiter (from the-weight-of-heaven/tools/mix_bell.py): gain from the 4x oversampled peak,
    looking ahead, slow release."""
    c = lin(ceiling_db - 0.08)
    os4 = np.abs(signal.resample_poly(x, 4, 1, axis=0)).max(1)
    pk = os4[:len(x) * 4].reshape(len(x), 4).max(1)
    pk = np.maximum(pk, np.abs(x).max(1))
    pk = ndimage.maximum_filter1d(pk, 3)
    req = np.minimum(1.0, c / np.maximum(pk, 1e-12))
    if req.min() >= 1.0:
        return x.copy(), np.ones(len(x))
    L = int(lookahead * SR)
    g1 = ndimage.minimum_filter1d(req, L + 1, origin=-(L // 2))
    g1 = np.minimum(g1, ndimage.minimum_filter1d(req, 2 * L + 1))
    coef = np.exp(-1 / (release * SR))
    g2 = np.empty_like(g1)
    prev = 1.0
    for i in range(len(g1)):
        v = 1 - (1 - prev) * coef
        prev = g1[i] if g1[i] < v else v
        g2[i] = prev
    g = ndimage.uniform_filter1d(g2, L)
    g = np.minimum(g, 1.0)
    return x * g[:, None], g


def build(c1, l2, title, end):
    n = int(end * SR)
    fx = np.zeros((n, 2))
    br = np.zeros((n, 2))
    T = lambda s: s  # film time

    # ---- L1, 0:00-0:33 ------------------------------------------------------
    cue(fx, 'rumble_low_s11', 1.6, -40, lp=90, fi=0.8, fo=1.2, b=4.0)              # 01 the clay hardens
    cue(fx, 'palm_on_stone_s21', 5.25, -34)                                         # 02 palms settle
    cue(br, 'breath_inhale_s121', 6.7, -27, fo=0.3)                                 # the motif inhale
    cue(br, 'breath_exhale_s132', 10.05, -26, fo=0.4)                               # exhale and push
    cue(fx, 'stone_scrape_s41', 10.15, -33, a=0.3, b=2.3, fi=0.08, fo=0.4)
    cue(fx, 'grit_foot_s31', 10.4, -36)
    for k, t in enumerate((12.6, 14.9)):                                             # 03 the ascent
        cue(br, ('breath_exhale_s131', 'breath_exhale_s132')[k % 2], t, -28, fo=0.4)
        cue(fx, 'stone_scrape_s43', t + 0.1, -34, a=1.0 + 2 * k, b=2.4 + 2 * k, fi=0.1, fo=0.4)
        cue(fx, ('grit_foot_s32', 'grit_foot_s31')[k % 2], t + 0.35, -37)
    cue(br, 'breath_inhale_s122', 13.9, -30, fo=0.3)
    cue(br, 'breath_inhale_s123', 16.2, -30, fo=0.3)
    cue(br, 'breath_effort_s113', 17.2, -34, sync=0.5, b=3.6, fo=0.8)              # the pause: only ribs
    cue(fx, 'grit_foot_s32', 20.5, -36)                                             # 04 the footing
    cue(fx, 'gravel_slip_s62', 21.6, -34)
    cue(br, 'breath_exhale_s131', 22.7, -25, fo=0.5)
    cue(fx, 'grit_foot_s31', 23.1, -37)
    cue(fx, 'stone_scrape_s41', 24.1, -34, a=3.0, b=5.6, fi=0.15, fo=0.5)
    cue(br, 'breath_exhale_s132', 24.3, -28, fo=0.4)
    cue(br, 'breath_effort_s111', 26.9, -25, sync=0.5, b=4.6, fi=0.3, fo=0.6)       # 05 the eye: breath to the front
    cue(br, 'breath_inhale_s121', 32.2, -24, fo=0.05, b=1.25)                       # caught at its top, across the cut

    # ---- C1, 0:33-0:59 (times in C1 + c1) ---------------------------------------
    cue(br, 'breath_exhale_s131', c1 + 0.35, -26, fo=0.5)                           # the drawn eye completes it
    cue(br, 'breath_effort_s112', c1 + 2.0, -27, sync=0.5, b=6.0, fi=0.2, fo=0.6)   # colour cel: working rhythm
    for k, t in enumerate((3.2, 5.4, 7.4)):
        cue(fx, 'stone_scrape_s42', c1 + t, -34, a=0.2 + 2.5 * k, b=1.9 + 2.5 * k, fi=0.08, fo=0.3, hp=250)
    cue(br, 'breath_effort_s113', c1 + 10.2, -27, sync=0.5, b=7.4, fi=0.2, fo=0.5)  # ink: faster, less regular
    for k, t in enumerate((10.6, 12.3, 13.8, 15.4, 16.6)):
        cue(fx, 'stone_scrape_s43', c1 + t, -32, a=0.5 + 1.6 * k, b=1.6 + 1.6 * k, fi=0.04, fo=0.2, hp=400)
    cue(br, 'grunt_s142', c1 + 17.6, -27)                                           # the reduction: sparse, dry
    cue(br, 'breath_exhale_s132', c1 + 19.4, -29, fo=0.4)
    cue(br, 'grunt_s141', c1 + 21.0, -26)                                           # the stretch up the arc
    cue(br, 'breath_inhale_s123', c1 + 22.9, -27, fo=0.15, b=1.2)                   # it tips; the grip opens
    cue(fx, 'stone_scrape_s43', c1 + 23.4, -30, a=5.0, b=7.6, fi=0.3, fo=0.05, hp=150)   # the roll, on ones
    cue(fx, 'impact_roll_s73', l2, -25, sync=4.14, a=3.3, fi=0.6, fo=1.5)           # the strike, across the cut

    # ---- L2, 0:59-1:28 (times in L2 + l2) ---------------------------------------
    cue(fx, 'impact_roll_s71', l2 + 1.0, -30, sync=4.92, a=4.6, fi=0.05, fo=2.0, lp=900)  # the bounce, receding
    cue(fx, 'dust_settle_s81', l2 + 1.5, -40, fo=0.8)
    cue(fx, 'dust_settle_s82', l2 + 3.2, -42, fo=0.8)
    cue(br, 'breath_exhale_s131', l2 + 7.0, -34, fo=0.6)                            # one small breath out
    cue(fx, 'footsteps_bare_s92', l2 + 11.0, -47, sync=0.34, b=3.9, fo=0.4, lp=2500)    # distant, unhurried
    cue(br, 'breath_exhale_s132', l2 + 15.3, -32, fo=0.8)                           # the long exhale at his palm
    cue(fx, 'footsteps_bare_s91', l2 + 17.0, -47, sync=2.6, a=2.2, b=5.2, fo=0.5, lp=2500)
    cue(fx, 'footsteps_bare_s92', l2 + 19.2, -43, sync=0.34, b=2.6, fo=0.3, lp=5000)
    cue(fx, 'grit_foot_s31', l2 + 21.6, -38)                                        # the last two steps, close
    cue(fx, 'grit_foot_s32', l2 + 22.2, -44)
    cue(fx, 'wool_rustle_s102', l2 + 22.5, -36)
    cue(fx, 'palm_on_stone_s22', l2 + 24.3, -33)
    cue(fx, 'grit_foot_s32', l2 + 25.8, -38)
    cue(br, 'breath_inhale_s121', l2 + 26.7, -27, fo=0.05, b=1.6)                   # the motif, the same file

    wind = wind_bed(n, [(0, -60), (0.6, -40), (3.5, -3), (c1 - 0.5, 0), (c1 + 9.0, -2), (c1 + 11.0, -5),
                        (l2 - 0.5, -5), (l2 + 0.5, 0), (title, -1), (end - 0.2, -40), (end, -60)])
    # tame the crest of the close sounds before the master, as a voice would be compressed: breath and effects
    # each go through the same lookahead limiter with a slow release, so the master's limiter only shaves
    br, _ = limiter(br, BREATH_CEIL, release=0.25)
    fx, _ = limiter(fx, FX_CEIL, release=0.25)
    return {'wind': wind, 'fx': fx, 'breath': br}


def integrated(x):
    return pyln.Meter(SR).integrated_loudness(x)


def master(stems):
    pre = sum(stems.values())
    gain = TARGET_I - integrated(pre)
    for _ in range(6):
        y, g = limiter(pre * lin(gain), MAX_TP - 0.5)
        err = TARGET_I - integrated(y)
        if abs(err) < 0.05:
            break
        gain += err
    work = float((g < lin(-3)).mean()) * 100
    return y, gain, work


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--c1', type=float, required=True)
    ap.add_argument('--l2', type=float, required=True)
    ap.add_argument('--title', type=float, required=True)
    ap.add_argument('--end', type=float, required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    stems = build(a.c1, a.l2, a.title, a.end)
    for k, v in stems.items():
        print(f'stem {k}: peak {db(np.abs(v).max()):.1f} dBFS')
    y, gain, work = master(stems)
    sf.write(a.out, y.astype(np.float32), SR, subtype='FLOAT')
    print(f'master gain {gain:+.1f} dB; limiter over 3 dB {work:.2f} % of the time; '
          f'integrated {integrated(y):.1f} LUFS; sample peak {db(np.abs(y).max()):.2f} dBFS')


if __name__ == '__main__':
    main()
