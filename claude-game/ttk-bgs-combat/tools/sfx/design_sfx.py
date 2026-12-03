"""Build the BGS fight's shipped sounds from the picked Stable Audio takes: layers, variants, levels.

    <earshot venv>/bin/python tools/sfx/design_sfx.py [--only hit-light,ko]   -> $SFX_BUILD/<sound>-<n>.wav, build.json

audio/sfx/design.json names every shipped sound, its loudness target against the voice ('level', dB) and its
variants. A variant is a list of layers summed in mono at 48 kHz:

  {"take": "tr_punch_snap/101", "gain": 0, "at": 0, "from": 0, "to": 0.3, "fade": 0.05, "hp": 80, "lp": 9000,
   "pitch": -2, "tilt": 0}
  {"sub": [70, 42, 0.18], "gain": -6, "at": 0}        a low sine falling from 70 to 42 Hz over 0.18 s: weight under a hit
  {"noise": [0.12, 400, 6000], "gain": -18, "at": 0}  band-passed air, 0.12 s, decaying

AAA impacts are layered: a sharp transient, a body and a short tail, aligned on their onsets (every take was trimmed to
its first audible energy). 'pitch' moves a layer in semitones by resampling (lower is also longer and bigger), so the
layers of a family sit in one register; tonal layers are kept few, because the score's key is not fixed. A sound with
'peak_at' has every variant shifted so its loudest 10 ms lands there (whooshes, whose peak is placed on the contact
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


def load_take(ref):
    tid, seed = ref.split('/')
    x, sr = sf.read(sa.take_path(tid, int(seed)), dtype='float64', always_2d=True)
    assert sr == SR, ref
    return x.mean(axis=1)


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
    x = load_take(L['take'])
    a, b = int(L.get('from', 0) * SR), L.get('to')
    x = x[a:int(b * SR) if b else None]
    if a:
        n = min(len(x), int(0.002 * SR))
        x[:n] *= np.linspace(0, 1, n)
    x = pitch_shift(x, L.get('pitch', 0))
    x = band(x, L.get('hp'), L.get('lp'))
    if L.get('decay'):  # an extra exponential decay (s) to tighten a long tail
        x = x * np.exp(-np.arange(len(x)) / SR / L['decay'])
    if L.get('fade'):
        x = fade_out(x, L['fade'])
    return x / (np.abs(x).max() + 1e-12)


def build_variant(layers, length, rng):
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
    design = json.load(open(DESIGN))
    only = set(a.only.split(',')) if a.only else None
    os.makedirs(BUILD, exist_ok=True)
    bp = os.path.join(BUILD, 'build.json')
    report = json.load(open(bp)) if os.path.exists(bp) else {}
    for sid, s in design['sounds'].items():
        if only and sid not in only:
            continue
        rng = np.random.default_rng(sum(map(ord, sid)))  # deterministic per sound
        outs = []
        for i, v in enumerate(s['variants']):
            layers = v['layers'] if isinstance(v, dict) else v
            length = (v.get('length') if isinstance(v, dict) else None) or s['length']
            x = build_variant(layers, length + (s.get('peak_at') or 0), rng)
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
            rows.append({'file': os.path.basename(f), 'length_s': round(len(x) / SR, 3),
                         'peak_s': round(envelope_peak(x), 3), 'm_max_lufs': round(momentary_max(x), 2),
                         'sample_peak_dbfs': round(20 * np.log10(np.abs(x).max()), 2)})
        report[sid] = {'level': s['level'], 'spread': s.get('spread', 0), 'role': s.get('role', ''),
                       'contact_s': s.get('contact', rows[0]['peak_s']), 'variants': rows}
        print(f"{sid}: " + '; '.join(f"{r['file']} {r['length_s']} s, peak {r['peak_s']} s, M {r['m_max_lufs']}"
                                     for r in rows), flush=True)
    json.dump(report, open(bp, 'w'), indent=1)


if __name__ == '__main__':
    main()
