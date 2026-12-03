"""The typing hold: a held, suspenseful E-flat for "Mum is typing" (four minutes), made in code, because Lyria would not
hold a note (T3 and T6 both came back as melodies). It is a music bed like the Lyria takes (audio/score/H1.flac; the bed
`hold` in audio/score_plan.json), and it drops out on "Okay." (the sound map's timeline cuts it there).

  /home/user/leonxlnx/earshot/.venv/bin/python tools/score_hold.py      -> audio/score/H1.flac (48 kHz stereo, 24-bit, 12 s)

Three layers, all on E-flat, swelling from a whisper to full over 12 s (gain 0.15 -> 1, a power of 1.5):
- a pizzicato tremolo: E-flat5 and E-flat4 plucked alternately about twelve times a second (earshot's pizzicato: single
  notes recorded by Versilian Studios / VSCO-2 CE and VCSL and dedicated CC0), each pluck a little louder than the last;
- a bowed string ensemble held under it, made here: eleven detuned band-limited saw voices (E-flat4 and E-flat5), each with
  its own vibrato and its own 10-14 Hz bow tremolo, through four body resonances, with a little bow noise;
- a soft clock: pizzicato B-flat4 on every beat at 100 BPM.
Deterministic (seeded). Checked with earshot: "a rising riser building tension", "dark and tense music", cinematic
orchestral (audio/score/check.json); a human ear should judge whether it reads as comic suspense (audio/README.md).
"""
import os
import numpy as np
import soundfile as sf
from scipy import signal
from earshot.synth import phrase

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR = 12.0
t = np.arange(int(DUR * SR)) / SR


def saw(ph, f0):
    """a band-limited saw (harmonics up to 9 kHz, the upper ones rolled off)"""
    x = np.zeros_like(ph)
    for k in range(1, int(min(40, 9000 // f0)) + 1): x += np.sin(k * ph) / k * (1.0 if k < 8 else 0.7 ** (k - 8))
    return x


def ensemble(f0, n, seed):
    r = np.random.default_rng(seed); out = np.zeros_like(t)
    for i in range(n):
        f = f0 * 2 ** (r.uniform(-7, 7) / 1200) * (1 + 0.003 * np.sin(2 * np.pi * r.uniform(4.8, 5.8) * t + r.uniform(0, 6)))
        x = saw(2 * np.pi * np.cumsum(f) / SR + r.uniform(0, 6), f0)
        rate = r.uniform(10.5, 13.5) * (1 + 0.03 * np.sin(2 * np.pi * 0.7 * t + i))
        out += x * (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(rate) / SR + r.uniform(0, 6))) ** 1.5)   # bow strokes
    b = np.zeros_like(out)
    for fc, q, g in ((280, 1.2, 0.6), (520, 1.5, 1.0), (1250, 2.0, 0.7), (2600, 2.5, 0.45)):
        bb, aa = signal.iirpeak(fc, q, fs=SR); b += g * signal.lfilter(bb, aa, out)
    b = signal.sosfilt(signal.butter(2, [90, 6000], 'bandpass', fs=SR, output='sos'), b)
    b += 0.02 * np.abs(b).max() * signal.sosfilt(signal.butter(2, [2000, 7000], 'bandpass', fs=SR, output='sos'), r.standard_normal(len(t)))
    return b / np.abs(b).max()


def pad(y):
    y = y.mean(axis=1) if y.ndim > 1 else y
    return np.pad(y, (0, max(0, len(t) - len(y))))[: len(t)]


def main():
    r = np.random.default_rng(5); ev = []; tt = 0.0; i = 0; rate = 12.0
    while tt < DUR - 0.3:                                   # the pizzicato tremolo, each pluck louder than the last
        v = (0.25 + 0.75 * (tt / DUR) ** 1.3) * (0.85 if i % 2 else 1.0)
        ev.append((tt + r.uniform(-0.006, 0.006), 'Eb5', float(v))); ev.append((tt + 0.5 / rate, 'Eb4', float(v)))
        i += 1; tt += 1 / rate * (1 + 0.05 * r.standard_normal())
    trem = pad(phrase.play(ev, 'pizzicato', np.random.default_rng(5), vel=0.55))
    clock = pad(phrase.play([(k * 0.6, 'Bb4', 0.5 + 0.5 * k * 0.6 / DUR) for k in range(int(DUR / 0.6))], 'pizzicato', np.random.default_rng(9), vel=0.6))
    swell = 0.15 + 0.85 * (t / DUR) ** 1.5
    strings = (0.55 * ensemble(311.13, 6, 1) + 0.45 * ensemble(622.25, 5, 4)) * swell
    y = trem + 0.45 * strings + 0.22 * clock
    y *= np.minimum(1, t / 0.3)
    y = y / np.abs(y).max() * 10 ** (-1 / 20)
    st = np.stack([y, y], axis=1)                            # mono-safe: identical channels (the mix widens nothing it cannot fold)
    os.makedirs(os.path.join(ROOT, 'audio', 'score'), exist_ok=True)
    sf.write(os.path.join(ROOT, 'audio', 'score', 'H1.flac'), st.astype(np.float32), SR, subtype='PCM_24', format='FLAC')
    print(f'audio/score/H1.flac: {DUR} s')


if __name__ == '__main__':
    main()
