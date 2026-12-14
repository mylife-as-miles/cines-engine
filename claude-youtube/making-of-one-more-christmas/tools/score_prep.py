"""Prepare the series' five music takes for this video: move each into E-flat major, find its bars, and find the
seamless jumps that let a bed skip a take's voice-like passage or wrap from its end back into its full section.

  /root/leonxlnx/earshot/.venv/bin/python tools/score_prep.py      (or /home/user/leonxlnx/...; needs librosa)
      -> out/mix/takes/T*_eb.wav (48 kHz stereo, float), audio/score/bars.json

1. Key: each take (audio/score/T*.mp3) is pitch-shifted by its bed's pitch_cents in audio/score_plan.json (the series'
   shifts into E-flat major, 0/+3/-4/+1/-4 semitones, each less its measured tuning), with ffmpeg's rubberband at its
   quality setting (tempo kept, so take seconds stay take seconds).
2. Bars: librosa's beat tracker on the shifted take; the bar phase (which beat of four is the downbeat) is the phase
   whose beats carry the most low-frequency onset energy. Downbeats are written to audio/score/bars.json.
3. Jumps: a bed plays its take along a path of clean sections (score_plan beds[*].sections); where one section ends the
   next begins, and after the last the path wraps to the bed's loop section. Each jump is cut on a downbeat at the end of
   one section and a downbeat at the start of the next, chosen where the 8 beats either side sound most alike (beat-
   synchronous chroma, MFCC and loudness; cosine similarity), so the join is a bar-line splice, not an audible loop.
"""
import json, os, subprocess, sys
import numpy as np, librosa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN_P = os.path.join(ROOT, 'audio', 'score_plan.json')
TK = os.path.join(ROOT, 'out', 'mix', 'takes'); os.makedirs(TK, exist_ok=True)
SR = 48000; AS = 22050


def shifted(tid, cents):
    """out/mix/takes/<tid>_eb.wav: the take moved by `cents` (rubberband, tempo kept); remade only when the shift changes"""
    dst = os.path.join(TK, f'{tid}_eb.wav'); tag = dst + '.cents'
    if os.path.exists(dst) and os.path.exists(tag) and abs(float(open(tag).read()) - cents) < 0.01: return dst
    src = os.path.join(ROOT, 'audio', 'score', tid + '.mp3')
    af = f'aresample={SR}:resampler=soxr'
    if abs(cents) >= 0.5: af = f'rubberband=pitch={2 ** (cents / 1200):.6f}:transients=crisp:pitchq=quality:channels=together,' + af
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-af', af, '-ac', '2', '-ar', str(SR), '-c:a', 'pcm_f32le', dst], check=True)
    open(tag, 'w').write(f'{cents:.3f}')
    return dst


def analyse(path, bpm):
    y, _ = librosa.load(path, sr=AS, mono=True)
    hop = 256
    oenv = librosa.onset.onset_strength(y=y, sr=AS, hop_length=hop)
    tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=AS, hop_length=hop, start_bpm=bpm, tightness=400)
    bt = librosa.frames_to_time(beats, sr=AS, hop_length=hop)
    # bar phase: the beat of four with the most low-end onset energy (bass and kick land on the one)
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop)); fr = librosa.fft_frequencies(sr=AS, n_fft=2048)
    low = librosa.onset.onset_strength(S=librosa.amplitude_to_db(S[fr < 200]), sr=AS, hop_length=hop)
    lb = low[np.clip(beats, 0, len(low) - 1)]
    phase = int(np.argmax([lb[p::4].mean() for p in range(4)]))
    # beat-synchronous features for the splice search
    C = librosa.feature.chroma_cqt(y=y, sr=AS, hop_length=hop)
    M = librosa.feature.mfcc(y=y, sr=AS, hop_length=hop, n_mfcc=13)
    R = librosa.amplitude_to_db(librosa.feature.rms(y=y, hop_length=hop), ref=1.0)
    Cs = librosa.util.sync(C, beats, aggregate=np.median); Ms = librosa.util.sync(M, beats, aggregate=np.mean); Rs = librosa.util.sync(R, beats, aggregate=np.mean)
    Cs = Cs / (np.linalg.norm(Cs, axis=0, keepdims=True) + 1e-9)
    Ms = (Ms - Ms.mean(axis=1, keepdims=True)) / (Ms.std(axis=1, keepdims=True) + 1e-9)
    Ms = Ms / (np.linalg.norm(Ms, axis=0, keepdims=True) + 1e-9)
    # util.sync returns one more column (the segment after the last beat); keep one feature per beat start
    nb = len(bt)
    F = {'chroma': Cs[:, :nb], 'mfcc': Ms[:, :nb], 'rms': Rs[0, :nb]}
    return float(np.atleast_1d(tempo)[0]), bt, phase, F, len(y) / AS


def splice(bt, phase, F, a_win, b_win, k=8, tol=0.03):
    """a bar-line splice: play up to downbeat i (in a_win seconds), continue from downbeat j (in b_win), where the 2k
    beats around i sound most like the 2k beats around j. Among the splices within `tol` of the best score, the one that
    keeps the most material (the largest i - j in seconds) wins, then the best score."""
    nb = len(bt); cand = []
    down = [i for i in range(nb) if (i - phase) % 4 == 0]
    ks = np.arange(-k, k)
    for i in down:
        if not (a_win[0] <= bt[i] <= a_win[1]) or i - k < 0 or i + k > nb: continue
        for j in down:
            if not (b_win[0] <= bt[j] <= b_win[1]) or j - k < 0 or j + k > nb or abs(i - j) < 8: continue
            sc = float(np.mean(np.sum(F['chroma'][:, i + ks] * F['chroma'][:, j + ks], axis=0)))
            sm = float(np.mean(np.sum(F['mfcc'][:, i + ks] * F['mfcc'][:, j + ks], axis=0)))
            sr_ = -float(np.mean(np.abs(F['rms'][i + ks] - F['rms'][j + ks]))) / 6.0
            cand.append((0.5 * sc + 0.4 * sm + 0.1 * (1 + sr_), i, j, sc, sm))
    if not cand: raise SystemExit(f'no splice between {a_win} and {b_win}')
    top = max(c[0] for c in cand)
    s, i, j, sc, sm = max((c for c in cand if c[0] >= top - tol), key=lambda c: (round(bt[c[1]] - bt[c[2]], 1), c[0]))
    return {'from_s': round(float(bt[i]), 3), 'to_s': round(float(bt[j]), 3), 'score': round(s, 3), 'chroma_sim': round(sc, 3),
            'timbre_sim': round(sm, 3), 'best_score_in_window': round(top, 3)}


def main():
    plan = json.load(open(PLAN_P)); check = json.load(open(os.path.join(ROOT, 'audio', 'score', 'check.json')))
    bars = {}
    for name, b in plan['beds'].items():
        tid = b['take']
        p = shifted(tid, float(b['pitch_cents']))
        tempo, bt, phase, F, dur = analyse(p, check.get(tid, {}).get('tempo_bpm', 100))
        down = [round(float(t), 3) for i, t in enumerate(bt) if (i - phase) % 4 == 0]
        row = {'take': tid, 'file': os.path.relpath(p, ROOT), 'dur_s': round(dur, 3), 'tempo_bpm': round(tempo, 2),
               'bar_s': round(float(np.median(np.diff(down))), 3), 'downbeats': down}
        # the path: clean sections joined at bar-line splices, then a wrap into the loop section
        secs = b.get('sections') or []
        joins = []
        for (a0, a1), (b0, b1) in zip(secs[:-1], secs[1:]):
            joins.append(splice(bt, phase, F, (a1 - 12.0, a1), (b0, b0 + 15.0)) | {'why': f'skip the take between {a1:g} and {b0:g} s'})
        if b.get('wrap'):
            w = b['wrap']
            joins.append(splice(bt, phase, F, tuple(w['from_win']), tuple(w['to_win'])) | {'why': 'wrap: the last section back into the loop', 'wrap': True})
        row['joins'] = joins
        bars[name] = row
        print(f"{name:9s} {tid} {tempo:6.1f} BPM bar {row['bar_s']:.3f} s, {len(down)} downbeats (first {down[:3]}), "
              + '; '.join(f"{j['from_s']:.2f}->{j['to_s']:.2f} s ({j['score']:.2f})" for j in joins))
    json.dump({'about': 'tools/score_prep.py: downbeats of each shifted take (take seconds) and the bar-line splices each bed\'s path uses',
               'beds': bars}, open(os.path.join(ROOT, 'audio', 'score', 'bars.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
