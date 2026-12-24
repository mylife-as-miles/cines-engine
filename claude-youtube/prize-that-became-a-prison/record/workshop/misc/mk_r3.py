import json, numpy as np, soundfile as sf
from scipy import signal
KIT = '/home/user/wyzowl/sfx-kit'; SFX = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/audio/sfx'; SR = 48000
S = {s['id']: s for s in json.load(open(f'{KIT}/sounds.json'))['sounds']}
def kit(i):
    x, sr = sf.read(f"{KIT}/{S[i]['file']}", always_2d=True); return x.mean(1)
def lp(x, hz): return signal.sosfilt(signal.butter(4, hz, 'low', fs=SR, output='sos'), x)
def norm(x): return x / np.abs(x).max() * 0.5
m = kit('notification-message-in-soft')
for cut in [0.030, 0.040]:
    y = m[int(cut * SR):].copy(); n = int(0.01 * SR); y[:n] *= np.linspace(0, 1, n)
    sf.write(f'r3/mail_trim{int(cut*1000)}_lp2500.wav', norm(lp(y, 2500)), SR, subtype='PCM_24')
# envelope of message-in-soft: where is the bubble?
e = np.abs(m); w = int(0.002 * SR); e = np.convolve(e, np.ones(w) / w, 'same')
print('mail env (ms:dB):', [(t, round(20 * np.log10(e[int(t / 1000 * SR)] / e.max() + 1e-9), 1)) for t in range(0, 140, 5)])
# spectral centroid and fundamental for clicks and booms
for i in ['click-latch-medium', 'mechanical-switch-heavy', 'click-latch-soft', 'data-tick', 'boom-hit-medium', 'boom-hit-soft', 'impact-heavy-soft']:
    x = kit(i); X = np.abs(np.fft.rfft(x * np.hanning(len(x)), 1 << 17)); f = np.fft.rfftfreq(1 << 17, 1 / SR)
    cen = (f * X).sum() / X.sum(); lo = (f > 25) & (f < 400); f0 = f[lo][np.argmax(X[lo])]
    print(i, 'centroid', round(cen), 'Hz; strongest 25-400 Hz', round(f0, 1), 'Hz', 'midi', round(69 + 12 * np.log2(f0 / 440), 2))
x, _ = sf.read(f'{SFX}/sfx_seam_click.flac', always_2d=True); x = x.mean(1)
X = np.abs(np.fft.rfft(x * np.hanning(len(x)), 1 << 17)); f = np.fft.rfftfreq(1 << 17, 1 / SR); print('sfx_seam_click centroid', round((f * X).sum() / X.sum()))
