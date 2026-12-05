"""Listen to the Lyria take(s) with earshot and measure them: does anyone sing, hum or talk anywhere; what each 2.5 s
window sounds like; tempo, key and tuning; and the best windows for the sting.

  /home/user/leonxlnx/earshot/.venv/bin/python tools/score_check.py [T1]   -> audio/score/check.json

Adapted from claude-youtube/zine-test/tools/score_check.py. Vocals are checked two ways in every window: AudioSet's
voice labels (Singing, Speech, Humming, Choir, Whistling ...) and a forced choice between the instrumental folk
ensemble and the same with a voice (a woman singing, a choir, someone humming). A window passes when the voice labels
stay under 0.15 and the instrumental description wins the choice. Key by Krumhansl-Schmuckler on CQT chroma; tuning by
librosa.estimate_tuning at 36 bins an octave (a bin is 1200/36 cents; sound.md Lessons).
"""
import json, os, sys
import numpy as np
import librosa
from earshot import api

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = os.path.join(ROOT, 'audio', 'score')
VOCAL = ('Singing', 'Speech', 'Shout', 'Male singing', 'Female singing', 'Child singing', 'Vocal music', 'Choir', 'Yell',
         'Humming', 'Whistling', 'Male speech, man speaking', 'Female speech, woman speaking', 'Chant', 'Human voice',
         'Narration, monologue', 'A capella', 'Lullaby')
INSTR = 'gentle instrumental folk music: a nylon-string guitar, a celesta, a glockenspiel and a soft harmonium, no voice'
ALTS = ['a folk song with a woman singing softly', 'a choir singing', 'a person humming a tune', 'a man singing with a guitar']
NAMES = 'C C# D D# E F F# G G# A A# B'.split()
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def key_of(chroma):
    best = []
    for k in range(12):
        for mode, prof in (('major', MAJ), ('minor', MIN)):
            r = float(np.corrcoef(chroma, np.roll(prof, k))[0, 1]); best.append((r, f'{NAMES[k]} {mode}'))
    best.sort(reverse=True); return best[:3]


def labels(d):
    out = {}
    for e in d.get('audioset', []) or []:
        if isinstance(e, dict): out[e.get('label') or e.get('name')] = float(e.get('p', e.get('score', 0)))
    return out


def music_facts(p):
    y, sr = librosa.load(p, sr=22050, mono=True)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    tun = float(librosa.estimate_tuning(y=y, sr=sr, bins_per_octave=36)) * 1200 / 36
    ch = librosa.feature.chroma_cqt(y=y, sr=sr)
    whole = key_of(ch.mean(axis=1))
    end = key_of(ch[:, -int(6 * sr / 512):].mean(axis=1))                 # the last 6 s: where it resolves
    hop = int(0.25 * sr)
    lev = [round(float(20 * np.log10(np.sqrt(np.mean(y[i:i + hop] ** 2)) + 1e-9)), 1) for i in range(0, len(y), hop)]
    return {'duration_s': round(len(y) / sr, 2), 'tempo_bpm': round(float(np.atleast_1d(tempo)[0]), 1),
            'beats_s': [round(float(b), 3) for b in librosa.frames_to_time(beats, sr=sr)],
            'tuning_cents': round(tun, 1), 'key': [(round(r, 3), k) for r, k in whole],
            'key_last_6s': [(round(r, 3), k) for r, k in end], 'rms_db_250ms': lev}


def main():
    ids = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(D) if f.endswith('.mp3'))
    out_p = os.path.join(D, 'check.json')
    res = json.load(open(out_p)) if os.path.exists(out_p) else {}
    for tid in ids:
        p = os.path.join(D, tid + '.mp3')
        facts = music_facts(p); dur = facts['duration_s']
        print(tid, {k: v for k, v in facts.items() if k not in ('beats_s', 'rms_db_250ms')}, flush=True)
        whole = api.describe(p)
        wins = []; t = 0.0
        while t + 2.5 <= dur + 0.01:
            d = api.describe(p, start=t, end=t + 2.5, top=6)
            lab = labels(d)
            voc = max([lab.get(k, 0.0) for k in VOCAL] + [0.0])
            mt = api.match(p, INSTR, alts=ALTS, start=t, end=t + 2.5)
            mt = {'p_instrumental': mt.get('p_vs_alts'), 'z': mt.get('z'), 'alts': [(a['query'], round(a['p'], 3)) for a in mt.get('alts', [])]}
            wins.append({'t': round(t, 2), 'vocal_label': round(voc, 3),
                         'vocal_top': sorted(((k, round(v, 3)) for k, v in lab.items() if k in VOCAL), key=lambda kv: -kv[1])[:3],
                         'match': mt, 'top_labels': sorted(((k, round(v, 3)) for k, v in lab.items()), key=lambda kv: -kv[1])[:5],
                         'summary': d.get('summary')})
            print(f"{tid} {t:5.1f}s vocal {voc:.2f} instr {100 * (mt['p_instrumental'] or 0):3.0f} %", wins[-1]['top_labels'][:3], flush=True)
            t += 2.5
        best = api.find(p, 'a gentle music box and celesta melody over a nylon-string guitar waltz', win=10.0, top=5)
        ending = api.find(p, 'a soft final chord of a gentle folk waltz ringing out to silence', win=4.0, top=3)
        bad = [w['t'] for w in wins if w['vocal_label'] >= 0.15 or (w['match']['p_instrumental'] or 0) < 0.5]
        res[tid] = {'facts': facts, 'describe': whole.get('summary'), 'audioset': whole.get('audioset'),
                    'vocal_windows': bad, 'windows': wins, 'find_10s': best, 'find_ending_4s': ending}
        print(tid, 'windows with a voice:', bad or 'none')
    json.dump(res, open(out_p, 'w'), indent=1, default=str)
    print('wrote audio/score/check.json')


if __name__ == '__main__':
    main()
