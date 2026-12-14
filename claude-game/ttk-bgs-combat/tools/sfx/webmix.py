"""The fight's master chain as the browser runs it (storm/mixer.mjs), for levelling and the review renders.

storm/mixer.mjs: bus gains (sfx -3, music -9, voice 0, ui -8 dB) into a glue DynamicsCompressorNode (threshold -12,
knee 12, ratio 2, attack 5 ms, release 150 ms), a gain node that takes its make-up gain back, then a limiter
DynamicsCompressorNode (threshold -3, knee 0, ratio 20, attack 1 ms, release 80 ms) and a gain node that takes its
make-up back too. The Web Audio compressor (spec section 'DynamicsCompressorNode', Chromium's DynamicsCompressorKernel)
adds an automatic make-up gain of (1 / curve(0 dBFS))^0.6; the mixer cancels it with COMPRESSOR_MAKEUP (glue 1.708 dB,
limiter 1.710 dB, measured in Chrome with an OfflineAudioContext), so the chain is unity below -12 dBFS. The static
curve (soft knee k solved for the ratio's slope at the knee's end) and the make-up are the spec's; the envelope here is
a simpler attack/release follower in dB on the 6 ms pre-delayed signal, close enough to level by, not a bit-exact model.

The scholar's voice lines play on the mixer's voice bus (0 dB), through the same glue and limiter.

The mixer also ducks the music bus under the voice (DUCK: depth -5 dB, attack 60 ms, release 550 ms; it was -9 dB
before round 2). Nothing here plays music, so the duck is not emulated: the effects are levelled against the voice
alone, and the review exchange has no music (tools/review/combine_exchange.py adds the score).
"""
import math

import numpy as np

SR = 48000
BUSES = {'sfx': -3.0, 'music': -9.0, 'voice': 0.0, 'ui': -8.0}
GLUE = dict(threshold=-12.0, knee=12.0, ratio=2.0, attack=0.005, release=0.15)
LIMIT = dict(threshold=-3.0, knee=0.0, ratio=20.0, attack=0.001, release=0.08)
COMPRESSOR_MAKEUP = {'glue': 1.708, 'limit': 1.710}   # dB, storm/mixer.mjs (taken back after each compressor)
DUCK = dict(depth=-5.0, attack=0.06, release=0.55)   # storm/mixer.mjs, music bus only: documented, not emulated
VOICE_HTML_DB = 20 * math.log10(0.74)   # the old HTMLAudioElement voice path, kept for comparison
PREDELAY = 0.006
BLOCK = 32


def lin(db):
    return 10 ** (db / 20)


def dbs(x):
    return 20 * math.log10(max(x, 1e-12))


class Curve:
    """The spec's static compression curve and makeup gain for one DynamicsCompressorNode."""

    def __init__(self, threshold, knee, ratio, **_):
        self.t_lin, self.slope = lin(threshold), 1 / ratio
        self.knee_db = threshold + knee
        self.knee_lin = lin(self.knee_db)
        lo, hi, k = 0.1, 10000.0, 5.0
        for _ in range(15):
            if self.slope_at(self.knee_lin, k) < self.slope:
                hi = k
            else:
                lo = k
            k = math.sqrt(lo * hi)
        self.k = k
        self.y_knee_db = dbs(self.knee_curve(self.knee_lin))
        self.makeup = (1 / self.saturate(1.0)) ** 0.6

    def knee_curve(self, x, k=None):
        k = self.k if k is None else k
        return x if x < self.t_lin else self.t_lin + (1 - math.exp(-k * (x - self.t_lin))) / k

    def slope_at(self, x, k):
        if x < self.t_lin:
            return 1.0
        x2 = x * 1.001
        return (dbs(self.knee_curve(x2, k)) - dbs(self.knee_curve(x, k))) / (dbs(x2) - dbs(x))

    def saturate(self, x):
        if x < self.knee_lin:
            return self.knee_curve(x)
        return lin(self.y_knee_db + self.slope * (dbs(x) - self.knee_db))

    def gain_db(self, peak):
        """static gain (dB, <= 0) for an array of absolute levels"""
        out = np.zeros_like(peak)
        on = peak > self.t_lin
        if on.any():
            v = np.array([self.saturate(float(p)) / float(p) for p in peak[on]])
            out[on] = 20 * np.log10(v)
        return out


def compress(x, p):
    """one DynamicsCompressorNode on a mono signal (its make-up included, 6 ms pre-delay)"""
    c = Curve(**p)
    n = len(x)
    nb = (n + BLOCK - 1) // BLOCK
    pad = np.zeros(nb * BLOCK)
    pad[:n] = np.abs(x)
    peak = pad.reshape(nb, BLOCK).max(axis=1)
    want = c.gain_db(peak)
    dt = BLOCK / SR
    a_att, a_rel = math.exp(-dt / max(p['attack'], 1e-4)), math.exp(-dt / p['release'])
    g, env = 0.0, np.zeros(nb)
    for i in range(nb):
        w = want[i]
        g = w + (g - w) * (a_att if w < g else a_rel)
        env[i] = g
    gain = np.interp(np.arange(nb * BLOCK), np.arange(nb) * BLOCK + BLOCK / 2, env)[:n]
    d = int(PREDELAY * SR)
    delayed = np.concatenate([np.zeros(d), x])[:n]
    return delayed * lin(gain) * c.makeup


def master(bus_sum):
    """the mixer's output for a sum that already carries its bus gains: glue, unglue, limiter, unlimit"""
    glued = compress(bus_sum, GLUE) * lin(-COMPRESSOR_MAKEUP['glue'])
    return compress(glued, LIMIT) * lin(-COMPRESSOR_MAKEUP['limit'])


def makeup_db():
    """the compressors' own make-up gains (dB), as the spec computes them"""
    return dbs(Curve(**GLUE).makeup), dbs(Curve(**LIMIT).makeup)


def net_makeup_db():
    """what is left of the make-up after the mixer's gain nodes take it back (dB, about 0)"""
    g, l = makeup_db()
    return g - COMPRESSOR_MAKEUP['glue'], l - COMPRESSOR_MAKEUP['limit']


def static_db(level_db, seconds=1.0, hz=1000.0):
    """steady-state output peak (dBFS) of a sine at level_db peak through the whole chain"""
    t = np.arange(int(seconds * SR)) / SR
    y = master(lin(level_db) * np.sin(2 * np.pi * hz * t))
    return dbs(float(np.abs(y[len(y) // 2:]).max()))


if __name__ == '__main__':
    g, l = makeup_db()
    ng, nl = net_makeup_db()
    print(f'glue makeup {g:+.3f} dB (net {ng:+.3f}), limiter makeup {l:+.3f} dB (net {nl:+.3f})')
    for lv in (-40, -24, -12, -6, 0):
        print(f'{lv:+4d} dBFS -> {static_db(lv):+.2f} dBFS')
