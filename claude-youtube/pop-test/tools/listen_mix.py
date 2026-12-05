"""Check the finished ident soundtrack: the delivery spec by measurement, then earshot's ears.

  /home/user/leonxlnx/earshot/.venv/bin/python tools/listen_mix.py [--video out/<render>.mp4] [--timeline-only]
      -> audio/listen.json

Adapted from claude-youtube/stitch-test/tools/listen_mix.py (spec check new; music and effects for the Pop Test).
0. The spec of audio/ident_mix.wav, measured here (no earshot): 10.000 s, 48 kHz, stereo; integrated loudness
   -14.0 +- 0.1 LUFS (ITU-R BS.1770-4: K-weighting, 400 ms blocks, -70 LUFS absolute and -10 LU relative gates); true
   peak at or under -2.0 dBTP (4x oversampled). `spec.pass` is all of them. The same for audio/sting.wav when present.
1. The sting (audio/sting.wav): every 1.25 s window, AudioSet's voice labels (Singing, Speech, Humming, Choir ...)
   and a forced choice between the instrumental funk band and the same with a voice: does anyone sing or talk?
2. The story effects in the mix (audio/mix_report.json's cues): for each, the window from 0.1 s before to 0.5 s after
   it, as a forced choice between "funk music with <the effect>" and the music alone or with a drum hit. Short foley
   under a busy band is hard for it; a fail is evidence, the ear decides.
3. earshot's description and timeline of the mix (events, loudness), with sync against the video when given.
"""
import json, os, sys
import numpy as np, soundfile as sf
from scipy import signal
from earshot import api

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
A = lambda *p: os.path.join(ROOT, *p)
VOCAL = ('Singing', 'Speech', 'Shout', 'Male singing', 'Female singing', 'Child singing', 'Vocal music', 'Choir', 'Yell',
         'Humming', 'Whistling', 'Male speech, man speaking', 'Female speech, woman speaking', 'Chant', 'Human voice',
         'Narration, monologue', 'A capella', 'Rapping', 'Beatboxing', 'Grunt')
MUSIC = 'tight instrumental funk with drums, slap bass, clavinet and horn stabs'
HEROES = {   # cue sound -> what it should read as over the music
    'cutlery': 'cutlery clinking on plates',
    'clink_1': 'a fork tapping a plate',
    'fork_scrape': 'a fork scraping a plate',
    'chair': 'a wooden chair creaking',
    'fade_1': 'a soft downward whoosh',
    'fade_3': 'a soft downward whoosh',
    'big_pop': 'a big cartoon pop',
    'head_turn': 'a fast whoosh',
    'crunch': 'a dog crunching food',
    'bowl_drop': 'something dropped with a soft thud',
    'slide': 'a plate set down on a table',
    'pop_1': 'a cartoon pop',
    'thud': 'a deep soft thud',
    'boing': 'a cartoon spring boing',
}
SPEC = {'dur_s': 10.0, 'sr': 48000, 'channels': 2, 'lufs': -14.0, 'lufs_tol': 0.1, 'tp_max': -2.0}


def lufs(x, sr):
    """integrated loudness, ITU-R BS.1770-4 (the filters' coefficients by the standard's analogue prototypes)"""
    x = x.reshape(len(x), -1)
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196           # stage 1: the head's high shelf
    K = np.tan(np.pi * f0 / sr); Vh = 10 ** (G / 20); Vb = Vh ** 0.4996667741545416; a0 = 1 + K / Q + K * K
    b1 = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0]
    a1 = [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    f0, Q = 38.13547087602444, 0.5003270373238773                                  # stage 2: the RLB high-pass
    K = np.tan(np.pi * f0 / sr); a0 = 1 + K / Q + K * K
    b2 = [1, -2, 1]; a2 = [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    y = signal.lfilter(b2, a2, signal.lfilter(b1, a1, x, axis=0), axis=0)
    n, h = int(0.4 * sr), int(0.1 * sr)
    z = np.array([np.mean(y[i:i + n] ** 2, axis=0).sum() for i in range(0, len(y) - n + 1, h)])
    L = lambda m: -0.691 + 10 * np.log10(m + 1e-20)
    z = z[L(z) > -70]
    if not len(z): return -120.0
    z = z[L(z) > L(z.mean()) - 10]
    return float(L(z.mean()))


def true_peak(x):
    x = x.reshape(len(x), -1)
    return float(20 * np.log10(np.abs(signal.resample_poly(x, 4, 1, axis=0)).max() + 1e-12))


def spec(path):
    x, sr = sf.read(path, always_2d=True)
    m = {'file': os.path.relpath(path, ROOT), 'dur_s': round(len(x) / sr, 4), 'sr': sr, 'channels': x.shape[1],
         'lufs': round(lufs(x, sr), 2), 'true_peak_dbtp': round(true_peak(x), 2), 'sample_peak_dbfs': round(float(20 * np.log10(np.abs(x).max() + 1e-12)), 2)}
    m['pass'] = bool(abs(m['dur_s'] - SPEC['dur_s']) < 0.5 / sr + 1e-9 and sr == SPEC['sr'] and m['channels'] == SPEC['channels']
                     and abs(m['lufs'] - SPEC['lufs']) <= SPEC['lufs_tol'] and m['true_peak_dbtp'] <= SPEC['tp_max'] + 1e-6)
    print(f"{m['file']}: {m['dur_s']} s, {sr} Hz, {m['channels']} ch, {m['lufs']} LUFS, {m['true_peak_dbtp']} dBTP -> {'PASS' if m['pass'] else 'FAIL'}", flush=True)
    return m


def main():
    a = sys.argv[1:]
    video = A(a[a.index('--video') + 1]) if '--video' in a else None
    mix = A('audio', 'ident_mix.wav'); st = A('audio', 'sting.wav')
    res = {'spec': {}, 'sting': [], 'effects': [], 'describe': None, 'timeline': None}
    if '--timeline-only' in a and os.path.exists(A('audio', 'listen.json')):   # keep 1 and 2, redo 0 and 3 (after a new render)
        res = json.load(open(A('audio', 'listen.json')))
    res['spec'] = {'mix': spec(mix), **({'sting': spec(st)} if os.path.exists(st) else {})}
    t = 0.0 if '--timeline-only' not in a and os.path.exists(st) else 99.0
    while t + 1.25 <= 10.0 + 1e-6:
        d = api.describe(st, start=t, end=t + 1.25, top=5)
        lab = {e['label']: e['p'] for e in d.get('audioset', [])}
        voc = max([lab.get(k, 0.0) for k in VOCAL] + [0.0])
        m = api.match(st, 'instrumental funk: drums, slap bass, clavinet, electric piano and a horn section, no voice',
                      alts=['a funk song with a man singing', 'a woman singing over a funk band', 'rapping over a beat'], start=t, end=t + 1.25)
        res['sting'].append({'t': t, 'vocal_label': round(voc, 3), 'p_instrumental': round(m['p_vs_alts'], 3),
                             'alts': {x['query']: round(x['p'], 3) for x in m['alts']}, 'labels': list(lab.items())[:4]})
        print(f"sting {t:5.2f}s vocal {voc:.2f} instrumental {100 * m['p_vs_alts']:.0f} %  {list(lab.items())[:3]}", flush=True)
        t += 1.25
    rep = json.load(open(A('audio', 'mix_report.json'))) if os.path.exists(A('audio', 'mix_report.json')) else {'cues': []}
    done = set()
    for c in (rep['cues'] if '--timeline-only' not in a else []):
        if c['sound'] not in HEROES or c['sound'] in done: continue
        done.add(c['sound']); what = HEROES[c['sound']]
        s0 = max(0.0, c['t'] - 0.1); s1 = min(10.0, c['t'] + 0.5)
        if c.get('align') == 'start': s0, s1 = max(0.0, c['t'] - 0.05), min(10.0, c['t'] + 0.7)
        m = api.match(mix, f'{MUSIC} and {what}', alts=[f'{MUSIC} alone', f'{MUSIC} and a drum hit'], start=s0, end=s1)
        e = {'sound': c['sound'], 't': c['t'], 'window': [round(s0, 3), round(s1, 3)], 'query': what, 'p': round(m['p_vs_alts'], 3), 'z': round(m['z'], 2),
             'alts': {x['query']: round(x['p'], 3) for x in m['alts']}}
        res['effects'].append(e)
        print(f"{c['sound']:13s} {c['t']:5.2f}s '{what}': {100 * e['p']:.0f} % (z {e['z']:+.1f})", flush=True)
    res['describe'] = api.describe(mix).get('summary')
    print(res['describe'])
    try: tl = api.timeline(mix, video=video if video and os.path.exists(video) else None)
    except ValueError as e: print('timeline with the video failed:', e, '- without it'); tl = api.timeline(mix)
    res['timeline'] = tl.get('summary') if isinstance(tl, dict) else str(tl)
    print(res['timeline'])
    if isinstance(tl, dict):
        for k in ('sync', 'cuts', 'events', 'sections'):
            if k in tl: res[k] = tl[k]
    json.dump(res, open(A('audio', 'listen.json'), 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
