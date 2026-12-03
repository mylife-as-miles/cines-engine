"""Listen to the Lyria take(s) with earshot: what each 2.5 s window sounds like, whether anyone sings, shouts or talks,
its tempo, and the best 10 s windows for the sting.

  /home/user/leonxlnx/earshot/.venv/bin/python tools/score_check.py [T1]   -> audio/score/check.json

Vocals are checked three ways in every window: AudioSet labels (Singing, Speech, Shout, Male/Female singing, Vocal
music...), a forced choice between "instrumental punk rock" and "punk rock with a man shouting/singing vocals", and
earshot describe's own tags. A window passes when the vocal labels stay under 0.15 and instrumental wins the choice.
"""
import json, os, sys
from earshot import api

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = os.path.join(ROOT, 'audio', 'score')
VOCAL = ('Singing', 'Speech', 'Shout', 'Male singing', 'Female singing', 'Vocal music', 'Choir', 'Yell', 'Rapping',
         'Male speech, man speaking', 'Female speech, woman speaking', 'Chant', 'Human voice', 'Narration, monologue', 'Screaming')
INSTR = 'loud instrumental punk rock: fast drums and distorted electric guitar, no voice'
ALTS = ['punk rock with a man shouting vocals', 'a rock band with a singer singing', 'a man speaking']


def labels(d):
    """AudioSet labels of a describe() result as {name: score}"""
    out = {}
    for k in ('audioset', 'labels', 'audioset_labels'):
        v = d.get(k)
        if isinstance(v, list):
            for e in v:
                if isinstance(e, dict): out[e.get('label') or e.get('name')] = float(e.get('score', e.get('p', 0)))
                elif isinstance(e, (list, tuple)): out[e[0]] = float(e[1])
        elif isinstance(v, dict):
            out.update({a: float(b) for a, b in v.items() if isinstance(b, (int, float))})
    return out


def main():
    ids = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(D) if f.endswith('.mp3'))
    res = {}
    for tid in ids:
        p = os.path.join(D, tid + '.mp3')
        m = api.measure(p, music=True, light=True)
        dur = float(m.get('duration_s') or m.get('duration') or 0)
        whole = api.describe(p)
        wins = []; t = 0.0
        while t + 2.5 <= dur + 0.01:
            d = api.describe(p, start=t, end=t + 2.5, top=6)
            lab = labels(d)
            voc = max([lab.get(k, 0.0) for k in VOCAL] + [0.0])
            mt = api.match(p, INSTR, alts=ALTS, start=t, end=t + 2.5)
            mt = {'p_instrumental': mt.get('p_vs_alts'), 'z': mt.get('z'), 'alts': [(a['query'], a['p']) for a in mt.get('alts', [])]}
            wins.append({'t': round(t, 2), 'vocal_label': round(voc, 3),
                         'vocal_top': sorted(((k, round(v, 3)) for k, v in lab.items() if k in VOCAL), key=lambda kv: -kv[1])[:3],
                         'match': mt, 'top_labels': sorted(((k, round(v, 3)) for k, v in lab.items()), key=lambda kv: -kv[1])[:5]})
            print(tid, f"{t:5.1f}s vocal {voc:.2f} instr {mt['p_instrumental']}", wins[-1]['top_labels'][:3], flush=True)
            t += 2.5
        best = api.find(p, 'fast loud hardcore punk rock, frantic drums and a distorted guitar riff', win=10.0, top=5)
        bad = [w['t'] for w in wins if w['vocal_label'] >= 0.15 or (w['match']['p_instrumental'] or 0) < 0.5]
        res[tid] = {'measure': m, 'describe': whole.get('summary'), 'audioset': whole.get('audioset'), 'vocal_windows': bad,
                    'windows': wins, 'find_10s': best}
        print(tid, 'windows with a voice:', bad or 'none')
    json.dump(res, open(os.path.join(D, 'check.json'), 'w'), indent=1, default=str)
    print('wrote audio/score/check.json')


if __name__ == '__main__':
    main()
