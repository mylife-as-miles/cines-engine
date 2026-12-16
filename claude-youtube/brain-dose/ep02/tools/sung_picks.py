#!/usr/bin/env python3
"""Cut Nora's takes out of the Lyria recording that followed the guide, and derive Nora at twelve.

  $EP tools/sung_picks.py            # writes audio/sung/picks/*.wav and listening MP3s; free, no requests

The recording (takes/nora28_lyria_b.wav) sits on the guide's timeline (guide/boat_guide.json), so every
syllable's time is known from the score. Nora at twelve is the adult voice with its formants raised
(Praat "Change gender": same notes, same length, a shorter vocal tract), so the two ages are one person.
Needs praat-parselmouth for that step (pip install praat-parselmouth).
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
SUNG = os.path.join(HERE, '..', 'audio', 'sung')
SRC = os.path.join(SUNG, 'takes', 'nora28_lyria_b.wav'); G = json.load(open(os.path.join(SUNG, 'guide', 'boat_guide.json')))
OUT = os.path.join(SUNG, 'picks'); BEAT = G['beat_s']
FINAL, ATTEMPT1, CHILD_FROM = 2, 0, 4          # zero-based takes: 3rd = the final take, 1st = her first attempt, 5th -> Nora at twelve
CHILD_FORMANT = 1.19                           # vocal-tract ratio, adult woman -> twelve-year-old


def t0(c):
    return [n for n in G['notes'] if n['cycle'] == c][0]['t0']


def fade(x, sr, a=0.02, b=0.06):
    x = x.copy(); na, nb = int(a * sr), int(b * sr)
    x[:na] *= np.linspace(0, 1, na); x[-nb:] *= np.linspace(1, 0, nb); return x


def quiet_point(m, sr, t, before=0.16, after=0.10):
    """the quietest 20 ms near t: where one syllable hands over to the next"""
    w = int(0.02 * sr); a, b = int((t - before) * sr), int((t + after) * sr)
    e = np.convolve(m[a:b] ** 2, np.ones(w) / w, 'same'); return (a + int(np.argmin(e))) / sr


def norm(x, peak_db=-3.0):
    return x * (10 ** (peak_db / 20) / np.abs(x).max())


def main():
    y, sr = sf.read(SRC); m = y.mean(axis=1)
    os.makedirs(OUT, exist_ok=True); made = {}

    def cut(a, b, a_fade=0.02, b_fade=0.06):
        return norm(fade(m[int(a * sr):int(b * sr)], sr, a_fade, b_fade))

    # the final take: the whole line, a breath of room before, the long note to its end
    a = t0(FINAL); made['nora28_final'] = cut(a - 0.30, a + 8 * BEAT + 0.15, 0.05, 0.25)
    # her first attempt: the six notes, stopped where "home" would have begun (the laugh lands on "me")
    a = t0(ATTEMPT1); stop = quiet_point(m, sr, a + 4 * BEAT); made['nora28_attempt1_six'] = cut(a - 0.30, stop, 0.05, 0.05)
    # the playback at 00:54: the last three syllables of that same attempt, "car-ry me"
    car = quiet_point(m, sr, a + 2 * BEAT, 0.10, 0.06); made['nora28_attempt1_carry_me'] = cut(car - 0.02, stop, 0.02, 0.05)
    # Nora at twelve: another take's six notes, vocal tract shortened
    a = t0(CHILD_FROM); stop5 = quiet_point(m, sr, a + 4 * BEAT); six = cut(a - 0.30, stop5, 0.05, 0.05)
    try:
        import parselmouth
        from parselmouth.praat import call
        snd = parselmouth.Sound(six, sampling_frequency=sr)
        kid = call(snd, 'Change gender', 180, 650, CHILD_FORMANT, 0, 1, 1)     # formants up; pitch, range and length untouched
        made['nora12_six'] = norm(kid.values[0])
    except ImportError:
        print('praat-parselmouth is not installed: Nora at twelve was not made')
    for name, x in made.items():
        p = os.path.join(OUT, name + '.wav'); sf.write(p, x, sr, subtype='PCM_24')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-b:a', '192k', p.replace('.wav', '.mp3')], check=True)
        print(f'{name:28} {len(x) / sr:5.2f} s')
    json.dump({'source': os.path.basename(SRC), 'final_take': FINAL + 1, 'attempt1_take': ATTEMPT1 + 1, 'child_from_take': CHILD_FROM + 1,
               'child_formant_ratio': CHILD_FORMANT, 'files': {k: round(len(v) / sr, 3) for k, v in made.items()}}, open(os.path.join(OUT, 'picks.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
