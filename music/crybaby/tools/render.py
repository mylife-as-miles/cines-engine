#!/usr/bin/env python3
"""Crybaby, played in code: Countermelody's piano arrangement of Kensuke Ushio's "Crybaby" (Devilman Crybaby OST),
produced after the original recording as measured from its iTunes preview.

    python music/crybaby/tools/render.py            -> music/crybaby/out/crybaby.wav, .m4a  (CRY_STEMS=1: stems/ too)

The notes come from music/crybaby/data/notes.py (read from the author's screenshots of the MuseScore score; not in
git, as the arrangement is someone else's). Sounds: the Salamander Grand Piano (CC-BY 3.0) and the VSCO-2-CE cello
section (CC0) and tonejs contrabass (CC-BY 3.0) from TWELVE's bank (ai-film/twelve/audio/score/bank, credits there),
played with TWELVE's sample code; the hall is TWELVE's synthesised stone church.

What the original does (measured, see README): a soft, dark grand piano whose held notes die away (B4 falls 14 dB
over 3 s), no drums, no voice; under the block-chord sections a bowed low bass swells in (B1 rises over 0.3 s at
bar 45); its attacks sit 22.5 dB under its sustained sound; brightness 961 Hz; -15.1 LUFS over bars 41-49.
"""
import os
import subprocess
import sys

import numpy as np
from scipy.signal import firwin2
import pyloudnorm as pyln
import soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import lfilter, resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(ROOT))
TWELVE = os.path.join(REPO, 'ai-film', 'twelve', 'tools')
sys.path.insert(0, TWELVE)
sys.path.insert(0, HERE)
import score_dsp as D                                                    # noqa: E402
from score_render import Bank, stretch_cents                            # noqa: E402
import score                                                             # noqa: E402

SR = D.SR
OUT = os.path.join(ROOT, 'out')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(int(os.environ.get('CRY_SEED', '72')))
M = score.load()
NOTES = score.notes(M)
NB = M.NBARS
# film cues (ai-film/mutant-world/audio/score/): CRY_BARS=a-b plays only those bars, at their own times in the piece;
# CRY_TRANSPOSE moves every note by that many semitones; CRY_OUT is the cue's file. A cue skips the level match to
# bars 41-49 and the glue compressor, so cues cut from different bars keep their levels against each other.
CUE = os.environ.get('CRY_BARS')
CUE_B0, CUE_B1 = map(int, CUE.split('-')) if CUE else (1, NB)
SHIFT = int(os.environ.get('CRY_TRANSPOSE', '0'))
NOTES = [dict(e, midi=e['midi'] + SHIFT, chord=[p + SHIFT for p in e['chord']])
         for e in NOTES if CUE_B0 <= e['bar'] <= CUE_B1]
LEAD = 0.6                                  # silence before bar 1, s
TUNE = bool(os.environ.get('CRY_TUNE'))     # tuning runs: no m4a
STEMS = bool(os.environ.get('CRY_STEMS'))   # CRY_STEMS=1: also write out/stems/ (about 140 MB)

# ---------------------------------------------------------------- the time line: 72 to the crotchet, with breath
spb = np.full(NB * 4 + 8, 60.0 / M.BPM)
for beat, f in [(39, 1.06), (135, 1.10), (143, 1.07), (247, 1.12), (255, 1.10)]:   # phrase ends
    spb[beat] *= f
for k, beat in enumerate(range(264, 272)):                               # bars 67-68 ease off
    spb[beat] *= 1.0 + 0.25 * (k + 1) / 8
spb[272:] *= 1.3                                                         # the last low Bs
T = LEAD + np.concatenate([[0.0], np.cumsum(spb)])


def at(beat):
    i = int(np.floor(beat)); f = beat - i
    return T[i] + f * spb[i]


# ---------------------------------------------------------------- dynamics: base velocity at bar starts
DYN = [(1, .25), (6, .29), (7, .32), (10, .35), (11, .39), (18, .43), (19, .49), (26, .53), (27, .52), (30, .57),
       (31, .62), (33, .65), (34, .58), (35, .40), (36, .35), (37, .41), (41, .43), (44, .50), (45, .56), (47, .57),
       (49, .63), (52, .64), (53, .62),
       (56, .64), (57, .66), (60, .67), (61, .68), (62, .62), (63, .33), (64, .31), (65, .34), (67, .31), (68, .30),
       (69, .27), (71, .25)]
dyn_b = np.array([(b - 1) * 4 for b, _ in DYN], float)
dyn_v = np.array([v for _, v in DYN])


def base_vel(beat):
    return float(np.interp(beat, dyn_b, dyn_v))


# ---------------------------------------------------------------- the pedal: changed at each bar, each beat in 33/61
PEDAL = sorted(set([4.0 * b for b in range(NB + 2)] + [4.0 * 32 + k for k in (1, 2, 3)]
                   + [4.0 * 60 + k for k in (1, 2, 3)]))
PEDAL = [p for p in PEDAL if p < 4.0 * 68]                               # 69-70: held to the end


def pedal_up_after(beat):
    for p in PEDAL:
        if p > beat + 1e-6:
            return p
    return None


# ---------------------------------------------------------------- the performance: when and how hard each key goes down
def voice_vel(e):
    v = base_vel(e['beat'])
    ch = e['chord']; n = len(ch); top = e['midi'] == ch[-1]
    pos = e['beat'] % 1.0
    v += 0.03 if abs(e['beat'] % 4) < 1e-6 else (0.015 if abs(e['beat'] % 4 - 2) < 1e-6 else (0.0 if pos < 1e-6 else -0.02))
    if e['hand'] == 'R':
        if e['bar'] <= 10:                                               # the intro's low right hand is accompaniment
            v -= 0.05
        elif n == 2 and ch[1] - ch[0] == 12:                             # tune in octaves: the top octave lighter
            v += -0.09 if top else 0.02
        elif n >= 2:
            v += 0.05 if top else -0.07
        else:
            v += 0.05
    else:
        lowest = e['midi'] == ch[0]
        if e['beats'] <= 0.5 and n == 1 and not (abs(pos) < 1e-6 and e['beat'] % 4 == 0):
            v -= 0.11                                                    # running eighths and sixteenths
        elif lowest:
            v += 0.0
        else:
            v -= 0.05
    v += rng.normal(0, 0.02)
    return float(np.clip(v, 0.08, 0.95))


events = []
by_pitch = {}
for e in NOTES:
    t = at(e['beat']) + rng.normal(0, 0.005) + (-0.010 if e['hand'] == 'R' and e['midi'] == e['chord'][-1] else 0.0)
    events.append(dict(e, t=t, vel=voice_vel(e)))
# rolled chords: spread upward 32 ms a note across both hands
rolled = {}
for ev in events:
    if ev['rolled']:
        rolled.setdefault(ev['beat'], []).append(ev)
for beat, evs in rolled.items():
    evs.sort(key=lambda x: x['midi'])
    t0 = at(beat) - 0.02
    for k, ev in enumerate(evs):
        ev['t'] = t0 + 0.032 * k
events.sort(key=lambda x: x['t'])
for ev in events:
    by_pitch.setdefault(ev['midi'], []).append(ev)

END_BEAT = NB * 4
for ev in events:
    written_end = ev['beat'] + ev['beats']
    up = pedal_up_after(ev['beat'])
    end_beat = max(written_end, up) if up is not None else max(written_end, END_BEAT)
    t_end = at(min(end_beat, END_BEAT)) + (2.5 if end_beat >= END_BEAT - 1e-6 else 0.03)
    same = [o for o in by_pitch[ev['midi']] if o['t'] > ev['t'] + 0.01]
    if same:
        t_end = min(t_end, same[0]['t'] + 0.015)                         # struck again: the string is stopped
    ev['dur'] = max(0.08, t_end - ev['t'])
    ev['release'] = 1.6 if end_beat >= END_BEAT - 1e-6 else 0.32

# ---------------------------------------------------------------- render
bank = Bank(os.path.join(REPO, 'ai-film', 'twelve', 'audio', 'score', 'bank', 'bank.json'))
TOTAL = at(END_BEAT) + 9.0
N = int(TOTAL * SR)
stem = {k: np.zeros((N, 2), np.float32) for k in ('piano', 'strings', 'sub')}


def put(name, y, t):
    i = int(round(t * SR))
    if i < 0:
        y = y[-i:]; i = 0
    j = min(N, i + len(y))
    stem[name][i:j] += y[:j - i]


sp_piano = bank.spec('piano')
LAYER_UP = 0.22
for ev in events:
    m = ev['midi']; v = ev['vel']
    s = bank.sample('piano', max(m, 36), min(1.0, v + LAYER_UP))     # brighter recording, same loudness
    y = D.render_sample_note(s, m + stretch_cents(sp_piano, m) / 100.0, ev['dur'], 0.004, ev['release'], rng)
    pan = float(np.clip((m - 60) / 60.0, -0.3, 0.3))
    put('piano', D.place(y * v ** 1.5, pan, 0.55), ev['t'])
print('piano:', len(events), 'notes')


# strings: the bowed low bass that swells in under the block-chord sections (cello section an octave up, softer)
def bass_root(b):
    ls = [p for beat, d, names in M.BARS[b].get('L', []) for p in map(score.midi, names.split())]
    return min(ls) if ls else None


STR_BARS = [b for b in list(range(31, 35)) + list(range(45, 53)) + list(range(53, 63)) if CUE_B0 <= b <= CUE_B1]
STR_VEL = {b: 0.30 + 0.25 * (base_vel((b - 1) * 4) - 0.5) for b in STR_BARS}
runs = []
for b in STR_BARS:
    r = bass_root(b) + SHIFT
    if b == 34:
        r = score.midi('F#1')
    if b == 62:
        r = score.midi('F#2')
    if runs and runs[-1][2] == r and runs[-1][1] == b - 1:
        runs[-1][1] = b
    else:
        runs.append([b, b, r])
for b0, b1, r in runs:
    t0 = at((b0 - 1) * 4) - 0.05; t1 = at(b1 * 4) + 0.25
    v = float(np.mean([STR_VEL[b] for b in range(b0, b1 + 1)]))
    cb = r
    while cb < 30:
        cb += 12
    y = D.render_sample_note(bank.sample('contrabass', cb, v), cb, t1 - t0, 0.35, 0.9, rng)
    put('strings', D.place(D.lowpass(y, 900, 2) * v ** 1.5, -0.15, 0.6), t0)
    ce = r + 12
    while ce < 36:
        ce += 12
    y = D.render_sample_note(bank.sample('cello', ce, v * 0.8), ce, t1 - t0, 0.5, 1.0, rng)
    put('strings', D.place(D.lowpass(y, 1600, 2) * (0.8 * v) ** 1.5 * 0.7, 0.2, 0.7), t0)
    # under it a soft sine sub on the root, swelling in like the original's low bass
    f = 440.0 * 2 ** ((r - 69) / 12.0)
    while f > 70:
        f /= 2
    n = int((t1 - t0 + 0.8) * SR); tt = np.arange(n) / SR
    env = np.clip(tt / 0.35, 0, 1) ** 2 * np.clip((t1 - t0 + 0.8 - tt) / 0.8, 0, 1)
    y = (np.sin(2 * np.pi * f * tt) + 0.22 * np.sin(4 * np.pi * f * tt + 0.3)) * env * v ** 1.5
    put('sub', np.repeat(y[:, None].astype(np.float32), 2, axis=1), t0)
print('strings:', len(runs), 'held notes')

def shelf(x, f0, gain_db, kind):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; c, sn = np.cos(w), np.sin(w); sA = 2 * np.sqrt(A) * sn / 2 * np.sqrt(2)
    if kind == 'low':
        bb = [A * ((A + 1) - (A - 1) * c + sA), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - sA)]
        aa = [(A + 1) + (A - 1) * c + sA, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - sA]
    else:
        bb = [A * ((A + 1) + (A - 1) * c + sA), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sA)]
        aa = [(A + 1) - (A - 1) * c + sA, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sA]
    return lfilter(np.array(bb) / aa[0], np.array(aa) / aa[0], x, axis=0).astype(np.float32)


# ---------------------------------------------------------------- mix: dark piano, low strings, one hall
LEVEL_DB = {'piano': 0.0, 'strings': -9.0, 'sub': -21.0}
PIANO_LP = 12000.0
PIANO_LOW_DB, PIANO_HIGH_DB = -3.0, 4.0


def hall_ir(rt=4.2, seed=11, predelay=0.028, length=6.0):
    """a bright digital hall: decaying stereo noise, each octave band with its own decay (the top keeps 55% of the
    low decay, so the tail stays airy, as the original's does), a soft build over 40 ms, unit energy per side"""
    from scipy.signal import butter, sosfilt
    n = int(length * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed)
    edges = [30, 120, 250, 500, 1000, 2000, 4000, 8000, 16000, 22000]
    scale = [1.0, 1.0, 0.97, 0.93, 0.88, 0.8, 0.7, 0.6, 0.55]
    out = np.zeros((n, 2))
    for c in range(2):
        noise = r.standard_normal(n)
        for (lo, hi), s_ in zip(zip(edges[:-1], edges[1:]), scale):
            sos = butter(2, [lo, min(hi, 0.45 * SR)], 'bandpass', fs=SR, output='sos')
            out[:, c] += sosfilt(sos, noise) * np.exp(-6.91 * t / (rt * s_))
    out *= (1 - np.exp(-t / 0.04))[:, None]
    m = 0.5 * (out[:, 0] + out[:, 1]); sd = 0.5 * (out[:, 0] - out[:, 1]) * 0.6       # narrower than free
    out = np.stack([m + sd, m - sd], 1)
    out = np.pad(out, ((int(predelay * SR), 0), (0, 0)))
    out /= np.sqrt(np.sum(out ** 2, axis=0, keepdims=True))
    return out.astype(np.float32)


ir = hall_ir()
SEND = {'piano': 0.85, 'strings': 0.5, 'sub': 0.0}
wet_bus = np.zeros((N + len(ir) - 1, 2), np.float32)
dry_sum = np.zeros((N, 2), np.float32)
stems_out = {}
for k in stem:
    x = stem[k] * D.lin(LEVEL_DB[k])
    if k == 'piano':
        x = D.lowpass(x, PIANO_LP, 2)
        x = D.highpass(x, 28, 2)
        x = shelf(shelf(x, 140, PIANO_LOW_DB, 'low'), 3500, PIANO_HIGH_DB, 'high')
    snd = D.highpass(x, 90, 2)                                          # the hall gets no rumble
    w = D.convolve(snd, ir) * SEND[k]
    stems_out[k] = np.pad(x, ((0, len(w) - len(x)), (0, 0))) + w
    dry_sum += x
    wet_bus += w
mix = np.pad(dry_sum, ((0, len(wet_bus) - N), (0, 0))) + wet_bus
L = int((at(END_BEAT) + 12.0) * SR)
mix = mix[:L]
for k in stems_out:
    stems_out[k] = stems_out[k][:L]


# the original's tone: a smooth EQ curve (Hz, dB) worked out from the long-term spectrum of the iTunes preview
# against this render's, over the same bars; linear phase (no distortion), applied to the whole mix. Boosts stop at
# 10 kHz: above that the piano samples hold only their recording's noise, so the top is left darker than Ushio's.
# (An exciter that made the missing top by rectifying the piano was tried and taken out: its products, louder than
# the piano itself above 4 kHz, made the sound grainy.)
MATCH = [(31.5, -1.0), (40, -2.3), (50, -0.4), (63, 1.0), (80, 1.1), (100, -0.6), (125, -2.2), (160, -2.2), (200, 0.7),
         (250, 3.0), (315, 3.0), (400, 3.0), (500, 3.0), (630, -2.7), (800, -3.0), (1000, -3.0), (1250, -3.0), (1600, -3.0),
         (2000, 1.8), (2500, 2.2), (3150, 1.7), (4000, 3.6), (5000, 3.1), (6300, 4.9), (8000, 8.0), (10000, 9.0),
         (12500, 4.0), (16000, 0.0)]


def match_eq(x, pts, taps=2049):
    if not pts:
        return x
    f = np.array([0.0] + [p[0] for p in pts] + [SR / 2]); g = np.array([pts[0][1]] + [p[1] for p in pts] + [pts[-1][1]])
    h = firwin2(taps, f / (SR / 2), 10 ** (g / 20))
    y = np.stack([np.convolve(x[:, c], h)[taps // 2: taps // 2 + len(x)] for c in range(2)], axis=1)
    return y.astype(np.float32)


mix = match_eq(mix, MATCH)
for k in stems_out:
    stems_out[k] = match_eq(stems_out[k], MATCH) if STEMS else stems_out[k]

if CUE:
    import json
    t0 = max(0.0, at((CUE_B0 - 1) * 4) - 1.0)
    t1 = min(L / SR, at(CUE_B1 * 4) + 8.0)
    seg = mix[int(round(t0 * SR)):int(round(t1 * SR))]
    path = os.environ.get('CRY_OUT', os.path.join(OUT, f'crybaby_bars{CUE_B0}-{CUE_B1}.wav'))
    sf.write(path, seg.astype(np.float32), SR, subtype='FLOAT')
    bars = {b: at((b - 1) * 4) - t0 for b in range(CUE_B0, CUE_B1 + 2)}
    json.dump({'bars': bars, 'transpose': SHIFT, 'seed': int(os.environ.get('CRY_SEED', '72'))},
              open(os.path.splitext(path)[0] + '.json', 'w'), indent=1)
    print(f'cue: bars {CUE_B0}-{CUE_B1} -> {path}, {len(seg) / SR:.2f} s; bar {CUE_B0} at {bars[CUE_B0]:.3f} s')
    sys.exit(0)


# gentle glue: a slow 2:1 compressor on the loud passages only
def glue(x, thr_db=-23.0, ratio=2.0, att=0.08, rel=0.6):
    p = np.mean(x ** 2, axis=1)
    a = np.exp(-1 / (att * SR)); r_ = np.exp(-1 / (rel * SR))
    env = np.sqrt(lfilter([1 - r_], [1, -r_], p) + 1e-12)
    lvl = 20 * np.log10(env + 1e-12)
    gr = np.minimum(0.0, (thr_db - lvl) * (1 - 1 / ratio))
    gr = lfilter([1 - a], [1, -a], gr)
    return 10 ** (gr / 20)


g = glue(mix * (0.5 / (np.max(np.abs(mix)) + 1e-9)))
mix = mix * g[:, None]
for k in stems_out:
    stems_out[k] = stems_out[k] * g[:, None]


def tp_env(x):
    up = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)
    return up[:len(x) * 4].reshape(-1, 4).max(1)


def limit(x, ceil_db, look=0.004, rel=0.2, blk=32):
    c = 10 ** (ceil_db / 20); nb = -(-len(x) // blk)
    pk = np.pad(tp_env(x), (0, nb * blk - len(x))).reshape(nb, blk).max(1)
    need = np.minimum(1, c / (pk + 1e-12)); Lk = max(1, int(look * SR / blk))
    need = minimum_filter1d(need, 2 * Lk + 3); gg = np.empty(nb); cur = 1.0; ar = np.exp(-blk / (rel * SR))
    for i in range(nb):
        cur = need[i] if need[i] < cur else need[i] + (cur - need[i]) * ar
        gg[i] = cur
    gg = uniform_filter1d(gg, 2 * Lk + 1)
    return np.interp(np.arange(len(x)), np.arange(nb) * blk + blk / 2, gg)


# level: bars 41-49 (the stretch the iTunes preview holds) at the preview's -15.1 LUFS
REF_LUFS = -15.1
CEIL_DB = -1.5
meter = pyln.Meter(SR)
a, b = int(at(40 * 4) * SR), int((at(40 * 4) + 30.0) * SR)
gain_db = REF_LUFS - meter.integrated_loudness(mix[a:b])
for it in range(4):
    gs = limit(mix * D.lin(gain_db), CEIL_DB)
    out = mix * D.lin(gain_db) * gs[:, None]
    lu = meter.integrated_loudness(out[a:b])
    gain_db += REF_LUFS - lu
    if abs(REF_LUFS - lu) < 0.05:
        break
fade = np.clip((L / SR - np.arange(L) / SR) / 3.0, 0, 1) ** 2
out *= fade[:, None]
red = -20 * np.log10(gs + 1e-12)
if TUNE:
    np.save(os.environ.get('CRY_GR', '/dev/null'), red[::480].astype(np.float32))
print(f'bars 41-49: {lu:.1f} LUFS; whole: {meter.integrated_loudness(out):.1f} LUFS; '
      f'limiter max {red.max():.1f} dB, over 2 dB on {(red > 2).mean() * 100:.2f}% of samples')
sf.write(os.path.join(OUT, 'crybaby.wav'), out.astype(np.float32), SR, subtype='PCM_24')
if STEMS:
    os.makedirs(os.path.join(OUT, 'stems'), exist_ok=True)
for k, x in (stems_out.items() if STEMS else []):
    sf.write(os.path.join(OUT, 'stems', k + '.wav'), (x * D.lin(gain_db) * gs[:, None] * fade[:, None]).astype(np.float32),
             SR, subtype='PCM_16')
if not TUNE:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(OUT, 'crybaby.wav'), '-c:a', 'aac', '-b:a',
                    '256k', os.path.join(OUT, 'crybaby.m4a')], check=True)
print(f'wrote out/crybaby.wav and .m4a, {L / SR:.1f} s; bars 41-49 start at {at(160):.2f} s')
