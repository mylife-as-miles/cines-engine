"""Listen to the Lyria take(s) with earshot and measure them: does anyone sing, hum or talk anywhere; what each 2.5 s
window sounds like; tempo, beats, downbeats, key and tuning; the stop-time hits and the final button.

  /home/user/leonxlnx/earshot/.venv/bin/python tools/score_check.py [T1]   -> audio/score/check.json

Adapted from claude-youtube/stitch-test/tools/score_check.py. Vocals are checked two ways in every window: AudioSet's
voice labels (Singing, Speech, Humming, Choir, Whistling ...) and a forced choice between the instrumental funk band and
the same with a voice. A window passes when the voice labels stay under 0.15 and the instrumental description wins the
choice. Key by Krumhansl-Schmuckler on CQT chroma; tuning by librosa.estimate_tuning at 36 bins an octave (a bin is
1200/36 cents; sound.md Lessons). `hits` are the take's loudest isolated attacks (a band hit followed by a near-silent
rest: the stop-time breaks and the button): each with its time, its level and how far the level falls in the 0.35 s
after it.
"""
import json, os, sys
import numpy as np
import librosa
from earshot import api

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = os.path.join(ROOT, 'audio', 'score')
VOCAL = ('Singing', 'Speech', 'Shout', 'Male singing', 'Female singing', 'Child singing', 'Vocal music', 'Choir', 'Yell',
         'Humming', 'Whistling', 'Male speech, man speaking', 'Female speech, woman speaking', 'Chant', 'Human voice',
         'Narration, monologue', 'A capella', 'Rapping', 'Beatboxing')
INSTR = 'instrumental funk: drums, slap bass, clavinet, electric piano and a horn section, no voice'
ALTS = ['a funk song with a man singing', 'a woman singing over a funk band', 'rapping over a beat', 'a choir singing']
BY_TAKE = {   # per-take descriptions (T1 the funk sting, T2 the calm jazz bed of round 3)
    'T2': {'instr': 'instrumental jazz: brushed drums, upright bass, felt piano and electric piano, no voice',
           'alts': ['a jazz song with a man singing', 'a woman singing over a jazz trio', 'a man humming over a piano', 'scat singing'],
           'groove': 'a calm jazz trio: brushed drums, walking upright bass and soft piano chords',
           'ending': 'a jazz trio ending on a soft final piano chord that rings out', 'start_bpm': 90},
}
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


def hits(y, sr, top=12):
    """isolated band hits: an onset whose 50 ms level is high and whose level 0.15-0.45 s later has fallen far"""
    hop = 256; rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=hop)[0]; ldb = 20 * np.log10(rms + 1e-9)
    on = librosa.onset.onset_detect(y=y, sr=sr, hop_length=hop, backtrack=False, units='frames')
    fps = sr / hop; out = []
    for f in on:
        a = int(f); pk = ldb[a:a + int(0.06 * fps)].max() if a < len(ldb) else -99
        after = ldb[a + int(0.15 * fps):a + int(0.45 * fps)]
        if not len(after): continue
        drop = pk - float(np.median(after))
        out.append({'t': round(a / fps, 3), 'level_db': round(float(pk), 1), 'drop_db': round(drop, 1)})
    out.sort(key=lambda h: -(h['drop_db'] + 0.5 * h['level_db']))
    return sorted(out[:top], key=lambda h: h['t'])


def music_facts(p, start_bpm=120):
    y, sr = librosa.load(p, sr=22050, mono=True)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr, start_bpm=start_bpm, tightness=200)
    bt = librosa.frames_to_time(beats, sr=sr)
    period = float(np.median(np.diff(bt))) if len(bt) > 2 else 0.5
    tun = float(librosa.estimate_tuning(y=y, sr=sr, bins_per_octave=36)) * 1200 / 36
    ch = librosa.feature.chroma_cqt(y=y, sr=sr)
    whole = key_of(ch.mean(axis=1))
    end = key_of(ch[:, -int(6 * sr / 512):].mean(axis=1))
    # downbeat phase: the beat phase (0-3) whose beats carry the most low-frequency onset energy (kick and bass)
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512)); low = S[:int(200 / (sr / 2048))].sum(axis=0)
    flux = np.maximum(0, np.diff(low, prepend=low[0])); fr = librosa.time_to_frames(bt, sr=sr, hop_length=512)
    acc = [float(np.mean([flux[max(0, f - 2):f + 3].max() for f in fr[k::4] if f < len(flux)] or [0])) for k in range(4)]
    phase = int(np.argmax(acc))
    hop = int(0.25 * sr)
    lev = [round(float(20 * np.log10(np.sqrt(np.mean(y[i:i + hop] ** 2)) + 1e-9)), 1) for i in range(0, len(y), hop)]
    return {'duration_s': round(len(y) / sr, 2), 'tempo_bpm': round(float(np.atleast_1d(tempo)[0]), 2), 'beat_period_s': round(period, 4),
            'beats_s': [round(float(b), 3) for b in bt], 'downbeats_s': [round(float(b), 3) for b in bt[phase::4]], 'downbeat_phase_low_flux': [round(v, 2) for v in acc],
            'tuning_cents': round(tun, 1), 'key': [(round(r, 3), k) for r, k in whole],
            'key_last_6s': [(round(r, 3), k) for r, k in end], 'hits': hits(y, sr), 'rms_db_250ms': lev}


def main():
    ids = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(D) if f.endswith('.mp3'))
    out_p = os.path.join(D, 'check.json')
    res = json.load(open(out_p)) if os.path.exists(out_p) else {}
    for tid in ids:
        p = os.path.join(D, tid + '.mp3')
        bt = BY_TAKE.get(tid, {})
        instr, alts = bt.get('instr', INSTR), bt.get('alts', ALTS)
        facts = music_facts(p, bt.get('start_bpm', 120)); dur = facts['duration_s']
        print(tid, {k: v for k, v in facts.items() if k not in ('beats_s', 'downbeats_s', 'rms_db_250ms', 'hits')}, flush=True)
        print('hits', facts['hits'], flush=True)
        whole = api.describe(p)
        wins = []; t = 0.0
        while t + 2.5 <= dur + 0.01:
            d = api.describe(p, start=t, end=t + 2.5, top=6)
            lab = labels(d)
            voc = max([lab.get(k, 0.0) for k in VOCAL] + [0.0])
            mt = api.match(p, instr, alts=alts, start=t, end=t + 2.5)
            mt = {'p_instrumental': mt.get('p_vs_alts'), 'z': mt.get('z'), 'alts': [(a['query'], round(a['p'], 3)) for a in mt.get('alts', [])]}
            wins.append({'t': round(t, 2), 'vocal_label': round(voc, 3),
                         'vocal_top': sorted(((k, round(v, 3)) for k, v in lab.items() if k in VOCAL), key=lambda kv: -kv[1])[:3],
                         'match': mt, 'top_labels': sorted(((k, round(v, 3)) for k, v in lab.items()), key=lambda kv: -kv[1])[:5],
                         'summary': d.get('summary')})
            print(f"{tid} {t:5.1f}s vocal {voc:.2f} instr {100 * (mt['p_instrumental'] or 0):3.0f} %", wins[-1]['top_labels'][:3], flush=True)
            t += 2.5
        best = api.find(p, bt.get('groove', 'a tight funky groove: drums, slap bass, clavinet and horn stabs'), win=4.0, top=5)
        ending = api.find(p, bt.get('ending', 'a funk band ending on one short staccato final hit, then silence'), win=2.0, top=3)
        bad = [w['t'] for w in wins if w['vocal_label'] >= 0.15 or (w['match']['p_instrumental'] or 0) < 0.5]
        res[tid] = {'facts': facts, 'describe': whole.get('summary'), 'audioset': whole.get('audioset'),
                    'vocal_windows': bad, 'windows': wins, 'find_groove_4s': best, 'find_ending_2s': ending}
        print(tid, 'windows with a voice:', bad or 'none')
        print('groove', best); print('ending', ending)
    json.dump(res, open(out_p, 'w'), indent=1, default=str)
    print('wrote audio/score/check.json')


if __name__ == '__main__':
    main()
