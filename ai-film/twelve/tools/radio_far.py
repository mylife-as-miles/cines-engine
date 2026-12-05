#!/usr/bin/env python3
"""TWELVE take 1: make the news voice and the radio's music sound like a broadcast from a small speaker, far off
down a hard corridor. Free, made here.

    python tools/radio_far.py <in.wav> <out.wav> <voice_end_s> <music_end_s>

0 .. voice_end      : the whole sound goes through the radio (it is the bulletin, and nothing near is in it).
voice_end .. music_end : only the tuned part of the sound (the band's sustained notes) goes through the radio;
                      what is struck or near (his shoes, the switch, the phone buzzing in his coat under 250 Hz)
                      stays as it was. The parts are split with harmonic/percussive separation.
music_end .. end    : untouched (the doors).

The radio: a small speaker (300 to 3,400 Hz, a resonance near 1.2 kHz, a little drive and squeeze), then the
corridor (hard, early reflections off glass and vinyl, about 0.7 s of tail), then distance (the top rolled off,
the level down). Mono, as a radio on a desk is.
"""
import sys
import numpy as np
import soundfile as sf
import librosa
from scipy import signal


def speaker(x, sr):
    sos = signal.butter(4, [300, 3400], btype='bandpass', fs=sr, output='sos')
    y = signal.sosfilt(sos, x)
    b, a = signal.iirpeak(1200, 1.4, fs=sr); y = y + 0.6 * signal.lfilter(b, a, y)
    y = y / (np.max(np.abs(y)) + 1e-9)
    y = np.tanh(2.2 * y) / np.tanh(2.2)                     # the small speaker's drive
    env = np.sqrt(signal.lfilter([1 - 0.995], [1, -0.995], y ** 2) + 1e-9)
    y = y / np.maximum(env, 0.12) ** 0.45                    # squeezed, as broadcast is
    return y / (np.max(np.abs(y)) + 1e-9)


def corridor_ir(sr, rng):
    n = int(0.9 * sr); ir = np.zeros(n)
    ir[0] = 1.0
    for t_ms, g in [(9, 0.55), (17, 0.45), (23, 0.38), (31, 0.33), (44, 0.28), (57, 0.22), (73, 0.18)]:
        ir[int(t_ms * sr / 1000)] += g * rng.choice([-1, 1])
    tail = rng.standard_normal(n) * np.exp(-np.arange(n) / (0.7 / 6.9 * sr))
    tail[:int(0.02 * sr)] = 0
    ir += 0.35 * tail
    return ir / np.sqrt(np.sum(ir ** 2))


def far(x, sr, ir):
    wet = signal.fftconvolve(x, ir)[:len(x)]
    y = 0.45 * x + 0.85 * wet
    sos = signal.butter(2, 2600, btype='lowpass', fs=sr, output='sos')
    return signal.sosfilt(sos, y)


def radio(x, sr, ir, level):
    y = far(speaker(x, sr), sr, ir)
    return level * y / (np.sqrt(np.mean(y ** 2)) + 1e-9)


def fade(n, sr, ms=60):
    k = int(ms * sr / 1000); w = np.ones(n)
    w[:k] = np.linspace(0, 1, k); w[-k:] = np.linspace(1, 0, k)
    return w


def main():
    src, dst, v_end, m_end = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    x, sr = sf.read(src, always_2d=True)
    mono = x.mean(axis=1)
    rng = np.random.default_rng(12)
    ir = corridor_ir(sr, rng)
    out = x.copy()
    rms = lambda a: np.sqrt(np.mean(a ** 2)) + 1e-12
    # 1. the bulletin: everything up to voice_end, through the radio, about 9 dB under where it was
    a, b = 0, int(v_end * sr)
    seg = mono[a:b]
    v = radio(seg, sr, ir, rms(seg) * 10 ** (-9 / 20))
    k = int(0.06 * sr); w = np.ones(b - a); w[-k:] = np.linspace(1, 0, k)
    for c in range(x.shape[1]):
        out[a:b, c] = v * w + x[a:b, c] * (1 - w)
    # 2. the band: the tuned part above 250 Hz, through the radio; the rest stays
    a, b = int(v_end * sr), int(m_end * sr)
    seg = x[a:b]
    D = [librosa.stft(seg[:, c], n_fft=2048, hop_length=512) for c in range(x.shape[1])]
    Dm = librosa.stft(seg.mean(axis=1), n_fft=2048, hop_length=512)
    H, P = librosa.decompose.hpss(Dm, margin=2.0)
    mask_h = np.abs(H) / (np.abs(H) + np.abs(P) + 1e-9)
    fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
    mask_h[fr < 250] = 0.0                                   # the phone in his coat, his steps: left as they are
    tuned = librosa.istft(Dm * mask_h, hop_length=512, length=b - a)
    keep = [librosa.istft(D[c] * (1 - mask_h), hop_length=512, length=b - a) for c in range(x.shape[1])]
    m = radio(tuned, sr, ir, rms(tuned) * 10 ** (-4 / 20))
    w = fade(b - a, sr)
    for c in range(x.shape[1]):
        out[a:b, c] = keep[c] + m * w + tuned * (1 - w)          # at the two ends, the take as it was
    peak = np.max(np.abs(out))
    if peak > 0.98: out *= 0.98 / peak
    sf.write(dst, out, sr, subtype='PCM_24')
    print('bulletin %.1f dB -> %.1f dB RMS; band %.1f dB -> %.1f dB RMS' % (
        20 * np.log10(rms(x[:int(v_end * sr)])), 20 * np.log10(rms(out[:int(v_end * sr)])),
        20 * np.log10(rms(tuned)), 20 * np.log10(rms(m))))


if __name__ == '__main__':
    main()
