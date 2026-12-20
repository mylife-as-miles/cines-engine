#!/usr/bin/env python3
"""D.V.M.N., played in code: Freontwel's orchestral arrangement of Kensuke Ushio's "D.V.M.N." (Devilman Crybaby
OST) - piccolo, flutes, oboes, clarinets, horns, trumpet, trombone, tuba, timpani, toms, chudaiko, cymbals,
tambourine, SATB choir and strings, 59 bars at crotchet = 66.

    python music/dvmn/tools/render.py           -> music/dvmn/out/dvmn.wav, .m4a   (DV_STEMS=1: out/stems/ too)

The notes come from music/dvmn/data/notes.py (read from the author's 17 screenshots of the MuseScore score; not in
git, as the arrangement is someone else's). Each section is written to a MIDI file and played by FluidSynth through
MuseScore General (MIT licence, the soundfont MuseScore itself plays scores with: apt musescore-general-soundfont).
Everything after that is done here: a little human timing, seating, a synthesised concert hall, linear EQ, a slow
glue compressor and a true-peak limiter. No exciter or saturation (the lesson from Crybaby: they make it grainy).
"""
import importlib.util
import os
import subprocess
import tempfile

import mido
import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, firwin2, lfilter, resample_poly, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, HERE)
import sampler as SMP                                     # noqa: E402
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'out')
os.makedirs(OUT, exist_ok=True)
SF = os.environ.get('DV_SF', '/usr/share/sounds/sf3/MuseScore_General_Full.sf3')
SR = 48000
STEMS = bool(os.environ.get('DV_STEMS'))
TUNE = bool(os.environ.get('DV_TUNE'))           # tuning runs: no m4a
rng = np.random.default_rng(66)

spec = importlib.util.spec_from_file_location('dvmn_notes', os.path.join(ROOT, 'data', 'notes.py'))
N = importlib.util.module_from_spec(spec)
spec.loader.exec_module(N)

# a film cue (ai-film/mutant-world/audio/score/): DV_PLAN is a JSON {"bars": [...], "bpm": ...} that plays the
# score's bars in that order (0 = a bar's rest), at that tempo; DV_OUT is the cue's file
PLAN = os.environ.get('DV_PLAN')
TREM_SPLIT = 58 * 4 - 2                          # the strings' last A: bar 58 swells, bar 59 dies away
if PLAN:
    import json
    plan = json.load(open(PLAN))
    src, ev = N.EV, []
    for k, b in enumerate(plan['bars']):
        for part, beat, beats, key, vel, art in (src if b else []):
            if (b - 1) * 4 - 1e-6 <= beat < b * 4 - 1e-6:
                ev.append((part, k * 4 + beat - (b - 1) * 4, beats, key, vel, art))
    N.EV, N.NBARS, N.BPM = ev, len(plan['bars']), float(plan.get('bpm', N.BPM))
    if 58 in plan['bars']:
        TREM_SPLIT = 4 * (plan['bars'].index(58) + 1) - 2
LEAD = 0.5                                       # silence before bar 1, s
SPB = 60.0 / N.BPM                               # seconds per crotchet


def at(beat):
    return LEAD + beat * SPB


# ------------------------------------------------------------------ instruments
# part -> (bank, program, MIDI key mapping or None for pitched, pan -1..1)
DRUM = 128
INST = {
    'Picc': (0, 72, None, -0.05), 'Fl': (0, 73, None, -0.12), 'Ob': (0, 68, None, 0.05), 'Cl': (0, 71, None, 0.14),
    'Hn13': (0, 60, None, -0.38), 'Hn24': (0, 60, None, -0.30), 'Tpt': (0, 56, None, 0.18),
    'Tbn': (0, 57, None, 0.32), 'Tba': (0, 58, None, 0.42),
    'Timp': (0, 47, None, -0.22),
    'W': (0, 52, None, -0.30), 'M': (0, 52, None, 0.30),
    'Vln1': (20, 48, None, -0.55), 'Vln2': (25, 48, None, -0.25), 'Vla': (30, 48, None, 0.22),
    'Vc': (40, 48, None, 0.42), 'Cb': (50, 48, None, 0.58),
}
# per-part balance inside a stem, dB (sent as CC7)
PART_DB = {'Ob': -6.9, 'Cl': -6.9, 'Fl': -1.0, 'Picc': -4.0, 'Hn24': -3.0, 'Tba': -2.0, 'Vln2': -2.5, 'Vla': -1.5,
           'Cb': 0.0, 'W': 0.0, 'M': -1.0}
TREM = {'Vln1': (20, 44), 'Vln2': (25, 44), 'Vla': (30, 44), 'Vc': (40, 44), 'Cb': (50, 44)}
PIZZ = {'Vln1': (20, 45), 'Vln2': (25, 45), 'Vla': (30, 45), 'Vc': (40, 45), 'Cb': (50, 45)}
# the section samples rise slowly (14 dB under full 60 ms in), so a short bowed note hardly speaks: under every
# staccato stroke goes the same section's pizzicato, 7 dB down, and the bow starts 25 ms early
BITE_DB, BOW_EARLY = -7.0, 0.025
# the choir's second section: pan, pitch bend (+-8 cents of a 2-semitone range), delay s
CHOIR2 = {'W': (-0.55, 330, 0.018), 'M': (0.55, -330, 0.022)}
# drums: part -> list of (bank, program, key, pan, velocity scale) layers; 'G4'/'B4' on the toms staff = low/high
KIT = {
    'Toms': {'G4': [(DRUM, 0, 43, 0.10, 1.0), (0, 116, 45, 0.05, 0.55)],
             'B4': [(DRUM, 0, 47, -0.08, 1.0), (0, 116, 52, -0.05, 0.50)]},
    'Chu18': {None: [(0, 116, 50, 0.15, 0.9), (DRUM, 48, 86, 0.15, 0.5)]},
    'Chu16': {None: [(0, 116, 57, -0.15, 0.85)], 'x': [(DRUM, 48, 37, -0.15, 0.9)]},
    'Tamb': {None: [(DRUM, 48, 54, -0.30, 0.8)]},
    'Cym': {None: [(DRUM, 48, 57, 0.25, 0.95), (DRUM, 48, 59, -0.15, 0.6)]},
}

# which parts go to which stem (each stem is one FluidSynth run and one bus in the mix)
STEM = {
    'winds': ['Picc', 'Fl', 'Ob', 'Cl'],
    'horns': ['Hn13', 'Hn24'],
    'trumpet': ['Tpt'],
    'lowbrass': ['Tbn', 'Tba'],
    'timpani': ['Timp'],
    'toms': ['Toms'],
    'taiko': ['Chu18', 'Chu16'],
    'metals': ['Tamb', 'Cym', 'SusCym'],
    'choir': ['W', 'M'],
    'violins': ['Vln1', 'Vln2'],
    'lowstrings': ['Vla', 'Vc', 'Cb'],
}

# ------------------------------------------------------------------ the recorded orchestra
# Strings, flutes, clarinet, brass and timpani are played from recordings (tools/sampler.py, bank built by
# tools/bank.py); the oboes, choir, toms, chudaiko and metals stay on MuseScore General. part, art -> layers of
# (instrument, articulation, dB, release s, other take): "other take" plays the neighbouring recorded note, so two
# parts in unison never sound the same recording twice (that would comb-filter)
STR_SHORT = ('st', 'ac')
KIT_PAN = {'Chu18': 0.15}


def rec_layers(part, key, art):
    alt = part in ('Vln2', 'Hn24')
    if part in ('Vln1', 'Vln2'):
        if art in STR_SHORT:
            return [('violins', 'detache', -3.5, 0.12, alt)] + ([('cello_spic', 'spic', -9.5, 0.15, alt)] if key <= 77 else [])
        if art == '':
            return [('violins', 'legato', 0.0, None, alt)]
    if part == 'Vla' and art in STR_SHORT:
        return [('cello_spic', 'spic', 0.0, 0.15, False), ('violins', 'detache', -5.0, 0.12, True)]
    if part == 'Vc' and art in STR_SHORT:
        return [('cello_spic', 'spic', 0.0, 0.15, False), ('cello', 'detache', -5.0, 0.12, False)]
    if part == 'Cb' and art in STR_SHORT:
        return [('contrabass', 'detache', 0.0, 0.12, False), ('cello_spic', 'spic', -5.0, 0.15, True)]
    if part in ('Vc', 'Cb') and art == 'cl':                 # col legno: a light spiccato; the stick's wood is a kit
        return [('cello_spic', 'spic', 4.0, 0.08, part == 'Cb')]
    one = {'Fl': 'flute', 'Picc': 'flute', 'Cl': 'clarinet', 'Hn13': 'horn', 'Hn24': 'horn', 'Tbn': 'trombone',
           'Tba': 'tuba'}
    if part in one:
        return [(one[part], 'legato', 0.0, None, alt)]
    if part == 'Tpt':
        return [('trumpet', 'detache', 0.0, 0.15, False)]
    if part == 'Timp':
        return [('timpani', 'hit', 0.0, None, False)]
    if part == 'Chu18':                                       # under the chudaiko: the concert bass drum
        return [('bassdrum', 'hit', -3.0, None, False)]
    if art == 'trem' and part in TREM:
        return [({'Vc': 'cello', 'Cb': 'contrabass'}.get(part, 'violins'), 'legato', 0.0, None, part == 'Vln2')]
    return []


def recorded(part, art):
    return bool(rec_layers(part, 60, art)) and part != 'Chu18'


# a sampled note sounds a little after the recording starts: legato bows start early, detached strokes a touch
EARLY = {'legato': 0.03, 'detache': 0.008, 'spic': 0.0, 'hit': 0.0}
INS = None


def rec(parts, ev, L):
    """the recorded instruments of one stem, mixed to stereo"""
    global INS
    INS = INS or SMP.load()
    buf = np.zeros((L, 2), np.float32)
    r = np.random.default_rng(11)
    for part, t0, t1, key, vel, art in ev:
        if part not in parts:
            continue
        pan = INST.get(part, (0, 0, None, 0.0))[3] if part in INST else KIT_PAN.get(part, 0.0)
        for inst, mode, gdb, release, alt in rec_layers(part, key, art):
            I = INS[inst]
            dur = max(0.05, t1 - t0)
            if part == 'Timp':
                if art == 'roll':                            # strokes at 14 a second, swelling into the next bar
                    n = max(4, int((t1 - t0) * 14))
                    for i in range(n):
                        v = int(np.clip(vel * (0.5 + 0.5 * i / (n - 1)), 1, 127))
                        y = I.note(key, 0.25, v, 'hit', release=0.35, rng=r)
                        SMP.mix_in(buf, y, t0 + i / 14 + r.normal(0, 0.004), pan, 0.8, -8.0)
                    continue
                dur = 1.6
            if inst == 'bassdrum':
                dur, vel = 0.9, int(vel * 0.75)
            y = I.note(key, dur, vel, mode, release=release, rng=r, alt=alt)
            if art == 'trem':
                y = tremolo(y, t0, r)
            SMP.mix_in(buf, y, t0 - EARLY[mode], pan, 0.8, PART_DB.get(part, 0.0) + gdb)
    return buf


def tremolo(y, t0, r):
    """bowed tremolo from a sustained note: uneven strokes about 13 a second; bar 58 p < mf, bar 59 mf dim."""
    n = len(y); t = np.arange(n) / SR
    f = 6.5 + 0.6 * np.sin(2 * np.pi * 0.7 * t + r.uniform(0, 6))
    ph = 2 * np.pi * np.cumsum(f) / SR + r.uniform(0, 6)
    m = 0.55 + 0.45 * np.abs(np.sin(ph)) ** 0.7
    b = (t0 - LEAD) / SPB
    if b < TREM_SPLIT:
        env = 10 ** ((-12 + 12 * np.clip(t / max(t[-1] - 0.3, 0.1), 0, 1) ** 1.5) / 20)
    else:
        env = 10 ** ((-20 * np.clip(t / max(t[-1], 0.1), 0, 1) ** 1.2) / 20)
    return y * (m * env)[:, None].astype(np.float32)


# ------------------------------------------------------------------ performance
# how long a staccato note sounds (fraction of its written length), legato overlap for held lines
GATE = {'st': 0.55, 'ac': 0.6, 'cl': 0.35, 'x': 0.5, '': 0.96}
# per part: timing spread (s) and a fixed lag (s) - basses speak a touch late, brass a touch late
HUMAN = {'Vln1': (0.006, 0.0), 'Vln2': (0.006, 0.002), 'Vla': (0.006, 0.003), 'Vc': (0.006, 0.006),
         'Cb': (0.007, 0.010), 'W': (0.010, 0.004), 'M': (0.010, 0.006), 'Hn13': (0.008, 0.008),
         'Hn24': (0.008, 0.008), 'Tpt': (0.005, 0.004), 'Tbn': (0.007, 0.010), 'Tba': (0.008, 0.014)}


def events():
    """the score's notes -> list of (part, t0, t1, key, vel, art) in seconds, humanised"""
    ev = []
    for part, beat, beats, key, vel, art in N.EV:
        sd, lag = HUMAN.get(part, (0.003, 0.0))
        t0 = at(beat) + lag + rng.normal(0, sd)
        t1 = at(beat + beats * GATE.get(art, 0.96))
        if art == '' and part in INST and part not in ('Timp',):
            t1 = at(beat + beats) + 0.015               # held lines slur into the next note
        v = int(np.clip(vel + rng.normal(0, 3.5), 20, 127))
        ev.append((part, max(0.0, t0), t1, key, v, art))
    # a note must let go before the same key sounds again on its channel
    ev.sort(key=lambda e: (e[0], e[3], e[1]))
    for i in range(len(ev) - 1):
        a, b = ev[i], ev[i + 1]
        if a[0] == b[0] and a[3] == b[3] and a[2] > b[1] - 0.012:
            ev[i] = a[:2] + (max(a[1] + 0.03, b[1] - 0.012),) + a[3:]
    return ev


def cresc(t0, t1, v0, v1):
    """a CC11 ramp as (time, value) pairs"""
    ts = np.linspace(t0, t1, 24)
    return [(t, int(round(v0 + (v1 - v0) * (i / 23) ** 1.5))) for i, t in enumerate(ts)]


class Song:
    """a multi-channel MIDI file built from timed events"""

    def __init__(self):
        self.msgs = []           # (time, order, channel, msg)
        self.ch = {}

    def channel(self, key):
        if key not in self.ch:
            c = len(self.ch)
            c = c + 1 if c >= 9 else c                # keep 9 free (FluidSynth treats it as drums)
            assert c < 16, 'too many channels in one stem'
            self.ch[key] = c
            bank, prog = key[0], key[1]
            if bank == DRUM:
                # a drum kit on an ordinary channel: FluidSynth needs the drum flag via bank 128 + CC0 trick;
                # simpler to keep kits on channel 9 below, so this is never reached
                raise ValueError
            self.msgs.append((0.0, 0, c, mido.Message('control_change', channel=c, control=0, value=bank)))
            self.msgs.append((0.0, 1, c, mido.Message('program_change', channel=c, program=prog)))
            self.msgs.append((0.0, 2, c, mido.Message('control_change', channel=c, control=10,
                                                          value=int(64 + 63 * key[2]))))
            self.msgs.append((0.0, 2, c, mido.Message('control_change', channel=c, control=7,
                                                          value=int(round(127 * 10 ** (key[3] / 40))))))
            self.msgs.append((0.0, 2, c, mido.Message('control_change', channel=c, control=11, value=127)))
            if len(key) > 4 and key[4]:
                self.msgs.append((0.0, 2, c, mido.Message('pitchwheel', channel=c, pitch=int(key[4]))))
        return self.ch[key]

    def note(self, key, t0, t1, note, vel):
        c = self.channel(key)
        self.msgs.append((t0, 5, c, mido.Message('note_on', channel=c, note=note, velocity=vel)))
        self.msgs.append((t1, 3, c, mido.Message('note_off', channel=c, note=note, velocity=0)))

    def cc(self, key, t, ctl, val):
        c = self.channel(key)
        self.msgs.append((t, 4, c, mido.Message('control_change', channel=c, control=ctl, value=int(val))))

    def drum(self, prog, t0, t1, note, vel):
        if ('kit', prog) not in self.ch:
            assert not any(k[0] == 'kit' for k in self.ch), 'one drum kit per stem'
            self.ch[('kit', prog)] = 9
            self.msgs.append((0.0, 1, 9, mido.Message('program_change', channel=9, program=prog)))
        self.msgs.append((t0, 5, 9, mido.Message('note_on', channel=9, note=note, velocity=vel)))
        self.msgs.append((t1, 3, 9, mido.Message('note_off', channel=9, note=note, velocity=0)))

    def write(self, path, end_t):
        self.msgs.append((end_t, 9, 0, mido.Message('control_change', channel=0, control=121, value=0)))
        mf = mido.MidiFile(ticks_per_beat=960)
        tr = mido.MidiTrack(); mf.tracks.append(tr)
        tr.append(mido.MetaMessage('set_tempo', tempo=500000))   # 120 bpm: 1 s = 1920 ticks
        last = 0
        for t, _, _, msg in sorted(self.msgs, key=lambda m: (m[0], m[1])):
            tick = int(round(t * 1920))
            tr.append(msg.copy(time=tick - last)); last = tick
        mf.save(path)


def build(parts, ev):
    s = Song()
    kits = set()
    for part, t0, t1, key, vel, art in ev:
        if part not in parts:
            continue
        if part in KIT:
            if part == 'Toms':
                layers = KIT[part]['G4' if key == N.m('G4') else 'B4']
            else:
                layers = KIT[part]['x' if art == 'x' else None]
            for bank, prog, k, pan, vs in layers:
                v = int(np.clip(vel * vs, 1, 127))
                if bank == DRUM:
                    kits.add(prog)
                    s.drum(prog, t0, t0 + 0.4, k, v)
                else:
                    s.note((bank, prog, pan, 0.0), t0, t0 + 1.5, k, v)
            continue
        if part == 'SusCym':
            # a soft-mallet roll: overlapping strokes on the ride and the orchestral crash, p < f, into the bar line
            t_end = at(round((t0 - LEAD) / SPB) + 2)
            n = int((t_end - t0) * 16)
            for i in range(n):
                x = i / max(1, n - 1)
                tt = t0 + i / 16 + rng.normal(0, 0.006)
                s.drum(48, tt, tt + 0.2, 30 if i % 2 else 59, int(np.clip(22 + 70 * x ** 1.6 + rng.normal(0, 4), 10, 110)))
            continue
        if recorded(part, art):
            if art == 'cl':                           # col legno: the wood of the stick (the note is recorded)
                s.drum(48, t0, t0 + 0.1, 31, int(vel * 0.55))
            continue
        bank, prog, _, pan = INST[part]
        vol = PART_DB.get(part, 0.0)
        if part in CHOIR2:                            # a second, slightly detuned section, a hair late and wider
            pan2, bend, dly = CHOIR2[part]
            s.note((bank, prog, pan2, vol - 3.0, bend), t0 + dly, t1 + dly, key, int(vel * 0.92))
        if art == 'trem':
            bank, prog = TREM[part]
        if art == 'cl':
            bank, prog = PIZZ[part]                   # col legno: a short pizzicato plus the wood of the stick
            s.drum(48, t0, t0 + 0.1, 31, int(vel * 0.55))
            vel = int(vel * 0.8)
        k = (bank, prog, pan, vol)
        if part in PIZZ and art in ('st', 'ac'):
            pb, pp = PIZZ[part]
            s.note((pb, pp, pan, vol + BITE_DB), t0, t0 + 0.12, key, int(np.clip(vel * 0.85, 1, 127)))
            t0 = max(0.0, t0 - BOW_EARLY)
        if part == 'Timp' and art == 'roll':
            # a short roll on the quaver pick-up: strokes at 14 per second, swelling into the next bar
            n = max(4, int((t1 - t0) * 14))
            for i in range(n):
                tt = t0 + i / 14
                s.note(k, tt, tt + 0.25, key, int(np.clip(vel * (0.55 + 0.45 * i / (n - 1)), 1, 127)))
            continue
        if part == 'Timp':
            s.note(k, t0, t0 + 1.6, key, vel)
            continue
        s.note(k, t0, t1, key, vel)
        if art == 'trem':
            # bar 58: p < mf, bar 59: mf dim.
            b = (t0 - LEAD) / SPB
            if b < TREM_SPLIT:
                s.cc(k, t0, 11, 60); [s.cc(k, t, 11, v) for t, v in cresc(t0, t1, 60, 127)]
            else:
                [s.cc(k, t, 11, v) for t, v in cresc(t0, t1, 127, 40)]
    return s


def fluid(song, tag, end_t):
    with tempfile.TemporaryDirectory() as d:
        mid = os.path.join(d, tag + '.mid'); wav = os.path.join(d, tag + '.wav')
        song.write(mid, end_t)
        subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '0.5', '-r', str(SR),
                        '-o', 'synth.polyphony=1024', '-o', 'synth.midi-bank-select=gs',
                        '-O', 'float', '-F', wav, SF, mid], check=True, stdout=subprocess.DEVNULL)
        x, sr = sf.read(wav, dtype='float32')
    assert sr == SR
    return x


# ------------------------------------------------------------------ the hall and the mix
def hall_ir(rt=2.6, seed=7, predelay=0.024, length=4.5):
    """a concert hall: decaying stereo noise per octave band (the top dies at 55% of the low decay), early
    reflections over the first 80 ms, a soft build, unit energy per side"""
    n = int(length * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed)
    edges = [30, 120, 250, 500, 1000, 2000, 4000, 8000, 16000, 22000]
    scale = [1.15, 1.08, 1.0, 0.95, 0.88, 0.78, 0.66, 0.55, 0.5]
    out = np.zeros((n, 2))
    for c in range(2):
        noise = r.standard_normal(n)
        for (lo, hi), s_ in zip(zip(edges[:-1], edges[1:]), scale):
            sos = butter(2, [lo, min(hi, 0.45 * SR)], 'bandpass', fs=SR, output='sos')
            out[:, c] += sosfilt(sos, noise) * np.exp(-6.91 * t / (rt * s_))
        for _ in range(14):                                   # early reflections
            d = int(r.uniform(0.006, 0.080) * SR)
            out[d, c] += r.uniform(-1, 1) * 9 * np.exp(-d / SR / 0.06)
    out *= (1 - np.exp(-t / 0.05))[:, None]
    m = 0.5 * (out[:, 0] + out[:, 1]); sd = 0.5 * (out[:, 0] - out[:, 1]) * 0.8
    out = np.stack([m + sd, m - sd], 1)
    out = np.pad(out, ((int(predelay * SR), 0), (0, 0)))
    out /= np.sqrt(np.sum(out ** 2, axis=0, keepdims=True))
    return out.astype(np.float32)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, 'highpass', fs=SR, output='sos'), x, axis=0)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, 'lowpass', fs=SR, output='sos'), x, axis=0)


def eq(x, pts, taps=4097):
    """linear-phase EQ through (Hz, dB) points"""
    f = [0] + [p[0] for p in pts] + [SR / 2]
    g = [pts[0][1]] + [p[1] for p in pts] + [pts[-1][1]]
    h = firwin2(taps, np.array(f) / (SR / 2), 10 ** (np.array(g) / 20))
    y = fftconvolve(x, h[:, None], axes=0)[taps // 2: taps // 2 + len(x)]
    return y.astype(np.float32)


def width(x, w):
    m = 0.5 * (x[:, 0] + x[:, 1]); s = 0.5 * (x[:, 0] - x[:, 1]) * w
    return np.stack([m + s, m - s], 1)


# stem: level dB, hall send, highpass Hz, EQ points, stereo width. The levels put every section back at the balance
# the soundfont version had, measured per section in LUFS (the recordings are levelled far hotter than the soundfont)
BUS = {
    'violins':    (-7.3, 0.55, 140, [(200, -1), (400, -1.5), (2500, 1.0), (6000, 1.5), (11000, 0), (16000, -4)], 1.1),
    'lowstrings': (-10.6, 0.45, 35, [(60, 1), (250, -1), (500, -1.5), (3000, 0.5), (6000, -2), (10000, -6), (15000, -9)], 1.0),
    'winds':      (-7.1, 0.60, 200, [(400, -1), (3000, 1), (9000, 0.5), (15000, -3)], 0.9),
    'horns':      (-10.9, 0.70, 70, [(250, 0.5), (600, -1), (1800, 0.5), (6000, -1)], 0.9),
    'trumpet':    (-13.4, 0.55, 150, [(500, -1), (1500, 0.5), (4000, 1), (9000, -1)], 0.8),
    'lowbrass':   (-15.9, 0.50, 35, [(70, 1), (200, 0), (500, -1.5), (1500, 1), (5000, -1)], 0.8),
    'timpani':    (-4.6, 0.55, 30, [(60, 1.5), (300, -1.5), (2500, 1)], 0.7),
    'toms':       (5.0, 0.45, 40, [(80, 1.5), (250, -1), (500, -2), (3000, 1.0), (9000, 0)], 1.0),
    'taiko':      (2.0, 0.50, 30, [(60, 2), (250, -1), (500, -2), (3000, 1.0), (9000, 0)], 1.1),
    'metals':     (1.0, 0.50, 250, [(500, -2), (4000, 0), (9000, 1), (14000, 0)], 1.2),
    'choir':      (-1.9, 0.75, 110, [(250, -1), (600, -1.5), (2500, 1.5), (5000, 1), (10000, -1)], 1.15),
}


# minimum-phase lowpass per stem (no pre-ring on hits): the Standard-kit toms carry a bright stick click
SOFTEN = {'toms': 5000}
# a percussion bus's sharpest peaks taken down on the bus itself (dB), so the master limiter does not duck the
# whole orchestra on every recorded timpani stroke
TAME = {'timpani': 4.0}


METER = pyln.Meter(SR)
SECTIONS = [(1, 4), (5, 12), (13, 16), (17, 20), (21, 28), (29, 32), (33, 40), (42, 45), (46, 53), (54, 57),
            (58, 59)] if not PLAN else [(1, N.NBARS)]


def main():
    ev = events()
    print(' ' * 11 + ''.join(f'{f"{a}-{b}":>7s}' for a, b in SECTIONS))
    end_t = at(N.NBARS * 4) + 7.0
    L = int(end_t * SR)
    ir = hall_ir()
    dry = np.zeros((L, 2), np.float32); wet = np.zeros((L + len(ir), 2), np.float32)
    stems = {}
    for name, parts in STEM.items():
        song = build(set(parts), ev)
        x = fluid(song, name, end_t) if song.msgs else np.zeros((L, 2), np.float32)
        x = np.pad(x, ((0, max(0, L - len(x))), (0, 0)))[:L]
        x = x + rec(set(parts), ev, L)
        lvl, send, hpf, pts, w = BUS[name]
        x = hp(x, hpf, 2)
        if name in SOFTEN:                                  # the drum-kit tom's 3 ms stick click
            x = lp(x, SOFTEN[name], 2)
        x = eq(x, pts) * 10 ** (lvl / 20)
        if name in TAME:
            pk = 20 * np.log10(tp_env(x).max() + 1e-12)
            x = x * limit(x, pk - TAME[name], rel=0.08)[:, None]
        x = width(x, w)
        snd = hp(x, 160, 2)
        y = fftconvolve(snd, ir, axes=0).astype(np.float32) * send
        dry += x
        wet[:len(y)] += y
        if STEMS:
            stems[name] = (x, y)
        z = x + y[:L]
        row = []
        for a, b in SECTIONS:
            seg = z[int(at((a - 1) * 4) * SR):int(at(b * 4) * SR)]
            row.append(max(-99.0, METER.integrated_loudness(seg)))
        print(f'{name:11s}' + ''.join(f'{v:7.1f}' for v in row))
    mix = dry + wet[:L]
    mix = finish(mix, stems)
    return mix


# the whole mix: a gentle tilt, then glue and a true-peak limiter
MASTER_EQ = [(25, 0), (40, 3.0), (70, 3.0), (120, 2.0), (250, 0), (500, -1.0), (1000, -2.0), (2000, -1.5),
             (3500, -0.5), (6000, 0), (10000, 1.0), (14000, 0), (19000, -4)]
TARGET_LUFS = -13.0
CEIL_DB = -1.2


def glue(x, thr_db=-21.0, ratio=2.0, att=0.06, rel=0.5):
    p = np.mean(x ** 2, axis=1)
    a = np.exp(-1 / (att * SR)); r_ = np.exp(-1 / (rel * SR))
    env = np.sqrt(lfilter([1 - r_], [1, -r_], p) + 1e-12)
    lvl = 20 * np.log10(env + 1e-12)
    gr = np.minimum(0.0, (thr_db - lvl) * (1 - 1 / ratio))
    gr = lfilter([1 - a], [1, -a], gr)
    return (10 ** (gr / 20)).astype(np.float32)


def tp_env(x):
    up = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)
    return up[:len(x) * 4].reshape(-1, 4).max(1)


def limit(x, ceil_db, look=0.004, rel=0.15, blk=32):
    c = 10 ** (ceil_db / 20); nb = -(-len(x) // blk)
    pk = np.pad(tp_env(x), (0, nb * blk - len(x))).reshape(nb, blk).max(1)
    need = np.minimum(1, c / (pk + 1e-12)); Lk = max(1, int(look * SR / blk))
    need = minimum_filter1d(need, 2 * Lk + 3); gg = np.empty(nb); cur = 1.0; ar = np.exp(-blk / (rel * SR))
    for i in range(nb):
        cur = need[i] if need[i] < cur else need[i] + (cur - need[i]) * ar
        gg[i] = cur
    gg = uniform_filter1d(gg, 2 * Lk + 1)
    return np.interp(np.arange(len(x)), np.arange(nb) * blk + blk / 2, gg).astype(np.float32)


def finish(mix, stems):
    mix = eq(mix, MASTER_EQ)
    g = glue(mix * (0.5 / (np.abs(mix).max() + 1e-9)))
    mix = mix * g[:, None]
    meter = pyln.Meter(SR)
    gain = TARGET_LUFS - meter.integrated_loudness(mix)
    for _ in range(5):
        gs = limit(mix * 10 ** (gain / 20), CEIL_DB)
        out = mix * 10 ** (gain / 20) * gs[:, None]
        lu = meter.integrated_loudness(out)
        gain += TARGET_LUFS - lu
        if abs(TARGET_LUFS - lu) < 0.05:
            break
    L = len(out)
    fade = np.clip((L / SR - np.arange(L) / SR) / 2.5, 0, 1) ** 2
    out *= fade[:, None]
    red = -20 * np.log10(gs + 1e-12)
    print(f'{lu:.1f} LUFS; limiter max {red.max():.1f} dB, over 2 dB on {(red > 2).mean() * 100:.2f}% of samples')
    if TUNE:
        np.save(os.path.join(OUT, 'gr.npy'), red[::480].astype(np.float32))
    if stems:
        os.makedirs(os.path.join(OUT, 'stems'), exist_ok=True)
        for k, (x, y) in stems.items():
            z = (eq(x + y[:len(x)], MASTER_EQ) * g[:, None] * 10 ** (gain / 20) * gs[:, None] * fade[:, None])
            sf.write(os.path.join(OUT, 'stems', k + '.wav'), z, SR, subtype='PCM_16')
    return out


if __name__ == '__main__':
    out = main()
    if PLAN:
        path = os.environ.get('DV_OUT', os.path.join(OUT, 'dvmn_cue.wav'))
        sf.write(path, out.astype(np.float32), SR, subtype='FLOAT')
        print(f'cue: {N.NBARS} bars at {N.BPM} bpm -> {path}, {len(out) / SR:.1f} s; bar 1 at {LEAD:.3f} s')
        raise SystemExit(0)
    sf.write(os.path.join(OUT, 'dvmn.wav'), out.astype(np.float32), SR, subtype='PCM_24')
    if not TUNE:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(OUT, 'dvmn.wav'), '-c:a', 'aac',
                        '-b:a', '256k', os.path.join(OUT, 'dvmn.m4a')], check=True)
    print(f'wrote out/dvmn.wav, {len(out) / SR:.1f} s')
