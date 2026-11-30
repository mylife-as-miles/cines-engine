#!/usr/bin/env python3
"""TWELVE: what a take of the child's song holds, measured here (no ears): its sounding stretches, her pitch in each,
whether anything plays under her, and each stretch cut out for the local speech model to hear its words.

    python tools/song_check.py out/audio/CHILD_song_t2.mp3   ->  prints the stretches; writes out/audio/_part_N.wav
"""
import sys, warnings
import numpy as np, librosa, soundfile as sf
warnings.filterwarnings('ignore')


def main():
    path = sys.argv[1]; y, sr = librosa.load(path, sr=22050, mono=True); print('seconds %.2f' % (len(y) / sr))
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]; t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=512)
    db = 20 * np.log10(rms + 1e-6); on = db > (db.max() - 32); segs = []; s = None
    for i, o in enumerate(on):
        if o and s is None: s = t[i]
        if not o and s is not None:
            if t[i] - s > 0.25: segs.append([s, t[i]])
            s = None
    if s is not None: segs.append([s, t[-1]])
    m = [segs[0]]
    for a, b in segs[1:]:
        if a - m[-1][1] < 0.9: m[-1][1] = b
        else: m.append([a, b])
    f0, _, _ = librosa.pyin(y, fmin=150, fmax=900, sr=sr, frame_length=2048, hop_length=512)
    for k, (a, b) in enumerate(m):
        sel = (t >= a) & (t < b); f = f0[sel]; v = np.isfinite(f)
        print('  part %d  %5.2f to %5.2f  %4.1f s   pitch %s Hz (%s to %s)   voiced %3.0f %%   %5.1f dB' % (k + 1, a, b, b - a, ('%3.0f' % np.nanmedian(f)) if v.any() else '  -', ('%3.0f' % np.nanpercentile(f, 10)) if v.any() else '-', ('%3.0f' % np.nanpercentile(f, 90)) if v.any() else '-', 100 * v.mean(), db[sel].mean()))
        sf.write('out/audio/_part_%d.wav' % (k + 1), y[int(max(a - 0.2, 0) * sr):int((b + 0.2) * sr)], sr)
    S = np.abs(librosa.stft(y, n_fft=4096, hop_length=1024)); fr = librosa.fft_frequencies(sr=sr, n_fft=4096)
    print('energy under 180 Hz: %.2f %%;  quiet between parts: %.0f dB under the peaks' % (100 * S[fr < 180].sum() / S.sum(), db.max() - np.percentile(db, 3)))
    print('parts', len(m))


if __name__ == '__main__':
    main()
