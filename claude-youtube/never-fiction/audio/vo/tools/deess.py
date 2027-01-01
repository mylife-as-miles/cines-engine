"""The narrator's de-esser: takes the sting out of the strongest s sounds and touches nothing else.

    ~/venv-voice/bin/python audio/vo/tools/deess.py IN.wav OUT.wav      one file
    ~/venv-voice/bin/python audio/vo/tools/deess.py IN.wav              only measure it
    from deess import deess; voice, _ = deess(voice, 48000)             for the film's mixer (listen_copy.py already has it)

am_michael's strongest s is almost as loud as its vowels, which stings on a phone. Only the band of the s (4.3 to 12 kHz) is turned
down, only when it comes too near the vowels (at -16 LUFS: when it passes -22 dB), by 6 dB at most. Attack 1.5 ms, release 50 ms,
looking 4 ms ahead. The rest of the sound is the same sample for sample: the band is taken out with a filter that has no delay, and
only the difference is subtracted. The threshold follows the voice's own vowels, so the level of the track and the silences in it do
not matter. Use it on the narrator's whole track, mono, after the high-pass and before the gain and the limiter. Never on the music
or on the real voices.

What is measured: "vowels" = 120 to 3000 Hz, "s" = 4.5 to 11.5 kHz, both RMS in 20 ms steps. The printed vowel level is the 95th
percentile of every step in the file, pauses included.
"""
import sys
import numpy as np

UNDER, MOST, RATIO, ATTACK, RELEASE, AHEAD = 8.7, 6.0, 6.0, .0015, .050, .002      # dB under the vowels, dB, x:1, seconds
CUT, S_BAND, V_BAND = (4300, 12000), (4500, 11500), (120, 3000)                   # Hz: turned down, measured as s, measured as vowels


def band(x, sr, lo, hi, ms=10):
    """a band-pass without delay (windowed sinc), in blocks, so that a whole film's voice fits in memory"""
    n = int(sr * ms / 2000); t = np.arange(-n, n + 1); hi = min(hi, sr / 2 * .999); B, L = 1 << 18, 1 << 19
    h = (2 * hi / sr * np.sinc(2 * hi / sr * t) - 2 * lo / sr * np.sinc(2 * lo / sr * t)) * np.blackman(2 * n + 1)
    H, y = np.fft.rfft(h, L), np.empty(len(x), np.float32)
    for s in range(0, len(x), B):
        a = max(0, s - n); k = s - a + n
        y[s:s + B] = np.fft.irfft(np.fft.rfft(x[a:s + B + n], L) * H, L)[k:k + min(B, len(x) - s)]
    return y


def steps(x, sr, ms=20):
    """RMS in dB, one number per step"""
    h = int(sr * ms / 1000); n = len(x) // h
    return 10 * np.log10((x[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12)


def vowels(x, sr):
    """the vowels' level while the voice is speaking: silences are left out, so a track with long gaps gives the same threshold"""
    v = steps(band(x, sr, *V_BAND, ms=40), sr)
    return float(np.percentile(v[v > v.max() - 50], 95))


def deess(x, sr, vowel_db=None):
    """mono in; (mono out, the reduction in dB at every 0.25 ms) out. vowel_db: the vowels' level, if known from a longer piece"""
    x = np.array(x, np.float64); h = max(1, sr // 4000); n = -(-len(x) // h); k = 16
    p = np.pad(band(x, sr, *S_BAND) ** 2, (0, n * h - len(x))).reshape(n, h).mean(1)
    lev = 10 * np.log10(np.convolve(p, np.ones(k) / k, 'same') + 1e-12)                 # over 4 ms, centred
    want = np.clip((lev - ((vowels(x, sr) if vowel_db is None else vowel_db) - UNDER)) * (1 - 1 / RATIO), 0, MOST)
    a, r, g, v = np.exp(-h / sr / ATTACK), np.exp(-h / sr / RELEASE), np.zeros(n), 0.0
    for i, w in enumerate(want):
        v = w + (v - w) * (a if w > v else r); g[i] = v
    m = int(AHEAD * sr / h); g = np.concatenate([g[m:], np.zeros(m)])
    c, at, gain = band(x, sr, *CUT), np.arange(n) * h + h / 2, 10 ** (-g / 20)
    for s in range(0, len(x), 1 << 20):
        e = min(len(x), s + (1 << 20)); x[s:e] += (np.interp(np.arange(s, e), at, gain) - 1) * c[s:e]
    return x, g


def sting(x, sr):
    """the numbers that matter: the vowels' level, the loudest s sounds (dB, when), the mean level of all s sounds and how many"""
    S, V = steps(band(x, sr, *S_BAND), sr), steps(band(x, sr, *V_BAND, ms=40), sr); v = float(np.percentile(V, 95))
    hiss = (S > V) & (S > v - 24); runs, i = [], 0                  # an s: the s band is louder than the vowel band, and not faint
    while i < len(S):
        if hiss[i]:
            j = i
            while j < len(S) and hiss[j]: j += 1
            runs.append((float(S[i:j].max()), (i + int(S[i:j].argmax())) * .02)); i = j
        i += 1
    return {'vowels': v, 'loudest': sorted(runs, reverse=True), 'mean': float(S[hiss].mean()) if hiss.any() else None, 'mask': hiss, 'levels': S, 'count': len(runs)}


if __name__ == '__main__':
    import soundfile as sf
    x, sr = sf.read(sys.argv[1]); x = x[:, 0] if x.ndim > 1 else x
    def tell(n, q): print(f"{n}: vowels {q['vowels']:.1f} dB; {q['count']} s sounds, mean {q['mean']:.1f} dB, loudest " + ', '.join(f'{l:.1f} at {t:.2f} s' for l, t in q['loudest'][:6]) + f"; the loudest is {q['vowels'] - q['loudest'][0][0]:.1f} dB under the vowels")
    b = sting(x, sr); tell('before', b)
    if len(sys.argv) > 2:
        y, g = deess(x, sr); a = sting(y, sr); tell('after ', a)
        print(f"over the same s sounds: {b['levels'][b['mask']].mean():.1f} -> {a['levels'][b['mask']].mean():.1f} dB; most reduction {g.max():.1f} dB; working {100 * (g > .5).mean():.0f}% of the time; "
              f"samples untouched {100 * np.mean(np.abs(y - x) < 1e-7):.0f}%")
        sf.write(sys.argv[2], y, sr, subtype='PCM_24')
