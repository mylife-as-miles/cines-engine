#!/usr/bin/env python3
"""TWELVE score: build the sound bank the renderer (tools/score_render.py) plays from. Free, made here.

    python tools/score_bank.py --vsco DIR --tonejs DIR --salamander DIR [--only samples,beds,child,radio]

Writes audio/score/bank/<instrument>/*.flac (48 kHz) and audio/score/bank/bank.json; CREDITS.md beside it says
where every sound came from and under what licence.

Sources (downloaded to a scratch folder, never run, only read as audio):
  --vsco        VSCO-2-CE (Versilian Studios Chamber Orchestra 2, Community Edition, CC0), the folder holding
                Strings/, Keys/, Brass/ (the npm packages @minicut/music-samples-1 and -2 carry the files byte for
                byte; two were checked against github.com/sgossner/VSCO-2-CE by SHA-256)
  --tonejs      a folder of the npm packages tonejs-instrument-<name>-wav 1.1.0 unpacked as
                tonejs-instrument-<name>-wav/package/<Note>.wav (nbrosowsky/tonejs-instruments, samples CC-BY 3.0)
  --salamander  a folder of the npm packages @audio-samples/piano-velocity{4,8,12} 1.0.5 unpacked as
                audio-samples-piano-velocity<N>-1.0.5/package/audio/<Note>v<N>.ogg (Salamander Grand Piano V3 by
                Alexander Holm, CC-BY 3.0)
The Stable Audio takes (bowed metal, wind, strip-light hum) are read from audio/gen/score/ (made by the plans
audio/gen/score/sa_plan_*.json, Stable Audio 3.0 Small on this machine). The child's voice is the production's own:
out/takes/T01_girl_voice.mp3 and the sound of out/takes/CHILD_C5_t1.mp4.
"""
import argparse, glob, hashlib, json, os, re, sys

import numpy as np
import soundfile as sf
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score_dsp as D                                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BANK = os.path.join(ROOT, 'audio', 'score', 'bank')
GEN = os.path.join(ROOT, 'audio', 'gen', 'score')
SR = D.SR
NOTE = {'C': 0, 'C#': 1, 'Cs': 1, 'D': 2, 'D#': 3, 'Ds': 3, 'E': 4, 'F': 5, 'F#': 6, 'Fs': 6, 'G': 7, 'G#': 8,
        'Gs': 8, 'A': 9, 'A#': 10, 'As': 10, 'B': 11}
LIC_VSCO = 'CC0 1.0 (VSCO-2-CE, Versilian Studios: recorded by Sam Gossner and Simon Dalzell)'
LIC_TONEJS = 'CC-BY 3.0 (tonejs-instruments by Nicholaus Brosowsky; these notes from VSCO 2, Versilian Studios)'
LIC_SAL = 'CC-BY 3.0 (Salamander Grand Piano V3 by Alexander Holm)'
LIC_SA = 'Stability AI Community License (Stable Audio 3.0 Small, generated here; free below USD 1M revenue a year)'
LIC_OWN = "the production's own (made here from TWELVE's own takes or synthesised in code)"


def midi_of(name, octave_shift=0):
    m = re.match(r'([A-G](?:#|s)?)(-?\d)', name)
    return 12 * (int(m.group(2)) + 1 + octave_shift) + NOTE[m.group(1)]


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def trim_onset(x, floor_db=-50.0):
    m = np.abs(D.mono(x))
    thr = m.max() * D.lin(floor_db)
    i = int(np.argmax(m > thr))
    i = max(0, i - int(0.004 * SR))
    y = D.as2d(x)[i:].copy()
    k = int(0.002 * SR)
    y[:k] *= D.rcos(k)[:, None]
    return y


def rel(p):
    return os.path.relpath(p, BANK)


# ---------------------------------------------------------------------------------------------- sampled instruments

def prep_sustained(path, nominal, out_path, max_len=None, mono=False, lo_hz=25, hi_hz=1500, tune_window=None):
    x = D.read(path)
    if mono:
        x = D.mono(x)[:, None]
    x = trim_onset(x, -45)
    if max_len and len(x) > max_len * SR:
        x = D.fades(x[:int(max_len * SR)], 0, 0.6)
    ls, le, ra = D.analyse_sustain(x)
    level = np.median(D.env_db(x[int(ls * SR):int(le * SR)], 0.1))
    x = x * D.lin(-20.0 - level)
    t0, t1 = tune_window or (ls, le)
    f = 440 * 2 ** ((nominal - 69) / 12)
    m = D.measure_pitch(x, max(lo_hz, f / 1.5), min(hi_hz, f * 1.5), t0, t1)
    tune = 0.0 if m is None or abs(m - nominal) > 0.45 else round(100 * (m - nominal), 1)
    D.write(out_path, x)
    return {'file': rel(out_path), 'root_midi': nominal, 'tune_cents': tune, 'loop_s': [ls, le], 'release_at_s': ra,
            'len_s': round(len(x) / SR, 3), 'source': os.path.basename(path), 'source_sha256_16': sha(path)}


def prep_decaying(path, nominal, out_path, max_len):
    x = D.read(path)
    x = trim_onset(x, -50)
    if len(x) > max_len * SR:
        x = D.fades(x[:int(max_len * SR)], 0, min(2.0, max_len * 0.25))
    level = D.db(D.rms(x[:int(1.0 * SR)]))
    x = x * D.lin(-20.0 - level)
    f = 440 * 2 ** ((nominal - 69) / 12)
    m = D.measure_pitch(x, max(25, f / 1.5), min(4000, f * 1.5), 0.05, 1.2) if nominal < 100 else None
    tune = 0.0 if m is None or abs(m - nominal) > 0.45 else round(100 * (m - nominal), 1)
    D.write(out_path, x)
    return {'file': rel(out_path), 'root_midi': nominal, 'tune_cents': tune, 'len_s': round(len(x) / SR, 3),
            'source': os.path.basename(path), 'source_sha256_16': sha(path)}


def build_samples(a, bank):
    ins = bank['instruments']
    # cello: VSCO-2-CE cello section, sustained with vibrato; v1 (soft bow) and v3 (full bow) as two layers
    d = os.path.join(BANK, 'cello'); os.makedirs(d, exist_ok=True)
    src = os.path.join(a.vsco, 'Strings', 'Cello Section', 'susvib')
    smp = {}
    for f in sorted(glob.glob(os.path.join(src, 'susvib_*_v1_1.wav'))):
        name = os.path.basename(f).split('_')[1]
        m = midi_of(name, +1)                                   # VSCO names its octaves one lower
        if m > 74:
            continue
        lay = {}
        for tag, v in (('p', 'v1'), ('f', 'v3')):
            g = f.replace('_v1_1.wav', '_%s_1.wav' % v)
            if os.path.exists(g):
                lay[tag] = prep_sustained(g, m, os.path.join(d, '%d_%s.flac' % (m, tag)), max_len=12)
        smp[str(m)] = dict(lay['p'], layers=lay)
        print('cello', m, {k: (v['tune_cents'], v['loop_s']) for k, v in lay.items()}, flush=True)
    ins['cello'] = {'kind': 'sampled', 'sustain': True, 'layers': [['p', 0.6], ['f', 1.01]], 'samples': smp,
                    'licence': LIC_VSCO, 'what': 'VSCO-2-CE Cello Section, sustain with vibrato (susvib), two bow '
                    'weights', 'defaults': {'send': 0.35, 'dry': 1.0, 'lp_vel': True, 'width': 0.8}}

    # contrabass: tonejs-instruments (VSCO 2), sustained, mono
    d = os.path.join(BANK, 'contrabass'); os.makedirs(d, exist_ok=True)
    src = os.path.join(a.tonejs, 'tonejs-instrument-contrabass-wav', 'package')
    smp = {}
    for n in ['Fs1', 'As1', 'C2', 'D2', 'E2', 'Fs2', 'A2', 'Cs3', 'E3', 'Gs3']:
        m = midi_of(n)
        smp[str(m)] = prep_sustained(os.path.join(src, n + '.wav'), m, os.path.join(d, '%d.flac' % m), max_len=12,
                                     mono=True)
        print('contrabass', m, smp[str(m)]['tune_cents'], smp[str(m)]['loop_s'], flush=True)
    ins['contrabass'] = {'kind': 'sampled', 'sustain': True, 'samples': smp, 'licence': LIC_TONEJS,
                         'what': 'tonejs-instruments contrabass (VSCO 2), arco sustain',
                         'defaults': {'send': 0.3, 'dry': 1.0, 'lp_vel': True}}

    # organ: tonejs-instruments (VSCO 2) pipe organ, mono; made distant in the renderer (dark, wet, a 16' below)
    d = os.path.join(BANK, 'organ'); os.makedirs(d, exist_ok=True)
    src = os.path.join(a.tonejs, 'tonejs-instrument-organ-wav', 'package')
    smp = {}
    for n in ['C1', 'Ds1', 'Fs1', 'A1', 'C2', 'Ds2', 'Fs2', 'A2', 'C3', 'Ds3', 'Fs3', 'A3', 'C4', 'Ds4', 'Fs4', 'A4',
              'C5']:
        m = midi_of(n)
        smp[str(m)] = prep_sustained(os.path.join(src, n + '.wav'), m, os.path.join(d, '%d.flac' % m), max_len=11,
                                     mono=True)
        print('organ', m, smp[str(m)]['tune_cents'], smp[str(m)]['loop_s'], flush=True)
    ins['organ'] = {'kind': 'sampled', 'sustain': True, 'samples': smp, 'licence': LIC_TONEJS,
                    'what': 'tonejs-instruments organ (VSCO 2), one registration; the renderer puts it at the far end '
                    'of the church: low-passed, mostly reverb, with the same note an octave down as a soft 16-foot stop. '
                    'It reads as an organ when it speaks quickly (attack up to 0.3 s) and stops short (release up to '
                    '1 s, the church carries the tail); slow swells make it sound like a pad',
                    'defaults': {'send': 1.0, 'dry': 0.35, 'lp_hz': 3000, 'sub_octave_db': -10, 'width': 1.0}}

    # piano: Salamander Grand Piano (a Yamaha C5 grand), three velocity layers, every minor third C2 to C7
    d = os.path.join(BANK, 'piano'); os.makedirs(d, exist_ok=True)
    smp = {}
    names = ['C', 'D#', 'F#', 'A']
    for octv in range(2, 8):
        for nn in names:
            m = 12 * (octv + 1) + NOTE[nn]
            if m < 36 or m > 96:
                continue
            lay = {}
            for tag, v in (('p', 4), ('mf', 8), ('f', 12)):
                f = os.path.join(a.salamander, 'audio-samples-piano-velocity%d-1.0.5' % v, 'package', 'audio',
                                 '%s%dv%d.ogg' % (nn, octv, v))
                max_len = float(np.interp(m, [36, 60, 84, 96], [14, 11, 7, 4]))
                lay[tag] = prep_decaying(f, m, os.path.join(d, '%d_%s.flac' % (m, tag)), max_len)
            smp[str(m)] = dict(lay['mf'], layers=lay)
            print('piano', m, {k: v['tune_cents'] for k, v in lay.items()}, flush=True)
    # an upright too: VSCO-2-CE's upright piano, one (medium) dynamic, every major third, recorded at a distance
    d = os.path.join(BANK, 'piano_upright'); os.makedirs(d, exist_ok=True)
    src = os.path.join(a.vsco, 'Keys', 'Upright Piano')
    smpu = {}
    for i in range(0, 37, 2):                                   # Player_dyn2_rr1_000 = A0, then up a major third each
        m = 21 + 2 * i
        if m < 33 or m > 93:
            continue
        f = os.path.join(src, 'Player_dyn2_rr1_%03d.wav' % i)
        max_len = float(np.interp(m, [36, 60, 84, 96], [14, 11, 7, 4]))
        smpu[str(m)] = prep_decaying(f, m, os.path.join(d, '%d.flac' % m), max_len)
        print('piano_upright', m, smpu[str(m)]['tune_cents'], flush=True)
    ins['piano_upright'] = {'kind': 'sampled', 'sustain': False, 'samples': smpu, 'licence': LIC_VSCO,
                            'what': 'VSCO-2-CE upright piano, one dynamic (the renderer darkens it for soft notes), '
                            'every major third A1 to A6',
                            'defaults': {'send': 0.4, 'dry': 1.0, 'release': 0.35, 'width': 0.9, 'lp_vel': True}}
    ins['piano'] = {'kind': 'sampled', 'sustain': False, 'layers': [['p', 0.42], ['mf', 0.75], ['f', 1.01]],
                    'samples': smp, 'licence': LIC_SAL,
                    'what': 'Salamander Grand Piano V3 (Yamaha C5), velocity layers 4, 8 and 12 of 16',
                    'defaults': {'send': 0.4, 'dry': 1.0, 'release': 0.35, 'width': 0.9}}


# ---------------------------------------------------------------------------------------------- generated beds

def flatten(x, win_s=4.0, limit_db=6.0):
    """take the slow swells out of a bed (keeps gusts and flicker, removes a take's overall crescendo)"""
    m = D.mono(x)
    e = np.sqrt(signal.filtfilt(*signal.butter(1, 1.0 / win_s, fs=SR), m ** 2) + 1e-12)
    ref = np.median(e)
    g = np.clip(ref / e, D.lin(-limit_db), D.lin(limit_db))
    return D.as2d(x) * g[:, None].astype(np.float32)


def steady(x, below_db=8.0):
    """cut a take down to its steady stretch (drops a fade-in or fade-out the model put at its ends)"""
    e = D.env_db(x, 0.25)
    ok = np.flatnonzero(e >= np.median(e) - below_db)
    return D.as2d(x)[ok[0] * int(0.25 * SR):(ok[-1] + 1) * int(0.25 * SR)]


def chain(parts, xf_s=2.0):
    out = parts[0]
    k = int(xf_s * SR)
    for p in parts[1:]:
        fi, fo = D.eqpow(k)
        joined = np.concatenate([out[:-k], out[-k:] * fo + p[:k] * fi, p[k:]])
        out = joined
    return out


def sa_take(name):
    p = os.path.join(GEN, name + '.f32.wav')
    x = D.read(p)
    return x, {'take': os.path.relpath(p, ROOT), 'sha256_16': sha(p)}


def sa_prompt(name):
    for pl in sorted(glob.glob(os.path.join(GEN, 'sa_plan_*.json'))):
        for e in json.load(open(pl)):
            if e['name'] == name:
                return {'model': 'Stable Audio 3.0 Small ' + e['model'].upper() + ' (q8_0 GGUF, audio.cpp, CPU, 8 '
                        'steps, guidance 1.0)', 'prompt': e['prompt'], 'seed': e['seed'], 'asked_s': e['dur']}
    return {}


def build_beds(a, bank):
    ins = bank['instruments']
    d = os.path.join(BANK, 'beds'); os.makedirs(d, exist_ok=True)
    # the cold outside: three takes of soft winter wind, their slow swells evened out, chained, a seamless loop;
    # the right side plays the loop half a turn later, so it is wide without being two different winds
    takes = [n for n in ('winter_wind_s51', 'winter_wind_s52', 'winter_wind_s53') if os.path.exists(os.path.join(GEN, n + '.f32.wav'))]
    parts = [flatten(steady(D.mono(sa_take(n)[0])[:, None], 8.0), 3.0, 5.0) for n in takes]
    parts = [D.fades(p[int(0.3 * SR):len(p) - int(0.3 * SR)], 0.01, 0.01) for p in parts]
    w = D.loopify(chain(parts, 2.5), 2.5)
    w = D.highpass(w, 45)
    half = len(w) // 2
    w = np.concatenate([w, np.roll(w, half, axis=0)], axis=1)
    w *= D.lin(-20 - D.db(D.rms(w)))
    D.write(os.path.join(d, 'winter_wind.flac'), w)
    ins['winter_wind'] = {'kind': 'bed', 'file': 'beds/winter_wind.flac', 'loop': True, 'licence': LIC_SA,
                          'made_from': [dict(sa_prompt(n), **sa_take(n)[1]) for n in takes],
                          'what': 'soft winter wind outside a building, %.1f s seamless loop, wide' % (len(w) / SR),
                          'defaults': {'send': 0.08, 'dry': 1.0}}
    print('winter_wind', round(len(w) / SR, 1), 's', flush=True)

    # the station's strip lights: 50 Hz mains (a hum on 100 Hz and its overtones, a ballast's buzz), steady
    takes = [n for n in ('fluoro_hum_s41', 'fluoro_hum_s42') if os.path.exists(os.path.join(GEN, n + '.f32.wav'))]
    parts = [flatten(steady(D.mono(sa_take(n)[0])[:, None], 6.0), 3.0, 4.0) for n in takes]
    parts = [D.fades(p[int(0.3 * SR):len(p) - int(0.3 * SR)], 0.01, 0.01) for p in parts]
    h = D.loopify(chain(parts, 2.0), 2.0)
    h = D.highpass(h, 70)
    h *= D.lin(-20 - D.db(D.rms(h)))
    D.write(os.path.join(d, 'fluorescent_hum.flac'), h)
    ins['fluorescent_hum'] = {'kind': 'bed', 'file': 'beds/fluorescent_hum.flac', 'loop': True, 'licence': LIC_SA,
                              'made_from': [dict(sa_prompt(n), **sa_take(n)[1]) for n in takes],
                              'what': 'old fluorescent tubes, 100 Hz hum and ballast buzz, %.1f s seamless loop, mono'
                              % (len(h) / SR), 'defaults': {'send': 0.0, 'dry': 1.0}}
    print('fluorescent_hum', round(len(h) / SR, 1), 's', flush=True)

    # bowed metal: generated takes of bowed metal, each kept as a pitched sample rooted on its strongest partial,
    # plus the bowed cymbal as the unpitched bed
    d = os.path.join(BANK, 'bowed_metal'); os.makedirs(d, exist_ok=True)
    smp = {}
    made = []
    for n in a.bowed:
        x, rec = sa_take(n)
        x = trim_onset(x, -40)
        f = strongest_partial(x)
        root = 69 + 12 * np.log2(f / 440.0)
        m = int(round(root))
        ls, le, ra = D.analyse_sustain(x, 1.2)
        level = np.median(D.env_db(x[int(ls * SR):int(le * SR)], 0.1))
        x = x * D.lin(-20 - level)
        x = D.fades(x, 0, 0.5)
        path = os.path.join(d, '%d.flac' % m)
        D.write(path, x)
        smp[str(m)] = {'file': rel(path), 'root_midi': m, 'tune_cents': round(100 * (root - m), 1), 'loop_s': [ls, le],
                       'release_at_s': ra, 'len_s': round(len(x) / SR, 3), 'strongest_partial_hz': round(f, 1),
                       'made_from': dict(sa_prompt(n), **rec)}
        made.append(n)
        print('bowed_metal', n, 'root %.2f' % root, (ls, le, ra), flush=True)
    x, rec = sa_take(a.bowed_bed)
    x = trim_onset(x, -40)
    x = D.fades(x * D.lin(-20 - np.percentile(D.env_db(x, 0.1), 90) + 3), 0, 0.8)
    D.write(os.path.join(d, 'bed.flac'), x)
    ins['bowed_metal'] = {'kind': 'sampled', 'sustain': True, 'samples': smp, 'bed_file': 'bowed_metal/bed.flac',
                          'bed_made_from': dict(sa_prompt(a.bowed_bed), **rec), 'licence': LIC_SA,
                          'what': 'bowed metal (generated takes: %s), each rooted on its strongest partial; with no midi '
                          'a bed plays the bowed cymbal (%s) as it is' % (', '.join(made), a.bowed_bed),
                          'defaults': {'send': 0.5, 'dry': 0.9, 'attack': 1.5, 'release': 2.5}}


def strongest_partial(x):
    m = D.mono(x)
    a = int(1.0 * SR); seg = m[a:a + int(4 * SR)]
    S = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    fr = np.fft.rfftfreq(len(seg), 1 / SR)
    S[fr < 60] = 0
    return float(fr[int(np.argmax(S))])


# ---------------------------------------------------------------------------------------------- the child's voice

def stretch_pv(x, factor):
    import librosa
    return librosa.effects.time_stretch(D.mono(x), rate=1.0 / factor, n_fft=4096, hop_length=512).astype(np.float32)


def grain_cloud(x, length_s, grain_s=(0.12, 0.28), density=14.0, spread_c=12.0, seed=0, region=None, drift=None):
    """a slow cloud of the voice: short Hann-windowed grains from random places in `region` (s), each a few cents
    off, overlapping, panned a little; the words dissolve into the sound of a child's voice"""
    rng = np.random.default_rng(seed)
    m = D.mono(x)
    a, b = (int(region[0] * SR), int(region[1] * SR)) if region else (0, len(m))
    n = int(length_s * SR)
    out = np.zeros((n + int(0.5 * SR), 2), dtype=np.float32)
    count = int(length_s * density)
    for i in range(count):
        t = rng.uniform(0, length_s)
        g = rng.uniform(*grain_s)
        L = int(g * SR)
        if drift is not None:                                   # the read head drifts slowly through the phrase
            centre = a + (b - a - L) * (0.5 + 0.5 * np.sin(2 * np.pi * t / drift + rng.uniform(-0.6, 0.6)))
            s = int(np.clip(centre + rng.normal(0, 0.08 * SR), a, b - L))
        else:
            s = int(rng.integers(a, max(a + 1, b - L)))
        gr = m[s:s + L]
        cents = rng.normal(0, spread_c)
        gr = D.varispeed(gr, 2 ** (cents / 1200))
        gr = gr * np.hanning(len(gr)).astype(np.float32)
        p = rng.uniform(-0.5, 0.5)
        gl, grr = D.pan_gains(p)
        o = int(t * SR)
        k = min(len(gr), len(out) - o)
        out[o:o + k, 0] += gr[:k] * gl
        out[o:o + k, 1] += gr[:k] * grr
    return out[:n]


def whisperise(x, lifter=36, seed=0):
    """the words without the voice: the voice's spectral envelope (formants, consonants; the harmonics smoothed
    away by liftering the cepstrum) laid on noise, frame by frame, so it is breath shaped like her words"""
    import librosa
    m = D.mono(x)
    n_fft, hop = 2048, 256
    X = librosa.stft(m, n_fft=n_fft, hop_length=hop)
    mag = np.abs(X) + 1e-9
    c = np.fft.irfft(np.log(mag), axis=0)
    c[lifter:-lifter] = 0
    env = np.exp(np.fft.rfft(c, axis=0).real)[:mag.shape[0]]
    rng = np.random.default_rng(seed)
    N = librosa.stft(rng.standard_normal(len(m)).astype(np.float32), n_fft=n_fft, hop_length=hop)
    N = N / (np.abs(N) + 1e-9)
    y = librosa.istft(N * env, hop_length=hop, length=len(m))
    return y.astype(np.float32)


def freeze_vowel(x, t0, t1, length_s, seed=0):
    """hold one sung vowel of hers for as long as asked: a phase-vocoder freeze that wanders slowly among the frames
    of [t0, t1] so the held note keeps her small unsteadiness"""
    import librosa
    m = D.mono(x)
    n_fft, hop = 4096, 512
    X = librosa.stft(m[int(t0 * SR):int(t1 * SR)], n_fft=n_fft, hop_length=hop)
    mag, ph = np.abs(X), np.angle(X)
    k = X.shape[1]
    omega = 2 * np.pi * hop * np.arange(X.shape[0]) / n_fft
    dphi = np.diff(ph, axis=1) - omega[:, None]
    dphi = dphi - 2 * np.pi * np.round(dphi / (2 * np.pi))
    inst = omega[:, None] + dphi                                     # true phase advance per hop, per frame pair
    rng = np.random.default_rng(seed)
    frames = int(length_s * SR / hop) + 4
    pos = (k - 2) / 2.0
    vel = 0.0
    out = np.zeros((X.shape[0], frames), dtype=np.complex64)
    phase = ph[:, int(pos)].copy()
    for j in range(frames):
        vel = 0.97 * vel + rng.normal(0, 0.05)
        pos = float(np.clip(pos + vel, 1, k - 2))
        i0 = int(pos); fr = pos - i0
        mg = (1 - fr) * mag[:, i0] + fr * mag[:, i0 + 1]
        phase = phase + inst[:, min(i0, inst.shape[1] - 1)]
        out[:, j] = mg * np.exp(1j * phase)
    y = librosa.istft(out, hop_length=hop, length=int(length_s * SR))
    return y.astype(np.float32)


def tame(y, ratio=3.0, attack_s=0.008, release_s=0.35, pct=40):
    """keep a voice from leaping out: a compressor with a quick attack and a slow release above the quieter part of
    its sounding level, so an exclaimed word or a consonant out of a pause comes up gently"""
    m = D.mono(y).astype(np.float64)
    a = np.abs(m)
    ka, kr = np.exp(-1 / (attack_s * SR)), np.exp(-1 / (release_s * SR))
    env = np.empty_like(a); e = 0.0
    for i in range(len(a)):                                   # peak follower (a few seconds of audio: fine)
        c = ka if a[i] > e else kr
        e = c * e + (1 - c) * a[i]
        env[i] = e
    live = env[env > env.max() * D.lin(-40)]
    thr = np.percentile(live, pct) if len(live) else env.max()
    g = np.where(env > thr, (env / thr) ** (1.0 / ratio - 1.0), 1.0)
    out = D.as2d(y) * g[:, None].astype(np.float32)
    return out[:, 0] if np.asarray(y).ndim == 1 else out


def far_away(y, wet=0.85, dry=0.2, lp=3200.0, hp=140.0, rt='church_far'):
    """the voice put a long way off in a dark stone space: darkened, mostly reverberation"""
    y = D.as2d(y)
    y = D.highpass(D.lowpass(y, lp), hp)
    ir = D.reverb_ir(rt)
    w = D.convolve(y, ir)
    out = np.zeros_like(w)
    out[:len(y)] += D.to_stereo(y) * dry
    out += w * wet
    out = D.lowpass(out, lp * 1.1)
    return out


def tidy(y, fin, fout, tail_db=-60.0):
    """trim a texture's dead tail, fade it, normalise to -20 dBFS RMS over its sounding part"""
    y = D.as2d(y)
    e = D.env_db(y, 0.05)
    last = np.flatnonzero(e > e.max() + tail_db)
    if len(last):
        y = y[:min(len(y), (last[-1] + 2) * int(0.05 * SR))]
    y = D.fades(y, fin, fout)
    e = D.env_db(y, 0.1)
    lev = np.mean(e[e > e.max() - 20])
    return y * D.lin(-20 - lev)


def build_child(a, bank):
    import librosa
    ins = bank['instruments']
    d = os.path.join(BANK, 'child'); os.makedirs(d, exist_ok=True)
    srcA = os.path.join(ROOT, 'out', 'takes', 'T01_girl_voice.mp3')
    srcB = os.path.join(ROOT, 'out', 'takes', 'CHILD_C5_t1.mp4')
    tmp = os.path.join(GEN, 'CHILD_C5_t1.voice.wav')
    if not os.path.exists(tmp):
        import subprocess
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', srcB, '-vn', '-ac', '1', '-ar', str(SR), '-c:a',
                        'pcm_f32le', tmp], check=True)
    A = D.highpass(D.read(srcA)[:, :1], 110, 2)[:, 0]
    B = D.highpass(D.read(tmp)[:, :1], 110, 2)[:, 0]
    A = A[int(0.30 * SR):int(4.05 * SR)]          # "and a partridge in a pear tree" (0.39 to 3.9 s in the take)
    B = B[int(1.00 * SR):int(4.15 * SR)]          # "Five... gold... rings!" (1.05 to 4.1 s)
    A = D.fades(A, 0.05, 0.12)[:, 0]
    B = D.fades(B, 0.05, 0.12)[:, 0]
    made = {}

    def keep(name, y, what, root=None, loop=False, sources=('A',)):
        p = os.path.join(d, name + '.flac')
        D.write(p, y)
        made[name] = {'kind': 'bed', 'file': rel(p), 'loop': loop, 'root_midi': root, 'what': what,
                      'len_s': round(len(y) / SR, 2), 'licence': LIC_OWN,
                      'made_from': [{'A': 'out/takes/T01_girl_voice.mp3', 'B': 'out/takes/CHILD_C5_t1.mp4'}[s]
                                    for s in sources],
                      'defaults': {'send': 0.25, 'dry': 1.0}}
        print(name, round(len(y) / SR, 1), 's', flush=True)

    def pitch(y, lo=180, hi=900):
        return D.measure_pitch(y, lo, hi)

    # 1. the ghost of the melody: her phrase at half speed, pitch kept, far off in the dark
    g = far_away(tame(stretch_pv(A, 2.0)), wet=0.9, dry=0.18, lp=2800)
    keep('child_ghost_partridge', tidy(g, 1.2, 3.0),
         '"and a partridge in a pear tree" at half speed, her pitch kept, far away under a long dark reverb',
         root=round(pitch(A), 2))
    g = far_away(tame(stretch_pv(B, 2.0), 4.0), wet=0.9, dry=0.18, lp=2600)
    keep('child_ghost_rings', tidy(g, 1.2, 3.0), '"Five gold rings" at half speed, pitch kept, far away',
         root=round(pitch(B), 2), sources=('B',))
    # 2. reversed: the phrase backwards, slowed a little, the reverb after it (it breathes out of the dark, no swell
    # into a hit)
    r = far_away(tame(stretch_pv(A[::-1].copy(), 1.5)), wet=0.85, dry=0.25, lp=2600)
    keep('child_reverse_partridge', tidy(r, 1.5, 3.0), 'the partridge phrase reversed, at two-thirds speed, far away')
    r = far_away(tame(stretch_pv(B[::-1].copy(), 1.5), 4.0), wet=0.85, dry=0.25, lp=2400)
    keep('child_reverse_rings', tidy(r, 1.5, 3.0), '"Five gold rings" reversed, at two-thirds speed, far away',
         sources=('B',))
    # 3. slowed like a tape running down: half speed and an octave lower, then a quarter speed, pitch kept
    s = far_away(tame(D.varispeed(A, 0.5)), wet=0.8, dry=0.25, lp=2200, hp=90)
    keep('child_slow_partridge', tidy(s, 2.0, 3.0), 'the partridge phrase at half speed like slowed tape (an octave '
         'lower), dark and far', root=round(pitch(A) - 12, 2))
    s = far_away(tame(stretch_pv(B, 4.0), 4.0), wet=0.85, dry=0.2, lp=2400)
    keep('child_stretch_rings', tidy(s, 2.5, 4.0), '"Five gold rings" stretched to a quarter speed with her pitch kept: '
         'three long held vowels, far', root=round(pitch(B), 2), sources=('B',))
    s = far_away(tame(librosa.effects.pitch_shift(stretch_pv(A, 3.0), sr=SR, n_steps=-5).astype(np.float32)),
                 wet=0.85, dry=0.2, lp=2200)
    keep('child_low_partridge', tidy(s, 2.5, 4.0), 'the partridge phrase at a third of its speed and a fourth lower, '
         'far', root=round(pitch(A) - 5, 2))
    # 4. the smear: a 24 s seamless cloud of grains from her phrase, words gone, her voice left
    for name, src, region, root_src, srcs in (('child_smear_partridge', A, (0.1, 3.6), A, ('A',)),
                                               ('child_smear_rings', B, (0.1, 3.0), B, ('B',))):
        c = grain_cloud(src, 26.0, density=16, seed=5, region=region, drift=9.0)
        c = D.loopify(c, 2.0)
        c = far_away(c, wet=0.65, dry=0.45, lp=3400)
        # wrap the reverb tail back to the start so the loop stays seamless
        n = int(24.0 * SR)
        loopd = c[:n].copy(); tail = c[n:]
        loopd[:len(tail)] += tail[:n]
        loopd = loopd * D.lin(-20 - D.db(D.rms(loopd)))
        keep(name, loopd, 'a slow cloud of grains of her voice (%s), the words dissolved, 24 s seamless loop'
             % ('the partridge phrase' if src is A else '"Five gold rings"'), root=round(pitch(root_src), 2),
             loop=True, sources=srcs)
    # 5. breath: the words as a whisper (her formants on breath), slowed by half, close but soft
    w = whisperise(A, seed=3)
    w = tame(stretch_pv(w, 1.5), 4.0, release_s=0.6)
    w = D.highpass(D.lowpass(w, 6000), 700)
    w = far_away(w, wet=0.5, dry=0.6, lp=6000, hp=600, rt='church')
    keep('child_whisper_partridge', tidy(w, 0.6, 2.0), 'the partridge phrase as breath only, no voice, at two-thirds '
         'speed, a little room')
    w = whisperise(B, seed=4)
    w = tame(stretch_pv(w, 1.5), 4.0, release_s=0.6)
    w = D.highpass(D.lowpass(w, 6000), 700)
    w = far_away(w, wet=0.5, dry=0.6, lp=6000, hp=600, rt='church')
    keep('child_whisper_rings', tidy(w, 0.6, 2.0), '"Five gold rings" as breath only, two-thirds speed',
         sources=('B',))
    # 6. a held note of hers: the last vowel of "pear tree" and of "rings" frozen, 24 s seamless, far
    for name, src, (t0, t1), srcs, what in (
            ('child_hum_tree', A, (3.05, 3.55), ('A',), 'the "ee" of "pear tree" held on, about middle C'),
            ('child_hum_rings', B, (2.20, 2.85), ('B',), 'the "i" of "rings" held on, about F above middle C')):
        z = freeze_vowel(src, t0, t1, 27.0, seed=2)
        z = D.lowpass(z, 4500)
        z = D.loopify(z, 3.0)
        z = far_away(z, wet=0.7, dry=0.45, lp=3800)
        n = int(24.0 * SR)
        loopd = z[:n].copy(); tail = z[n:]
        loopd[:len(tail)] += tail[:n]
        loopd = loopd * D.lin(-20 - D.db(D.rms(loopd)))
        r = D.measure_pitch(loopd, 180, 700)
        keep(name, loopd, what + ', 24 s seamless loop, far', root=round(r, 2) if r else None, loop=True, sources=srcs)
    ins.update(made)


# ---------------------------------------------------------------------------------------------- the radio band

SILENT_NIGHT = [  # (bar, beat in eighths 0-5, length in eighths, melody midi in C); 6/8, 8 bars
    (0, 0, 1.5, 67), (0, 1.5, .5, 69), (0, 2, 1, 67), (0, 3, 3, 64),
    (1, 0, 1.5, 67), (1, 1.5, .5, 69), (1, 2, 1, 67), (1, 3, 3, 64),
    (2, 0, 2, 74), (2, 2, 1, 74), (2, 3, 3, 71),
    (3, 0, 2, 72), (3, 2, 1, 72), (3, 3, 3, 67),
    (4, 0, 2, 69), (4, 2, 1, 69), (4, 3, 1.5, 72), (4, 4.5, .5, 71), (4, 5, 1, 69),
    (5, 0, 1.5, 67), (5, 1.5, .5, 69), (5, 2, 1, 67), (5, 3, 3, 64),
    (6, 0, 2, 69), (6, 2, 1, 69), (6, 3, 1.5, 72), (6, 4.5, .5, 71), (6, 5, 1, 69),
    (7, 0, 1.5, 67), (7, 1.5, .5, 69), (7, 2, 1, 67), (7, 3, 3, 64),
]
CHORDS = {0: 'C', 1: 'C', 2: 'G7', 3: 'C', 4: 'F', 5: 'C', 6: 'F', 7: 'C'}
VOICING = {  # horn (alto), trombone (tenor), tuba (bass), in C; held for the bar
    'C': (64, 55, 36), 'G7': (65, 59, 43), 'F': (65, 60, 41)}


def brass_samples(a):
    sets = {}
    vs = os.path.join(a.vsco, 'Brass')
    def load(paths, nominal_fn, mono=False):
        out = []
        for p in paths:
            m = nominal_fn(os.path.basename(p))
            x = D.read(p)
            if mono:
                x = D.mono(x)[:, None]
            x = trim_onset(x, -45)
            ls, le, ra = D.analyse_sustain(x, 1.0)
            lev = np.median(D.env_db(x[int(ls * SR):int(le * SR)], 0.1))
            out.append(D.Sample(x * D.lin(-20 - lev), m, (ls, le), ra, True))
        return out
    sets['trumpet'] = load(sorted(glob.glob(os.path.join(a.tonejs, 'tonejs-instrument-trumpet-wav', 'package', '*.wav'))),
                           lambda n: midi_of(n[:-4]), mono=True)
    sets['horn'] = load(sorted(glob.glob(os.path.join(vs, 'F Horn', 'sus', '*_v2_1.wav'))),
                        lambda n: midi_of(n.split('_')[2], +1))
    sets['trombone'] = load(sorted(glob.glob(os.path.join(vs, 'Tenor Trombone', 'sus', '*_v2_1.wav'))),
                            lambda n: midi_of(n.split('_')[2], +1))
    sets['tuba'] = load(sorted(glob.glob(os.path.join(vs, 'Tuba', 'sus', '*_v2_rr1_Mid.wav'))),
                        lambda n: midi_of(n.split('_')[2], +1))
    return sets


def nearest(samples, midi):
    return min(samples, key=lambda s: abs(s.root - midi) + (0.2 if s.root < midi else 0))


def build_radio(a, bank):
    import radio_far
    sets = brass_samples(a)
    rng = np.random.default_rng(1818)
    key = -2                                     # into B flat, as a brass band plays it
    bar = 2.5                                    # dotted crotchet = 48: eight bars, 20 s
    eighth = bar / 6
    loop_n = int(8 * bar * SR)
    buf = np.zeros((loop_n + int(6 * SR), 2), dtype=np.float32)

    def put(inst, midi, t, dur, vel, pan):
        s = nearest(sets[inst], midi)
        y = D.render_sample_note(s, midi + rng.normal(0, 0.04), dur, attack=0.03, release=0.25, rng=rng)
        y = D.place(y * vel, pan, 0.6)
        o = int(max(0, t + rng.normal(0, 0.012)) * SR)
        buf[o:o + len(y)] += y[:len(buf) - o]
    for b, beat, ln, m in SILENT_NIGHT:
        t = b * bar + beat * eighth
        put('trumpet', m + key, t, ln * eighth * 0.93, 0.9 * rng.uniform(0.85, 1.0), -0.15)
    for b in range(8):
        hn, tb, tu = VOICING[CHORDS[b]]
        t = b * bar
        put('horn', hn + key, t, bar * 0.96, 0.55, 0.25)
        put('trombone', tb + key, t, bar * 0.96, 0.55, 0.1)
        put('tuba', tu + key, t, bar * 0.48, 0.7, 0.0)
        put('tuba', tu + key + (7 if CHORDS[b] != 'G7' else -5), t + bar / 2, bar * 0.46, 0.6, 0.0)
    band = D.mono(buf)
    # wrap what rings past the eighth bar back onto the start: a seamless loop
    loop = band[:loop_n].copy()
    tail = band[loop_n:]
    loop[:len(tail)] += tail[:loop_n]
    # through a cheap radio's small speaker, then down a hard corridor, then far off (tools/radio_far.py, the same
    # treatment take 1's radio has); processed over two turns of the loop so the room's tail wraps too
    two = np.concatenate([loop, loop])
    sp = radio_far.speaker(two, SR)
    hiss = np.random.default_rng(5).standard_normal(len(two)) * 0.012
    hiss = signal.sosfilt(signal.butter(2, [900, 5000], 'bandpass', fs=SR, output='sos'), hiss)
    ir = radio_far.corridor_ir(SR, np.random.default_rng(12))
    y = radio_far.far(sp + hiss, SR, ir)
    y = y[loop_n:2 * loop_n]
    y = y * D.lin(-20 - D.db(D.rms(y)))
    d = os.path.join(BANK, 'beds'); os.makedirs(d, exist_ok=True)
    D.write(os.path.join(d, 'radio_band.flac'), y[:, None])
    D.write(os.path.join(GEN, 'radio_band_dry.wav'), band, subtype='FLOAT')
    bank['instruments']['radio_band'] = {
        'kind': 'bed', 'file': 'beds/radio_band.flac', 'loop': True, 'licence': LIC_VSCO + '; trumpet ' + LIC_TONEJS,
        'what': '"Silent Night" (Gruber, public domain; harmony written here) for trumpet, horn, trombone and tuba from '
                'samples, B flat, dotted crotchet 48, eight bars, 20.0 s seamless loop, through a cheap radio\'s '
                'speaker and down a hard corridor (tools/radio_far.py), mono',
        'defaults': {'send': 0.0, 'dry': 1.0}}
    print('radio_band', round(len(y) / SR, 2), 's', flush=True)


# ---------------------------------------------------------------------------------------------- synthesised

def add_synths(bank):
    ins = bank['instruments']
    ins['music_box'] = {'kind': 'synth', 'licence': LIC_OWN,
                        'what': 'comb-and-pin music box, synthesised per note (tools/score_dsp.py music_box_note): a '
                                'clamped tine\'s four bending modes as beating pairs, a 2 ms pluck, the pin\'s click, a '
                                'small wooden box; every tine a fixed few cents off (an old comb). Rings 1 to 2.5 s by '
                                'register; dur longer than that is not held',
                        'defaults': {'send': 0.0, 'dry': 1.0}}
    ins['sub'] = {'kind': 'synth', 'licence': LIC_OWN,
                  'what': 'sub-bass drone, synthesised (score_dsp.sub_drone): two sines a fifth of a hertz apart, a '
                          'trace of the octave, a slow drift; meant for 30 to 60 Hz (MIDI 23 to 35)',
                  'defaults': {'send': 0.0, 'dry': 1.0, 'attack': 3.0, 'release': 3.0}}


# ---------------------------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--vsco', required=False)
    ap.add_argument('--tonejs', required=False)
    ap.add_argument('--salamander', required=False)
    ap.add_argument('--only', default='samples,beds,child,radio')
    ap.add_argument('--bowed', nargs='*', default=['bowed_sheet_s31', 'bowed_sheet_s32', 'crotale_bowed_s81'])
    ap.add_argument('--bowed-bed', default='bowed_cymbal_s12')
    a = ap.parse_args()
    os.makedirs(BANK, exist_ok=True)
    path = os.path.join(BANK, 'bank.json')
    bank = json.load(open(path)) if os.path.exists(path) else {}
    bank.update({'sr': SR, 'made_by': 'tools/score_bank.py', 'level': 'every file is normalised so that its steady '
                 'part (a sustained note\'s loop, a struck note\'s first second, a bed\'s whole) sits at -20 dBFS RMS',
                 'files': 'paths are relative to this folder; sampled notes are <midi>.flac or <midi>_<layer>.flac',
                 'instruments': bank.get('instruments', {})})
    only = set(a.only.split(','))
    if 'samples' in only:
        build_samples(a, bank)
    if 'beds' in only:
        build_beds(a, bank)
    if 'child' in only:
        build_child(a, bank)
    if 'radio' in only:
        build_radio(a, bank)
    add_synths(bank)
    for name in ('piano', 'piano_upright'):
        pno = bank['instruments'].get(name)
        if not pno:
            continue
        # a piano is stretch-tuned (its top a little sharp, its bottom a little flat); keep that, but smoothly, so
        # notes played between two recordings do not jump: the renderer aims at equal temperament plus this curve
        ms = sorted(pno['samples'], key=float)
        xs = [float(m) for m in ms]
        ys = [(pno['samples'][m]['layers']['mf'] if 'layers' in pno['samples'][m] else pno['samples'][m])['tune_cents']
              for m in ms]
        pno['stretch_poly'] = [round(float(c), 8) for c in np.polyfit(xs, ys, 2)]
    with open(path, 'w') as f:
        json.dump(bank, f, indent=1)
    print('wrote', path, 'with', len(bank['instruments']), 'instruments')


if __name__ == '__main__':
    main()
