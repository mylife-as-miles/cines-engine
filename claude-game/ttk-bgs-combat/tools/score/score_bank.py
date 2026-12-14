#!/usr/bin/env python3
"""BGS fight score: build the sound bank the renderer (score_render.py) plays from. Free, made here.
Adapted from TWELVE's tools/score_bank.py (cines-engine, ai-film/twelve): the same preparation of each recorded
note (onset trimmed, levelled, its loop region and release found, its tuning measured), for an action orchestra.

    python -I tools/score/score_bank.py --src SRC_DIR [--bank BANK_DIR] [--only NAME,NAME]

SRC_DIR holds the downloaded packages, unpacked, read only as audio (never run):
  minicut-music-samples-1-1.0.0/package/VSCO-2-CE, minicut-music-samples-2-1.0.0/package/VSCO-2-CE (npm
      @minicut/music-samples-1 and -2 1.0.0: VSCO-2-CE files byte for byte, CC0) and .../package/VCSL (CC0)
  vsco-git/  a sparse checkout of github.com/sgossner/VSCO-2-CE (master 4403009, CC0) for the articulations the
      npm packages leave out (spiccato and pizzicato sections, trumpet, staccato brass, the rest of the percussion);
      a file found in the npm packages is read from there first
  tonejs-instrument-contrabass-wav-1.1.0/package (npm, tonejs-instruments by Nicholaus Brosowsky, samples CC-BY 3.0)
  audio-samples-piano-velocity{4,8,12}-1.0.5/package/audio (npm @audio-samples/piano-velocity*, Salamander Grand
      Piano V3 by Alexander Holm, CC-BY 3.0)
BANK_DIR (default: env SCORE_BANK or the scratchpad's score/bank) gets <instrument>/*.flac (48 kHz) and bank.json;
bank.json is also copied to audio/score/bank/bank.json beside CREDITS.md (the audio itself is rebuilt, not committed).

Levels: a sustained note's loop region sits at -20 dBFS RMS; a struck or short note's loudest 50 ms at -14 dBFS RMS.
Pitch: VSCO names some sets an octave low; every note's pitch is measured (YIN) and each set's octave is the
majority vote of its notes; a note's tuning is kept in cents when it was measured within 45 cents of its root.
"""
import argparse, glob, hashlib, json, os, re, shutil, sys

import numpy as np
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score_dsp as D                                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRATCH = os.environ.get('SCORE_SCRATCH', '/tmp/claude-0/-home-user/95fff3c4-43c8-5b0b-9d7b-75c96eb3ae8e/scratchpad/score')
SR = D.SR
NOTE = {'C': 0, 'C#': 1, 'Cs': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Ds': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Fs': 6,
        'Gb': 6, 'G': 7, 'G#': 8, 'Gs': 8, 'Ab': 8, 'A': 9, 'A#': 10, 'As': 10, 'Bb': 10, 'B': 11}
LIC_VSCO = 'CC0 1.0 (VSCO-2-CE, Versilian Studios: recorded by Sam Gossner and Simon Dalzell; cutting by Elan Hickler)'
LIC_VCSL = 'CC0 1.0 (VCSL, Versilian Community Sample Library, Sam Gossner)'
LIC_TONEJS = 'CC-BY 3.0 (tonejs-instruments by Nicholaus P. Brosowsky; these notes recorded by Versilian Studios)'
LIC_SAL = 'CC-BY 3.0 (Salamander Grand Piano V3 by Alexander Holm)'
LIC_OWN = "the production's own (synthesised in code, or layered here from the CC0 recordings named)"


class Src:
    def __init__(self, root):
        self.root = root
        self.npm = [os.path.join(root, 'minicut-music-samples-%d-1.0.0' % i, 'package', 'VSCO-2-CE') for i in (1, 2)]
        self.git = os.path.join(root, 'vsco-git')

    def vsco(self, rel):
        for i, base in enumerate(self.npm):
            p = os.path.join(base, rel)
            if os.path.exists(p):
                return p, 'npm @minicut/music-samples-%d 1.0.0' % (i + 1)
        p = os.path.join(self.git, rel)
        if os.path.exists(p):
            return p, 'github sgossner/VSCO-2-CE master 4403009'
        raise FileNotFoundError(rel)

    def vsco_glob(self, rel_dir, pattern):
        names = set()
        for base in self.npm + [self.git]:
            for f in glob.glob(os.path.join(base, rel_dir, pattern)):
                names.add(os.path.basename(f))
        return [self.vsco(os.path.join(rel_dir, n)) for n in sorted(names)]


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def note_midi(name):
    """'A#2' -> 46 as written (octave as named)"""
    m = re.match(r'([A-G](?:#|s|b)?)(-?\d)$', name)
    return 12 * (int(m.group(2)) + 1) + NOTE[m.group(1)]


def trim_onset(x, floor_db=-50.0, pre_s=0.004):
    m = np.abs(D.mono(x))
    thr = m.max() * D.lin(floor_db)
    i = int(np.argmax(m > thr))
    i = max(0, i - int(pre_s * SR))
    y = D.as2d(x)[i:].copy()
    k = int(0.002 * SR)
    y[:k] *= D.rcos(k)[:, None]
    return y


def trim_tail(x, below_db=-62.0):
    e = D.env_db(x, 0.02)
    ok = np.flatnonzero(e > e.max() + below_db)
    end = min(len(x), (ok[-1] + 2) * int(0.02 * SR)) if len(ok) else len(x)
    return D.fades(x[:end], 0, min(0.05, end / SR * 0.2))


def measure(x, lo=25.0, hi=2400.0, t0=0.0, t1=None):
    try:
        return D.measure_pitch(x, lo, hi, t0, t1)
    except Exception:
        return None


def assign_roots(items, kind):
    """items: list of dicts with 'nominal' (as named) and 'measured' (fractional midi or None). Decide the set's
    octave shift by majority, then each note's root and tuning."""
    votes = {}
    for it in items:
        m = it['measured']
        if m is None:
            continue
        d = m - it['nominal']
        k = int(round(d / 12.0))
        if abs(d - 12 * k) < 0.6:
            votes[k] = votes.get(k, 0) + 1
    shift = max(votes, key=votes.get) if votes else 0
    for it in items:
        root = it['nominal'] + 12 * shift
        m = it['measured']
        tune = 0.0
        if m is not None:
            d = ((m - root + 6) % 12) - 6
            if abs(d) < 0.45:
                tune = round(100 * d, 1)
        it['root'] = root
        it['tune_cents'] = tune
    return shift, votes


def rel(bank, p):
    return os.path.relpath(p, bank)


# ---------------------------------------------------------------------------------------------- sustained sets

def prep_sustained(path, max_len=8.0, mono=False):
    x = D.read(path)
    if mono:
        x = D.mono(x)[:, None]
    x = trim_onset(x, -45)
    if max_len and len(x) > max_len * SR:
        x = D.fades(x[:int(max_len * SR)], 0, 0.6)
    ls, le, ra = D.analyse_sustain(x, 1.0)
    level = np.median(D.env_db(x[int(ls * SR):int(le * SR)], 0.1))
    x = x * D.lin(-20.0 - level)
    return x, (ls, le, ra)


def build_sustained(bank, ins, name, files, layer_of, nominal_of, lic, what, layers, defaults, mono=False,
                    max_len=8.0, lo=25.0, hi=2400.0):
    """files: [(path, provenance)]; layer_of(basename) -> tag; nominal_of(basename) -> midi as named"""
    d = os.path.join(bank, name); os.makedirs(d, exist_ok=True)
    items = []
    for p, prov in files:
        b = os.path.basename(p)
        tag = layer_of(b)
        if tag is None:
            continue
        x, (ls, le, ra) = prep_sustained(p, max_len, mono)
        nom = nominal_of(b)
        f = 440 * 2 ** ((nom - 69) / 12)
        m = measure(x, lo, hi, ls, le)
        items.append(dict(x=x, loop=(ls, le), ra=ra, nominal=nom, measured=m, tag=tag, src=b, prov=prov,
                          sha=sha(p)))
    shift, votes = assign_roots(items, 'sus')
    smp = {}
    for it in items:
        out = os.path.join(d, '%d_%s.flac' % (it['root'], it['tag']))
        D.write(out, it['x'])
        meta = {'file': rel(bank, out), 'root_midi': it['root'], 'tune_cents': it['tune_cents'],
                'loop_s': list(it['loop']), 'release_at_s': it['ra'], 'len_s': round(len(it['x']) / SR, 3),
                'source': it['src'], 'from': it['prov'], 'source_sha256_16': it['sha']}
        e = smp.setdefault(str(it['root']), {'layers': {}})
        e['layers'].setdefault(it['tag'], []).append(meta)
    for k, e in smp.items():                                    # a missing layer borrows its neighbour's recording
        for tag, _ in layers:
            if tag not in e['layers']:
                e['layers'][tag] = next(v for t, _ in layers for tt, v in e['layers'].items() if tt == t)
    ins[name] = {'kind': 'sampled', 'sustain': True, 'layers': layers, 'samples': smp, 'licence': lic, 'what': what,
                 'octave_shift_from_names': shift, 'defaults': defaults}
    print('%-10s %2d notes, octave %+d (votes %s), tunings %s' % (name, len(smp), shift, votes,
          sorted(set(round(i['tune_cents']) for i in items))[:12]), flush=True)


# ---------------------------------------------------------------------------------------------- short / struck sets

def prep_struck(path, max_len, mono=False, floor_db=-50.0):
    x = D.read(path)
    if mono:
        x = D.mono(x)[:, None]
    x = trim_onset(x, floor_db)
    if len(x) > max_len * SR:
        x = D.fades(x[:int(max_len * SR)], 0, min(0.5, max_len * 0.3))
    x = trim_tail(x)
    x = x * D.lin(-14.0 - D.db(D.peak_rms(x)))
    return x


def build_struck(bank, ins, name, files, key_of, lic, what, layers, defaults, max_len=1.5, pitched=True,
                 mono=False, lo=25.0, hi=2400.0, window=(0.02, 0.3), fixed_root=None):
    """files: [(path, provenance)]; key_of(basename) -> (nominal midi or None, layer tag, rr index) or None"""
    d = os.path.join(bank, name); os.makedirs(d, exist_ok=True)
    items = []
    for p, prov in files:
        b = os.path.basename(p)
        k = key_of(b)
        if k is None:
            continue
        nom, tag, rr = k
        x = prep_struck(p, max_len, mono)
        m = measure(x, lo, hi, window[0], min(window[1], len(x) / SR)) if pitched else None
        items.append(dict(x=x, nominal=nom if pitched else 60, measured=m, tag=tag, rr=rr, src=b, prov=prov,
                          sha=sha(p)))
    if pitched and fixed_root is None:
        shift, votes = assign_roots(items, 'struck')
    else:
        shift, votes = 0, {}
        for it in items:
            it['root'] = it['nominal']; it['tune_cents'] = 0.0
    smp = {}
    for it in items:
        out = os.path.join(d, '%d_%s_%d.flac' % (it['root'], it['tag'], it['rr']))
        D.write(out, it['x'])
        meta = {'file': rel(bank, out), 'root_midi': it['root'], 'tune_cents': it['tune_cents'],
                'len_s': round(len(it['x']) / SR, 3), 'source': it['src'], 'from': it['prov'],
                'source_sha256_16': it['sha']}
        e = smp.setdefault(str(it['root']), {'layers': {}})
        e['layers'].setdefault(it['tag'], []).append(meta)
    for k, e in smp.items():
        for tag, _ in layers:
            if tag not in e['layers']:
                order = [t for t, _ in layers]
                i = order.index(tag)
                near = sorted(e['layers'], key=lambda t: abs(order.index(t) - i) if t in order else 99)
                e['layers'][tag] = e['layers'][near[0]]
    ins[name] = {'kind': 'sampled', 'sustain': False, 'layers': layers, 'samples': smp, 'licence': lic, 'what': what,
                 'pitched': pitched, 'octave_shift_from_names': shift, 'defaults': defaults}
    print('%-10s %2d keys, %d files, octave %+d (votes %s)' % (name, len(smp), len(items), shift, votes), flush=True)


def rx(pattern, layer_map=None, rr_default=1):
    """a key_of() from a regex with groups note, vel and rr"""
    r = re.compile(pattern)

    def key_of(b):
        m = r.search(b)
        if not m:
            return None
        g = m.groupdict()
        v = g.get('vel')
        tag = layer_map.get(v) if layer_map else v
        if tag is None:
            return None
        nom = note_midi(g['note']) if g.get('note') else 60
        return nom, tag, int(g.get('rr') or rr_default)
    return key_of


# ---------------------------------------------------------------------------------------------- percussion

def timp_pitch(x):
    """a timpani's note: its principal tone, the (1,1) mode, found as the lowest strong spectral peak (40 to 400 Hz,
    within 18 dB of the loudest, 0.1 to 1.0 s after the stroke) that has the (2,1) mode about a fifth above it"""
    from scipy.signal import find_peaks
    m = D.mono(x)
    i = int(np.argmax(np.abs(m) > np.abs(m).max() * 0.05))
    seg = m[i + int(0.1 * SR):i + int(1.0 * SR)]
    S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), n=1 << 18))
    fr = np.fft.rfftfreq(1 << 18, 1 / SR)
    band = (fr > 40) & (fr < 600)
    S, fr = S[band], fr[band]
    pk, _ = find_peaks(S, height=S.max() * D.lin(-18), distance=200)
    freqs = sorted(fr[pk])
    for f in freqs:
        if f < 400 and any(abs(g / f - 1.5) < 0.06 for g in freqs):
            return 69 + 12 * np.log2(f / 440.0)
    return 69 + 12 * np.log2(freqs[0] / 440.0)


def build_timpani(bank, ins, src):
    d = os.path.join(bank, 'timp'); os.makedirs(d, exist_ok=True)
    files = src.vsco_glob('Percussion/Timpani', 'Timpani*_Hit_*.wav')
    pitch = {}
    for p, prov in files:
        b = os.path.basename(p)
        if '_v3_rr1' in b:
            drum = int(re.match(r'Timpani(\d)', b).group(1))
            pitch[drum] = timp_pitch(D.read(p))
    smp = {}
    lmap = {'v1': 'p', 'v3': 'mf', 'v4': 'f'}
    for p, prov in files:
        b = os.path.basename(p)
        m = re.match(r'Timpani(\d)_Hit_(v\d)_rr(\d)', b)
        drum, v, rr = int(m.group(1)), m.group(2), int(m.group(3))
        x = prep_struck(p, 4.0)
        root = int(round(pitch[drum]))
        tune = round(100 * (pitch[drum] - root), 1)
        out = os.path.join(d, '%d_%s_%d.flac' % (root, lmap[v], rr))
        D.write(out, x)
        e = smp.setdefault(str(root), {'layers': {}})
        e['layers'].setdefault(lmap[v], []).append({'file': rel(bank, out), 'root_midi': root, 'tune_cents': tune,
                                                   'len_s': round(len(x) / SR, 3), 'source': b, 'from': prov,
                                                   'source_sha256_16': sha(p)})
    for e in smp.values():
        for tag in ('p', 'mf', 'f'):
            if tag not in e['layers']:
                e['layers'][tag] = e['layers'].get('mf') or next(iter(e['layers'].values()))
    ins['timp'] = {'kind': 'sampled', 'sustain': False, 'layers': [['p', 0.45], ['mf', 0.8], ['f', 1.01]],
                   'samples': smp, 'licence': LIC_VSCO, 'pitched': True, 'max_shift': 4,
                   'what': 'VSCO-2-CE timpani, five drums (pitches measured: %s), hits at three dynamics, two round '
                           'robins; a note is played on the nearest drum, retuned' % ', '.join(
                               '%.1f' % pitch[k] for k in sorted(pitch)),
                   'defaults': {'send': 0.28, 'dry': 1.0, 'width': 0.7}}
    print('timp', {k: round(v, 2) for k, v in pitch.items()}, flush=True)
    # rolls: sustained, per drum, mf (v3) and f (v5 or v4)
    d = os.path.join(bank, 'timp_roll'); os.makedirs(d, exist_ok=True)
    smp = {}
    for p, prov in src.vsco_glob('Percussion/Timpani/Rolls', 'Timpani*_Roll_*.wav'):
        b = os.path.basename(p)
        m = re.match(r'Timpani(\d)_Roll_(v\d)', b)
        drum, v = int(m.group(1)), m.group(2)
        tag = 'mf' if v == 'v3' else 'f'
        x, (ls, le, ra) = prep_sustained(p, 9.0)
        root = int(round(pitch[drum])); tune = round(100 * (pitch[drum] - root), 1)
        out = os.path.join(d, '%d_%s.flac' % (root, tag))
        D.write(out, x)
        e = smp.setdefault(str(root), {'layers': {}})
        e['layers'].setdefault(tag, []).append({'file': rel(bank, out), 'root_midi': root, 'tune_cents': tune,
                                                'loop_s': [ls, le], 'release_at_s': ra, 'len_s': round(len(x) / SR, 3),
                                                'source': b, 'from': prov, 'source_sha256_16': sha(p)})
    ins['timp_roll'] = {'kind': 'sampled', 'sustain': True, 'layers': [['mf', 0.6], ['f', 1.01]], 'samples': smp,
                        'licence': LIC_VSCO, 'max_shift': 4,
                        'what': 'VSCO-2-CE timpani rolls on the same five drums, two dynamics, sustained by looping '
                                'their steady part; shape a crescendo with attack and gain',
                        'defaults': {'send': 0.3, 'dry': 1.0, 'width': 0.7}}


def mix_layers(parts):
    """[(audio, gain_db, delay_s, cents)] -> one mono-or-stereo hit"""
    ys = []
    for x, g, dl, c in parts:
        y = D.varispeed(D.to_stereo(x), 2 ** (c / 1200.0)) if c else D.to_stereo(x)
        y = np.concatenate([np.zeros((int(dl * SR), 2), np.float32), y]) * D.lin(g)
        ys.append(y)
    n = max(len(y) for y in ys)
    return sum(np.pad(y, ((0, n - len(y)), (0, 0))) for y in ys)


def build_taiko(bank, ins, src):
    """An ensemble "taiko" from layered CC0 low drums: the giant hand drum played with a mallet (the deep body), the
    same drum with sticks (the crack), the concert bass drum (the floor) and the lower tenor drum (the slap), each a
    few milliseconds apart and a few cents off, as several players would be."""
    G = 'VSCO 1 Percussion/drums/other/ethnic/giant'
    mallet = {k: src.vsco(G + '/mallet/EthnicLargeMallet_hit_%s.wav' % k) for k in ('pp_1', 'mf_1', 'f_1', 'ff_1', 'ff_2')}
    sticks = {k: src.vsco(G + '/sticks/EthnicLargeSticks_hit_%s.wav' % k) for k in ('p_1', 'mf_1', 'mf_2', 'f_1', 'f_2', 'fff_1')}
    bd = {k: src.vsco('Percussion/BDrumNewhit_%s_Sum.wav' % k) for k in ('v2_rr1', 'v2_rr2', 'v4_rr1', 'v4_rr2', 'v6_rr1', 'v6_rr2', 'v7_rr1', 'v7_rr2')}
    tn = {k: src.vsco('VSCO 1 Percussion/drums/tenor/tenor_lower/tenor_%s.wav' % k) for k in ('pp_1', 'pp_2', 'mf_1', 'mf_2', 'mf_3', 'mf_4', 'ff_1', 'ff_2', 'ff_3', 'fff_1', 'fff_2')}
    load = lambda pp: prep_struck(pp[0], 3.0)                                       # noqa: E731
    recipes = {
        'p': [('pp_1', 'p_1', 'v2_rr1', 'pp_1'), ('pp_1', 'p_1', 'v2_rr2', 'pp_2'), ('mf_1', 'p_1', 'v2_rr1', 'pp_2'),
              ('pp_1', 'mf_1', 'v2_rr2', 'pp_1')],
        'mf': [('mf_1', 'mf_1', 'v4_rr1', 'mf_1'), ('mf_1', 'mf_2', 'v4_rr2', 'mf_2'), ('f_1', 'mf_1', 'v4_rr2', 'mf_3'),
               ('f_1', 'mf_2', 'v4_rr1', 'mf_4')],
        'f': [('f_1', 'f_1', 'v6_rr1', 'ff_1'), ('ff_1', 'f_2', 'v6_rr2', 'ff_2'), ('ff_2', 'f_1', 'v6_rr2', 'ff_3'),
              ('f_1', 'f_2', 'v6_rr1', 'ff_2')],
        'ff': [('ff_1', 'fff_1', 'v7_rr1', 'fff_1'), ('ff_2', 'f_2', 'v7_rr2', 'fff_2'), ('ff_1', 'f_1', 'v7_rr2', 'ff_1'),
               ('ff_2', 'fff_1', 'v7_rr1', 'fff_2')],
    }
    d = os.path.join(bank, 'taiko'); os.makedirs(d, exist_ok=True)
    rng = np.random.default_rng(808)
    layers = {}
    used = set()
    for tag, rs in recipes.items():
        for i, (a, b, c, e) in enumerate(rs):
            parts = [(load(mallet[a]), 0.0, 0.0, rng.uniform(-30, 30)),
                     (load(sticks[b]), -6.0 if tag in ('p', 'mf') else -4.0, rng.uniform(0.002, 0.008), rng.uniform(-40, 40)),
                     (load(bd[c]), -2.0, rng.uniform(0.0, 0.006), rng.uniform(-60, 0)),
                     (load(tn[e]), -9.0, rng.uniform(0.004, 0.012), rng.uniform(-50, 50))]
            used |= {mallet[a], sticks[b], bd[c], tn[e]}
            y = mix_layers(parts)
            y = D.lowpass(y, 9000)
            y = trim_tail(y)
            y = y * D.lin(-14.0 - D.db(D.peak_rms(y)))
            out = os.path.join(d, '60_%s_%d.flac' % (tag, i + 1))
            D.write(out, y)
            layers.setdefault(tag, []).append({'file': rel(bank, out), 'root_midi': 60, 'tune_cents': 0.0,
                                               'len_s': round(len(y) / SR, 3), 'source': '+'.join(
                                                   os.path.basename(pp[0]) for pp in (mallet[a], sticks[b], bd[c], tn[e]))})
    ins['taiko'] = {'kind': 'sampled', 'sustain': False, 'pitched': False,
                    'layers': [['p', 0.35], ['mf', 0.6], ['f', 0.85], ['ff', 1.01]], 'samples': {'60': {'layers': layers}},
                    'licence': LIC_OWN + '; the drums ' + LIC_VSCO,
                    'what': 'ensemble "taiko" layered here: VSCO 1 giant hand drum (mallet and sticks), the VSCO-2-CE '
                            'concert bass drum and the lower tenor drum, 2 to 12 ms apart and a few cents off; four '
                            'dynamics, four round robins',
                    'made_from': sorted({'%s (%s, sha256 %s)' % (os.path.basename(p), prov, sha(p)) for p, prov in used}),
                    'defaults': {'send': 0.16, 'dry': 1.0, 'width': 0.8}}
    print('taiko', {k: len(v) for k, v in layers.items()}, flush=True)


def build_perc(bank, ins, src):
    def single(name, files, key_of, layers, what, defaults, max_len, lic=LIC_VSCO):
        build_struck(bank, ins, name, files, key_of, lic, what, layers, defaults, max_len=max_len, pitched=False)

    single('bdrum', src.vsco_glob('Percussion', 'BDrumNewhit_*.wav'),
           rx(r'_(?P<vel>v\d)_rr(?P<rr>\d)', {'v1': 'p', 'v2': 'p', 'v3': 'mf', 'v4': 'mf', 'v5': 'f', 'v6': 'f', 'v7': 'ff'}),
           [['p', 0.35], ['mf', 0.6], ['f', 0.85], ['ff', 1.01]], 'VSCO-2-CE concert bass drum, seven dynamics as four',
           {'send': 0.18, 'dry': 1.0, 'width': 0.8}, 3.5)
    single('crash', src.vsco_glob('Percussion', 'cymbal-crash1_*.wav'),
           rx(r'crash1_(?P<vel>pp|mp|mf|ff)_rr(?P<rr>\d)', {'pp': 'p', 'mp': 'mp', 'mf': 'mf', 'ff': 'f'}),
           [['p', 0.35], ['mp', 0.55], ['mf', 0.8], ['f', 1.01]], 'VSCO-2-CE crash cymbals (a pair), four dynamics',
           {'send': 0.3, 'dry': 1.0, 'width': 1.0}, 6.0)
    single('susp', src.vsco_glob('Percussion', 'susCymb1-hit_*.wav'),
           rx(r'hit_(?P<vel>pp|mp|f|fff)_rr(?P<rr>\d)', {'pp': 'p', 'mp': 'mp', 'f': 'f', 'fff': 'ff'}),
           [['p', 0.35], ['mp', 0.55], ['f', 0.8], ['ff', 1.01]], 'VSCO-2-CE suspended cymbal, soft mallet hits',
           {'send': 0.3, 'dry': 1.0, 'width': 1.0}, 6.0)
    single('gong', src.vsco_glob('Percussion', 'gongHit_*.wav'),
           rx(r'gongHit_(?P<vel>p|mf|f|fff)\.wav', {'p': 'p', 'mf': 'mf', 'f': 'f', 'fff': 'ff'}),
           [['p', 0.35], ['mf', 0.6], ['f', 0.85], ['ff', 1.01]], 'VSCO-2-CE gong, four dynamics',
           {'send': 0.3, 'dry': 1.0, 'width': 1.0}, 8.0)
    single('snare', src.vsco_glob('Percussion', 'Snare2-HitNS_*.wav'),
           rx(r'_(?P<vel>v\d)_rr(?P<rr>\d)', {'v1': 'p', 'v3': 'mf', 'v5': 'f', 'v6': 'ff'}),
           [['p', 0.35], ['mf', 0.6], ['f', 0.85], ['ff', 1.01]], 'VSCO-2-CE concert snare (snares off), four dynamics',
           {'send': 0.2, 'dry': 1.0, 'width': 0.7}, 1.5)
    single('drum_lo', src.vsco_glob('VSCO 1 Percussion/drums/tenor/tenor_lower', 'tenor_*.wav'),
           rx(r'tenor_(?P<vel>ppp|pp|mp|mf|f|ff|fff)_(?P<rr>\d)', {'ppp': 'p', 'pp': 'p', 'mp': 'mf', 'mf': 'mf',
                                                                    'f': 'f', 'ff': 'f', 'fff': 'ff'}),
           [['p', 0.35], ['mf', 0.6], ['f', 0.85], ['ff', 1.01]], 'VSCO 1 lower tenor drum (taiko fills and patterns)',
           {'send': 0.16, 'dry': 1.0, 'width': 0.7}, 2.0)
    wb = [(p, 'npm @minicut/music-samples-1 1.0.0 (VCSL)') for p in sorted(glob.glob(os.path.join(
        src.root, 'minicut-music-samples-1-1.0.0/package/VCSL/Idiophones/Struck Idiophones/Woodblock/*.wav')))]
    single('woodblock', wb, rx(r'click_(?P<vel>f|pp)_rr(?P<rr>\d)', {'pp': 'p', 'f': 'f'}),
           [['p', 0.55], ['f', 1.01]], 'VCSL woodblock (the exam clock)', {'send': 0.15, 'dry': 1.0, 'width': 0.5},
           1.0, lic=LIC_VCSL)
    # cymbal swells: whole files, aligned by their peak (the renderer can put the peak on a hit)
    d = os.path.join(bank, 'cym_swell'); os.makedirs(d, exist_ok=True)
    smp = {}
    for i, (p, prov) in enumerate(src.vsco_glob('Percussion', 'susCymb1-cresc-*.wav')):
        x = trim_onset(D.read(p), -55)
        e = D.env_db(x, 0.01)
        pk = int(np.argmax(e)) * 0.01
        x = x * D.lin(-14.0 - D.db(D.peak_rms(x)))
        x = D.fades(x, 0.02, 0.6)
        out = os.path.join(d, os.path.basename(p).replace('.wav', '.flac'))
        D.write(out, x)
        smp[os.path.basename(p)] = {'file': rel(bank, out), 'peak_s': round(pk, 3), 'len_s': round(len(x) / SR, 3),
                                    'source': os.path.basename(p), 'from': prov, 'source_sha256_16': sha(p)}
        print('cym_swell', os.path.basename(p), 'peak at %.2f s of %.2f' % (pk, len(x) / SR), flush=True)
    ins['cym_swell'] = {'kind': 'swell', 'takes': smp, 'licence': LIC_VSCO,
                        'what': 'VSCO-2-CE suspended cymbal crescendo rolls (short, medium, long); the renderer picks the '
                                'take whose rise fits and puts its peak on `peak_at`',
                        'defaults': {'send': 0.3, 'dry': 1.0, 'width': 1.0}}


# ---------------------------------------------------------------------------------------------- piano

def build_piano(bank, ins, salamander):
    d = os.path.join(bank, 'piano'); os.makedirs(d, exist_ok=True)
    smp = {}
    for octv in range(0, 8):
        for nn in ['C', 'D#', 'F#', 'A']:
            m = 12 * (octv + 1) + NOTE[nn]
            if m < 21 or m > 96:
                continue
            lay = {}
            for tag, v in (('p', 4), ('mf', 8), ('f', 12)):
                f = os.path.join(salamander, 'audio-samples-piano-velocity%d-1.0.5' % v, 'package', 'audio',
                                 '%s%dv%d.ogg' % (nn, octv, v))
                max_len = float(np.interp(m, [36, 60, 84, 96], [8, 6, 4, 3]))
                x = D.read(f)
                x = trim_onset(x, -50)
                if len(x) > max_len * SR:
                    x = D.fades(x[:int(max_len * SR)], 0, min(1.5, max_len * 0.25))
                x = x * D.lin(-14.0 - D.db(D.peak_rms(x)))
                mm = measure(x, max(25, 440 * 2 ** ((m - 69) / 12) / 1.5), min(4000, 440 * 2 ** ((m - 69) / 12) * 1.5), 0.05, 1.0)
                tune = 0.0 if mm is None or abs(mm - m) > 0.45 else round(100 * (mm - m), 1)
                out = os.path.join(d, '%d_%s.flac' % (m, tag))
                D.write(out, x)
                lay[tag] = [{'file': rel(bank, out), 'root_midi': m, 'tune_cents': tune, 'len_s': round(len(x) / SR, 3),
                             'source': os.path.basename(f), 'from': 'npm @audio-samples/piano-velocity%d 1.0.5' % v,
                             'source_sha256_16': sha(f)}]
            smp[str(m)] = {'layers': lay}
    ms = sorted(smp, key=float)
    ys = [smp[k]['layers']['mf'][0]['tune_cents'] for k in ms]
    ins['piano'] = {'kind': 'sampled', 'sustain': False, 'pitched': True,
                    'layers': [['p', 0.42], ['mf', 0.75], ['f', 1.01]], 'samples': smp, 'licence': LIC_SAL,
                    'what': 'Salamander Grand Piano V3 (Yamaha C5), velocity layers 4, 8 and 12 of 16, every minor third '
                            'A0 to C7; its stretch tuning kept as a smooth curve',
                    'stretch_poly': [round(float(c), 8) for c in np.polyfit([float(k) for k in ms], ys, 2)],
                    'defaults': {'send': 0.3, 'dry': 1.0, 'release': 0.3, 'width': 0.85}}
    print('piano', len(smp), 'keys', flush=True)


# ---------------------------------------------------------------------------------------------- main

HYBRID = {
    'synth_bass': {'kind': 'synth', 'licence': LIC_OWN, 'what': 'hybrid pulse bass (score_dsp.synth_bass): two saws '
                   'either side of the note and a sub octave, plucked by a closing low-pass, a little saturation',
                   'defaults': {'send': 0.05, 'dry': 1.0, 'width': 0.3}},
    'hybrid_hit': {'kind': 'synth', 'licence': LIC_OWN, 'what': 'designed hit (score_dsp.hybrid_hit): a falling sine '
                   'body, a short 1.5-6 kHz noise crack, a metal ring', 'defaults': {'send': 0.12, 'dry': 1.0}},
    'kick': {'kind': 'synth', 'licence': LIC_OWN, 'what': 'hybrid kick (score_dsp.kick): a sine falling two octaves '
             'onto its note in 30 ms, a 2 ms click', 'defaults': {'send': 0.03, 'dry': 1.0, 'width': 0.0}},
    'hat': {'kind': 'synth', 'licence': LIC_OWN, 'what': 'hi-hat (score_dsp.hat): noise over 7 kHz, closed or open',
            'defaults': {'send': 0.08, 'dry': 1.0, 'width': 0.4}},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=os.path.join(SCRATCH, 'src'))
    ap.add_argument('--bank', default=os.environ.get('SCORE_BANK', os.path.join(SCRATCH, 'bank')))
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    src = Src(a.src)
    bank = a.bank
    os.makedirs(bank, exist_ok=True)
    path = os.path.join(bank, 'bank.json')
    B = json.load(open(path)) if os.path.exists(path) else {}
    B.update({'sr': SR, 'made_by': 'tools/score/score_bank.py',
              'level': 'a sustained note\'s loop region at -20 dBFS RMS; a struck or short note\'s loudest 50 ms at '
                       '-14 dBFS RMS', 'instruments': B.get('instruments', {})})
    ins = B['instruments']
    only = set(filter(None, a.only.split(',')))
    want = lambda n: not only or n in only                                     # noqa: E731
    S, V = 'Strings/', 'Brass/'
    two = [['p', 0.55], ['f', 1.01]]
    three = [['p', 0.4], ['mf', 0.72], ['f', 1.01]]
    sus_def = lambda send=0.34, width=0.85: {'send': send, 'dry': 1.0, 'width': width}   # noqa: E731
    short_def = lambda send=0.26, width=0.85: {'send': send, 'dry': 1.0, 'width': width}  # noqa: E731
    by_note = lambda pat: (lambda b: note_midi(re.search(pat, b).group(1)))              # noqa: E731

    # ---- sustained
    if want('vln_sus'):
        build_sustained(bank, ins, 'vln_sus', src.vsco_glob(S + 'Violin Section/susVib', '*.wav'),
                        lambda b: {'v1': 'p', 'v2': 'f'}.get(re.search(r'_(v\d)', b).group(1)),
                        by_note(r'susVib_([A-G]#?\d)_'), LIC_VSCO, 'VSCO-2-CE violin section, sustain with vibrato, two '
                        'dynamics', two, sus_def(0.36), lo=150, hi=2400)
    if want('vln_trem'):
        build_sustained(bank, ins, 'vln_trem', src.vsco_glob(S + 'Violin Section/Trem', '*.wav'),
                        lambda b: {'v1': 'p', 'v2': 'f'}.get(re.search(r'_(v\d)', b).group(1)),
                        by_note(r'Trem_([A-G]#?\d)_'), LIC_VSCO, 'VSCO-2-CE violin section, tremolo, two dynamics', two,
                        sus_def(0.36), lo=150, hi=2400)
    if want('vc_sus'):
        build_sustained(bank, ins, 'vc_sus', src.vsco_glob(S + 'Cello Section/susvib', '*.wav'),
                        lambda b: {'v1': 'p', 'v3': 'f'}.get(re.search(r'_(v\d)_', b).group(1)),
                        by_note(r'susvib_([A-G]#?\d)_'), LIC_VSCO, 'VSCO-2-CE cello section, sustain with vibrato, two '
                        'bow weights', two, sus_def(0.32, 0.8), lo=50, hi=1000)
    if want('cb_sus'):
        tj = os.path.join(a.src, 'tonejs-instrument-contrabass-wav-1.1.0', 'package')
        files = [(f, 'npm tonejs-instrument-contrabass-wav 1.1.0') for f in sorted(glob.glob(os.path.join(tj, '*.wav')))]
        build_sustained(bank, ins, 'cb_sus', files, lambda b: 'f', lambda b: note_midi(b[:-4].replace('s', '#')),
                        LIC_TONEJS, 'tonejs-instruments contrabass (VSO2), arco sustain, mono', [['f', 1.01]],
                        sus_def(0.28, 0.6), mono=True, lo=30, hi=400)
    for name, folder, pat, vmap, layers, lo, hi, what in [
            ('hn_sus', 'F Horn/sus', r'sus_([A-G]#?\d)_', {'v1': 'p', 'v2': 'mf', 'v3': 'f'}, three, 50, 1000,
             'VSCO-2-CE F horn, sustain, three dynamics'),
            ('tbn_sus', 'Tenor Trombone/sus', r'sus_([A-G]#?\d)_', {'v1': 'p', 'v2': 'mf', 'v3': 'f'}, three, 40, 800,
             'VSCO-2-CE tenor trombone, sustain, three dynamics'),
            ('tpt_sus', 'Trumpet/sus', r'sus_([A-G]#?\d)_', {'v1': 'p', 'v3': 'f'}, two, 120, 1500,
             'VSCO-2-CE trumpet, sustain, two dynamics'),
            ('tuba_sus', 'Tuba/sus', r'sus_([A-G]#?\d)_', {'v1': 'p', 'v2': 'mf', 'v3': 'f'}, three, 25, 400,
             'VSCO-2-CE tuba, sustain, three dynamics')]:
        if want(name):
            build_sustained(bank, ins, name, src.vsco_glob(V + folder, '*.wav'),
                            (lambda vm: lambda b: vm.get(re.search(r'_(v\d)', b).group(1)))(vmap), by_note(pat),
                            LIC_VSCO, what, layers, sus_def(0.36, 0.7), lo=lo, hi=hi)

    # ---- short notes
    shorts = [
        ('vln_spic', S + 'Violin Section/Spic', r'Spic_(?P<note>[A-G]#?\d)_(?P<vel>v\d)_rr(?P<rr>\d)',
         {'v1': 'p', 'v2': 'f'}, two, 150, 2400, 'VSCO-2-CE violin section, spiccato, two dynamics, two round robins', 0.9),
        ('vla_spic', S + 'Viola Section/spic', r'spic_(?P<note>[A-G]#?\d)_(?P<vel>v\d)_rr(?P<rr>\d)',
         {'v1': 'p', 'v2': 'f'}, two, 100, 1500, 'VSCO-2-CE viola section, spiccato', 0.9),
        ('vc_spic', S + 'Cello Section/spic', r'spic_(?P<note>[A-G]#?\d)_(?P<vel>v\d)_RR(?P<rr>\d)',
         {'v1': 'p', 'v2': 'f'}, two, 50, 1000, 'VSCO-2-CE cello section, spiccato', 0.9),
        ('cb_spic', S + 'Solo Contrabass/Spic', r'Spic_(?P<note>[A-G]#?\d)_(?P<vel>v\d)_rr(?P<rr>\d)',
         {'v1': 'p', 'v3': 'f'}, two, 28, 400, 'VSCO-2-CE solo double bass, spiccato', 0.9),
        ('vln_pizz', S + 'Violin Section/Pizz', r'Pizz_(?P<note>[A-G]#?\d)_(?P<vel>v\d)_rr(?P<rr>\d)',
         {'v1': 'p', 'v2': 'f'}, two, 150, 2400, 'VSCO-2-CE violin section, pizzicato', 1.6),
        ('vc_pizz', S + 'Cello Section/pizzT', r'pizzT_(?P<note>[A-G]#?\d)_(?P<vel>v\d)_RR(?P<rr>\d)',
         {'v1': 'p', 'v2': 'f'}, two, 50, 1000, 'VSCO-2-CE cello section, pizzicato', 2.0),
        ('cb_pizz', S + 'Solo Contrabass/Pizz', r'Pizz_(?P<note>[A-G]#?\d)_(?P<vel>v\d)_rr(?P<rr>\d)',
         {'v1': 'p', 'v3': 'f'}, two, 28, 400, 'VSCO-2-CE solo double bass, pizzicato', 2.0),
        ('hn_stac', V + 'F Horn/stac', r'stac_(?P<note>[A-G]#?\d)_(?P<vel>v\d)_rr(?P<rr>\d)',
         {'v1': 'p', 'v2': 'mf', 'v3': 'f'}, three, 50, 1000, 'VSCO-2-CE F horn, staccato', 1.3),
        ('tbn_stac', V + 'Tenor Trombone/stac', r'stac_(?P<note>[A-G]#?\d)_(?P<vel>v\d)_rr(?P<rr>\d)',
         {'v1': 'p', 'v2': 'mf', 'v3': 'f', 'v4': 'ff'}, [['p', 0.35], ['mf', 0.6], ['f', 0.85], ['ff', 1.01]], 40, 800,
         'VSCO-2-CE tenor trombone, staccato, four dynamics', 1.3),
        ('tpt_stac', V + 'Trumpet/stac', r'stac_(?P<note>[A-G]#?\d)_(?P<vel>v\d)_rr(?P<rr>\d)',
         {'v1': 'p', 'v2': 'mf', 'v3': 'f'}, three, 120, 1500, 'VSCO-2-CE trumpet, staccato', 1.3),
        ('tuba_stac', V + 'Tuba/stac', r'stac_(?P<note>[A-G]#?\d)_(?P<vel>v\d)_rr(?P<rr>\d)',
         {'v1': 'p', 'v2': 'f'}, two, 25, 400, 'VSCO-2-CE tuba, staccato', 1.3),
        ('flute_stac', 'Woodwinds/Flute/stac', r'stac_(?P<note>[A-G]#?\d)_(?P<vel>v\d)_rr(?P<rr>\d)',
         {'v1': 'p', 'v2': 'mf', 'v3': 'f'}, three, 200, 3000, 'VSCO-2-CE flute, staccato', 1.0),
    ]
    for name, folder, pat, vmap, layers, lo, hi, what, ml in shorts:
        if want(name):
            build_struck(bank, ins, name, src.vsco_glob(folder, '*.wav'), rx(pat, vmap), LIC_VSCO, what, layers,
                         short_def(0.26 if 'pizz' not in name else 0.3), max_len=ml, lo=lo, hi=hi)
    if want('glock'):
        build_struck(bank, ins, 'glock', src.vsco_glob('Percussion/Glock', '*.wav'),
                     rx(r'medium_(?P<note>[A-G]#?\d)\.wav', {None: 'f'}), LIC_VSCO, 'VSCO-2-CE glockenspiel',
                     [['f', 1.01]], short_def(0.3, 0.6), max_len=3.0, lo=400, hi=5000, window=(0.02, 0.5))
    if want('timp'):
        build_timpani(bank, ins, src)
    if want('taiko'):
        build_taiko(bank, ins, src)
    if want('perc'):
        build_perc(bank, ins, src)
    if want('piano'):
        build_piano(bank, ins, a.src)
    ins['sub_hit'] = {'kind': 'synth', 'licence': LIC_OWN, 'what': 'sub hit (score_dsp.sub_hit): a sine falling an '
                      'octave onto its note in 60 ms, a trace of the octave, a 2 ms click; about 1 s', 'defaults':
                      {'send': 0.0, 'dry': 1.0}}
    ins['riser'] = {'kind': 'synth', 'licence': LIC_OWN, 'what': 'riser (score_dsp.riser): a climbing noise band and '
                    'gliding saw voices, an exponential swell that ends on `t + dur` (put that on the hit)',
                    'defaults': {'send': 0.15, 'dry': 1.0}}
    ins['sub'] = {'kind': 'synth', 'licence': LIC_OWN, 'what': 'sub-bass drone (score_dsp.sub_drone)',
                  'defaults': {'send': 0.0, 'dry': 1.0, 'attack': 1.0, 'release': 1.0}}
    ins.update(HYBRID)
    with open(path, 'w') as f:
        json.dump(B, f, indent=1)
    keep = os.path.join(ROOT, 'audio', 'score', 'bank')
    os.makedirs(keep, exist_ok=True)
    shutil.copy(path, os.path.join(keep, 'bank.json'))
    print('wrote', path, 'with', len(ins), 'instruments')


if __name__ == '__main__':
    main()
