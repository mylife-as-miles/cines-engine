#!/usr/bin/env python3
"""TWELVE: is the voice in one take like the voice in another? A rough measure, made here (no ears).

    python tools/voice_compare.py out/takes/T01_girl-sings_t1.mp4 out/takes/CHILD_C5_t1.mp4 [more takes]

For each take: the pitch of the voiced sound (median and range) and the average shape of its spectrum (20 mel
cepstral numbers over the voiced frames, the first left out so that loudness does not count). Then, for every take
after the first, how close that shape is to the first take's (1.00 = the same). Two takes of one child singing
different words usually come out above about 0.9; a woman's voice or a different child lower. It is a pointer for
the author's ear, not a verdict.
"""
import subprocess, sys, warnings
import numpy as np, librosa
warnings.filterwarnings('ignore')


def voice(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', '22050', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.float32); sr = 22050; hop = 256
    f0, _, _ = librosa.pyin(y, fmin=140, fmax=1000, sr=sr, frame_length=2048, hop_length=hop)
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop)[0]
    n = min(len(f0), len(rms)); f0, rms = f0[:n], rms[:n]
    v = np.isfinite(f0) & (20 * np.log10(rms + 1e-6) > 20 * np.log10(rms.max() + 1e-6) - 30)
    m = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=21, n_fft=2048, hop_length=hop)[1:, :n]
    return dict(med=float(np.nanmedian(f0[v])), lo=float(np.nanpercentile(f0[v], 5)), hi=float(np.nanpercentile(f0[v], 95)), shape=m[:, v].mean(axis=1), voiced=float(v.mean()))


def main():
    vs = [(p, voice(p)) for p in sys.argv[1:]]
    ref = vs[0][1]['shape']
    for p, v in vs:
        c = float(np.dot(ref, v['shape']) / (np.linalg.norm(ref) * np.linalg.norm(v['shape'])))
        print('%-44s pitch %3.0f Hz (%3.0f to %3.0f), voiced %2.0f %%, likeness to the first %.2f' % (p.split('/')[-1], v['med'], v['lo'], v['hi'], 100 * v['voiced'], c))


if __name__ == '__main__':
    main()
