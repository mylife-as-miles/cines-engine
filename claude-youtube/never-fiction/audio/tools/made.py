"""Sounds that are made here in numpy, because no generator makes them right or because what they are must be certain.

Used by sfx.py ("source": "made" in sfx/plan.json). Each function takes a random generator and returns stereo at 48 kHz.
  tv_wall      a television through a wall: two invented voices that say nothing. There are no words in it to be made out: the
               voices are pulses shaped by wandering formants, with the rhythm of talk, and the wall leaves only what is under
               about 500 Hz. It is no programme and imitates none.
  tubes, tube_on   fluorescent tubes on British mains (100 Hz), humming, and one waking up
  phone_wood   a phone that vibrates on a wooden table: the motor, the case that chatters, the table that answers. No ringtone.
  candle, cutlery_far, phone_down, screen_off, pin, slips, folder, shutter (the metal door of the locker, to the picture's own times)
  room_*       the sound of every place when nothing happens in it. A room tone is air, pipes and mains, so it is made from
               shaped noise that moves a little, plus the few things the place has: a fridge, lamps, a far road, leaves, a stove.
Nothing here sweeps, booms or rings on.
"""
import glob
import os

import numpy as np
from scipy import signal as sg

SR = 48000
amp = lambda d: 10 ** (d / 20)


def band(x, lo=None, hi=None, order=2):
    if lo and hi:
        s = sg.butter(order, [lo, hi], "bandpass", fs=SR, output="sos")
    else:
        s = sg.butter(order, lo or hi, "highpass" if lo else "lowpass", fs=SR, output="sos")
    return sg.sosfilt(s, x, axis=0)


def norm(x):
    return x / (np.abs(x).max() or 1)


def unit(x):
    return x / (np.sqrt((x ** 2).mean()) or 1)


def slow(r, n, rate, lo=-3.0, hi=3.0):
    """A random curve that turns about `rate` times a second, zero on average, about one in size."""
    k = int(n / SR * rate) + 4
    y = r.standard_normal(k)
    x = np.arange(n) / SR * rate
    i = np.minimum(x.astype(int), k - 2)
    u = x - i
    return np.clip(y[i] * (1 - (3 * u * u - 2 * u ** 3)) + y[i + 1] * (3 * u * u - 2 * u ** 3), lo, hi)


def ring(n, parts, r):
    t = np.arange(n) / SR
    return sum(a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + r.uniform(0, 0.6)) for f, d, a in parts)


def burst(r, n, lo, hi, d):
    return band(r.standard_normal(n), lo, hi) * np.exp(-np.arange(n) / SR / d)


def loop(x, s=2.0):
    """The end laid over the beginning at equal power: the bed can go round."""
    k = int(s * SR)
    u = np.linspace(0, np.pi / 2, k)[:, None]
    return np.concatenate([x[:k] * np.sin(u) + x[-k:] * np.cos(u), x[k:-k]])


def small_room(x, r, seconds=0.35, level=-14, hi=2600):
    """A few early reflections and a short tail, the same for a whole sound."""
    n = int(seconds * 1.6 * SR)
    t = np.arange(n) / SR
    ir = band(r.standard_normal((n, 2)), 120, hi) * (10 ** (-3 * t / seconds))[:, None] * np.minimum(1, t / 0.006)[:, None]
    ir /= np.sqrt((ir ** 2).sum() / 2)
    x = np.concatenate([x, np.zeros((n, 2))])
    return x + amp(level) * np.stack([sg.oaconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)


def pair(x, pan=0.0):
    a = (pan + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 2 ** 0.5


# ------------------------------------------------------------------------------------------------ the television
def _talker(r, n, f0, tract, talk):
    """A voice without words. talk: [(start, end)] seconds. Excitation: pulses with breath; shape: three formants that wander
    from one open shape to the next at the speed of syllables."""
    t = np.arange(n) / SR
    gate = np.zeros(n)
    pitch = np.full(n, f0, float)
    for a, b in talk:
        i, j = int(a * SR), min(n, int(b * SR))
        u = np.linspace(0, 1, max(1, j - i))
        q, env = 0.0, np.zeros(j - i)
        while q < b - a:                                                  # syllables: uneven, some pressed, some swallowed
            d = r.uniform(0.11, 0.27)
            s, e = int(q * SR), min(j - i, int((q + d) * SR))
            if e > s:
                env[s:e] = r.uniform(0.35, 1.0) * np.sin(np.pi * np.linspace(0, 1, e - s)) ** 0.6
            q += d * r.uniform(0.9, 1.15)
        gate[i:j] = env
        pitch[i:j] = f0 * (1.16 - 0.30 * u) * (1 + 0.07 * slow(r, j - i, 3.5)) * r.uniform(0.94, 1.08)
    ph = np.cumsum(pitch / SR)
    saw = 2 * (ph % 1) - 1
    src = sg.lfilter([1], [1, -0.95], np.diff(saw, prepend=0) * -1) + 0.02 * r.standard_normal(n)
    size, hop = 2048, 512
    win = np.hanning(size + 1)[:size]
    f = np.fft.rfftfreq(size, 1 / SR)
    out = np.zeros(n + size)
    F = [tract * k * (1 + w * slow(r, n, 5.0)) for k, w in ((520, 0.22), (1350, 0.24), (2500, 0.10))]
    for i in range(0, n - size, hop):
        m = i + size // 2
        if gate[i:i + size].max() < 1e-3:
            continue
        H = sum(a / (1 + ((f - c[m]) / bw) ** 2) for c, a, bw in zip(F, (1, 0.55, 0.25), (90, 130, 190)))
        out[i:i + size] += np.fft.irfft(np.fft.rfft(src[i:i + size] * win) * H, size) * win
    return out[:n] * gate


def tv_wall(r, seconds=26.0):
    n = int(seconds * SR)
    men, women, t = [], [], 0.4
    while t < seconds - 0.4:                                              # they take turns, sometimes over each other, sometimes nobody
        d = r.uniform(0.8, 3.1)
        (men if r.random() < 0.55 else women).append((t, min(t + d, seconds - 0.1)))
        t += d + r.choice([r.uniform(-0.15, 0.25), r.uniform(0.35, 0.9), r.uniform(1.0, 2.0)], p=[0.45, 0.35, 0.20])
    v = 1.0 * unit(_talker(r, n, 108, 1.0, men)) + 0.85 * unit(_talker(r, n, 186, 1.16, women))
    back, t = np.zeros(n), 0.0                                            # the scene behind them changes with the picture
    while t < seconds:
        d = r.uniform(2.4, 6.0)
        i, j = int(t * SR), min(n, int((t + d + 0.08) * SR))
        x = band(r.standard_normal(j - i), 60 * r.uniform(0.8, 1.6), r.uniform(260, 900), 1)
        e = np.minimum(1, np.minimum(np.arange(j - i), np.arange(j - i)[::-1]) / (0.07 * SR))
        back[i:j] += unit(x) * e * amp(r.uniform(-22, -13))
        t += d
    x = v * 0.9 + back
    x = band(x, 95, None, 2)                                              # a flat set has no low end
    w = np.zeros(n)                                                       # the wall: only what is low comes through, and the wall has notes of its own
    low = band(x, None, 430, 3)
    for f0, q, a in ((118, 5, 0.9), (171, 6, 0.7), (236, 7, 0.5), (322, 8, 0.35)):
        b, c = sg.iirpeak(f0, q, fs=SR)
        w += a * sg.lfilter(b, c, low)
    y = low + 0.8 * w
    y = pair(y, 0.0)
    y[:, 1] = np.roll(y[:, 1], int(0.0007 * SR)) * 0.94
    return loop(small_room(y, r, 0.42, -9, 700)[:n], 1.5)


# ------------------------------------------------------------------------------------------------ light
HUM = ((100, 1.0), (200, 0.55), (300, 0.42), (400, 0.22), (500, 0.20), (600, 0.13), (800, 0.10), (1000, 0.06), (1400, 0.04), (2000, 0.02))


def _tube(r, n, f=1.0):
    t = np.arange(n) / SR
    d = 1 + 0.10 * slow(r, n, 0.7)
    x = sum(a * np.sin(2 * np.pi * h * f * t + r.uniform(0, 6.28)) for h, a in HUM) * d
    fizz = band(r.standard_normal(n), 1800, 6500) * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 50 * f * t)) ** 3)
    return unit(x) + 0.16 * unit(fizz)


def tubes(r, seconds=26.0):
    n = int(seconds * SR)
    y = sum(pair(_tube(r, n, 1 + e), p) * g for e, p, g in ((0.0, -0.4, 1.0), (0.0, 0.45, 0.8), (0.0004, 0.1, 0.5)))
    return loop(small_room(y, r, 0.5, -10, 5000)[:n])


def tube_on(r, seconds=2.2, tries=3):
    """A tube that tries, and then burns: dry ticks of the starter in the glass, scraps of hum, hum."""
    n = int(seconds * SR)
    hum, x = _tube(r, n), np.zeros(n)
    e, t = np.zeros(n), 0.03
    tick = lambda g: norm(ring(int(0.05 * SR), [(1850 * r.uniform(0.9, 1.1), 0.006, 1), (2900 * r.uniform(0.9, 1.1), 0.004, 0.6), (620, 0.008, 0.5)], r)
                          + 0.5 * norm(burst(r, int(0.05 * SR), 1500, 6000, 0.0015))) * g
    for k in range(tries):
        i, j = int(t * SR), int((t + r.uniform(0.03, 0.09)) * SR)
        y = tick(r.uniform(0.35, 0.8))
        x[i:i + len(y)] += y
        e[i:j] = r.uniform(0.25, 0.6)
        t += r.uniform(0.11, 0.30)
    i = int(t * SR)
    y = tick(0.9)
    x[i:i + len(y)] += y
    u = np.arange(n - i) / SR
    e[i:] = (0.55 + 0.45 * np.exp(-u / 0.25)) * np.where(u < 0.5, 1, np.exp(-(u - 0.5) / 0.35))
    e = np.convolve(e, np.hanning(int(0.006 * SR)) / np.hanning(int(0.006 * SR)).sum(), "same")
    return small_room(pair(x * 0.8 + 0.30 * hum * e), r, 0.7, -8, 4200)


def _relay(r):
    n = int(0.12 * SR)
    x = norm(burst(r, n, 1100, 4800, 0.0017))
    i = int(r.uniform(0.0035, 0.0050) * SR)
    x[i:] += 0.7 * x[:-i].copy()
    return norm(x + 0.55 * ring(n, [(420, 0.012, 1), (760, 0.007, 0.6), (190, 0.018, 0.5)], r))


def screen_off(r):
    return small_room(pair(_relay(r)), r, 0.3, -12, 3000)


# ------------------------------------------------------------------------------------------------ the table
WOOD = [(128, 0.055, 1.0), (203, 0.046, 0.8), (297, 0.034, 0.6), (431, 0.024, 0.42), (614, 0.016, 0.28), (890, 0.010, 0.16)]


def _wood(r, x):
    """The oak answers whatever touches it."""
    n = int(0.25 * SR)
    ir = ring(n, [(f * (1 + r.normal(0, 0.01)), d, a) for f, d, a in WOOD], r)
    return sg.oaconvolve(x, ir)[:len(x)]


def _buzz(r, n, hold=None):
    """The motor turns (about 172 times a second), the case lifts off the wood and comes back a little differently each time."""
    t = np.arange(n) / SR
    f = 172 * (1 - 0.18 * np.exp(-t / 0.035)) * (1 + 0.006 * slow(r, n, 6))
    ph = np.cumsum(f / SR)
    e = np.minimum(1, t / 0.045) * np.minimum(1, (t[-1] - t) / 0.06)
    grip = np.ones(n) if hold is None else np.where(t < hold, 1, np.exp(-(t - hold) / 0.02))      # a hand takes it off the table
    turn = np.floor(ph).astype(int)
    hit = np.diff(turn, prepend=turn[0]) > 0
    k = hit.nonzero()[0]
    force = np.zeros(n)
    force[k] = np.clip(r.normal(0.72, 0.26, len(k)), 0.05, 1.4) * e[k] * grip[k]
    late = k + (r.uniform(0.25, 0.42, len(k)) * SR / 172).astype(int)     # the other edge of the phone
    ok = late < n
    force[late[ok]] += np.clip(r.normal(0.3, 0.2, ok.sum()), 0, 1) * e[k[ok]] * grip[k[ok]]
    knock = sg.oaconvolve(force, norm(burst(r, int(0.01 * SR), 500, 4200, 0.0011)))[:n]
    motor = (np.sin(2 * np.pi * ph) + 0.35 * np.sin(4 * np.pi * ph + 1)) * e
    rattle = band(r.standard_normal(n), 2100, 5200) * (0.5 + 0.5 * np.sin(2 * np.pi * ph)) ** 4 * e * grip
    wood = _wood(r, force)
    return 1.0 * norm(wood) + 0.16 * norm(knock) + 0.30 * motor * (0.45 + 0.55 * grip) + 0.05 * norm(rattle)


def _buzzes(r, plan):
    end = plan[-1][0] + plan[-1][1] + 0.3
    x = np.zeros(int(end * SR))
    for t, d, hold in plan:
        y = _buzz(r, int(d * SR), hold)
        x[int(t * SR):int(t * SR) + len(y)] += y
    return small_room(pair(band(x, 90, 6500), 0.06), r, 0.28, -15, 3000)


def phone_wood(r):
    return _buzzes(r, [(0.0, 0.46, None)])


def phone_wood_long(r):
    return _buzzes(r, [(0.0, 0.92, None), (1.50, 0.92, None), (3.00, 0.70, 0.34)])


def _tap(r, size=1.0, soft=0.6):
    n = int(0.34 * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum((66 + 40 * np.exp(-t / 0.018)) / size) / SR
    return norm(0.8 * np.sin(ph) * np.exp(-t / 0.040) + 0.6 * ring(n, [(214 / size, 0.034, 1), (331 / size, 0.022, 0.6), (520 / size, 0.012, 0.3)], r)
                + 0.3 * norm(burst(r, n, 180, 1000 - 500 * soft, 0.018)) + 0.14 * (1 - soft) * norm(burst(r, n, 1500, 5200, 0.003)))


def phone_down(r):
    """One edge, then the other, then the hand lets go."""
    x = np.zeros(int(0.6 * SR))
    for t, g, s in ((0.0, 0.75, 0.45), (0.034, 1.0, 0.35), (0.082, 0.16, 0.7)):
        y = _tap(r, 0.9, s) * g
        i = int(t * SR)
        x[i:i + len(y)] += y[:len(x) - i]
    glass = ring(int(0.05 * SR), [(1480, 0.006, 1), (2240, 0.004, 0.5)], r)
    x[int(0.034 * SR):int(0.034 * SR) + len(glass)] += 0.10 * glass
    return small_room(pair(x, 0.05), r, 0.28, -14, 3000)


def _touch(r, size=1.0):
    """A small piece of paper comes to rest."""
    n = int(0.09 * SR)
    x = burst(r, n, 900 / size, 5200, r.uniform(0.006, 0.016))
    i = int(r.uniform(0.008, 0.030) * SR)
    x[i:] += r.uniform(0.2, 0.7) * burst(r, n, 1400, 6500, 0.005)[:n - i]
    return norm(x) + 0.25 * norm(burst(r, n, 220, 700, 0.010))


def pin(r):
    """Steel through paper into soft board."""
    n = int(0.25 * SR)
    x = np.zeros(n)
    y = _touch(r)
    x[:len(y)] += 0.5 * y
    y = norm(burst(r, int(0.12 * SR), 250, 1500, 0.012)) + 0.5 * norm(burst(r, int(0.12 * SR), 2200, 7000, 0.0022))
    i = int(0.028 * SR)
    x[i:i + len(y)] += y
    return small_room(pair(x), r, 0.22, -15, 3000)


def slips(r, seconds=6.6, count=174):
    """One slip of paper for every headline, until the table is covered."""
    x = np.zeros((int((seconds + 0.4) * SR), 2))
    when = np.sort(r.beta(1.7, 1.9, count)) * seconds
    for t in when:
        far = r.random()
        y = band(_touch(r, r.uniform(0.8, 1.3)), None, 6500 - 3200 * far) * amp(r.normal(-7 * far, 2.0))
        i = int(t * SR)
        x[i:i + len(y)] += pair(y, r.uniform(-0.55, 0.55))[:len(x) - i]
    return small_room(x, r, 0.3, -12, 4000)


def folder(r):
    """A cardboard cover laid shut, and the paper in it settling."""
    n = int(0.7 * SR)
    x = np.zeros(n)
    y = norm(burst(r, int(0.3 * SR), 120, 900, 0.030)) + 0.25 * norm(burst(r, int(0.3 * SR), 900, 3600, 0.016)) + 0.5 * _tap(r, 1.2, 0.8)[:int(0.3 * SR)]
    i = int(0.05 * SR)
    x[i:i + len(y)] += y
    for t, g in ((0.0, 0.10), (0.16, 0.09), (0.27, 0.05)):
        y = _touch(r)
        x[int(t * SR):int(t * SR) + len(y)] += g * y
    return small_room(pair(x), r, 0.3, -14, 3000)


# ------------------------------------------------------------------------------------------------ the last room
def candle(r, seconds=26.0):
    """A flame in a room where nobody moves: a soft low flutter, now and then a tiny spit."""
    n = int(seconds * SR)
    gust = np.clip(0.75 + 0.20 * slow(r, n, 0.5), 0.45, 1.2)
    wave = 0.75 + 0.25 * np.sin(2 * np.pi * np.cumsum(8.5 + 2.2 * slow(r, n, 1.2)) / SR)
    y = np.stack([unit(band(r.standard_normal(n), 90, 320)) + 0.16 * unit(band(r.standard_normal(n), 400, 2400)) for _ in range(2)], 1)
    y *= (gust * (0.45 + 0.55 * wave))[:, None]
    for t in np.cumsum(r.gamma(2.0, 2.2, 40)):
        i = int(t * SR)
        if t < seconds - 0.2:
            c = burst(r, int(0.03 * SR), 1600, 7000, r.uniform(0.0008, 0.0025))
            y[i:i + len(c)] += pair(norm(c) * r.uniform(0.15, 0.5), r.uniform(-0.3, 0.3))
    return loop(y)


def cutlery_far(r, seconds=26.0, takes=None):
    """Someone lays a table two rooms away. Needs earshot's takes cutlery/plate and plate/set."""
    files = sorted(glob.glob(os.path.join(takes, "cutlery_plate*.wav"))) + sorted(glob.glob(os.path.join(takes, "plate_set*.wav")))
    if not files:
        raise SystemExit("cutlery_far needs the takes first: sfx.py takes")
    import engine as E
    bank = [norm(E.read(f)) for f in files]
    x = np.zeros((int(seconds * SR), 2))
    t = 0.8
    while t < seconds - 2.5:
        y = bank[r.integers(len(bank))] * amp(r.uniform(-11, 0))
        y = sg.resample(y, int(len(y) * r.uniform(0.94, 1.09)))
        i = int(t * SR)
        x[i:i + len(y)] += pair(y.mean(1), r.uniform(-0.5, -0.1))[:len(x) - i]
        t += r.choice([r.uniform(0.25, 0.6), r.uniform(1.1, 2.4), r.uniform(2.6, 4.5)], p=[0.35, 0.40, 0.25])
    x = band(x, 180, 1700, 2)
    return loop(small_room(x, r, 0.75, -3, 1800)[:int(seconds * SR)])


def tube_on2(r):
    return tube_on(r, 2.0, 2)


def tube_on3(r):
    return tube_on(r, 2.5, 4)


# ------------------------------------------------------------------------------------------------ rooms
def air(r, n, curve, move=1.0, rate=0.25, width=0.75):
    """Air: noise with this spectrum [(Hz, dB)], a little different on either side, its weight shifting slowly between low and high."""
    f = np.fft.rfftfreq(n, 1 / SR)
    x, y = np.log2([c[0] for c in curve]), [c[1] for c in curve]
    H = amp(np.interp(np.log2(np.maximum(f, 1)), x, y)) / np.sqrt(np.maximum(f, 20))      # the curve is over pink noise
    H[f < 25] = 0
    def one():
        return np.fft.irfft(np.fft.rfft(r.standard_normal(n)) * H, n)
    both, l, q = one(), one(), one()
    out = np.stack([both * np.sqrt(1 - width ** 2) + l * width, both * np.sqrt(1 - width ** 2) + q * width], 1)
    out /= np.sqrt((out ** 2).mean())
    lo = band(out, None, 300, 1)
    return (lo * amp(move * slow(r, n, rate))[:, None] + (out - lo) * amp(move * slow(r, n, rate * 1.7))[:, None])


def mains(r, n, parts, wander=0.05):
    """What is plugged in: partials of 50 Hz [(multiple, dB)], each breathing on its own."""
    t = np.arange(n) / SR
    return pair(sum(amp(g) * np.sin(2 * np.pi * 50 * k * t + r.uniform(0, 6.28)) * (1 + wander * slow(r, n, 0.3)) for k, g in parts), 0.0)


def passing(r, n, every, lo, hi, db):
    """Cars on a road far away: each one comes up and goes over many seconds, and only its low rush gets here."""
    x, t = np.zeros((n, 2)), r.uniform(0, every)
    while t < n / SR:
        d = r.uniform(5.0, 11.0)
        i, k = int(t * SR), int(d * SR)
        k = min(k, n - i)
        u = np.linspace(0, 1, k)
        y = unit(band(r.standard_normal(k), lo, hi * r.uniform(0.7, 1.3), 1)) * np.sin(np.pi * u) ** 2.2 * amp(db + r.uniform(-5, 2))
        a, b = r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6)
        g = (a + (b - a) * u + 1) * np.pi / 4
        x[i:i + k] += np.stack([y * np.cos(g), y * np.sin(g)], 1) * 2 ** 0.5
        t += r.gamma(2.2, every / 2.2)
    return x


def leaves(r, n, db, rate=0.35):
    """Small dry leaves moving against each other, in gusts."""
    g = np.clip(0.5 + 0.5 * slow(r, n, rate), 0, 1.6) ** 1.6
    y = np.stack([unit(band(r.standard_normal(n), 1800, 7000, 1)) * (0.7 + 0.3 * slow(r, n, 11)) for _ in (0, 1)], 1)
    return y * (g * amp(db))[:, None]


QUIET = [(30, -14), (60, -4), (120, 0), (300, -5), (700, -13), (1500, -21), (4000, -31), (12000, -44)]       # a room with the window shut
N = lambda s: int(s * SR)


def room_record(r, seconds=26.0):
    """The table: nobody in the room, one lamp."""
    n = N(seconds)
    return loop(air(r, n, QUIET, 0.5) + mains(r, n, [(2, -24), (4, -32), (6, -36)]))


def room_kitchen(r, seconds=26.0):
    """A kitchen at night: a fridge that runs, and the quiet round it."""
    n = N(seconds)
    motor = mains(r, n, [(1, -12), (2, -5), (3, -19), (4, -10), (6, -15), (8, -24), (10, -27), (14, -34)], 0.10)
    beat = 1 + 0.10 * np.sin(2 * np.pi * 24.3 * np.arange(n) / SR + 0.7 * slow(r, n, 0.4))[:, None]
    hiss = air(r, n, [(30, -30), (200, -6), (420, 0), (900, -9), (2500, -22), (9000, -40)], 0.4)
    return loop(air(r, n, QUIET, 0.5) * 0.7 + motor * beat * 0.9 + 0.35 * hiss)


def room_hall(r, seconds=26.0):
    """A hall in a shared house at night: stairs, pipes, a road outside the door."""
    n = N(seconds)
    x = air(r, n, [(30, -9), (70, 0), (140, -2), (260, -6), (600, -16), (1500, -27), (6000, -42)], 0.8, 0.2)
    return loop(x + passing(r, n, 11, 60, 260, -9))


def room_plain(r, seconds=26.0):
    """A bedroom that nobody lives in: shut window, grey air."""
    n = N(seconds)
    return loop(air(r, n, [(30, -12), (80, -1), (160, 0), (400, -7), (1000, -17), (3000, -29), (10000, -44)], 0.5) + passing(r, n, 14, 70, 330, -12))


def room_home(r, seconds=26.0):
    """A hall in a lived-in flat: warm, close, a fridge behind a door."""
    n = N(seconds)
    return loop(air(r, n, [(30, -16), (90, -3), (180, 0), (380, -5), (900, -15), (2500, -26), (9000, -43)], 0.5) + mains(r, n, [(2, -21), (4, -27)]))


def room_lab(r, seconds=26.0):
    """A teaching lab by day: the ventilation, rows of tubes."""
    n = N(seconds)
    vent = air(r, n, [(30, -10), (90, 0), (200, -1), (420, -3), (900, -8), (2000, -15), (5000, -24), (12000, -38)], 0.3)
    return loop(vent + 0.16 * tubes(r, seconds + 2)[:n])


def room_hospital(r, seconds=26.0):
    """A hospital at four in the morning: the air plant, a long corridor behind a curtain. No machine that beeps."""
    n = N(seconds)
    x = air(r, n, [(30, -8), (60, 0), (118, -1), (240, -5), (500, -6), (900, -10), (2000, -18), (5000, -28), (12000, -42)], 0.4)
    b, a = sg.iirpeak(118, 9, fs=SR)
    return loop(x + 0.5 * sg.lfilter(b, a, x, axis=0) + 0.10 * tubes(r, seconds + 2)[:n])


def room_lockers(r, seconds=26.0):
    """A corridor of steel doors: big hard air, lamps."""
    n = N(seconds)
    x = air(r, n, [(30, -6), (55, 0), (110, -4), (220, -7), (450, -9), (900, -14), (2200, -22), (8000, -38)], 0.5)
    for f, q, g in ((74, 10, 0.6), (163, 9, 0.4), (301, 11, 0.3)):
        b, a = sg.iirpeak(f, q, fs=SR)
        x = x + g * sg.lfilter(b, a, x, axis=0)
    return loop(x + 0.22 * tubes(r, seconds + 2)[:n])


def room_court(r, seconds=26.0):
    """A large panelled room with nobody in it, in daylight."""
    n = N(seconds)
    return loop(air(r, n, [(30, -11), (70, -2), (150, 0), (350, -4), (800, -10), (1800, -18), (5000, -29), (12000, -43)], 0.4) + passing(r, n, 13, 80, 300, -14))


def room_stove(r, seconds=26.0):
    """A room with a wood stove that has burned down: a low draught, and now and then a small crack."""
    n = N(seconds)
    x = air(r, n, [(30, -14), (80, -1), (150, 0), (320, -5), (800, -14), (2200, -24), (9000, -42)], 0.9, 0.5)
    t = 0.4
    while t < seconds - 0.3:
        for _ in range(1 + int(r.random() < 0.35)):
            i = N(t + r.uniform(0, 0.09))
            c = norm(burst(r, N(0.05), r.uniform(700, 1500), r.uniform(3500, 6500), r.uniform(0.0012, 0.006))) + 0.4 * norm(ring(N(0.05), [(r.uniform(240, 420), 0.008, 1)], r))
            x[i:i + len(c)] += pair(c * amp(r.uniform(-8, 5)), r.uniform(-0.25, 0.35))[:n - i]
        t += r.gamma(1.6, 1.1)
    return loop(x)


def room_snow(r, seconds=26.0):
    """Outside, while snow comes down: nearly nothing, soft, without any edge. A little wind."""
    n = N(seconds)
    x = air(r, n, [(30, -16), (90, -4), (200, 0), (450, -3), (900, -9), (2000, -18), (5000, -24), (9000, -28), (14000, -40)], 1.6, 0.18)
    return loop(x)


def street_night(r, seconds=30.0):
    """A damp street at night: a far road, and the wet air in between."""
    n = N(seconds)
    x = air(r, n, [(30, -8), (70, 0), (160, -3), (350, -8), (800, -14), (1800, -22), (5000, -31), (12000, -45)], 1.0, 0.15)
    return loop(x + passing(r, n, 7, 70, 520, -5) + leaves(r, n, -27, 0.2))


def street_day(r, seconds=30.0):
    """The same street by day."""
    n = N(seconds)
    x = air(r, n, [(30, -7), (70, 0), (160, -2), (350, -5), (800, -9), (1800, -16), (5000, -27), (12000, -42)], 0.9, 0.2)
    return loop(x + passing(r, n, 4.5, 70, 900, -2) + leaves(r, n, -24, 0.25))


def hedge_wind(r, seconds=30.0):
    """A road with nobody on it, and a hedge in the wind."""
    n = N(seconds)
    x = air(r, n, [(30, -10), (80, -2), (180, 0), (380, -3), (800, -8), (1800, -15), (5000, -24), (12000, -40)], 2.2, 0.28)
    return loop(x + leaves(r, n, -11, 0.33))


def patrol_idle(r, seconds=26.0):
    """A diesel that stands with its engine running, at some distance: a soft knock thirteen times a second... and the street."""
    n = N(seconds)
    t = np.arange(n) / SR
    ph = np.cumsum(26.6 * (1 + 0.004 * slow(r, n, 1.5))) / SR                 # 800 turns a minute, two of four cylinders each turn
    k = (np.diff(np.floor(ph), prepend=0) > 0).nonzero()[0]
    hit = np.zeros(n)
    hit[k] = np.clip(r.normal(0.8, 0.12, len(k)), 0.4, 1.2) * np.where(np.arange(len(k)) % 2, 1, 0.82)
    knock = sg.oaconvolve(hit, norm(burst(r, N(0.03), 240, 1500, 0.004)))[:n]
    body = sg.oaconvolve(hit, ring(N(0.12), [(53, 0.030, 1), (80, 0.022, 0.7), (133, 0.014, 0.5), (212, 0.009, 0.3)], r))[:n]
    x = pair(band(unit(body) + 0.28 * unit(knock), 40, 1400, 1), 0.1)
    return loop(0.8 * x + 0.9 * street_night(r, seconds + 2)[:n])


# ------------------------------------------------------------------------------------------------ the locker
def shutter(r, falls=1.05, second=0.15, third=0.23):
    """A ribbed steel roller door, about a metre wide, in a corridor with a concrete floor. It is let go, rattles down its rails for
    `falls` seconds, faster and faster, strikes, and strikes twice more as it settles. Times from the picture (marks in the cut).
    The strike lies `falls` seconds after the beginning of the sound."""
    n = N(falls + 2.6)
    x = np.zeros((n, 2))
    steel = [(187, 0.16, 1.0), (243, 0.13, 0.8), (341, 0.11, 0.75), (478, 0.085, 0.6), (655, 0.065, 0.5), (911, 0.05, 0.38), (1290, 0.036, 0.3), (1870, 0.026, 0.2), (2710, 0.017, 0.13)]
    def clank(size, bright, d=1.0):
        m = N(0.6)
        y = ring(m, [(f * r.uniform(0.96, 1.04), t * d, a * (1 if f < 700 else bright)) for f, t, a in steel], r)
        return norm(y) * size + norm(burst(r, m, 500, 5200, 0.012 * d)) * size * 0.45 * bright
    u = 0.0
    slat = 0.0
    while True:                                                           # a slat leaves the roll every eight centimetres of the way
        slat += 0.08
        u = falls * (slat / 1.38) ** (1 / 1.9)
        if u > falls - 0.02:
            break
        v = (u / falls) ** 0.9
        y = clank(amp(-27 + 15 * v), 0.5 + 0.5 * v, 0.35)
        i = N(u + r.uniform(-0.004, 0.004))
        x[i:i + len(y)] += pair(y, r.uniform(-0.25, 0.25))[:n - i]
    k = N(falls)
    e = (np.linspace(0, 1, k) ** 1.5)[:, None]                            # the rush of the curtain in its rails
    x[:k] += pair(unit(band(r.standard_normal(k), 700, 4200, 1)), 0) * e * amp(-27)
    for t, g, b in ((falls, 0, 1.0), (falls + second, -11, 0.7), (falls + third, -19, 0.5)):
        y = clank(amp(g), b) + amp(g - 5) * _tap(r, 1.5, 0.3)[np.minimum(np.arange(N(0.6)), N(0.34) - 1)] * (np.arange(N(0.6)) < N(0.34))
        i = N(t)
        x[i:i + len(y)] += pair(y, 0)[:n - i]
    return small_room(x, r, 1.15, -7, 3200)
