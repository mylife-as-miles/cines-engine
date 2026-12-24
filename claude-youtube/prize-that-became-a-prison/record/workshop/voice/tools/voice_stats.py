"""Pace and pitch of a voiced set.

    python voice_stats.py AUDIO_DIR [AUDIO_DIR ...]      # each dir holds lines.json from vo_kokoro.py

Per set: speech seconds, words, speech-only wpm, paced wpm (speech + the ordinary 0.35 s paragraph gaps, without the
marked beats and silences), median pitch in Hz and its spread (interquartile range in semitones: small = flat/monotone),
and the share of the speech that is pauses inside lines (sentence breaks the model makes).
"""
import json, os, sys
import numpy as np
import soundfile as sf

GAP = 0.35


def f0_track(x, sr):
    hop, win = int(0.01 * sr), int(0.04 * sr)
    lo, hi = int(sr / 300), int(sr / 60)
    rms_all = np.sqrt(np.mean(x ** 2)) + 1e-9
    out = []
    for s in range(0, len(x) - win, hop):
        f = x[s:s + win] - np.mean(x[s:s + win])
        if np.sqrt(np.mean(f ** 2)) < 0.3 * rms_all:
            continue
        ac = np.correlate(f, f, 'full')[win - 1:]
        if ac[0] <= 0:
            continue
        ac = ac / ac[0]
        lag = lo + int(np.argmax(ac[lo:hi]))
        if ac[lag] > 0.5:
            out.append(sr / lag)
    return np.array(out)


def inner_pause_share(x, sr):
    hop = int(0.02 * sr)
    e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    thr = np.max(e) * 10 ** (-35 / 20)
    return float(np.mean(e < thr))


def main():
    for d in sys.argv[1:]:
        lines = json.load(open(os.path.join(d, 'lines.json'), encoding='utf-8'))
        speech = sum(l['duration'] for l in lines)
        words = sum(l['words'] for l in lines)
        ordinary = sum(GAP for l in lines[:-1] if l['pause_after'] == GAP)
        f0s, shares = [], []
        for l in lines:
            x, sr = sf.read(os.path.join(d, l['file']), dtype='float32')
            f0s.append(f0_track(x, sr)); shares.append(inner_pause_share(x, sr))
        f0 = np.concatenate(f0s)
        st = 12 * np.log2(f0 / np.median(f0))
        iqr = np.percentile(st, 75) - np.percentile(st, 25)
        print(f"{os.path.basename(d.rstrip('/')):12s} speech {speech:6.1f}s  words {words:4d}  "
              f"wpm speech-only {60 * words / speech:5.1f}  paced {60 * words / (speech + ordinary):5.1f}  "
              f"F0 median {np.median(f0):5.1f} Hz  spread(IQR) {iqr:4.2f} st  p10-p90 "
              f"{np.percentile(st, 90) - np.percentile(st, 10):4.2f} st  in-line pauses {100 * np.mean(shares):4.1f}%")


if __name__ == '__main__':
    main()
