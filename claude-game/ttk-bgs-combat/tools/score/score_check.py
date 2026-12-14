#!/usr/bin/env python3
"""BGS fight score: listen to the review renders with earshot, in one process (run under the audio lock, in
earshot's own environment):

    EARSHOT_THREADS=2 flock .../audio.lock /root/leonxlnx/earshot/.venv/bin/python -I tools/score/score_check.py

For every cue in audio/score/review/: earshot's description (tags), a match of the brief's words against
alternatives, the measurements as music (loudness, true peak, tempo, key); for the cues placed on picture (intro,
ultimates, victory) the timeline with the picture's marks as cues (sync of onsets to cuts and hits) and an annotated
sheet PNG (audio/score/review/sheets/). The stage theme is also heard across its loop point (end -> start).
Writes audio/score/check.json.
"""
import json, os, sys, tempfile, time

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REVIEW = os.path.join(ROOT, 'audio', 'score', 'review')
EVENTS = os.path.join(ROOT, 'audio', 'gen', 'score', 'events')
ORDER = ['intro', 'fight', 'loop', 'tome-of-oblivion', 'the-final-examination', 'the-theory-of-everything',
         'victory', 'defeat']
QUERY = 'energetic orchestral fighting game music with big drums and brass'
ALTS = ['calm ambient music', 'electronic dance music with synthesizers', 'a rock band with electric guitars',
        'a solo piano piece', 'sound effects of a fight with no music', 'a cheap synthesized video game melody']
MOODS = ['a sad melancholy orchestral ending', 'a heroic victory theme', 'a triumphant brass fanfare',
         'a dark ominous low orchestral drone', 'a comedic cartoon cue', 'energetic action music']
WORDS = {
    'victory': ('a heroic victory theme', [q for q in MOODS if q != 'a heroic victory theme']),
    'defeat': ('a sad melancholy orchestral ending', [q for q in MOODS if q != 'a sad melancholy orchestral ending']),
    'fight': ('a huge orchestral hit with drums and brass', ['a soft piano chord', 'an explosion sound effect', 'a gong alone']),
}


def slim(x, n=40):
    if isinstance(x, dict):
        return {k: slim(v, n) for k, v in x.items() if not str(k).startswith('_')}
    if isinstance(x, (list, tuple)):
        return [slim(v, n) for v in x[:n]] + (['... %d more' % (len(x) - n)] if len(x) > n else [])
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    if isinstance(x, np.ndarray):
        return slim(x.tolist(), n)
    if isinstance(x, float):
        return round(x, 4)
    return x


def main():
    from earshot import api
    out_path = os.path.join(ROOT, 'audio', 'score', 'check.json')
    res = json.load(open(out_path)) if os.path.exists(out_path) else {}
    only = set(filter(None, (sys.argv[1] if len(sys.argv) > 1 else '').split(',')))
    sheets = os.path.join(REVIEW, 'sheets'); os.makedirs(sheets, exist_ok=True)
    for name in ORDER:
        if only and name not in only:
            continue
        p = os.path.join(REVIEW, name + '.wav')
        if not os.path.exists(p):
            continue
        t0 = time.time()
        r = {}
        r['describe'] = slim(api.describe(p))
        q, alts = WORDS.get(name, (QUERY, ALTS))
        r['match'] = slim(api.match(p, q, alts=alts))
        r['measure'] = slim(api.measure(p, music=True))
        ev = os.path.join(EVENTS, name + '.json')
        if name != 'loop' and os.path.exists(ev):
            marks = json.load(open(ev)).get('marks', [])
            cues = [{'t': t, 'kind': 'cue', 'id': w[:40]} for t, w in marks
                    if any(k in w for k in ('drum', 'boom', 'impact', 'FIGHT', 'lands', 'stage', 'tag', 'motif',
                                            'D minor'))]
            if cues:
                tl = api.timeline(p, cues=cues)
                r['timeline'] = slim(tl, 60)
                try:
                    sh = api.sheet(p, os.path.join(sheets, name + '.png'), cues=cues, tl=tl)
                    r['sheet'] = os.path.relpath(sh.get('png', ''), ROOT) if isinstance(sh, dict) else str(sh)
                except Exception as e:                                       # noqa: BLE001
                    r['sheet'] = 'failed: %s' % e
        if name == 'loop':
            x, sr = sf.read(p, always_2d=True, dtype='float32')
            k = int(6 * sr)
            seam = np.concatenate([x[-k:], x[:k]])
            with tempfile.TemporaryDirectory() as d:
                sp = os.path.join(d, 'seam.wav')
                sf.write(sp, seam, sr, subtype='PCM_16')
                r['seam'] = {'what': 'the last 6 s then the first 6 s (the loop point at 6.0 s)',
                             'timeline': slim(api.timeline(sp, cues=[{'t': 6.0, 'kind': 'cue', 'id': 'loop point'}]), 60),
                             'measure': slim(api.measure(sp, music=True, light=True))}
                try:
                    api.sheet(sp, os.path.join(sheets, 'loop_seam.png'), cues=[{'t': 6.0, 'kind': 'cue', 'id': 'loop point'}])
                except Exception as e:                                       # noqa: BLE001
                    r['seam']['sheet'] = 'failed: %s' % str(e)[:120]
        r['seconds'] = round(time.time() - t0, 1)
        res[name] = r
        json.dump(res, open(out_path, 'w'), indent=1, default=str)
        m = r['match']
        print('%-26s %s' % (name, json.dumps(slim(m, 6), default=str)[:600]), flush=True)
    print('wrote', out_path)


if __name__ == '__main__':
    main()
