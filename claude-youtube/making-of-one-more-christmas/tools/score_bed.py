#!/usr/bin/env python3
"""The music bed of How I Made One More Christmas, written in code on the video's own clock, from the film's own score
(ai-film/one-more-christmas/tools/score_beat1.py): the same celesta, pizzicato strings, string pad and bass, the same
gingerbread theme in F major, the same D minor chase. Every turn is pinned to a word of the narration
(audio/vo/words.json), so the bed changes where the story changes: a cold turn at "The first finished cut", a question
held at "Is he dessert", a minor turn at "Claude made a mistake", a firm cadence at "The author's numbers are law", the
pulse at "failed it" and the theme at "So the cut holds". In chapter 8 the bed shows what the voice names: the theme at
"A celesta theme", the chase at "Plucked strings", the pad at "A soft bed of strings", a dead stop on "dead", silence at
"the music goes silent", the theme again at "The theme comes back". The end card closes on the theme and an F major chord.

    python3 tools/score_bed.py                 -> out/score/omc_bed.wav (48 kHz stereo, the video's length)

The mix (tools/build_mix.py) plays it on the video clock (audio/score_plan.json bed "omc", clock "video"), stops it
under the film's own sound and holds it under the voice. Numpy only; seeded, so every run is the same."""
import json, os, re, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
W = json.load(open(os.path.join(ROOT, 'audio/vo/words.json')))['words']
NW = [re.sub(r'[^a-z0-9]', '', w['w'].lower()) for w in W]
VO = os.path.join(ROOT, 'out/vo/narration.wav')
with wave.open(VO) as f:
    VDUR = f.getnframes() / f.getframerate()
TOTAL = VDUR + 8.0                                   # the narration and its 8 s end screen (sound_map mix.end_screen_s)
N = int(SR * TOTAL) + 1
rng = np.random.default_rng(11)
L = np.zeros(N); R = np.zeros(N)


def at(phrase, end=False, after=0.0):
    """the first word of phrase (or the end of its last word) spoken after `after` s"""
    p = [re.sub(r'[^a-z0-9]', '', x.lower()) for x in phrase.split()]
    for i in range(len(W) - len(p) + 1):
        if NW[i:i + len(p)] == p and W[i]['t0'] >= after:
            return W[i + len(p) - 1]['t1'] if end else W[i]['t0']
    raise SystemExit(f'not in the narration: {phrase!r}')


def hz(n): return 440 * 2 ** ((n - 69) / 12)
NT = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def m(s):
    p = NT[s[0]]; i = 1
    if s[1] == 'b': p -= 1; i = 2
    elif s[1] == '#': p += 1; i = 2
    return 12 * (int(s[i:]) + 1) + p
def add(t0, sig, gain=1.0, pan=0.0):
    a = int(t0 * SR); b = min(N, a + len(sig))
    if a >= N or a < 0: return
    s = sig[:b - a] * gain
    L[a:b] += s * np.cos((pan + 1) * np.pi / 4); R[a:b] += s * np.sin((pan + 1) * np.pi / 4)
def celesta(note, dur=1.6):
    t = np.arange(int(SR * dur)) / SR; f = hz(m(note))
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4) + 0.12 * np.sin(2 * np.pi * 4.02 * f * t) * np.exp(-t * 7)
    s *= np.minimum(1, t / 0.003); s[-200:] *= np.linspace(1, 0, 200); return s
def pizz(note, dur=0.35):
    t = np.arange(int(SR * dur)) / SR; f = hz(m(note))
    s = sum((1 / k) * np.sin(2 * np.pi * k * f * t) * np.exp(-t * (9 + 5 * k)) for k in range(1, 6))
    s *= np.minimum(1, t / 0.002); s[-100:] *= np.linspace(1, 0, 100); return s
def pad(notes, dur, att=0.8, rel=1.2):
    t = np.arange(int(SR * dur)) / SR; s = np.zeros(len(t))
    for n in notes:
        f = hz(m(n))
        for det in (-0.12, 0, 0.12):
            ff = f * 2 ** (det / 12); ph = rng.uniform(0, 6.28)
            s += sum((0.6 / k) * np.sin(2 * np.pi * k * ff * t + ph * k) * (0.75 ** k) for k in range(1, 6))
    env = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, dur - t) / rel); return s * env / len(notes) / 3
def bass(note, dur):
    t = np.arange(int(SR * dur)) / SR; f = hz(m(note))
    return (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / 0.05) * np.minimum(1, np.maximum(0, dur - t) / 0.4)

TH = ['F5', 'A5', 'C6', 'Bb5', 'A5', 'G5', 'A5', 'F5']           # the gingerbread theme (score_beat1.py)
CHASE = ['D3', 'A3', 'F3', 'A3', 'D3', 'A3', 'E3', 'A3']          # the chase ostinato (score_beat1.py)
BEAT = 60 / 88; BAR = 4 * BEAT                                   # the bed's own pulse: 88 bpm
# progressions: (pad chord, bass)
WARM = [(['F3', 'A3', 'C4'], 'F2'), (['D3', 'F3', 'A3'], 'D2'), (['Bb2', 'D3', 'F3'], 'Bb1'), (['C3', 'E3', 'G3'], 'C2')]
WINTER = [(['Bb2', 'D3', 'F3'], 'Bb1'), (['F3', 'A3', 'C4'], 'F2'), (['G2', 'Bb2', 'D3'], 'G1'), (['C3', 'E3', 'Bb3'], 'C2')]
MINOR = [(['D3', 'F3', 'A3'], 'D2'), (['Bb2', 'D3', 'F3'], 'Bb1'), (['G2', 'Bb2', 'D3'], 'G1'), (['A2', 'C#3', 'E3'], 'A1')]
FIG = {'F2': ['F3', 'C4', 'A3', 'C4'], 'D2': ['D3', 'A3', 'F3', 'A3'], 'Bb1': ['Bb2', 'F3', 'D3', 'F3'], 'C2': ['C3', 'G3', 'E3', 'G3'],
       'G1': ['G2', 'D3', 'Bb2', 'D3'], 'A1': ['A2', 'E3', 'C#3', 'E3']}


def theme(t0, q=0.64, gain=0.42, pan=0.2, notes=TH):
    for k, n in enumerate(notes): add(t0 + k * q, celesta(n, 1.8), gain, pan)
    return t0 + len(notes) * q


def groove(t0, t1, prog, pad_g=0.42, bass_g=0.22, fig_g=0.0, fig_div=2, sparkle=0.0, start_bar=0):
    """bar by bar from t0 to t1: a pad chord and its bass; fig_g > 0 adds a pizzicato figure (fig_div notes a beat);
    sparkle > 0 adds a celesta note on the last beat of every other bar"""
    t = t0; k = start_bar
    while t < t1 - 0.2:
        d = min(BAR, t1 - t); ch, b = prog[k % len(prog)]
        add(t, pad(ch, d + 0.5, att=0.5, rel=0.6), pad_g)
        add(t, bass(b, min(d, BAR * 0.95)), bass_g)
        if fig_g:
            fig = FIG[b]; step = BEAT / fig_div; j = 0; u = t
            while u < t + d - 0.05:
                add(u, pizz(fig[j % 4]), fig_g * (1.0 if j % (2 * fig_div) == 0 else 0.7), -0.25); j += 1; u += step
        if sparkle and k % 2 == 1 and d > 3 * BEAT:
            add(t + 3 * BEAT, celesta(ch[-1][:-1] + str(int(ch[-1][-1]) + 2), 1.4), sparkle, 0.35)
        t += BAR; k += 1


def chase(t0, t1, bpm=132, gain=0.45):
    e = 60 / bpm / 2; t = t0; i = 0
    while t < t1 - 0.05:
        add(t, pizz(CHASE[i % 8]), gain * (0.8 + 0.2 * min(1, (t - t0) / 3)), -0.3)
        if i % 4 == 0: add(t, pizz({0: 'D2', 1: 'D2', 2: 'Bb1', 3: 'A1'}[(i // 8) % 4], 0.5), gain * 1.1, 0)
        t += e; i += 1


def pulse(t0, t1, start=0.9, end=0.42, gain=0.5):
    """a low D pulse that quickens (the film's 'truth' section)"""
    t = t0
    while t < t1 - 0.1:
        u = (t - t0) / max(0.1, t1 - t0); add(t, pizz('D2', 0.45), gain); add(t, bass('D2', 0.3), gain * 0.5)
        t += start + (end - start) * u


def cadence(t0, dur, gain=0.5):
    add(t0, pad(['C3', 'E3', 'Bb3'], BAR * 0.9, att=0.2, rel=0.5), gain); add(t0, bass('C2', BAR * 0.85), 0.24)
    add(t0 + BAR * 0.9, pad(['F3', 'A3', 'C4', 'F4'], dur, att=0.3, rel=1.5), gain); add(t0 + BAR * 0.9, bass('F2', dur), 0.26)


# ---------------------------------------------------------------- the chapters' first words and the turns
C = {c: min(w['t0'] for w in W if w['chapter'] == c) for c in sorted({w['chapter'] for w in W})}
TITLE = C['C01'] - 2.0                                           # the title lands (C00): the bed begins under it

# title and C01, the hook: warm; cold at "The first finished cut"; bright again at "Here's how"
add(TITLE, pad(['F3', 'A3', 'C4'], 2.4, att=1.2, rel=0.6), 0.3); add(TITLE + 0.6, celesta('C6', 2.0), 0.25, 0.3)
cold = at('The first finished cut'); how = at("Here's how it was made")
groove(C['C01'], cold - 0.1, WARM, fig_g=0.16, fig_div=1)
theme(C['C01'] + 0.4, q=0.7, gain=0.34)
add(cold, pad(['D3', 'F3', 'A3', 'E4'], how - cold + 0.6, att=0.8, rel=0.5), 0.42)
pulse(cold + 1.4, how - 0.15, start=1.0, end=0.5, gain=0.42)
add(at('A reviewer caught it'), celesta('E6', 2.2), 0.2, 0.3)
theme(how, q=0.5, gain=0.4, notes=TH[:3]); add(how, pad(['F3', 'A3', 'C4', 'F4'], 2.6, att=0.3, rel=1.0), 0.45); add(how, bass('F2', 2.4), 0.25)

# C02, the brief: a light pizzicato walk in F; held on the question
q0 = at('Is he dessert'); q1 = at('The rules')
groove(how + 2.6, q0 - 0.1, WARM, fig_g=0.2, fig_div=2)
add(q0 - 0.05, pad(['C3', 'F3', 'G3', 'Bb3'], q1 - q0 + 0.4, att=0.3, rel=0.6), 0.45); add(q0 + 0.15, celesta('C6', 1.6), 0.28, 0.3); add(q0 + 0.9, celesta('Bb5', 1.8), 0.24, 0.3)
groove(q1, C['C03'] - 0.1, WARM, fig_g=0.18, fig_div=2, start_bar=2)

# C03, from 3D to 2D: slower winter colour, celesta sparkles; a little accent on "never pink"
groove(C['C03'], C['C04'] - 0.1, WINTER, pad_g=0.46, fig_g=0.0, sparkle=0.22)
np_ = at('never pink'); add(np_ + 0.05, pizz('F4'), 0.35, 0.2); add(np_ + 0.3, pizz('C4'), 0.35, 0.2)

# C04, the sheets: a steady working figure; a low thump at "too big", a sparkle at "Free", held at "No more image generations"
nm = at('no more image generations')
groove(C['C04'], nm - 0.1, WARM, fig_g=0.22, fig_div=2)
tb = at('too big', end=True); add(tb + 0.05, pizz('Bb1', 0.6), 0.6); add(tb + 0.05, bass('Bb1', 0.5), 0.3)
fr = at('Free.'); [add(fr + 0.1 + k * 0.12, celesta(n, 1.2), 0.24, 0.35) for k, n in enumerate(['C6', 'F6', 'A6'])]
add(nm, pad(['Bb2', 'F3', 'D4'], C['C05'] - nm + 0.3, att=0.4, rel=0.8), 0.48); add(nm, bass('Bb1', C['C05'] - nm), 0.24)

# C05, the prompt: the figure in eighths, building a little
groove(C['C05'], C['C06'] - 0.1, WARM, fig_g=0.24, fig_div=2, sparkle=0.16)

# C06, the takes: on into the minor at "Claude made a mistake"; a firm cadence at "The author's numbers are law"
mk = at('Then Claude made a mistake'); law = at("The author's numbers are law")
groove(C['C06'], mk - 0.1, WARM, fig_g=0.22, fig_div=2)
groove(mk, law - BAR * 0.9, MINOR, pad_g=0.4, fig_g=0.12, fig_div=1)
cadence(law - BAR * 0.9, BAR * 1.2); theme(law + 0.2, q=0.45, gain=0.38, notes=TH[:3])
groove(law + BAR * 1.3, C['C07'] - 0.1, WARM, fig_g=0.18, fig_div=2)

# C07, the edit and the review: on at "Join the clips"; a pulse for the agents; stopped at "failed it"; the theme at "So the cut holds"
ag = at('Then three agents'); fl = at('failed it', end=True); holds = at('So the cut holds'); eight = at('eight and a half minutes')
groove(C['C07'], ag - 0.1, WARM, fig_g=0.2, fig_div=2)
groove(ag, at('failed it') - 0.15, WARM, fig_g=0.26, fig_div=2, start_bar=1)
add(fl, pad(['D3', 'F3', 'A3', 'E4'], holds - fl + 0.4, att=0.6, rel=0.5), 0.44); pulse(fl + 0.4, holds - 0.2, start=0.9, end=0.45, gain=0.45)
e_ = theme(holds, q=0.62, gain=0.44)
for k, (ch, b) in enumerate([(['F3', 'A3', 'C4'], 'F2'), (['E3', 'G3', 'C4'], 'C2'), (['D3', 'F3', 'A3'], 'D2'), (['Bb2', 'D3', 'F3'], 'Bb1')]):
    add(holds + k * 1.25, pad(ch, 1.7, att=0.4, rel=0.7), 0.5); add(holds + k * 1.25, bass(b, 1.5), 0.26)
groove(holds + 5.0, eight - 0.1, WARM, fig_g=0.18, fig_div=2)
cadence(eight - 0.4, C['C08'] - eight + 1.2)

# C08, the score: the bed shows each thing as it is named
ce = at('A celesta theme'); pl = at('Plucked strings'); sb = at('A soft bed of strings'); dead = at('stops dead', end=True)
later = at('Later, the music goes silent'); back = at('The theme comes back')
add(C['C08'], pad(['F3', 'A3', 'C4'], ce - C['C08'] + 0.5, att=0.6, rel=0.5), 0.3)
theme(ce + 0.3, q=0.42, gain=0.5)
chase(pl + 0.35, dead, gain=0.42)
add(sb + 0.2, pad(['D3', 'A3', 'D4', 'F4'], dead - sb - 0.2, att=1.0, rel=0.08), 0.62)
# silence from "dead" to "The theme comes back" (the film's own sound plays in the air after "falls"; the scrape after "silent")
theme(back + 0.2, q=0.62, gain=0.5)
sw = C['C09'] - back
for k, (ch, b) in enumerate([(['F3', 'A3', 'C4'], 'F2'), (['E3', 'G3', 'C4'], 'C2'), (['D3', 'F3', 'A3'], 'D2'), (['Bb2', 'D3', 'F3', 'D4'], 'Bb1')]):
    add(back + k * sw / 4, pad(ch, sw / 4 + 0.6, att=0.4, rel=0.7), 0.42 + 0.06 * k); add(back + k * sw / 4, bass(b, sw / 4), 0.26)

# C09, what we'd keep: warm; quieter at "What fell short"; a ticking pulse at "The last commit"; the theme at "He was wanted"
fs = at('What fell short'); lc = at('The last commit'); hw = at('He was wanted'); guest = at('welcomed as a guest', end=True)
groove(C['C09'], fs - 0.1, WARM, fig_g=0.18, fig_div=2, sparkle=0.18)
groove(fs, lc - 0.1, WINTER, pad_g=0.36, fig_g=0.0)
u = lc
while u < hw - 0.2: add(u, pizz('A4', 0.2), 0.22, 0.3); u += BEAT / 2
add(lc, pad(['D3', 'F3', 'A3'], hw - lc + 0.3, att=0.3, rel=0.5), 0.36)
theme(hw, q=0.55, gain=0.46)
add(hw, pad(['Bb2', 'F3', 'D4'], 2.4, att=0.5, rel=0.8), 0.46); add(hw + 2.2, pad(['F3', 'A3', 'C4'], guest - hw - 2.2 + 0.8, att=0.4, rel=0.8), 0.46)
# the 4 s after "guest" belong to the film's own score (the mix stops the bed there)

# C10, the end card: the theme once more, then F major rings out to the last frame
end0 = C['C10']
theme(end0 + 0.2, q=0.72, gain=0.48)
for k, (ch, b) in enumerate([(['F3', 'A3', 'C4'], 'F2'), (['Bb2', 'D3', 'F3'], 'Bb1'), (['C3', 'E3', 'G3', 'Bb3'], 'C2')]):
    add(end0 + k * 1.9, pad(ch, 2.4, att=0.4, rel=0.8), 0.48); add(end0 + k * 1.9, bass(b, 2.1), 0.26)
fin = end0 + 3 * 1.9
add(fin, pad(['F2', 'C3', 'A3', 'F4', 'C5'], TOTAL - fin, att=0.4, rel=3.0), 0.55); add(fin, bass('F1', TOTAL - fin - 0.3), 0.28)
for k, n in enumerate(['F5', 'A5', 'C6', 'F6']): add(fin + 0.3 + k * 0.5, celesta(n, 2.4), 0.36, 0.25)

# ---------------------------------------------------------------- room: a short synthetic hall, as in the film's score
ir_t = np.arange(int(SR * 2.2)) / SR
nfft = 1 << int(np.ceil(np.log2(N + len(ir_t))))
for ch in (0, 1):
    ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 3.0); ir[0] = 0
    x = L if ch == 0 else R
    wet = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:N]
    wet *= np.max(np.abs(x)) * 0.35 / (np.max(np.abs(wet)) + 1e-9)
    if ch == 0: L = x + wet
    else: R = x + wet
fade = np.ones(N); fl_ = int(SR * 2.5); fade[-fl_:] = np.linspace(1, 0, fl_) ** 1.5
out = np.stack([L * fade, R * fade], 1); out *= 0.89 / np.max(np.abs(out))
os.makedirs(os.path.join(ROOT, 'out/score'), exist_ok=True)
p = os.path.join(ROOT, 'out/score/omc_bed.wav')
with wave.open(p, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
print(f'{p}: {N / SR:.2f} s (narration {VDUR:.2f} s + 8 s end screen)')
