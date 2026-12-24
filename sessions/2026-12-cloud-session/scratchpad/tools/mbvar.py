import sys, numpy as np, soundfile as sf
from scipy import signal
sys.path.insert(0, '/home/user/cines-engine/ai-film/twelve/tools')
import score_dsp as D
SR = 48000
def note(midi, vel=0.55, ring=1.0, p2=1.0, click=0.10, pluck=0.35, mech=0.0, lp=9500, seed=0):
    rng = np.random.default_rng(int(midi * 7 + seed))
    f0 = 440.0 * 2 ** ((midi - 69) / 12.0)
    t60 = float(np.clip(2.4 * (523.25 / f0) ** 0.45, 0.9, 3.2)) * ring
    n = int((t60 * 1.15 + 0.1) * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for k, (ratio, amp, tf) in enumerate([(1.0, 1.0, 1.0), (6.267, (0.22 + 0.15 * vel) * p2, 0.16), (17.55, (0.06 + 0.06 * vel) * p2, 0.045), (34.39, 0.02 + 0.03 * vel, 0.02)]):
        f = f0 * ratio
        if f > 0.45 * SR: continue
        tau = t60 * tf / 6.91; split = rng.uniform(0.25, 0.9) * (1 if k == 0 else 2.0); ph = rng.uniform(0, 6.28, 2)
        y += amp * np.exp(-t / tau) * (0.78 * np.sin(2 * np.pi * f * t + ph[0]) + 0.22 * np.sin(2 * np.pi * (f + split) * t + ph[1]))
    m = int(0.004 * SR)
    b = rng.standard_normal(m) * np.exp(-np.arange(m) / (0.0007 * SR))
    b = signal.sosfilt(signal.butter(2, [2500, 9000], 'bandpass', fs=SR, output='sos'), b)
    y[:m] += b * pluck * (0.5 + vel)
    c = int(0.0015 * SR); cl = rng.standard_normal(c) * np.hanning(c)
    cl = signal.sosfilt(signal.butter(2, 3500, 'highpass', fs=SR, output='sos'), cl)
    pre = int(0.012 * SR); y = np.concatenate([np.zeros(pre), y]); y[:c] += cl * click
    if mech:
        # the pin dragging off the tine: a short gritty scrape 5 ms after the pluck
        g = int(0.02 * SR); gr = rng.standard_normal(g) * np.exp(-np.arange(g) / (0.004 * SR))
        gr = signal.sosfilt(signal.butter(2, [1500, 6000], 'bandpass', fs=SR, output='sos'), gr)
        y[pre + int(0.005 * SR):pre + int(0.005 * SR) + g] += gr * mech
    body = np.zeros(int(0.12 * SR)); tb = np.arange(len(body)) / SR
    for fb, tb60, gg in [(310, 0.05, 1.0), (560, 0.04, 0.8), (930, 0.035, 0.6), (1480, 0.03, 0.45), (2350, 0.02, 0.3), (3600, 0.015, 0.2)]:
        body += gg * np.exp(-6.91 * tb / tb60) * np.sin(2 * np.pi * fb * tb + rng.uniform(0, 6.28))
    body /= np.sqrt(np.sum(body ** 2))
    wet = signal.fftconvolve(y, body)[:len(y)]
    y = 0.8 * y + 0.35 * wet * (D.rms(y) / (D.rms(wet) + 1e-12))
    y = signal.sosfilt(signal.butter(1, lp, 'lowpass', fs=SR, output='sos'), y)
    y = signal.sosfilt(signal.butter(2, 180, 'highpass', fs=SR, output='sos'), y)
    return y
mel = [(81, 0.0), (81, 0.32), (81, 0.62), (86, 1.25), (86, 1.57), (86, 1.88), (85, 2.55), (86, 2.9)]
V = {'base': {}, 'short': dict(ring=0.6), 'mech': dict(click=0.35, mech=0.25), 'thin': dict(p2=1.8, lp=12000),
     'shortmech': dict(ring=0.6, click=0.35, mech=0.25, p2=1.5), 'tinkly': dict(ring=0.5, p2=2.2, pluck=0.6, lp=14000)}
for name, kw in V.items():
    out = np.zeros(int(5.5 * SR))
    for i, (m, tt) in enumerate(mel):
        yy = note(m, seed=i, **kw); o = int(tt * 1.12 * SR); k = min(len(yy), len(out) - o); out[o:o + k] += yy[:k]
    sf.write('demo/mbv_%s.wav' % name, out / np.abs(out).max() * 0.5, SR)
