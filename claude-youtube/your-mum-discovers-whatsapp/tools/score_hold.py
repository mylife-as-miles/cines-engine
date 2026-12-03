"""The typing hold: a game-show "thinking" hold for "Mum is typing" (four minutes), made in code, because Lyria would not
hold a note (T3 and T6 both came back as melodies). It is a music bed like the Lyria takes (audio/score/H1.flac; the bed
`hold` in audio/score_plan.json), and it drops out dead on "OK" (the sound map's timeline cuts it there).

  /home/user/leonxlnx/earshot/.venv/bin/python tools/score_hold.py      -> audio/score/H1.flac (48 kHz stereo, 24-bit, 12 s)

Playful suspense, all consonant and in E-flat major, at 100 BPM, rising gently over 12 s (level 0.55 -> 1):
- a wood-block clock, tick-tock on every beat (E5, B-flat4; earshot's modelled wood block);
- a soft pizzicato tremolo in thirds, ten strokes a second, climbing a step at a time: E-flat5/G5, then F5/A-flat5 at
  4.8 s, then G5/B-flat5 at 8.4 s, each stroke a little louder than the last;
- a light pizzicato bass under it, every other beat (E-flat3 B-flat3 ... F3 C4 F3 G3 A-flat3 B-flat3);
- on top, after the review of preview 2, a cheeky clarinet and bassoon tiptoeing in staccato: 12 s of the Lyria take T7
  (asked for exactly that; B-flat major, 99 BPM), moved up 5 semitones into E-flat major with rubberband, at 0.55 of the
  hold's RMS. Synthesised reeds read as an organ, and the clarinet inside T1 and T2 is buried under their ukulele.
The pizzicato is earshot's real pizzicato notes: single notes recorded by Versilian Studios / VSCO-2 CE and VCSL and
dedicated CC0. No drones and no bowed strings: the first hold (a bowed ensemble on one E-flat) read 98 % "a horror movie
score". This one reads 99 % "comedic suspense music" and 59 % "quiz show thinking music, waiting for an answer" against
a horror score, dark suspense, a pop song, sad music and a ticking clock (audio/score/check.json). A vibraphone, a marimba
or a held pizzicato pedal in the same place read as a horror score or dark suspense. Deterministic (seeded).
"""
import os, subprocess
import numpy as np
import soundfile as sf
from earshot.synth import phrase

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR, BEAT = 12.0, 0.6
t = np.arange(int(DUR * SR)) / SR
WOODWIND = ('T7', 0.12, 499.0, 0.55)   # the Lyria clarinet-and-bassoon take: from 0.12 s (a beat), up 5 semitones less its
                                        # +1 c (B-flat major -> E-flat major), at this share of the hold's level
RISE = [(0.0, ('Eb5', 'G5')), (4.8, ('F5', 'Ab5')), (8.4, ('G5', 'Bb5'))]
BASS = ['Eb3', 'Bb3', 'Eb3', 'Bb3', 'F3', 'C4', 'F3', 'G3', 'Ab3', 'Bb3']


def pad(y):
    y = y.mean(axis=1) if y.ndim > 1 else y
    return np.pad(y, (0, max(0, len(t) - len(y))))[: len(t)]


def play(voice, ev, seed, vel):
    return pad(phrase.play(ev, voice, np.random.default_rng(seed), vel=vel))


def main():
    clock = play('wood_block', [(k * BEAT, 'E5' if k % 2 == 0 else 'Bb4', 0.7 + 0.3 * k * BEAT / DUR) for k in range(int(DUR / BEAT))], 9, 0.55)
    ev = []; tt = 0.0; i = 0; r = np.random.default_rng(5)
    while tt < DUR - 0.2:                                       # the tremolo in thirds, ten strokes a second, climbing
        pair = [p for a, p in RISE if a <= tt][-1]; g = (0.35 + 0.65 * (tt / DUR) ** 1.2) * (0.85 if i % 2 else 1.0)
        for nm in pair: ev.append((tt + r.uniform(-0.004, 0.004), nm, float(g)))
        i += 1; tt += 0.1
    trem = play('pizzicato', ev, 5, 0.5)
    bass = play('pizzicato', [(k * BEAT * 2, n, 0.8) for k, n in enumerate(BASS)], 11, 0.6)
    y = (0.45 * clock + trem + 0.5 * bass) * (0.55 + 0.45 * t / DUR)
    tid, a, cents, share = WOODWIND                             # the cheeky woodwinds on top (review of preview 2)
    src = os.path.join(ROOT, 'audio', 'score', tid + '.mp3')
    if os.path.exists(src):
        af = f'rubberband=pitch={2 ** (cents / 1200):.6f}:pitchq=quality:channels=together,aresample={SR}'
        raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(a), '-t', str(DUR), '-i', src, '-af', af, '-ac', '1',
                              '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        ww = pad(np.frombuffer(raw, np.float32).astype(np.float64)); ww *= np.minimum(1, t / 0.05)
        rms = lambda x: np.sqrt(np.mean(x ** 2)) + 1e-12
        y = y + ww * share * rms(y) / rms(ww)
    y = y / np.abs(y).max() * 10 ** (-1 / 20)
    st = np.stack([y, y], axis=1)                               # identical channels: mono-safe
    os.makedirs(os.path.join(ROOT, 'audio', 'score'), exist_ok=True)
    sf.write(os.path.join(ROOT, 'audio', 'score', 'H1.flac'), st.astype(np.float32), SR, subtype='PCM_24', format='FLAC')
    print(f'audio/score/H1.flac: {DUR} s')


if __name__ == '__main__':
    main()
