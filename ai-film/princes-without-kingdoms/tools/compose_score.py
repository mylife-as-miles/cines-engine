#!/usr/bin/env python3
"""The score for Crownfall: Princes Without Kingdoms, written note by note in code.
After the author's reference (a code-played orchestral score "between Interstellar and Tchaikovsky": piano, harp arpeggios,
choir, French horns, tuba, English horn, trumpets, inner string chords), on the film's own material:
the call D4 A4 E4 with beat four left empty for a live answer, and the answer is G (her hum G3, his hum G2).
96 BPM, one beat = 0.625 s = 15 frames, one bar = 2.5 s, 48 bars = 120 s.

  I   the call      0-30 s   piano and celesta call on the amber pulse; harp under Korvenia; the call breaks in Solforiz;
                             low strings under Cael (Bm G A); the English horn's theme (D A E G, F#-E-D, B-D-E).
  II  the wait     30-65 s   a suspended chord; a low pulse; one note from each world (harp, piano, horn); the key turns,
                             the call, a beat of air, the first swell; it drops when the bulb dies; the piano gives
                             "the beat" he asked for and stops at "Places?"; low brass under the families of the fallen.
  III the answer   65-95 s   harp and pizzicato tighten with the cuts; her G blooms into G major; a rising swell; warm and
                             held under the throne room and the theatre; the horn calls under the laugh; the full
                             orchestra calls, the answer does not come, one held chord, cut dead at 95.0.
  IV  the return   95-120 s  silence (the tower's room only); a far pad; the key; the call, soft, and his hum is beat four,
                             a G chord under it to black.

Each instrument family is written to its own MIDI file, played by FluidSynth (FluidR3 GM, its reverb off), given the same
synthetic concert hall, shaped with its own dynamics, summed, and lowered under every voice in the cut (from the voice-only
tracks tools/clean_takes.py writes). Output: out/score/crownfall_score.wav (the score) and crownfall_score_stems/ .
Free and local:  /root/leonxlnx/earshot/.venv/bin/python tools/compose_score.py"""
import os, re, ast, subprocess, numpy as np, soundfile as sf, mido
from scipy.signal import butter, sosfiltfilt, fftconvolve
from scipy.ndimage import binary_closing
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(HERE, *a)
OUT = P('out/score'); STEMS = os.path.join(OUT, 'crownfall_score_stems'); os.makedirs(STEMS, exist_ok=True)
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; SR = 48000; DUR = 120.0; B = 0.625
rng = np.random.default_rng(1203)
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def m(n):
    s = re.match(r'([A-G])([#b]?)(-?\d)', n); return 12 * (int(s[3]) + 1) + NOTE[s[1]] + {'#': 1, 'b': -1, '': 0}[s[2]]
def ns(s): return [m(x) for x in s.split()]

# family: list of (channel, GM program, pitch bend in cents); several channels layer and detune a family
FAM = {'piano': [(0, 0, 0)], 'celesta': [(0, 8, 0)], 'harp': [(0, 46, 0)], 'strings': [(0, 48, 0), (1, 49, 6)],
       'low': [(0, 42, 0), (1, 43, -4)], 'pizz': [(0, 45, 0)], 'ehorn': [(0, 69, 0)], 'horn': [(0, 60, 0), (1, 60, 7)],
       'brass': [(0, 61, 0), (1, 56, 0), (2, 58, 0)], 'choir': [(0, 52, 0), (1, 53, -5)], 'timp': [(0, 47, 0)],
       'organ': [(0, 19, 0)]}
EV = {k: [] for k in FAM}
def n(fam, t, d, notes, v=60, ch=None, hum=0.008):
    """notes from second t for d seconds; on every channel of the family unless ch is given"""
    for c in ([ch] if ch is not None else [c for c, _, _ in FAM[fam]]):
        for k in (notes if isinstance(notes, list) else ns(notes)):
            dt = float(rng.normal(0, hum)) if t > 0.05 else 0.0
            EV[fam].append((max(0.0, t + dt), d, k, int(np.clip(v + rng.normal(0, 3), 1, 127)), c))
def seq(fam, t, step, notes, v=60, d=None, ch=None):
    for i, k in enumerate(ns(notes) if isinstance(notes, str) else notes):
        if k is not None: n(fam, t + i * step, d or step * 1.05, [k], v, ch)
def arp(fam, t0, t1, step, pattern, v=48, d=None):
    k = ns(pattern); t = t0; i = 0
    while t < t1 - 1e-6:
        n(fam, t, d or step * 3, [k[i % len(k)]], v + (6 if i % len(k) == 0 else 0)); t += step; i += 1
def roll(fam, t, d, notes, v=60, gap=0.045):
    for i, k in enumerate(ns(notes)): n(fam, t + i * gap, d - i * gap, [k], v)

CALL = 'D4 A4 E4'
# ---------------- I. the call (0-30) ----------------
seq('piano', 0.60, B, CALL, 58, d=2.2); seq('celesta', 0.60, B, 'D5 A5 E5', 46, d=1.6)          # on the amber pulse
n('low', 0.6, 13.15, 'D2', 44, ch=1); n('low', 0.6, 13.15, 'D3', 40, ch=0)                       # low D pedal, ppp
n('strings', 2.5, 7.6, 'A4 E5', 34)                                                              # high open fifth, air
arp('harp', 5.0, 10.0, B / 2, 'D3 A3 D4 E4 F#4 A4 F#4 E4', 44)                                   # Korvenia: Dadd9
seq('piano', 10.0, B, CALL, 62, d=2.0)                                                           # Solforiz: the call
seq('piano', 12.5, B, 'D4 A4', 56, d=1.5)                                                        # ...and it breaks off
for t, lo, hi, hn in [(13.75, 'B1 B2 F#3', 'F#3 B3 D4', 'D4'), (16.25, 'G1 G2 D3', 'G3 B3 D4', 'D4'), (18.75, 'A1 A2 E3', 'A3 C#4 E4', 'C#4')]:
    d = 2.5 if t < 18 else 1.3                                                                   # Aethelgard: Bm G A
    n('low', t, d, lo, 56); n('strings', t, d, hi, 44); n('horn', t, d, hn, 42, ch=0)
for t, ch in [(20.0, 'D2 D3 A3'), (22.5, 'D2 D3 A3'), (25.0, 'B1 B2 F#3'), (27.5, 'G1 G2 D3')]:   # the tender theme
    n('low', t, 2.5, ch, 50)
n('strings', 20.0, 5.0, 'D4 F#4 A4', 40); n('strings', 25.0, 2.5, 'D4 F#4 B4', 42); n('strings', 27.5, 2.5, 'D4 G4 B4', 44)
arp('harp', 20.0, 25.0, B / 2, 'D3 A3 D4 E4 F#4 A4 F#4 E4', 46); arp('harp', 25.0, 27.5, B / 2, 'B2 F#3 B3 D4 F#4 B4 F#4 D4', 46)
arp('harp', 27.5, 30.0, B / 2, 'G2 D3 G3 B3 D4 G4 D4 B3', 48)
EH = [(22.5, 1, 'D4'), (23.125, 1, 'A4'), (23.75, 1, 'E4'), (24.375, 1, 'G4'), (25.0, 2, 'F#4'), (26.25, 1, 'E4'), (26.875, 1, 'D4'),
      (27.5, 1, 'B3'), (28.125, 1, 'D4'), (28.75, 6, 'E4')]
for t, beats, k in EH: n('ehorn', t, beats * B * 1.02, k, 66, hum=0.012)
# ---------------- II. the wait (30-65) ----------------
n('strings', 30.0, 5.0, 'A3 D4 E4 A4', 46); n('low', 30.0, 5.0, 'A1 A2 E3', 48); n('choir', 30.0, 5.0, 'D4 E4', 38, ch=1)
for i, t in enumerate(np.arange(35.0, 45.0 - 1e-6, B)):                                         # the low pulse
    n('timp', t, 0.5, 'D2', 34 + int(i * 1.2)); n('pizz', t, 0.4, 'D2', 44 + i)
n('low', 35.0, 10.0, 'D2 A2', 46); n('strings', 35.0, 2.5, 'B3 D4 F#4', 36); n('strings', 37.5, 2.5, 'B3 D4 G4', 38)
n('harp', 40.0, 3.0, 'D5', 72); n('piano', 41.25, 3.0, 'A4', 68); n('horn', 42.5, 2.0, 'E4', 62)  # one note from each world
n('strings', 40.0, 5.0, 'A3 D4', 34)
seq('piano', 46.25, B, CALL, 70, d=1.6); seq('celesta', 46.25, B, 'D5 A5 E5', 60, d=1.2); seq('harp', 46.25, B, 'D4 A4 E5', 58, d=1.5)
SW = 'D3 A3 D4 E4 F#4 A4'                                                                          # a beat of air, then the swell
n('strings', 48.75, 1.25, SW, 92); n('choir', 48.75, 1.25, 'D4 F#4 A4 E5', 80); n('horn', 48.75, 1.25, 'D3 A3 D4', 84)
n('low', 48.75, 1.25, 'D2 D3', 84); n('brass', 48.75, 1.25, 'D2', 70, ch=2)
for t in np.arange(48.75, 50.0 - 1e-6, B / 4): n('timp', t, 0.2, 'D2', 50 + int((t - 48.75) * 40))
n('low', 50.0, 5.0, 'D2', 40, ch=1); n('low', 50.0, 5.0, 'D3', 36, ch=0)                        # drop low as the bulb dies
seq('piano', 53.125, B / 2, ' '.join(' '.join(['D4 A4 E4 A4'] * 5).split()[:18]), 48, d=0.5)                    # "the beat", to "Places?"
n('strings', 55.0, 2.5, 'F#3 B3 D4', 38); n('low', 55.0, 2.5, 'B1 B2', 44); n('strings', 57.5, 2.5, 'G3 B3 D4', 38); n('low', 57.5, 2.5, 'G1 G2', 44)
n('brass', 60.0, 5.0, 'D2', 52, ch=2); n('horn', 60.0, 5.0, 'D3 A3', 44); n('low', 60.0, 5.0, 'D2 A2', 46)  # families of the fallen
n('choir', 61.25, 3.75, 'D3 A3', 34, ch=0)
# ---------------- III. the answer (65-95) ----------------
arp('harp', 65.0, 67.5, B / 2, 'B2 F#3 B3 D4', 54); arp('harp', 67.5, 70.0, B / 4, 'G2 D3 G3 B3 D4 B3 G3 D3', 54)
for t in np.arange(65.0, 67.5 - 1e-6, B): n('pizz', t, 0.3, 'B1 B2', 56)
for t in np.arange(67.5, 70.0 - 1e-6, B / 2): n('pizz', t, 0.25, 'G1 G2', 60)
n('strings', 65.0, 2.5, 'F#3 B3 D4 F#4', 50); n('strings', 67.5, 2.5, 'G3 B3 D4 G4', 58); n('low', 65.0, 2.5, 'B1 B2', 54); n('low', 67.5, 2.5, 'G1 G2', 58)
n('timp', 67.5, 0.5, 'G2', 50); n('timp', 68.75, 0.5, 'D2', 54)
n('strings', 70.0, 3.65, 'D4 A4', 34); n('low', 70.0, 3.65, 'D2', 38, ch=1)                    # back off for the old man's hums
roll('harp', 73.65, 3.0, 'G2 D3 G3 B3 D4 G4', 56)                                                  # her G: it blooms
n('strings', 73.65, 3.85, 'G3 B3 D4 G4', 48); n('low', 73.65, 3.85, 'G1 G2', 50); n('choir', 74.3, 3.2, 'B3 D4 G4', 36, ch=1)
for t, beats, k in [(75.0, 1, 'B4'), (75.625, 1, 'D5'), (76.25, 2, 'E5'), (77.5, 1, 'E5'), (78.125, 1, 'C#5'), (78.75, 1, 'E5'), (79.375, 4, 'F#5')]:
    n('strings', t, beats * B * 1.05, [m(k), m(k) - 12], 74, ch=0)                                  # the violins rise into the hall
n('strings', 77.5, 2.5, 'A3 C#4 E4 A4', 60); n('low', 77.5, 2.5, 'A1 A2', 60); n('horn', 77.5, 2.5, 'C#4 E4', 54); n('choir', 77.5, 2.5, 'C#4 E4 A4', 50, ch=1)
for t, lo, hi in [(80.0, 'B1 B2', 'F#3 B3 D4 F#4'), (82.5, 'G1 G2', 'G3 B3 D4 G4'), (85.0, 'D2 D3', 'F#3 A3 D4 F#4'), (87.5, 'A1 A2', 'A3 C#4 E4 A4')]:
    n('low', t, 2.5, lo, 56); n('strings', t, 2.5, hi, 54); n('choir', t, 2.5, ' '.join(hi.split()[-3:]), 40, ch=0)
seq('horn', 80.625, B, 'F#4 E4', 60, d=0.7, ch=0); n('horn', 81.875, 1.6, 'D4', 58, ch=0)        # between "Let them in" and "Eren"
seq('horn', 87.5, B, CALL, 70, d=0.7)                                                              # the call under the laugh
for t, k in zip([90.0, 90.625, 91.25], ns(CALL)):                                                 # the full orchestra's call
    n('brass', t, 0.62, [k], 104, ch=0); n('brass', t, 0.62, [k + 12], 92, ch=1)
    for fam, oct_, v in [('horn', 0, 104), ('strings', -12, 100), ('strings', 0, 100), ('strings', 12, 92),
                         ('choir', 0, 96), ('organ', -12, 70), ('piano', 0, 90), ('celesta', 12, 70)]:
        n(fam, t, 0.62, [k + oct_], v)
    n('low', t, 0.62, 'D2 D3', 100); n('timp', t, 0.4, 'D2', 96); n('brass', t, 0.62, 'D2', 96, ch=2)
CH = 'D3 A3 D4 E4 F#4 A4 D5 E5'                                                                  # beat four empty; then held
for fam, v in [('strings', 104), ('choir', 96), ('horn', 100), ('organ', 72)]: n(fam, 92.5, 2.55, CH, v)
n('brass', 92.5, 2.55, 'D3 A3 D4', 96, ch=0); n('brass', 92.5, 2.55, 'D4 A4 D5', 88, ch=1)
n('low', 92.5, 2.55, 'D1 D2 A2', 104); n('brass', 92.5, 2.55, 'D1 D2', 100, ch=2)
for t in np.arange(92.5, 95.0 - 1e-6, B / 4): n('timp', t, 0.2, 'D2', 60 + int((t - 92.5) * 22))
# ---------------- IV. the return (95-120) ----------------
n('strings', 105.0, 12.4, 'A4 D5', 30); n('choir', 106.25, 11.1, 'D4 A4', 30, ch=1)               # a far pad
n('low', 111.75, 5.6, 'D2', 38, ch=1); n('low', 111.75, 5.6, 'D3', 34, ch=0)                       # the key
T4 = 117.375 - 3 * B                                                                               # beat four is his hum
seq('celesta', T4, B, 'D5 A5 E5', 48, d=1.8); seq('piano', T4, B, CALL, 50, d=2.4)
n('strings', 117.375, 2.7, 'B3 D4 G4', 40); n('low', 117.375, 2.7, 'G1', 40, ch=1); roll('harp', 117.45, 2.6, 'G2 D3 B3 G4', 40)

# shape of each family over the film (seconds, dB); and its level and hall send
SHAPE = {
 'strings': [(0, -8), (10, -8), (13.75, -6), (20, -6), (30, -4), (34, -7), (40, -8), (48.75, -14), (49.9, 0), (50, -20), (55, -8), (65, -6),
             (70, -10), (73.65, -8), (77.5, -4), (80, -6), (87.5, -8), (89.4, -5), (90, 0), (92.5, -6), (94.9, 0), (95, 0), (105, -14), (115, -10), (120, -10)],
 'choir':   [(0, -6), (48.75, -16), (49.9, -2), (50, -20), (60, -8), (74, -8), (77.5, -4), (90, 0), (92.5, -6), (94.9, 0), (105, -6), (112, -4)],
 'horn':    [(0, -4), (13.75, 2), (20, -4), (40, 0), (48.75, -14), (49.9, 0), (50, -6), (80, 2), (84, -2), (87.5, 2), (89.4, 0), (92.5, -4), (94.9, 1)],
 'brass':   [(0, -4), (48.75, -16), (49.9, -2), (50, -6), (90, 4), (92.5, -4), (94.9, 4)],
 'low':     [(0, -12), (13.6, -12), (13.75, -8), (20, -9), (30, -6), (35, -9), (48.75, -12), (49.9, 0), (50, -8), (53, -12), (60, -7), (65, -5),
             (70, -9), (73.65, -6), (77.5, -4), (80, -6), (90, 0), (92.5, -4), (94.9, 0), (95, -10), (120, -10)],
 'timp':    [(0, -8), (35, -6), (40, -10), (44, -6), (48.75, -12), (49.9, -2), (90, 0)],
 'pizz':    [(0, 0), (40, -6), (44, -8), (65, 0)],
 'harp':    [(0, 0), (40, 4), (43, 0)],
 'piano':   [(0, 0), (41, 3), (43, 0), (115, 3)],
}
LEVEL = {'piano': 0, 'celesta': -7, 'harp': -2, 'strings': 0, 'low': -1, 'pizz': -6, 'ehorn': 1, 'horn': -2, 'brass': -1,
         'choir': -5, 'timp': -1, 'organ': -13}
SEND = {'piano': .30, 'celesta': .45, 'harp': .40, 'strings': .45, 'low': .30, 'pizz': .35, 'ehorn': .32, 'horn': .45, 'brass': .40,
        'choir': .55, 'timp': .35, 'organ': .50}

def write_midi(fam, path):
    mf = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mf.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo', tempo=625000))                                         # 96 BPM
    msgs = []
    for c, prog, cents in FAM[fam]:
        msgs += [(0, 0, mido.Message('program_change', channel=c, program=prog)),
                 (0, 1, mido.Message('control_change', channel=c, control=7, value=110)),
                 (0, 1, mido.Message('control_change', channel=c, control=91, value=0)),
                 (0, 1, mido.Message('control_change', channel=c, control=93, value=0)),
                 (0, 2, mido.Message('pitchwheel', channel=c, pitch=int(cents / 200 * 8191)))]
    for t, d, k, v, c in EV[fam]:
        msgs.append((t, 4, mido.Message('note_on', channel=c, note=k, velocity=v)))
        msgs.append((t + d, 3, mido.Message('note_off', channel=c, note=k, velocity=0)))
    msgs.sort(key=lambda x: (x[0], x[1])); last = 0
    for t, _, msg in msgs:
        tick = int(round(t / B * 960)); msg.time = tick - last; last = tick; tr.append(msg)
    mf.save(path)

def hall(seed=7, rt=2.6):
    g = np.random.default_rng(seed); nn = int(SR * rt * 1.3); t = np.arange(nn) / SR
    h = g.standard_normal((nn, 2)) * np.exp(-6.91 * t / rt)[:, None]; h[:int(0.025 * SR)] = 0
    h = sosfiltfilt(butter(2, 6500, fs=SR, output='sos'), h, axis=0)
    h = sosfiltfilt(butter(1, 120, btype='high', fs=SR, output='sos'), h, axis=0)
    return h / np.sqrt(np.sum(h ** 2) / 2)
IR = hall()

def env(points, N):
    t = np.arange(N) / SR; x, y = zip(*points); return 10 ** (np.interp(t, x, y) / 20)

N = int(DUR * SR); mix = np.zeros((N, 2))
for fam in FAM:
    if not EV[fam]: continue
    mid = os.path.join(STEMS, fam + '.mid'); wav = os.path.join(STEMS, fam + '_dry.wav'); write_midi(fam, mid)
    subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.5', '-r', str(SR), '-R', '0', '-C', '0', '-o', 'audio.file.format=float',
                    '-F', wav, SF2, mid], check=True, capture_output=True)
    x, _ = sf.read(wav, always_2d=True); os.remove(wav); x = np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
    x = x * env(SHAPE.get(fam, [(0, 0)]), N)[:, None] * 10 ** (LEVEL[fam] / 20)
    x = x + SEND[fam] * fftconvolve(x, IR, axes=0)[:N] * 0.35
    sf.write(os.path.join(STEMS, fam + '.flac'), np.clip(x, -1, 1), SR, subtype='PCM_24'); mix += x   # stems for remixing (peaks far below 1)
    print(f'{fam:8s} {len(EV[fam]):4d} notes  rms {20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12):6.1f} dBFS')

# ---- level: lift the quiet passages toward a steady body (3:1 upward below -28 dB, at most +16 dB) and ease the climaxes
#      (2:1 above -30 dB), as the reference holds its body about 9-12 dB under its peak ----
bp = butter(2, [100, 8000], btype='band', fs=SR, output='sos')
y = sosfiltfilt(bp, mix.mean(1)); hop2 = SR // 50
lv = np.array([20 * np.log10(np.sqrt(np.mean(y[i:i + SR] ** 2)) + 1e-9) for i in range(0, N, hop2)])     # 1 s windows
g = np.where(lv > -75, np.clip((-28 - lv) * (2 / 3), 0, 16) - np.clip((lv + 30) / 2, 0, None), 0.0)          # and 2:1 down above -30
gs = np.zeros_like(g); cur = 0.0
for i, x in enumerate(g): cur += (x - cur) / (25 if x < cur else 75); gs[i] = cur                         # 0.5 s down, 1.5 s up
mix = mix * 10 ** (np.interp(np.arange(N) / SR, np.arange(len(gs)) * hop2 / SR + 0.5, gs) / 20)[:, None]

# ---- master: silence after the dead cut at 95.0 until 105, then the far pad; fade to black at 120 ----
t = np.arange(N) / SR
gate = np.ones(N); gate[(t >= 95.0) & (t < 105.0)] = 0
cut = (t >= 94.995) & (t < 95.0); gate[cut] = np.linspace(1, 0, cut.sum())
gate *= np.clip((t - 105.0) / 3.0, 0, 1) * (t >= 105) + (t < 95.0)
gate *= np.clip((120.0 - t) / 0.8, 0, 1)

# ---- make room for every voice in the cut ----
SH = ast.literal_eval(re.search(r'SHOTS=(\[.*?\])\n', open(P('tools/assemble.py')).read(), re.S)[1])
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float([l for l in r.splitlines() if l.strip().startswith('I:')][-1].split()[1])
lev = {'KW1': 6.0}                                                   # the same gains tools/assemble.py gives each take
for tk in {s[3] for s in SH} - {'KW1'}: lev[tk] = -24.0 - lufs(P('out/takes_audio', tk + '.wav'))
voice = np.zeros(N)
for s, st, fr, tk, a, b in SH:
    f = P('out/takes_audio', tk + '_voice.wav')
    if not os.path.exists(f): continue
    L = fr / 24; off = min(3 / 24, max(0, (b - a) - L)) if a > 0 else 0
    x, _ = sf.read(f, always_2d=True); x = x.mean(1); i0 = int((a + off) * SR); seg = x[i0:i0 + int(L * SR)]
    voice[int(st / 24 * SR):int(st / 24 * SR) + len(seg)] = seg * 10 ** (lev[tk] / 20)
hop = SR // 50; fr_db = np.array([20 * np.log10(np.sqrt(np.mean(voice[i:i + hop] ** 2)) + 1e-9) for i in range(0, N, hop)])
sm = np.convolve(fr_db, np.ones(15) / 15, mode='same')                 # 0.3 s
duck_db = np.interp(sm, [-48, -40, -32], [0, -3, -9])                # full -9 dB under dialogue, -3 dB under murmur and chant
closed = binary_closing(duck_db < -6, structure=np.ones(int(0.6 * 50)))
duck_db = np.where(closed, np.minimum(duck_db, -9), duck_db)         # no pumping between the words of one line
ft = np.arange(len(duck_db)) / 50
duck_db[(ft >= 89.6) & (ft < 95.0)] = 0                              # the house laugh hands over to the full call
a_, r_ = 0.3 * 50, 1.0 * 50; d = np.zeros_like(duck_db); cur = 0.0     # attack 0.3 s (with 0.25 s lead), release 1 s
lead = np.concatenate([duck_db[12:], np.zeros(12)])
for i, target in enumerate(np.minimum(duck_db, lead)):
    cur += (target - cur) / (a_ if target < cur else r_); d[i] = cur
w = np.clip((ft - 89.3) / 0.5, 0, 1) * (ft < 95.0); d = d * (1 - w)   # free by 89.8, a beat before the call
duck = 10 ** (np.interp(t, np.arange(len(d)) * hop / SR, d) / 20)
np.save(os.path.join(STEMS, 'duck_db.npy'), d)
out = mix * (gate * duck)[:, None]
out *= 0.5 / (np.max(np.abs(out)) + 1e-9)                          # peak -6 dBFS; finish_film.sh sets the level under the cut
sf.write(os.path.join(OUT, 'crownfall_score.wav'), out.astype(np.float32), SR, subtype='FLOAT')
sf.write(os.path.join(OUT, 'crownfall_score_unducked.wav'), (mix * gate[:, None] * 0.5 / (np.max(np.abs(mix * gate[:, None])) + 1e-9)).astype(np.float32), SR, subtype='FLOAT')
print('lowered under voices', round((d < -3).mean() * 100, 1), '% of the film; wrote out/score/crownfall_score.wav')
