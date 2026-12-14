#!/usr/bin/env python3
"""BGS fight score: draw each review render's loudness shape against the picture it was written for.

    .../score/venv/bin/python -I tools/score/score_shape.py [cue,cue]

For every cue in audio/score/review/ with marks in its events JSON: the short-term level (50 ms RMS, dBFS), the
momentary loudness (400 ms, LUFS), the onset strength (spectral flux) and the picture's marks (cuts, hits, impacts,
lines, stages) as vertical lines; writes audio/score/review/sheets/<cue>_shape.png. Also prints, for each hit mark,
the nearest onset peak and how far it is from the mark (ms). Light work: no lock needed.
"""
import json, os, sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REVIEW = os.path.join(ROOT, 'audio', 'score', 'review')
EVENTS = os.path.join(ROOT, 'audio', 'gen', 'score', 'events')
ORDER = ['intro', 'fight', 'tome-of-oblivion', 'the-final-examination', 'the-theory-of-everything', 'victory',
         'defeat']
HITS = ('drum', 'boom', 'impact', 'FIGHT', 'lands', 'snap')


def flux(m, sr, hop=240, n=1024):
    win = np.hanning(n)
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(m, (n // 2, n // 2)), n)[::hop] * win
    S = np.log1p(np.abs(np.fft.rfft(frames, axis=1)) * 10)
    d = np.maximum(0, np.diff(S, axis=0, prepend=S[:1])).sum(1)
    return np.arange(len(d)) * hop / sr, d / (d.max() + 1e-9)


def main():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import pyloudnorm as pyln
    only = set(filter(None, (sys.argv[1] if len(sys.argv) > 1 else '').split(',')))
    out_dir = os.path.join(REVIEW, 'sheets'); os.makedirs(out_dir, exist_ok=True)
    for name in ORDER:
        if only and name not in only:
            continue
        p = os.path.join(REVIEW, name + '.wav')
        if not os.path.exists(p):
            continue
        x, sr = sf.read(p, always_2d=True, dtype='float32')
        m = x.mean(1)
        marks = json.load(open(os.path.join(EVENTS, name + '.json'))).get('marks', [])
        hop = int(0.01 * sr)
        t = np.arange(0, len(m) - int(0.05 * sr), hop) / sr
        rms = np.array([20 * np.log10(np.sqrt(np.mean(m[int(a * sr):int(a * sr) + int(0.05 * sr)] ** 2)) + 1e-9)
                        for a in t])
        meter = pyln.Meter(sr, block_size=0.4)
        tm = np.arange(0.2, len(m) / sr - 0.2, 0.05)
        mom = []
        for a in tm:
            seg = x[int((a - 0.205) * sr):int((a + 0.205) * sr)].astype(np.float64)
            try:
                mom.append(max(-60.0, meter.integrated_loudness(seg)))
            except Exception:                                                    # noqa: BLE001
                mom.append(np.nan)
        tf, fl = flux(m, sr)
        fig, ax = plt.subplots(2, 1, figsize=(14, 6), sharex=True, gridspec_kw={'height_ratios': [3, 1.3]})
        ax[0].plot(t, rms, lw=0.6, color='0.55', label='level, 50 ms (dBFS)')
        ax[0].plot(tm, mom, lw=1.6, color='C0', label='momentary loudness (LUFS)')
        ax[0].set_ylim(-60, 0); ax[0].grid(alpha=0.3); ax[0].legend(loc='lower left', fontsize=8)
        ax[1].plot(tf, fl, lw=0.7, color='C2'); ax[1].set_ylabel('onsets'); ax[1].set_xlabel('seconds')
        report = []
        for i, (mt, w) in enumerate(marks):
            hit = any(k in w for k in HITS)
            if w.startswith('bar '):
                continue
            col = 'C3' if hit else '0.3'
            for a in ax:
                a.axvline(mt, color=col, lw=0.9 if hit else 0.6, ls='-' if hit else ':', alpha=0.8)
            ax[0].text(mt, -2 - (i % 6) * 3.2, w[:26], fontsize=6.5, rotation=0, color=col, va='top')
            if hit:
                k = (tf > mt - 0.08) & (tf < mt + 0.08)
                if k.any():
                    j = np.argmax(fl[k]); report.append('%6.3f %+5.0f ms  %s' % (mt, (tf[k][j] - mt) * 1000, w[:40]))
        ax[0].set_title('%s: loudness shape against the picture (red: hits and cuts; dotted: lines and stages)' % name,
                        fontsize=10)
        fig.tight_layout()
        out = os.path.join(out_dir, name + '_shape.png')
        fig.savefig(out, dpi=90); plt.close(fig)
        print('==', name, os.path.relpath(out, ROOT))
        for r in report:
            print('  ', r)


if __name__ == '__main__':
    main()
