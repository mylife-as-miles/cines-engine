import sys, numpy as np, soundfile as sf, librosa
from scipy import signal
sys.path.insert(0, '/home/user/cines-engine/ai-film/twelve/tools')
import score_dsp as D
import score_bank as B
SR = 48000
A = D.highpass(D.read('/home/user/cines-engine/ai-film/twelve/out/takes/T01_girl_voice.mp3')[:, :1], 110, 2)[:, 0][int(0.30 * SR):int(4.05 * SR)]
Bv = D.highpass(D.read('/home/user/cines-engine/ai-film/twelve/audio/gen/score/CHILD_C5_t1.voice.wav')[:, :1], 110, 2)[:, 0][int(1.0 * SR):int(4.15 * SR)]
A = D.fades(A, 0.05, 0.12)[:, 0]; Bv = D.fades(Bv, 0.05, 0.12)[:, 0]

def gstretch(x, factor, grain=0.09, jitter=0.015, seed=0):
    rng = np.random.default_rng(seed)
    g = int(grain * SR); hop = g // 4
    n = int(len(x) * factor)
    out = np.zeros(n + g); wsum = np.zeros(n + g)
    w = np.hanning(g)
    for o in range(0, n, hop):
        s = int(o / factor + rng.normal(0, jitter * SR))
        s = min(max(s, 0), len(x) - g)
        out[o:o + g] += x[s:s + g] * w; wsum[o:o + g] += w
    return (out / np.maximum(wsum, 1e-3))[:n].astype(np.float32)

def soften(y, amount=0.5):
    """even out the exclaimed peaks: a slow compressor on the voice"""
    m = D.mono(y)
    e = np.sqrt(signal.filtfilt(*signal.butter(1, 4.0, fs=SR), m ** 2).clip(0) + 1e-9)
    ref = np.percentile(e[e > e.max() * 0.05], 60)
    g = (np.maximum(e, ref) / ref) ** (-amount)
    return D.as2d(y) * g[:, None]

V = {}
V['pv2_now'] = B.far_away(B.stretch_pv(A, 2.0), wet=0.9, dry=0.18, lp=3000)
V['gr2_lp22'] = B.far_away(gstretch(A, 2.0), wet=0.8, dry=0.3, lp=2200)
V['pv2_lp20_soft'] = B.far_away(soften(B.stretch_pv(A, 2.0), 0.6)[:, 0], wet=0.8, dry=0.25, lp=2000)
V['gr2_lp22_soft'] = B.far_away(soften(gstretch(A, 2.0), 0.6)[:, 0], wet=0.8, dry=0.3, lp=2200)
V['gr2_lp16_soft_far'] = B.far_away(soften(gstretch(A, 2.0), 0.6)[:, 0], wet=0.9, dry=0.12, lp=1600, rt='church_far')
V['rings_rev_now'] = B.far_away(B.stretch_pv(Bv[::-1].copy(), 1.5), wet=0.8, dry=0.3, lp=2800)
V['rings_rev_gr_soft'] = B.far_away(soften(gstretch(Bv[::-1].copy(), 1.5), 0.7)[:, 0], wet=0.85, dry=0.2, lp=1800)
V['rings_gr2_soft'] = B.far_away(soften(gstretch(Bv, 2.0), 0.7)[:, 0], wet=0.85, dry=0.2, lp=1800)
for k, v in V.items():
    v = B.tidy(v, 1.2, 3.0)
    sf.write('/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/demo/cv_%s.wav' % k, v, SR)
