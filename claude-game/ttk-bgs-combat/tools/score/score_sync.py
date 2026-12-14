#!/usr/bin/env python3
"""BGS fight score: the measurements the round-1 sound review scored, on the review renders (audio/score/review/).

    flock .../audio.lock /root/leonxlnx/earshot/.venv/bin/python -I tools/score/score_sync.py [cue ...] [--json OUT]

  intro       earshot's own sync (timeline.detect_events + timeline.sync, the 40 ms tolerance) against the picture's
              cuts and snaps (storm/intro-cues.mjs, via the events' timing.json); each cut's prominence over its bed
  ultimates   the six strongest onsets (librosa onset strength, 5 ms hop, 150 ms apart, as the review measured them)
              and where the strongest sits against the impact frame; the score's level in the 300 ms after the impact
              (low < 150 Hz and 1-4 kHz) against the 300 ms before it: the hole left for the effect
  loop        short-term loudness per bar (3 s window, one bar hop) across two passes, so the wrap shows; earshot's
              pulse clarity (timeline.music_grid)
  tonal cues  tuning (librosa.estimate_tuning at 22.05 kHz) and earshot's key estimate per third
Reads only; no models are loaded, so it takes seconds.
"""
import argparse, json, os, sys

import numpy as np
import soundfile as sf

from earshot import features as F
from earshot import timeline as TL

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REVIEW = os.path.join(ROOT, 'audio', 'score', 'review')
EVENTS = os.path.join(ROOT, 'audio', 'gen', 'score', 'events')
SR = 48000
FPS = 60.0
ULTS = ('tome-of-oblivion', 'the-final-examination', 'the-theory-of-everything')


def load(name):
    x, sr = sf.read(os.path.join(REVIEW, name + '.wav'), dtype='float32')
    assert sr == SR
    return x


def mono(x):
    return x.mean(axis=1) if x.ndim == 2 else x


def band_db(x, lo, hi, a, b):
    from scipy import signal
    sos = signal.butter(4, [lo, hi] if lo else hi, 'bandpass' if lo else 'lowpass', fs=SR, output='sos')
    y = signal.sosfilt(sos, mono(x).astype(np.float64))[int(a * SR):int(b * SR)]
    return float(10 * np.log10(np.mean(y ** 2) + 1e-20))


def intro(T):
    I = T['intro']
    cuts = [q for q in I['cues'] if q['kind'] in ('drum', 'boom')]
    snaps = [q for q in I['cues'] if q['kind'] == 'snap']
    cues = [{'t': q['at'] / FPS, 'kind': q['kind'], 'id': q.get('what', '')} for q in cuts + snaps]
    x = load('intro')
    ev = TL.detect_events(x)
    res = TL.sync(cues, ev, levels=TL.level_envs(x))
    out = []
    for it in sorted(res['items'], key=lambda i: i['t']):
        out.append({k: it.get(k) for k in ('t', 'kind', 'offset_ms', 'status', 'event_prominence_db')})
        print('  %6.3f %-5s %-24s %8s ms  %-8s over bed %s dB' % (
            it['t'], it.get('kind'), (it.get('id') or '')[:24], it.get('offset_ms'), it['status'],
            it.get('event_prominence_db')))
    ok = np.mean([i['status'] == 'OK' for i in res['items']])
    cut_items = [i for i in res['items'] if i.get('kind') in ('drum', 'boom')]
    prom = [i.get('event_prominence_db') or 0 for i in cut_items if i['status'] == 'OK']
    offs = [i['offset_ms'] for i in res['items'] if i['status'] == 'OK']
    s = {'within_40ms': round(float(ok), 3), 'n': len(res['items']),
         'cuts_ok': sum(i['status'] == 'OK' for i in cut_items), 'cuts': len(cut_items),
         'cuts_min_prominence_db': round(float(min(prom)), 1) if prom else None,
         'cuts_7db': sum(p >= 7 for p in prom), 'median_offset_ms': round(float(np.median(offs)), 1) if offs else None}
    print('  intro:', json.dumps(s))
    return {'items': out, 'stats': s}


def onset_strength(m):
    import librosa
    y = librosa.resample(m.astype(np.float64), orig_sr=SR, target_sr=22050)
    return librosa.onset.onset_strength(y=y, sr=22050, hop_length=110), 110 / 22050


def ultimate(name, T):
    U = T['ultimates'][name]
    imp = U['impact'] / FPS
    x = load(name)
    o, hop = onset_strength(mono(x))
    picks = []
    for i in np.argsort(o)[::-1]:
        if all(abs(i - j) * hop > 0.15 for j in picks):
            picks.append(i)
        if len(picks) == 6:
            break
    top = picks[0] * hop
    near = [p for p in picks if abs(p * hop - imp) < 0.3]
    hole = {nm: round(band_db(x, lo, hi, imp + 0.03, imp + 0.33) - band_db(x, lo, hi, imp - 0.33, imp - 0.03), 1)
            for nm, lo, hi in (('low', 0, 150), ('1-4k', 1000, 4000))}
    s = {'impact_s': round(imp, 3), 'strongest_s': round(top, 3), 'strongest_offset_ms': round((top - imp) * 1000),
         'near_impact_offset_ms': [round((p * hop - imp) * 1000) for p in near],
         'top6': [(round(p * hop, 3), round(float(o[p] / (np.median(o) + 1e-9)), 1)) for p in sorted(picks)],
         'after_vs_before_db': hole}
    print('  %s:' % name, json.dumps(s))
    return s


def loop():
    x = load('loop')
    xx = np.concatenate([x, x])
    bar = 4 * 28 / FPS
    t, S = F.loudness_curve(xx, 3.0, bar)
    n = int(round(len(x) / SR / bar))
    per_bar = [round(float(v), 1) for v in S]
    first, last = per_bar[:2], per_bar[n - 3:n - 1]
    wrap = [round(float(v), 1) for v in S[n - 3:n + 2]]
    mg = TL.music_grid(mono(x))
    s = {'short_term_per_bar': per_bar[:n], 'across_wrap': wrap, 'range_lu': round(max(per_bar[:n - 1]) - min(per_bar[:n - 1]), 1),
         'wrap_drop_lu': round(float(np.mean(last) - np.min(S[n - 1:n + 2])), 1),
         'pulse_clarity': mg.get('pulse_clarity'), 'tempo': mg.get('tempo'), 'tempo_alt': mg.get('tempo_alt'),
         'confidence': mg.get('confidence')}
    print('  loop:', json.dumps(s))
    return s


def tonal(name):
    import librosa
    x = load(name)
    m = mono(x)
    y = librosa.resample(m.astype(np.float64), orig_sr=SR, target_sr=22050)
    tun = round(float(librosa.estimate_tuning(y=y, sr=22050)) * 100, 1)
    L = len(m) / SR
    thirds = []
    for a, b in ((0, L / 3), (L / 3, 2 * L / 3), (2 * L / 3, L)):
        k = F.key_estimate(m[int(a * SR):int(b * SR)])[:2]
        thirds.append([(e['key'], e['r']) for e in k])
    whole = [(e['key'], e['r']) for e in F.key_estimate(m)[:2]]
    s = {'tuning_cents': tun, 'key': whole, 'thirds': thirds}
    print('  %s:' % name, json.dumps(s))
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cues', nargs='*')
    ap.add_argument('--events', default=EVENTS)
    ap.add_argument('--json')
    a = ap.parse_args()
    T = json.load(open(os.path.join(a.events, 'timing.json')))
    want = set(a.cues) or {'intro', 'loop', 'tonal', *ULTS}
    out = {}
    if 'intro' in want:
        out['intro'] = intro(T)
    for u in ULTS:
        if u in want:
            out[u] = ultimate(u, T)
    if 'loop' in want:
        out['loop'] = loop()
    if 'tonal' in want or 'key' in want:
        out['tonal'] = {c: tonal(c) for c in ('intro', 'fight', 'loop', *ULTS, 'victory', 'defeat')}
    if a.json:
        json.dump(out, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
