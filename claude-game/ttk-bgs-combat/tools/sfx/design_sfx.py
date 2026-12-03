"""Build the BGS fight's shipped sounds from the picked Stable Audio takes: layers, variants, levels.

    <earshot venv>/bin/python tools/sfx/design_sfx.py [--only hit-light,ko]   -> $SFX_BUILD/<sound>-<n>.wav, build.json

audio/sfx/design.json names every shipped sound, its loudness target against the voice ('level', dB) and its
variants. A variant is a list of layers summed in mono at 48 kHz:

  {"take": "tr_punch_snap/101", "gain": 0, "at": 0, "from": 0, "to": 0.3, "fade": 0.05, "hp": 80, "lp": 9000,
   "pitch": -2, "tilt": 0}
  {"sub": [73.42, 36.71, 0.18], "gain": -6, "at": 0}  a low sine falling from D2 to D1 over 0.18 s: weight under a hit
  {"noise": [0.12, 400, 6000], "gain": -18, "at": 0}  band-passed air, 0.12 s, decaying
  {"rec": "otm/crash2", ...}                          a CC0 recording named in design.json 'recordings' (trimmed to its
                                                      first audible energy like a take; every other layer key applies)
  {..., "tune": ["D", "F", "A"]}                      if the layer carries a heard pitch (its strongest spectral peak, as
                                                      cut and filtered, 40 Hz-8 kHz, stands TONAL_DB over the median of
                                                      the spectrum within a sixth of an octave of it), pitch it so that
                                                      partial lands on the nearest of those notes to where 'pitch'
                                                      (default 0) puts it; a layer with no clear pitch keeps 'pitch'
                                                      unless it is marked "pitched": true (a boom's long low tone)
  {..., "hall": [2.4, -9]}                            the layer in a large room: a seeded noise tail (RT60 2.4 s) at -9 dB

AAA impacts are layered: a sharp transient, a body and a short tail, aligned on their onsets (every take was trimmed to
its first audible energy). 'pitch' moves a layer in semitones by resampling (lower is also longer and bigger), so the
layers of a family sit in one register. The score's home key is D minor (audio/score/SCORE_PLAN.md): every layer
that can carry a pitch is marked 'tune' onto D, F or A (G, Bb or D in The Final Examination, whose cue is in G minor;
D, F# or A in The Theory of Everything, D Lydian/major), and every sub lands on D1, F1 or A1; build.json records each
layer's measured partial and shift ('tuned'). A sound with 'peak_at' has every variant shifted so its loudest 10 ms lands there (whooshes, whose peak is placed on the contact
tick). 'contact' (s) is the moment of the file that lands on the tick the sound is cued to; it defaults to the peak,
and a whoosh sets it a little after its peak so the swing has crested when the hit's transient arrives. Every variant
is DC-blocked, peak-normalised to -1 dBFS, cut to 'length' with a fade, and measured: peak time,
momentary loudness maximum (BS.1770 K-weighting, 400 ms), sample peak. Variants of one sound are matched in loudness.
"""
import argparse, json, os, sys

import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import stable_sfx as sa  # noqa: E402

SR = 48000
DESIGN = os.path.join(sa.ROOT, 'audio', 'sfx', 'design.json')
BUILD = os.environ.get('SFX_BUILD', os.path.join(sa.SCRATCH, 'foley', 'build'))

# BS.1770 K-weighting at 48 kHz (high shelf, then the RLB high-pass).
K1 = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585])
K2 = ([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621])


def kweight(x):
    return signal.lfilter(*K2, signal.lfilter(*K1, x))


def momentary_max(x, hop=0.01):
    """the loudest 400 ms of a mono signal, LUFS (one channel; the same meter is used for the voice)"""
    y = kweight(np.concatenate([x, np.zeros(int(0.4 * SR))]))
    p = np.cumsum(np.concatenate([[0.0], y * y]))
    w, h = int(0.4 * SR), int(hop * SR)
    starts = np.arange(0, max(1, len(y) - w), h)
    ms = (p[starts + w] - p[starts]) / w
    return float(-0.691 + 10 * np.log10(max(ms.max(), 1e-12)))


def envelope_peak(x, win=0.01):
    """time (s) of the loudest 10 ms"""
    w = int(win * SR)
    e = np.convolve(x * x, np.ones(w) / w, mode='same')
    return float(np.argmax(e) / SR)


CINES = os.path.dirname(os.path.dirname(sa.ROOT))   # the cines-engine checkout
RECORDINGS = {}                                       # filled from design.json by load_design()
TUNED = []                                            # what 'tune' did to each layer of the last build_variant()
NOTES = {'C': 0, 'C#': 1, 'D': 2, 'Eb': 3, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'Bb': 10, 'A#': 10,
         'B': 11}


def load_design():
    design = json.load(open(DESIGN))
    RECORDINGS.clear(); RECORDINGS.update({k: v for k, v in design.get('recordings', {}).items() if not k.startswith('_')})
    return design


def load_take(ref):
    tid, seed = ref.split('/')
    x, sr = sf.read(sa.take_path(tid, int(seed)), dtype='float64', always_2d=True)
    assert sr == SR, ref
    return x.mean(axis=1)


def load_rec(ref):
    """a CC0 recording (design.json 'recordings'), mono at 48 kHz, cut to its first audible energy"""
    x = sa.decode(os.path.join(CINES, RECORDINGS[ref]['path'])).astype(np.float64)
    x = x[max(0, sa.onset(x) - int(sa.PREROLL_S * SR)):]
    return x.mean(axis=1)


TONAL_DB = 9.0


def main_partial(x, lo=40.0, hi=8000.0):
    """(Hz, dB): the strongest spectral peak of a layer and how far it stands over the median spectrum around it"""
    n = 1 << max(16, int(np.ceil(np.log2(len(x)))))
    X = np.abs(np.fft.rfft(x * np.hanning(len(x)), n))
    f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    pk, _ = signal.find_peaks(X)
    if not len(pk):
        return 0.0, 0.0
    a = pk[int(np.argmax(X[pk]))]
    near = (f > f[a] / 2 ** (1 / 6)) & (f < f[a] * 2 ** (1 / 6))
    return float(f[a]), float(20 * np.log10(X[a] / (np.median(X[near]) + 1e-12)))


def tune_shift(hz, notes, near=0.0):
    """semitones that put a partial at hz on the nearest of `notes` to where `near` semitones would put it"""
    m = 69 + 12 * np.log2(hz / 440)
    best = None
    for note in ([notes] if isinstance(notes, str) else notes):
        pc = NOTES[note]
        target = pc + 12 * round((m + near - pc) / 12)
        if best is None or abs(target - (m + near)) < abs(best - (m + near)):
            best = target
    return float(best - m)


def hall(x, rt60, wet_db, seed):
    """a large room: the dry layer plus a seeded, darkening noise tail (20 ms pre-delay, RT60 rt60 s)"""
    rng = np.random.default_rng(seed)
    n = int(rt60 * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-6.91 * t / rt60) * np.minimum(1, t / 0.03)
    lo = signal.sosfilt(signal.butter(2, 2500, 'lowpass', fs=SR, output='sos'), ir)
    mix = np.exp(-t / (rt60 / 4))           # bright early, dark late
    ir = (ir * mix + lo * (1 - mix)) / np.sqrt(np.sum(ir * ir) + 1e-12)
    wet = signal.fftconvolve(x, ir)
    pre = int(0.02 * SR)
    out = np.zeros(len(wet) + pre)
    out[:len(x)] += x
    out[pre:] += wet * 10 ** (wet_db / 20) * np.abs(x).max() / (np.abs(wet).max() + 1e-12)
    return out


def pitch_shift(x, semis):
    """resample so the layer plays `semis` semitones higher (shorter) or lower (longer)"""
    if not semis:
        return x
    ratio = 2 ** (-semis / 12)  # output length / input length
    up, down = int(round(ratio * 1000)), 1000
    g = np.gcd(up, down)
    return signal.resample_poly(x, up // g, down // g)


def band(x, hp=None, lp=None):
    if hp:
        x = signal.sosfilt(signal.butter(2, hp, 'highpass', fs=SR, output='sos'), x)
    if lp:
        x = signal.sosfilt(signal.butter(4, lp, 'lowpass', fs=SR, output='sos'), x)
    return x


def fade_out(x, sec):
    n = min(len(x), int(sec * SR))
    if n > 0:
        x = x.copy()
        x[len(x) - n:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(1, n + 1) / n)
    return x


def layer_signal(L, rng):
    if 'sub' in L:
        f0, f1, dur = L['sub']
        t = np.arange(int(dur * SR)) / SR
        f = f1 + (f0 - f1) * np.exp(-t / (dur / 4))
        ph = 2 * np.pi * np.cumsum(f) / SR
        env = np.minimum(1, t / 0.002) * np.exp(-t / (dur / 3))
        return np.sin(ph) * env
    if 'noise' in L:
        dur, lo, hi = L['noise']
        n = int(dur * SR)
        t = np.arange(n) / SR
        x = band(rng.standard_normal(n), lo, hi) * np.minimum(1, t / 0.001) * np.exp(-t / (dur / 4))
        return x / (np.abs(x).max() + 1e-12)
    ref = L.get('take') or L['rec']
    x = load_take(ref) if 'take' in L else load_rec(ref)
    a, b = int(L.get('from', 0) * SR), L.get('to')
    x = x[a:int(b * SR) if b else None]
    if a:
        n = min(len(x), int(0.002 * SR))
        x[:n] *= np.linspace(0, 1, n)
    shift = L.get('pitch', 0)
    if L.get('tune'):
        hz, tonal = main_partial(band(x, L.get('hp'), L.get('lp')))
        row = {'layer': ref, 'partial_hz': round(hz, 1), 'tonal_db': round(tonal, 1)}
        if tonal >= TONAL_DB or L.get('pitched'):
            shift = tune_shift(hz, L['tune'], shift)
            row.update({'to': L['tune'], 'semitones': round(shift, 2)})
        else:
            row['left'] = f"no clear pitch, 'pitch' {shift:+g}"
        TUNED.append(row)
    x = pitch_shift(x, shift)
    x = band(x, L.get('hp'), L.get('lp'))
    if L.get('decay'):  # an extra exponential decay (s) to tighten a long tail
        x = x * np.exp(-np.arange(len(x)) / SR / L['decay'])
    if L.get('fade'):
        x = fade_out(x, L['fade'])
    if L.get('hall'):
        x = hall(x, *L['hall'], seed=sum(map(ord, ref)))
    return x / (np.abs(x).max() + 1e-12)


def build_variant(layers, length, rng):
    TUNED.clear()
    n = int(length * SR)
    out = np.zeros(n + SR)
    for L in layers:
        x = layer_signal(L, rng) * 10 ** (L.get('gain', 0) / 20)
        at = int(L.get('at', 0) * SR)
        m = min(len(x), len(out) - at)
        out[at:at + m] += x[:m]
    out = out[:n]
    out = signal.sosfilt(signal.butter(1, 20, 'highpass', fs=SR, output='sos'), out)  # DC block
    return out


def finish(x, fade):
    x = fade_out(x, fade)
    n = min(len(x), int(0.001 * SR))
    x[:n] *= np.linspace(0, 1, n) ** 0.5
    return x * 10 ** (-1 / 20) / (np.abs(x).max() + 1e-12)


def align(x, peak_at):
    """shift so the loudest 10 ms lands at peak_at seconds"""
    p = envelope_peak(x)
    d = int(round((peak_at - p) * SR))
    if d > 0:
        return np.concatenate([np.zeros(d), x])
    return x[-d:]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--only')
    a = ap.parse_args()
    design = load_design()
    only = set(a.only.split(',')) if a.only else None
    os.makedirs(BUILD, exist_ok=True)
    bp = os.path.join(BUILD, 'build.json')
    report = json.load(open(bp)) if os.path.exists(bp) else {}
    for sid, s in design['sounds'].items():
        if only and sid not in only:
            continue
        rng = np.random.default_rng(sum(map(ord, sid)))  # deterministic per sound
        outs, tuned = [], []
        for i, v in enumerate(s['variants']):
            layers = v['layers'] if isinstance(v, dict) else v
            length = (v.get('length') if isinstance(v, dict) else None) or s['length']
            x = build_variant(layers, length + (s.get('peak_at') or 0), rng)
            tuned.append(list(TUNED))
            if s.get('peak_at') is not None:
                x = align(x, s['peak_at'])
            x = finish(x[:int(length * SR)], s.get('fade', 0.06))
            outs.append(x)
        # match the variants' loudness to the first one, then keep every peak at or under -1 dBFS
        ref = momentary_max(outs[0])
        outs = [x * 10 ** ((ref - momentary_max(x)) / 20) for x in outs]
        top = max(np.abs(x).max() for x in outs)
        outs = [x * min(1, 10 ** (-1 / 20) / top) for x in outs]
        rows = []
        for i, x in enumerate(outs):
            f = os.path.join(BUILD, f'{sid}-{i + 1}.wav')
            sf.write(f, x.astype(np.float32), SR, subtype='FLOAT')
            rows.append({'file': os.path.basename(f), 'length_s': round(len(x) / SR, 3), 'tuned': tuned[i],
                         'peak_s': round(envelope_peak(x), 3), 'm_max_lufs': round(momentary_max(x), 2),
                         'sample_peak_dbfs': round(20 * np.log10(np.abs(x).max()), 2)})
        report[sid] = {'level': s['level'], 'spread': s.get('spread', 0), 'role': s.get('role', ''),
                       'contact_s': s.get('contact', rows[0]['peak_s']), 'variants': rows}
        print(f"{sid}: " + '; '.join(f"{r['file']} {r['length_s']} s, peak {r['peak_s']} s, M {r['m_max_lufs']}"
                                     for r in rows), flush=True)
    json.dump(report, open(bp, 'w'), indent=1)


if __name__ == '__main__':
    main()
