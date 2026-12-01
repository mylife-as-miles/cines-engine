#!/usr/bin/env python3
"""TWELVE: take the video model's own music out of a take, keep everything else. Free, made here.

    python tools/remove_held_music.py <in.wav> <out.wav> <from_s> <to_s>

Between from and to, the sustained tones above 250 Hz (a band's held notes) are found with a harmonic/percussive
split whose harmonic side only keeps what holds still for about three quarters of a second, and are taken out of
every channel. Steps, clicks, the switch, voices and the doves' coos glide or are short, so they stay; anything
under 250 Hz (the phone buzzing in his coat) stays. Outside from..to nothing changes. Prints how much was taken.
"""
import sys
import numpy as np, soundfile as sf, librosa


def main():
    src, dst, a_s, b_s = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    x, sr = sf.read(src, always_2d=True)
    n_fft, hop = 4096, 512
    a, b = int(a_s * sr), int(b_s * sr)
    pad = int(1.0 * sr)
    lo, hi = max(0, a - pad), min(len(x), b + pad)
    seg = x[lo:hi]
    Dm = librosa.stft(seg.mean(1), n_fft=n_fft, hop_length=hop)
    S = np.abs(Dm)
    Hm, _ = librosa.decompose.hpss(S, kernel_size=(41, 31), mask=True, power=2.0)   # soft mask of what holds still
    # and stands up as a narrow line above its neighbours in frequency (a note, not a hiss)
    from scipy.ndimage import median_filter, uniform_filter1d
    floor = median_filter(S, size=(25, 1))
    peaky = np.clip((S / (floor + 1e-9) - 1.8) / 2.0, 0, 1)
    peaky = uniform_filter1d(peaky, 5, axis=1)
    mask = np.clip(Hm * peaky * 1.6, 0, 1)
    mask = np.maximum(mask, median_filter(mask, size=(1, 9)))   # hold the notch through a note
    fr = librosa.fft_frequencies(sr=sr, n_fft=n_fft)
    mask[fr < 250] = 0.0
    t = librosa.frames_to_time(np.arange(Dm.shape[1]), sr=sr, hop_length=hop) + lo / sr
    ramp = np.clip(np.minimum((t - a_s) / 0.25, (b_s - t) / 0.25), 0, 1)
    mask = mask * ramp[None, :]
    out = x.copy()
    for c in range(x.shape[1]):
        D = librosa.stft(seg[:, c], n_fft=n_fft, hop_length=hop)
        out[lo:hi, c] = librosa.istft(D * (1 - mask), hop_length=hop, length=hi - lo)
    sf.write(dst, out, sr, subtype='PCM_24')
    r = lambda v: 20 * np.log10(np.sqrt(np.mean(v ** 2)) + 1e-12)
    print('from %.1f to %.1f s: level %.1f dB -> %.1f dB' % (a_s, b_s, r(x[a:b]), r(out[a:b])))


if __name__ == '__main__':
    main()
