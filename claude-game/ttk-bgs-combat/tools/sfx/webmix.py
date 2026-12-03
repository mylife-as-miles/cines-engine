"""The fight's master chain as the browser runs it (storm/mixer.mjs), for levelling and the review renders.

storm/mixer.mjs: bus gains (sfx -3, music -9, voice 0, ui -8 dB) into a glue DynamicsCompressorNode (threshold -18,
knee 8, ratio 2.5, attack 10 ms, release 180 ms), then a limiter DynamicsCompressorNode (threshold -3, knee 0, ratio
20, attack 1 ms, release 80 ms). The Web Audio compressor (spec section 'DynamicsCompressorNode', Chromium's
DynamicsCompressorKernel) adds an automatic makeup gain of (1 / curve(0 dBFS))^0.6: about +6.6 dB for the glue and
+1.7 dB for the limiter, so a quiet sound leaves the mixer louder than its bus gain says. The static curve (soft knee
k solved for the ratio's slope at the knee's end) and the makeup are the spec's; the envelope here is a simpler
attack/release follower in dB on the 6 ms pre-delayed signal, close enough to level by, not a bit-exact model.

The scholar's voice lines currently play outside the mixer (arsenal-curriculum-cinema.mjs createCurriculumVoice:
HTMLAudioElement, volume .74), so they get neither the bus gain nor the makeup.
"""
import math

import numpy as np

SR = 48000
BUSES = {'sfx': -3.0, 'music': -9.0, 'voice': 0.0, 'ui': -8.0}
GLUE = dict(threshold=-18.0, knee=8.0, ratio=2.5, attack=0.01, release=0.18)
LIMIT = dict(threshold=-3.0, knee=0.0, ratio=20.0, attack=0.001, release=0.08)
VOICE_HTML_DB = 20 * math.log10(0.74)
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
    """one DynamicsCompressorNode on a mono signal (makeup included, 6 ms pre-delay)"""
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


def master(sfx_bus_sum):
    """the mixer's output for a sum that already carries its bus gains"""
    return compress(compress(sfx_bus_sum, GLUE), LIMIT)


def makeup_db():
    return dbs(Curve(**GLUE).makeup), dbs(Curve(**LIMIT).makeup)


if __name__ == '__main__':
    g, l = makeup_db()
    print(f'glue makeup {g:+.2f} dB, limiter makeup {l:+.2f} dB, voice (HTMLAudio .74) {VOICE_HTML_DB:+.2f} dB')
