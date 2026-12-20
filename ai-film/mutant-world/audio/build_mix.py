#!/usr/bin/env python3
"""Mutant World, FOOTHOLD · KNOCK TWICE part 1: the soundtrack for takes A and B joined end to end (1:30).

Run with earshot's Python (numpy, scipy, soundfile, soxr, pyloudnorm), from the production folder:

    PY="/root/leonxlnx/earshot/.venv/bin/python -I"
    $PY audio/separate_voice.py TAKE_A.mp4 audio/gen/A_vocals.flac     take A's vocal stem (Demucs, once)
    $PY audio/build_mix.py gen                  the Stable Audio takes in sfx_plan.json -> audio/gen/raw/ (cached)
    $PY audio/build_mix.py mix --a A.mp4 --b B.mp4 --out MIX.wav [--stems DIR]
    $PY audio/build_mix.py original --a A.mp4 --b B.mp4 --out ORIG.wav
    $PY audio/build_mix.py original_wind --a A.mp4 --b B.mp4 --out ORIG_WIND.wav [--wind-lu -14]
    $PY audio/build_mix.py original_wind_film --a A.mp4 --b B.mp4 --a2 A2.mp4 --out FILM.wav    part 1 + part 2's A2

Everything is free and local:
  * effects: Stable Audio 3.0 Small SFX through audio.cpp (sfx_plan.json: prompts and seeds). earshot's coded
    catalogue (MIT) can be used through ES, but this mix uses none of it;
  * the wind, grass, far-city and air beds and the sub-bass layers: numpy, seeded;
  * the two spoken lines: take A's own vocal stem (htdemucs_ft), only inside their windows, with short fades.
    None of the takes' other audio is used.

The film clock: B starts at A's exact video length (A's frame count / 24); the mix is (frames A + frames B) / 24 s
long, 48 kHz stereo, 24-bit. Cue times in CUES are on that clock (B's events written as B + t). Loudness: AI films
master at -16 LUFS integrated with the true peak at or under -1.5 dBTP (sound.md section 13); this WAV is made to
-16 LUFS with a -2.0 dBTP ceiling, so the AAC in the final mux stays under -1.5 (CUES.md: what that costs).
"""
import argparse, json, os, subprocess, sys, time

import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GEN = os.path.join(HERE, 'gen')
RAW = os.path.join(GEN, 'raw')
PLAN = os.path.join(HERE, 'sfx_plan.json')
SR = 48000
FPS = 24
HOME = os.path.expanduser('~')
AUDIOCPP = os.environ.get('AUDIOCPP_CLI', f'{HOME}/0xshug0/audio.cpp/build/linux-cpu-release/bin/audiocpp_cli')
GGUF = os.path.join(os.environ.get('SOUNDBOX_DATA_DIR', f'{HOME}/.soundbox'),
                    'models/audiocpp/Stable-Audio-3-Small-SFX-GGUF/stable-audio-3-small-sfx-q8_0.gguf')
THREADS = os.environ.get('SFX_THREADS', '2')
EARSHOT = os.environ.get('EARSHOT', f'{HOME}/leonxlnx/earshot/.venv/bin/earshot')


# ------------------------------------------------------------------------------------------------ helpers

def db(v):
    return float(20 * np.log10(max(float(v), 1e-12)))


def lin(d):
    return 10 ** (d / 20)


def stereo(x):
    x = np.asarray(x, np.float64)
    return np.stack([x, x], 1) if x.ndim == 1 else x


def mono(x):
    x = np.asarray(x, np.float64)
    return x if x.ndim == 1 else x.mean(1)


def read48(path):
    import soxr
    x, sr = sf.read(path, always_2d=True, dtype='float64')
    return x if sr == SR else soxr.resample(x, sr, SR, quality='VHQ')


def decode(path, sr=SR):
    """a video's sound as float64 stereo at sr (ffmpeg, soxr)"""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '2', '-af',
                          f'aresample={sr}:resampler=soxr:precision=28', '-f', 'f32le', '-acodec', 'pcm_f32le', '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, '<f4').reshape(-1, 2).astype(np.float64)


def frames(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                          'stream=nb_read_frames', '-of', 'csv=p=0', path], capture_output=True, text=True, check=True)
    return int(out.stdout.strip().split(',')[0])


def rcos(n, rising=True):
    r = 0.5 - 0.5 * np.cos(np.pi * np.arange(n) / max(n, 1))
    return r if rising else r[::-1]


def fade(x, fin=0.0, fout=0.0):
    y = stereo(x).copy()
    a, b = min(int(fin * SR), len(y)), min(int(fout * SR), len(y))
    if a:
        y[:a] *= rcos(a)[:, None]
    if b:
        y[len(y) - b:] *= rcos(b, False)[:, None]
    return y


def bp(x, lo=None, hi=None, order=2):
    y = np.asarray(x, np.float64)
    if lo:
        y = signal.sosfiltfilt(signal.butter(order, lo, 'hp', fs=SR, output='sos'), y, axis=0)
    if hi:
        y = signal.sosfiltfilt(signal.butter(order, hi, 'lp', fs=SR, output='sos'), y, axis=0)
    return y


def env_ms(x, ms=5):
    """peak envelope in `ms` frames (mono)"""
    m = np.abs(mono(x))
    h = int(SR * ms / 1000)
    n = len(m) // h
    return m[:n * h].reshape(n, h).max(1), h


def onsets(x, thr_db=-30.0, rise_db=12.0, gap=0.06):
    """sample indices where the 5 ms peak envelope jumps by rise_db within 30 ms and is within thr_db of the take's
    peak: the starts of the separate hits in a take"""
    e, h = env_ms(x)
    ed = 20 * np.log10(e + 1e-9)
    top = ed.max()
    out, last = [], -10 ** 9
    for i in range(6, len(ed)):
        if ed[i] > top + thr_db and ed[i] - ed[i - 6:i].min() > rise_db and (i - last) * h > gap * SR:
            j = i
            while j > 0 and ed[j - 1] < ed[j] - 1:
                j -= 1
            out.append(j * h)
            last = i
    return out


def pan(x, p):
    """equal-power pan of a sound: p -1 (left) .. +1 (right); a stereo source is narrowed toward p"""
    m = mono(x)
    a = (p + 1) * np.pi / 4
    return np.stack([m * np.cos(a), m * np.sin(a)], 1) * np.sqrt(2)


def rms_db(x):
    return db(np.sqrt(np.mean(mono(x) ** 2)) + 1e-12)


# ------------------------------------------------------------------------------------------------ Stable Audio

def plan():
    with open(PLAN) as f:
        return json.load(f)


def raw_path(name, take):
    return os.path.join(RAW, f"{name}_s{take['seed']}_d{take['dur']}.wav")


def generate(name, take):
    path = raw_path(name, take)
    if os.path.exists(path):
        return path
    os.makedirs(RAW, exist_ok=True)
    tmp = path[:-4] + '.partial.wav'
    t0 = time.time()
    r = subprocess.run([AUDIOCPP, '--task', 'gen', '--family', 'stable_audio', '--model', GGUF, '--backend', 'cpu',
                        '--threads', THREADS, '--text', take['prompt'], '--out', tmp, '--num-inference-steps', '8',
                        '--guidance-scale', '1.0', '--duration-seconds', str(take['dur']), '--seed', str(take['seed']),
                        '--out-format', 'float32'], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if r.returncode or not os.path.isfile(tmp):
        raise RuntimeError('audio.cpp failed:\n' + '\n'.join((r.stdout + r.stderr).strip().splitlines()[-12:]))
    os.replace(tmp, path)
    x, _ = sf.read(path, always_2d=True)
    hot = int((np.abs(x) >= 0.9999).any(1).sum())
    print(f'  {name}: seed {take["seed"]} -> {os.path.basename(path)} in {time.time() - t0:.0f} s, '
          f'peak {db(np.abs(x).max()):.1f} dBFS, {hot} clamped samples', flush=True)
    return path


def cmd_gen(a):
    p = plan()
    names = a.names or [n for n, t in p['takes'].items() if 'note' not in t]   # 'note': a take the mix no longer uses
    for n in names:
        generate(n, p['takes'][n])



# ------------------------------------------------------------------------------------------------ cuts
# Which part of each raw take is used. 'k': the k-th hit found by onsets() (0 = first), 'at': a start in seconds
# instead (for textures; never inside a take's first second, so beds and textures skip the generator's start),
# 'len' seconds kept from 50 ms before that hit, fades in/out in seconds, 'speed' < 1 plays slower and lower (tape).
# Every cut is then high-passed at 25 Hz and peak-normalised to -1 dBFS; levels are the cue's business.
CUTS = {}          # filled below, after the takes were looked at (see CUES.md)
PRE = 0.050


def cut(name, spec):
    p = plan()['takes']
    take = p[spec.get('take', name)]
    x = read48(raw_path(spec.get('take', name), take))
    if spec.get('speed'):
        import soxr
        x = soxr.resample(x, SR, int(round(SR / spec['speed'])), quality='VHQ')
    if 'at' in spec:
        s = int(spec['at'] * SR)
    else:
        ons = onsets(x, thr_db=spec.get('thr', -30.0))
        s = max(0, ons[spec.get('k', 0)] - int(PRE * SR))
    y = x[s:s + int(spec['len'] * SR)]
    y = y - y.mean(0)
    y = bp(y, lo=spec.get('hp', 25), hi=spec.get('lp'))
    y = fade(y, spec.get('fin', 0.004), spec.get('fout', 0.12))
    return y * lin(-1.0) / (np.abs(y).max() + 1e-12)


def layer(parts, dur=1.0):
    """several cuts stacked into one sound: [(cut spec, offset s, gain dB), ...], peak-normalised to -1 dBFS"""
    out = np.zeros((int(dur * SR), 2))
    for spec, off, g in parts:
        y = stereo(cut('layer', spec))
        o = int(off * SR)
        k = min(len(y), len(out) - o)
        out[o:o + k] += y[:k] * lin(g)
    return out * lin(-1.0) / (np.abs(out).max() + 1e-12)


def earshot_sound(design, n=1, seed=1):
    """a sound from earshot's coded catalogue (MIT), cached in audio/gen/earshot/"""
    d = os.path.join(GEN, 'earshot')
    os.makedirs(d, exist_ok=True)
    out = os.path.join(d, design.replace('/', '_') + f'_s{seed}.wav')
    if not os.path.exists(out):
        subprocess.run([EARSHOT, 'make', '--sound', design, '--n', str(n), '--seed', str(seed), '-o', out],
                       check=True, capture_output=True, stdin=subprocess.DEVNULL)
    y = read48(out)
    y = fade(y - y.mean(0), 0.002, 0.05)
    return y * lin(-1.0) / (np.abs(y).max() + 1e-12)


# ------------------------------------------------------------------------------------------------ beds (numpy)

def smooth_noise(n, rate_hz, rng):
    """a slowly wandering control signal, about N(0,1), moving at about rate_hz"""
    k = max(4, int(n / SR * rate_hz * 4) + 4)
    pts = rng.standard_normal(k)
    xs = np.linspace(0, n, k)
    from scipy.interpolate import CubicSpline
    return CubicSpline(xs, pts)(np.arange(n))


def coloured(n, rng, lo, hi, order=2):
    """band-limited noise, unit RMS"""
    w = rng.standard_normal(n)
    y = bp(w, lo, hi, order)
    return y / (np.sqrt(np.mean(y ** 2)) + 1e-12)


def wind_bed(n, seed=7):
    """wind low across the grass from screen right: two decorrelated noise bands under one gust envelope (slow
    swells of about +-4 dB; a wider range let single gusts measure as loud as the blast and set the film's loudness),
    the gusts brightening the band"""
    rng = np.random.default_rng(seed)
    g = smooth_noise(n, 0.12, rng) * 0.6 + smooth_noise(n, 0.35, rng) * 0.25
    gust = np.exp(0.5 * np.tanh(g))                         # ~ -4 .. +4 dB
    out = np.zeros((n, 2))
    for ch, side in ((0, 0.72), (1, 1.0)):                  # right louder: the wind comes from screen right
        low = coloured(n, rng, 70, 420, 2)
        mid = coloured(n, rng, 300, 1600, 2)
        bright = np.clip(gust - 1, 0, None)
        out[:, ch] = side * (low * gust * 0.8 + mid * (0.25 + 0.5 * bright) * gust)
    return out / np.sqrt(np.mean(out ** 2))


def grass_bed(n, seed=11):
    """crushed grass hissing and stirring: high band noise in short swells that follow the wind a beat late"""
    rng = np.random.default_rng(seed)
    g = np.exp(0.8 * np.tanh(smooth_noise(n, 0.4, rng)))
    flutter = 1 + 0.35 * np.tanh(smooth_noise(n, 3.0, rng))
    out = np.stack([coloured(n, rng, 2200, 7500, 2), coloured(n, rng, 2200, 7500, 2)], 1)
    out *= (g * flutter)[:, None]
    out[:, 1] *= 1.15
    return out / np.sqrt(np.mean(out ** 2))


def city_bed(n, seed=13):
    """the far city at screen left: a low hum of traffic and machines, and far crackling fires as sparse soft ticks"""
    rng = np.random.default_rng(seed)
    hum = coloured(n, rng, 35, 190, 3) * (1 + 0.2 * np.tanh(smooth_noise(n, 0.08, rng)))
    crack = np.zeros(n)
    for t in rng.uniform(0, n / SR, int(n / SR * 2.2)):     # about two far crackles a second
        i = int(t * SR)
        L = int(SR * rng.uniform(0.004, 0.02))
        if i + L < n:
            crack[i:i + L] += rng.standard_normal(L) * np.exp(-np.arange(L) / (L / 4)) * rng.uniform(0.2, 1.0)
    crack = bp(crack, 900, 3500)
    crack /= np.sqrt(np.mean(crack ** 2)) + 1e-12
    left = hum + 0.18 * crack
    return np.stack([left, 0.55 * left], 1) / np.sqrt(np.mean(left ** 2))


def air_floor(n, seed=17):
    rng = np.random.default_rng(seed)
    a = np.stack([coloured(n, rng, 60, 900, 2), coloured(n, rng, 60, 900, 2)], 1)
    return a


def sub_drop(dur=1.8, f0=62.0, f1=31.0, seed=3):
    """a sub-bass drop: a sine falling f0 -> f1, fast attack, exponential tail, with a soft click of air on top"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.35)
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = (1 - np.exp(-t / 0.006)) * np.exp(-t / (dur / 3.2))
    y = np.sin(ph) * e + 0.25 * np.sin(2 * ph) * e
    y = fade(y, 0.0, 0.2)
    return y * lin(-1.0) / np.abs(y).max()


def thump(dur=0.6, f0=95.0, f1=42.0):
    """a short bass thump for the hit: a fast falling sine with a tight body"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.05)
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = (1 - np.exp(-t / 0.002)) * np.exp(-t / 0.12)
    y = fade(np.sin(ph) * e, 0.0, 0.1)
    return y * lin(-1.0) / np.abs(y).max()


# ------------------------------------------------------------------------------------------------ the mix

def place(buf, y, t, gain_db=0.0, p=None, align='start'):
    """add sound y into buf with its first sample at t seconds (align 'start'), or with its 50 ms pre-roll
    ending at t (align 'hit': the hit lands on t); p pans it"""
    y = stereo(y) if p is None else pan(y, p)
    i = int(round(t * SR)) - (int(PRE * SR) if align == 'hit' else 0)
    j0, k0 = max(0, i), max(0, -i)
    j1 = min(len(buf), i + len(y))
    if j1 > j0:
        buf[j0:j1] += y[k0:k0 + j1 - j0] * lin(gain_db)


def automation(n, points, default=0.0):
    """a gain curve in dB from (t, dB) points, linear in dB between them, as a linear gain array"""
    if not points:
        return np.full(n, lin(default))
    ts = np.array([p[0] for p in points]) * SR
    ds = np.array([p[1] for p in points], float)
    return lin(np.interp(np.arange(n), ts, ds))


def limiter(x, ceiling_db=-2.0, release=0.08, look=0.003):
    """true-peak limiter: 4x oversampled peak, gain held ahead of each peak (look) and released smoothly"""
    import soxr
    up = soxr.resample(x, SR, 4 * SR, quality='VHQ')
    pk = np.abs(up).max(1).reshape(-1, 4).max(1)[:len(x)]
    pk = np.pad(pk, (0, len(x) - len(pk)))
    need = np.minimum(1.0, lin(ceiling_db) / np.maximum(pk, 1e-9))
    L = int(look * SR)
    from scipy.ndimage import minimum_filter1d
    held = minimum_filter1d(need, size=2 * L + 1, origin=0)
    a = np.exp(-1 / (release * SR))
    g = np.ones_like(held)
    idx = np.flatnonzero(held < 1.0)
    if len(idx):                        # instant attack (already ahead by `look`), exponential release; only
        tail = int(12 * release * SR)   # the stretches near a peak are walked sample by sample
        starts = idx[np.r_[True, np.diff(idx) > tail]]
        ends = np.r_[idx[np.r_[np.diff(idx) > tail, True]] + tail]
        for s0, s1 in zip(starts, ends):
            cur = 1.0
            for i in range(s0, min(s1, len(held))):
                v = held[i]
                cur = v if v < cur else v + (cur - v) * a
                g[i] = cur
    sb, sa = [1 - np.exp(-1 / (0.0007 * SR))], [1, -np.exp(-1 / (0.0007 * SR))]
    g, _ = signal.lfilter(sb, sa, g, zi=signal.lfilter_zi(sb, sa) * g[0])     # start settled, not from 0
    g = np.minimum(g, held)
    return x * g[:, None], float(db(g.min()))


def true_peak_db(x):
    import soxr
    return db(np.abs(soxr.resample(x, SR, 4 * SR, quality='VHQ')).max())


def lufs(x):
    import pyloudnorm as pyln
    return float(pyln.Meter(SR).integrated_loudness(x))


# ------------------------------------------------------------------------------------------------ the cue sheet
# Times are on the film clock: A's events at A's own time, B's as B0 + t (B0 = A's frames / 24, set at run time).
# Each cue: (time, sound, gain dB on the -1 dBFS cut, pan -1..1 or None, align, the picture event).
# 'hit' cues land their first hit on the time; 'start' cues begin there. Drawn times were read from the picture
# (contact sheets, frame differences, crops); where nothing is drawn the prompt's time stands (CUES.md says which).
B0 = None


def cue_list(b0):
    B = lambda t: b0 + t          # noqa: E731
    return [
        # --- take A (0:00-0:45)
        (4.30, 'mud_press', -22, 0.35, 'hit', 'A 4.2: her left palm presses the mud'),
        (5.10, 'mud_give', -27, 0.45, 'hit', 'A 5.1: her right fingers give way in the mud'),
        (6.42, 'knock1', -19, 0.55, 'hit', 'A 6.42: first knock inside the hatch (dust lifts off the paint)'),
        (6.79, 'knock2', -20, 0.55, 'hit', 'A 6.79: second knock inside the hatch'),
        (7.79, 'tap1', -18, 0.25, 'hit', 'A 7.79: her left knuckles tap the hatch'),
        (8.25, 'tap2', -22, 0.25, 'hit', 'A 8.25: second tap, weaker'),
        (10.30, 'foot1', -17, -0.1, 'hit', 'A 10.30: his bare foot plants beside her hand'),
        (11.20, 'mud_push', -23, 0.1, 'hit', 'A 11.0-12.2: she pushes up onto one knee'),
        (13.05, 'whoosh_fist', -21, -0.1, 'start', 'A 12.8-13.5: the fist comes in one stretch smear'),
        (13.62, 'punch', -18, 0.0, 'hit', 'A 13.62 HIT: his knuckles meet her cheek (hit drawings 13.62-13.71)'),
        (14.48, 'whoosh_kick', -21, -0.2, 'start', 'A 14.3-14.9: the kick, a smear of three feet'),
        (14.92, 'kick', -17, 0.1, 'hit', 'A 14.92 HIT: the kick lands (hit drawings 14.92-15.00)'),
        (15.88, 'skid', -19, 0.4, 'hit', 'A 15.9-16.9: she lands and skids through the mud'),
        (17.70, 'mud_rise', -25, 0.3, 'hit', 'A 17.6-18.4: she pushes up onto her knees'),
        (18.25, 'foot2', -18, -0.2, 'hit', 'A 18.25: his stride as he overtakes her'),
        (18.70, 'stab', -19, 0.1, 'hit', 'A 18.70: the stab below her ribs'),
        (19.45, 'pull', -22, 0.1, 'hit', 'A 19.4: he pulls the steel out (he keeps it in his hand)'),
        (22.62, 'heel_drag', -17, 0.0, 'hit', 'A 22.6-23.6: her sneakers drag two furrows as she is lifted'),
        (28.83, 'neck', -17, 0.0, 'hit', 'A 28.83: the sideways jerk, a dry crack, then silence'),
        (29.98, 'whoosh_fling', -20, 0.3, 'start', 'A 30.0-30.35: he flings her down to screen right'),
        (30.83, 'land', -17, 0.1, 'hit', 'A 30.83: her shoulder strikes the mud (from above)'),
        (30.94, 'land_hip', -19, 0.1, 'hit', 'A 30.92: her hip'),
        (31.08, 'land_hand', -21, -0.1, 'hit', 'A 31.08: her limp left hand'),
        (31.12, 'mud_rain_a', -17, 0.0, 'start', 'A 31.1-32.6: the sheet of mud rains back over her'),
        (38.40, 'knock3', -20, 0.6, 'hit', 'A 38.4: two knocks again inside the hatch (not drawn: the prompt time)'),
        (39.00, 'knock4', -21, 0.6, 'hit', 'A 39.0: second knock'),
        (39.60, 'tram', -21, -0.7, 'start', 'A 39.6-B 1.8: one far tram on the elevated line, carried over the join'),
        (43.50, 'knot', -21, 0.4, 'start', 'A 43.5-44.1: the knot moves under her jacket, a faint wet creak'),
        # --- take B (0:45-1:30)
        (B(3.00), 'pebbles', -18, 0.1, 'hit', 'B 3.00: the pebbles snap in to her spine (drawn at 3.0, written 2.4)'),
        (B(3.21), 'blast', -16, 0.1, 'hit', 'B 3.21: colour back, the earth blasts up (impact frames 3.08-3.21 silent)'),
        (B(3.21), 'blast_sub', -24, 0.0, 'start', 'B 3.21: sub-bass drop under the blast'),
        (B(4.30), 'clods1', -17, 0.15, 'start', 'B 4.3-8.5: clods and spray rain back, the last ones by 8.5'),
        (B(6.60), 'clods2', -19, 0.1, 'start', 'B 6.6-8.5: the last clods'),
        (B(9.20), 'stitches', -20, 0.2, 'start', 'B 9.2-9.6: stitches pop along her spine'),
        (B(9.62), 'tear', -18, 0.2, 'hit', 'B 9.62-9.95: four cords tear out of her back'),
        (B(10.62), 'tip1', -19, 0.45, 'hit', 'B 10.62: a leg tip tests the mud'),
        (B(11.00), 'tip2', -19, -0.45, 'hit', 'B 11.00: the second'),
        (B(11.21), 'tip3', -19, 0.25, 'hit', 'B 11.21: the third'),
        (B(11.50), 'tip4', -19, -0.1, 'hit', 'B 11.50: the fourth'),
        (B(11.70), 'creak_lift', -16, 0.0, 'start', 'B 11.7-15.0: the legs lift her, joints creaking'),
        (B(12.70), 'step1', -22, 0.3, 'hit', 'B 12-15: hooked feet stepping beneath her'),
        (B(13.55), 'step2', -23, -0.3, 'hit', ''),
        (B(14.35), 'step3', -24, 0.2, 'hit', ''),
        (B(15.10), 'creak_rise', -17, 0.1, 'start', 'B 15.0-18.3: the legs straighten; hips, then shoulders, then the black tissue'),
        (B(18.54), 'jerk1', -22, 0.1, 'hit', 'B 18.54: her chin lifts, first jerk'),
        (B(19.04), 'jerk2', -23, 0.1, 'hit', 'B 19.04: second'),
        (B(19.67), 'jerk3', -22, 0.1, 'hit', 'B 19.67: third'),
        (B(20.35), 'breath', -18, 0.1, 'hit', 'B 20.4: one strained breath (shoulders barely move)'),
        (B(20.85), 'creak_turn', -17, 0.2, 'start', 'B 20.8-21.7: the legs turn her on him'),
        (B(21.80), 'hooks', -19, 0.35, 'hit', 'B 21.8: the rear legs brace, hooks biting mud'),
        (B(22.40), 'creak_coil', -19, 0.3, 'start', 'B 22.3-23.1: the front pair coil back'),
        (B(23.50), 'whip', -18, -0.3, 'start', 'B 23.5-23.95: the whip, smear and drybrush crescent at 23.8'),
        (B(24.375), 'hit_crack', -16, -0.2, 'hit', 'B 24.375 HIT: both tips strike his back (drawn 24.375, written 24.1)'),
        (B(24.42), 'hit_thump', -23, 0.0, 'start', 'B 24.42-24.54: white impact frames; the bass thump'),
        (B(24.42), 'hit_body', -20, -0.2, 'hit', 'B 24.42: the blow into his body'),
        (B(24.65), 'fence', -20, -0.35, 'start', 'B 24.6-26.1: the legs drive on, the steel fence buckles, bolts ping, metal screams'),
        (B(27.62), 'plough', -18, -0.3, 'hit', 'B 27.6-28.2: his feet end two furrows in the mud (not drawn sliding)'),
        (B(29.00), 'pop1', -19, -0.3, 'hit', 'B 29.0: a rib knocks back into place (not seen in the drawing)'),
        (B(29.30), 'pop2', -20, -0.3, 'hit', 'B 29.3: the second'),
        (B(33.55), 'drip', -20, 0.0, 'hit', 'B 30.1-34.4: near silence on her face; one drip of oil in the hold'),
        (B(34.45), 'oil_stretch', -16, 0.0, 'start', 'B 34.4-35.6: a bead of oil stretches on a thread'),
        (B(35.58), 'drip2', -18, 0.0, 'hit', 'B 35.6: the bead pinches free'),
        (B(35.70), 'orbs', -15, 0.0, 'start', 'B 35.7-39.6: dozens of orbs sag, sway and touch'),
        (B(37.70), 'cleaver', -18, -0.2, 'hit', 'B 37.7: one flattens into a cleaver'),
        (B(38.50), 'spear', -18, -0.3, 'start', 'B 38.5: another draws out into a spear'),
        (B(40.20), 'oil_creak', -19, 0.3, 'start', 'B 39.7-45.0: the standoff; a slow wet creak of oil'),
    ]


# The beds' level, as (time, dB) points on the film clock relative to each bed's nominal level. Silence where the
# picture asks: after the neck crack (A 28.83), B 2.0-3.2 (the wind drops away; the impact frames are silent), after
# the fence (near silence: wind and drips), and B's face close-up (30.1-34.4). Under the two lines the beds dip.
def bed_points(b0):
    B = lambda t: b0 + t          # noqa: E731
    return [
        (0.0, -60), (0.5, -6), (2.5, -2),                        # never an abrupt start; the seeded wind opens on a
                                                                 # gust, so it comes in under itself
        (5.9, 0), (6.05, -3),                                    # A cut 2: down at ground level by the hatch
        (8.9, -3), (9.15, -8), (10.2, -8), (10.6, -3),           # under the whisper
        (11.0, 0),
        (26.20, 0), (26.50, -5), (28.10, -5), (28.55, 0),        # under Gaku's line
        (28.80, 0), (28.95, -15), (29.75, -15), (30.3, -2),      # the crack, then silence; the fling
        (30.5, -2), (33.4, -2), (33.6, 1),                       # the largest, longest layout opens up
        (B(1.70), 1), (B(2.00), -22), (B(3.04), -22), (B(3.08), -45), (B(3.21), -45),
        (B(3.6), -16), (B(6.0), -5), (B(8.5), -4),
        (B(15.0), -2), (B(24.1), -2), (B(24.4), -7), (B(26.1), -7), (B(27.0), -14),
        (B(30.1), -14), (B(30.25), -19), (B(34.40), -19), (B(34.5), -10), (B(39.6), -10), (B(39.75), -3),
    ]


DIALOGUE = [                      # take A's vocal stem, only inside these windows (A time), with short fades
    (9.05, 10.40, 'LUCY: 聞こえたよ (Whisper medium: 9.04-9.9 s, tail to 10.35)'),
    (26.45, 28.15, 'GAKU: まだ立つ気か (Whisper medium: 26.72-28.24 s)'),
]
LEVELS = {                        # pre-master levels, dBFS RMS
    'wind': -38.0, 'grass': -51.0, 'city': -50.0, 'air': -66.0, 'speech': -37.0,
}


def sound(name, cache={}):
    """a cue's sound by name (CUTS: a raw Stable Audio take cut; ES: earshot's catalogue; SYN: numpy)"""
    if name not in cache:
        if name in CUTS:
            cache[name] = cut(name, CUTS[name])
        elif name in ES:
            d, seed, spec = ES[name]
            y = earshot_sound(d, seed=seed)
            if spec.get('k') is not None:
                ons = onsets(y)
                s = max(0, ons[spec['k']] - int(PRE * SR))
                y = fade(y[s:s + int(spec.get('len', 1.0) * SR)], 0.003, spec.get('fout', 0.05))
                y = y * lin(-1.0) / np.abs(y).max()
            cache[name] = y
        elif name in LAY:
            cache[name] = layer(LAY[name])
        elif name in SYN:
            cache[name] = SYN[name]()
        else:
            raise KeyError(name)
    return cache[name]


def build(a_path, b_path, stems=None):
    na, nb = frames(a_path), frames(b_path)
    b0 = na / FPS
    n = int(round((na + nb) / FPS * SR))
    print(f'A {na} frames, B {nb} frames: join at {b0:.6f} s, length {n / SR:.6f} s ({n} samples)')
    # beds
    auto = automation(n, bed_points(b0))
    wind = wind_bed(n) * lin(LEVELS['wind'])
    grass = grass_bed(n) * lin(LEVELS['grass'])
    city = city_bed(n) * lin(LEVELS['city'])
    beds = (wind + grass + city) * auto[:, None]
    beds += air_floor(n) * lin(LEVELS['air'])
    # dialogue
    v = read48(os.path.join(GEN, 'A_vocals.flac'))
    dlg = np.zeros((n, 2))
    sp = []
    for t0, t1, _ in DIALOGUE:
        i0, i1 = int(t0 * SR), int(t1 * SR)
        seg = fade(v[i0:i1], 0.04, 0.12)
        dlg[i0:i1] += seg
        sp.append(seg)
    g = LEVELS['speech'] - rms_db(np.concatenate([s[int(0.1 * SR):-int(0.1 * SR)] for s in sp]))
    dlg *= lin(g)
    # effects
    fx = np.zeros((n, 2))
    for t, name, gain, p, align, _ in cue_list(b0):
        place(fx, sound(name), t, gain, p, align)
    # nothing after the last frame; a 20 ms close so the sharp end does not click
    mix = beds + dlg + fx
    mix = fade(mix, 0.0, 0.02)
    # master: gain to -16 LUFS, true-peak limit at -2.0 dBTP, repeat the gain until it holds
    gain = -16.0 - lufs(mix)
    for _ in range(4):
        out, gr = limiter(mix * lin(gain), -2.0)
        L = lufs(out)
        if abs(L + 16.0) < 0.05:
            break
        gain += -16.0 - L
    rep = {'length_s': n / SR, 'join_s': b0, 'gain_db': round(gain, 2), 'limiter_max_gr_db': round(-gr, 2),
           'lufs': round(lufs(out), 2), 'true_peak_dbtp': round(true_peak_db(out), 2),
           'sample_peak_dbfs': round(db(np.abs(out).max()), 2), 'speech_gain_db': round(g, 2)}
    if stems:
        os.makedirs(stems, exist_ok=True)
        for nm, s in (('beds', beds), ('dialogue', dlg), ('effects', fx)):
            sf.write(os.path.join(stems, f'{nm}.flac'), np.clip(s * lin(gain), -1, 1), SR, subtype='PCM_24')
    return out, rep


def build_original(a_path, b_path):
    """A's and B's own audio joined at the same point: A cut or padded to its video length, B from there"""
    na, nb = frames(a_path), frames(b_path)
    b0 = int(round(na / FPS * SR))
    n = int(round((na + nb) / FPS * SR))
    xa, xb = decode(a_path), decode(b_path)
    out = np.zeros((n, 2))
    out[:min(b0, len(xa))] = xa[:b0]
    k = min(len(xb), n - b0)
    out[b0:b0 + k] = xb[:k]
    return out


# CUTS, ES, SYN: see the end of the file (filled from what the takes hold)
ES, SYN, LAY = {}, {}, {}


def original_wind_parts(a_path, b_path, wind_lu=-14.0):
    """part 1's takes and wind before they are summed: the takes' audio, the unit wind bed, its automation, the wind
    (bed x automation x gain) and the whole-file trim in dB. build_original_wind's output is (orig + wind) * lin(trim)."""
    orig = build_original(a_path, b_path)
    n = len(orig)
    bed = wind_bed(n)
    auto = automation(n, bed_points(frames(a_path) / FPS))
    wind = bed * auto[:, None]
    gain = lin(lufs(orig) + wind_lu - lufs(wind))
    wind *= gain
    trim = min(0.0, -2.0 - true_peak_db(orig + wind))
    return {'orig': orig, 'bed': bed, 'auto': auto, 'gain': gain, 'wind': wind, 'trim': trim}


def build_original_wind(a_path, b_path, wind_lu=-14.0):
    """The author, 20 December: "Please bring the original sound" then "Add the wind but not too loud". The takes'
    own audio, untouched, with only the wind bed under it: the same seeded wind and the same automation as the
    local mix (it dips under both lines and drops away where the picture is silent), set wind_lu LU under the takes'
    integrated loudness. No limiter: the whole is only turned down if its true peak would pass -2.0 dBTP."""
    p = original_wind_parts(a_path, b_path, wind_lu)
    orig, wind, trim = p['orig'], p['wind'], p['trim']
    out = orig + wind
    out *= lin(trim)
    stats = {'original_lufs': round(lufs(orig), 2), 'wind_lufs': round(lufs(wind * lin(trim)), 2),
             'wind_lu_under': wind_lu, 'trim_db': round(trim, 2), 'lufs': round(lufs(out), 2),
             'true_peak_dbtp': round(true_peak_db(out), 2)}
    return out, stats


# The wind under part 2's take A2, as (time, dB) points on the film clock (t0: where A2 starts, 90.083 s), on the same
# scale as bed_points. It carries on at part 1's last level (-3 from B 39.75); A2 times as measured in A2's own audio
# and picture (FH3_P2_take_A2.md).
def a2_bed_points(t0):
    T = lambda t: t0 + t          # noqa: E731
    return [
        (T(0.0), -3),
        (T(0.60), -3), (T(0.85), -8), (T(2.50), -8), (T(3.00), -3),         # under Gaku's line (heard 0.92-2.50)
        (T(13.30), -3), (T(13.50), -22), (T(13.542), -45), (T(13.667), -45),  # impact flash 1: three monochrome
        (T(14.00), -16), (T(15.00), -3),                                     # frames 13.542-13.667 (the take hits)
        (T(25.30), -3), (T(25.60), -9), (T(26.40), -9), (T(26.70), -3),     # the take goes quiet (-36 to -39 dBFS)
        (T(36.20), -3), (T(36.40), -7), (T(36.90), -7), (T(37.10), -3),     # the street after the screams stop
        (T(38.00), -3), (T(38.21), -22), (T(38.25), -45), (T(38.375), -45),  # impact flash 2: 38.25-38.375
        (T(38.75), -16), (T(39.75), -3),
        (T(42.00), -3), (T(42.70), -14), (T(43.00), -16),                   # the still hold from 42.0: the wind
    ]                                                                       # stays, under the take's tail


def build_original_wind_film(a_path, b_path, a2_path, wind_lu=-14.0, seed=10, xfade=(89.0, 90.0), join_fade=0.0):
    """Part 1 as delivered (build_original_wind, sample for sample up to xfade[0]) then part 2's take A2's own audio,
    untouched, from A's + B's frames / 24 s, cut or padded to A2's frames / 24. The wind carries on under A2: part 1's
    bed cannot be made longer (wind_bed normalises over its length and draws all its streams from one rng), so a
    second seeded bed at part 1's wind gain takes over in an equal-power crossfade over xfade (before the join), its
    gust level over the crossfade matched to part 1's and eased back to the nominal over 4 s. Under A2 it follows
    a2_bed_points and fades over the last 0.5 s; the takes do not. join_fade: a raised-cosine fade of that many
    seconds on each side of the join (0: none). The whole is only turned down if the true peak from xfade[0] on
    would pass -2.0 dBTP."""
    p = original_wind_parts(a_path, b_path, wind_lu)
    orig, wind1, trim = p['orig'], p['wind'], p['trim']
    part1 = orig + wind1
    part1 *= lin(trim)                                   # = build_original_wind's output
    n1 = len(orig)
    t2 = n1 / SR
    n2 = int(round(frames(a2_path) / FPS * SR))
    x2 = decode(a2_path)[:n2]
    take2 = np.zeros((n2, 2))
    take2[:len(x2)] = x2
    n = n1 + n2
    i0, i1 = int(round(xfade[0] * SR)), int(round(xfade[1] * SR))
    # the continuation bed, from the crossfade to the end
    bed2 = wind_bed(n - i0, seed=seed)
    match = rms_db(p['bed'][i0:i1]) - rms_db(bed2[:i1 - i0])
    m = automation(n - i0, [(0.0, match), ((i1 - i0) / SR, match), ((i1 - i0) / SR + 4.0, 0.0)])
    auto2 = automation(n, bed_points(frames(a_path) / FPS) + a2_bed_points(t2))[i0:]
    wind2 = bed2 * (auto2 * m * p['gain'] * lin(trim))[:, None]
    k = int(0.5 * SR)
    wind2[-k:] *= rcos(k, False)[:, None]
    th = np.pi / 2 * np.arange(i1 - i0) / (i1 - i0)
    windx = wind2.copy()
    windx[:i1 - i0] = wind1[i0:i1] * lin(trim) * np.cos(th)[:, None] + wind2[:i1 - i0] * np.sin(th)[:, None]
    # the takes from the crossfade on, with the optional fades either side of the join
    takes = np.concatenate([orig[i0:] * lin(trim), take2])
    if join_fade:
        f = int(join_fade * SR)
        j = n1 - i0
        takes[j - f:j] *= rcos(f, False)[:, None]
        takes[j:j + f] *= rcos(f)[:, None]
    out = np.zeros((n, 2))
    out[:i0] = part1[:i0]
    out[i0:] = takes + windx
    tp = true_peak_db(out[max(0, i0 - SR):])
    trim2 = min(0.0, -2.0 - tp)
    if trim2:
        out *= lin(trim2)
    wind_film = np.concatenate([wind1[:i0] * lin(trim), windx]) * lin(trim2)
    stats = {'length_s': round(n / SR, 6), 'join_s': round(t2, 6), 'xfade_s': list(xfade), 'seed': seed,
             'gust_match_db': round(match, 2), 'join_fade_ms': join_fade * 1000, 'trim_db': round(trim2, 2),
             'lufs': round(lufs(out), 2), 'lufs_part1': round(lufs(out[:n1]), 2), 'lufs_a2': round(lufs(out[n1:]), 2),
             'true_peak_dbtp': round(true_peak_db(out), 2),
             'wind_lufs_part1': round(lufs(wind_film[:n1]), 2), 'wind_lufs_a2': round(lufs(wind_film[n1:]), 2),
             'a2_lufs': round(lufs(take2), 2)}
    return out, stats, wind_film


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['gen', 'mix', 'original', 'original_wind', 'original_wind_film', 'cues'])
    ap.add_argument("--wind-lu", type=float, default=-14.0)
    ap.add_argument('names', nargs='*')
    ap.add_argument('--a')
    ap.add_argument('--b')
    ap.add_argument('--a2')
    ap.add_argument('--out')
    ap.add_argument('--stems')
    a = ap.parse_args()
    if a.cmd == 'gen':
        return cmd_gen(a)
    if a.cmd == 'cues':
        b0 = frames(a.a) / FPS if a.a else 1081 / FPS
        for t, name, gain, p, align, what in cue_list(b0):
            tk = plan()['takes']
            if name in CUTS or name in LAY:
                specs = [CUTS[name]] if name in CUTS else [sp for sp, _, _ in LAY[name]]
                src = 'Stable Audio ' + ' + '.join(dict.fromkeys(
                    f"`{sp['take']}` s{tk[sp['take']]['seed']}" for sp in specs))
            else:
                src = 'earshot' if name in ES else 'numpy'
            print(f'| {int(t // 60)}:{t % 60:05.2f} | {what} | {name} | {src} | {gain:+d} |')
        return
    if a.cmd == 'mix':
        out, rep = build(a.a, a.b, a.stems)
        sf.write(a.out, out, SR, subtype='PCM_24')
        print(json.dumps(rep, indent=1))
    if a.cmd == 'original':
        out = build_original(a.a, a.b)
        sf.write(a.out, out, SR, subtype='PCM_24')
        print(f'{a.out}: {len(out) / SR:.6f} s')
    if a.cmd == 'original_wind':
        out, stats = build_original_wind(a.a, a.b, a.wind_lu)
        sf.write(a.out, out, SR, subtype='PCM_24')
        print(f'{a.out}: {len(out) / SR:.6f} s', json.dumps(stats))
    if a.cmd == 'original_wind_film':
        out, stats, _ = build_original_wind_film(a.a, a.b, a.a2, a.wind_lu)
        sf.write(a.out, out, SR, subtype='PCM_24')
        print(f'{a.out}: {len(out) / SR:.6f} s', json.dumps(stats))


# ------------------------------------------------------------------------------------------------ what each cue plays
# Chosen from each take's hits (onsets) and envelope, then checked with earshot (CUES.md). 'k' counts the hits
# onsets() finds in the take; 'at' starts a texture at a time in its take (beds and textures skip the first second
# where the take allows). lp: a low-pass for distance or for sounds heard through steel.
CUTS = {
    # take A
    'mud_press':    dict(take='mud_hand', at=1.85, len=0.65, fin=0.03, fout=0.25),
    'mud_give':     dict(take='mud_hand', k=2, len=0.45, fout=0.2),
    'knock1':       dict(take='hatch_knock_b', k=0, len=0.42, fout=0.18, lp=1300),
    'knock2':       dict(take='hatch_knock_b', k=1, len=0.42, fout=0.18, lp=1300),
    'knock3':       dict(take='hatch_knock_b', k=2, len=0.42, fout=0.18, lp=1100),
    'knock4':       dict(take='hatch_knock_b', k=1, len=0.42, fout=0.18, lp=1100, speed=0.94),
    'tap1':         dict(take='knuckle_tap_b', k=0, len=0.30, fout=0.12),
    'tap2':         dict(take='knuckle_tap_b', k=2, len=0.30, fout=0.12),
    'foot1':        dict(take='foot_mud', k=1, len=0.30, fout=0.12, speed=0.85),
    'foot2':        dict(take='foot_mud', k=4, len=0.30, fout=0.12, speed=0.85),
    'mud_push':     dict(take='mud_hand', at=2.55, len=1.0, fin=0.06, fout=0.35),
    'whoosh_fist':  dict(take='whoosh_fist', at=0.75, len=0.75, fin=0.05, fout=0.25),
    'whoosh_kick':  dict(take='whoosh_fist', at=0.80, len=0.60, fin=0.05, fout=0.2, speed=1.1),
    'whoosh_fling': dict(take='whoosh_fist', at=0.70, len=0.95, fin=0.08, fout=0.3, speed=0.8),
    'punch':        dict(take='punch_crack', k=0, len=0.50, fout=0.25),
    'kick':         dict(take='kick_thud', k=0, len=0.80, fout=0.3),
    'skid':         dict(take='mud_skid', at=0.22, len=1.35, fin=0.01, fout=0.4),
    'mud_rise':     dict(take='mud_hand', at=0.90, len=0.8, fin=0.04, fout=0.3),
    'pull':         dict(take='wet_creak', at=0.90, len=0.40, fin=0.03, fout=0.15),
    'heel_drag':    dict(take='heel_drag', at=1.50, len=1.10, fin=0.04, fout=0.3),
    'neck':         dict(take='neck_crack', k=2, len=0.30, fout=0.12),
    'land':         dict(take='body_land', k=0, len=1.10, fout=0.45),
    'land_hip':     dict(take='foot_mud', k=4, len=0.35, fout=0.15, speed=0.8),
    'land_hand':    dict(take='mud_hand', k=7, len=0.30, fout=0.12),
    'mud_rain_a':   dict(take='mud_rain', at=1.90, len=2.0, fin=0.05, fout=0.8),
    'tram':         dict(take='tram_far_b', at=1.20, len=7.2, fin=2.0, fout=2.4, lp=2500),
    'knot':         dict(take='wet_creak', at=2.10, len=0.8, fin=0.1, fout=0.3),
    # take B
    'blast':        dict(take='blast', k=0, len=3.6, fout=1.6),
    'clods1':       dict(take='mud_rain', at=1.10, len=4.2, fin=0.1, fout=1.2),
    'clods2':       dict(take='mud_rain', at=3.50, len=1.9, fin=0.1, fout=0.6),
    'stitches':     dict(take='cords_tear', at=2.55, len=0.45, fin=0.02, fout=0.1),
    'tear':         dict(take='cords_tear', k=0, len=0.95, fout=0.3),
    'tip1':         dict(take='leg_tap', k=3, len=0.25, fout=0.1),
    'tip2':         dict(take='leg_tap', k=2, len=0.25, fout=0.1, lp=3000, speed=0.9),
    'tip3':         dict(take='leg_tap', k=7, len=0.25, fout=0.1),
    'tip4':         dict(take='leg_tap', k=5, len=0.25, fout=0.1, lp=3000),
    'hooks':        dict(take='leg_tap', k=3, len=0.30, fout=0.12, speed=0.85),
    'step1':        dict(take='leg_tap', k=8, len=0.22, fout=0.1),
    'step2':        dict(take='leg_tap', k=2, len=0.22, fout=0.1, lp=3000, speed=0.8),
    'step3':        dict(take='leg_tap', k=5, len=0.22, fout=0.1, lp=3000, speed=0.9),
    'creak_lift':   dict(take='joint_creak', at=2.10, len=3.3, fin=0.3, fout=0.6),
    'creak_rise':   dict(take='joint_creak', at=4.20, len=3.3, fin=0.3, fout=0.6),
    'creak_turn':   dict(take='joint_creak', at=5.60, len=1.0, fin=0.1, fout=0.3),
    'creak_coil':   dict(take='wet_creak', at=3.00, len=0.8, fin=0.1, fout=0.25),
    'jerk1':        dict(take='wet_creak', k=5, len=0.25, fout=0.1),
    'jerk2':        dict(take='wet_creak', k=6, len=0.25, fout=0.1),
    'jerk3':        dict(take='wet_creak', k=12, len=0.25, fout=0.1),
    'breath':       dict(take='breath', at=1.30, len=0.95, fin=0.04, fout=0.3),
}
CUTS.update({
    'whip':         dict(take='whip_rush', at=0.85, len=0.60, fin=0.06, fout=0.2),
    'hit_crack':    dict(take='punch_crack', k=1, len=0.35, fout=0.15),
    'hit_body':     dict(take='kick_thud', k=0, len=0.60, fout=0.25),
    'fence':        dict(take='fence_tear', at=0.05, len=2.6, fin=0.03, fout=1.0),
    'plough':       dict(take='mud_plough', at=0.40, len=0.75, fin=0.02, fout=0.3),
    'pop1':         dict(take='bone_pop', k=1, len=0.20, fout=0.08),
    'pop2':         dict(take='bone_pop', k=2, len=0.20, fout=0.08),
    'drip':         dict(take='oil_drip', k=1, len=0.30, fout=0.12),
    'drip2':        dict(take='oil_drip', k=4, len=0.30, fout=0.12),
    'oil_stretch':  dict(take='oil_stretch', at=1.00, len=1.2, fin=0.1, fout=0.3),
    'orbs':         dict(take='orbs', at=1.10, len=3.9, fin=0.3, fout=0.8),
    'cleaver':      dict(take='orbs', k=13, len=0.30, fout=0.12),
    'spear':        dict(take='oil_stretch', at=2.00, len=1.0, fin=0.08, fout=0.3),
    'oil_creak':    dict(take='wet_creak', at=1.30, len=2.8, fin=0.3, fout=1.0),
})
# LAY: two or three Stable Audio cuts stacked into one sound: (cut spec, offset s, gain dB), then peak -1 dBFS
LAY.update({
    'stab': [(dict(take='stab', k=1, len=0.60, fout=0.25), 0.0, -3),             # the dull blow ...
             (dict(take='oil_stretch', at=1.0, len=0.5, fin=0.01, fout=0.25), 0.02, 0)],   # ... and the wet give
    'pebbles': [(dict(take='pebble_tick', k=3, len=0.2, fout=0.08), 0.0, 0),     # three small stones clicking in
                (dict(take='pebble_tick', k=1, len=0.2, fout=0.08), 0.045, -4),
                (dict(take='pebble_tick', k=4, len=0.2, fout=0.08), 0.11, -7)],
})
SYN.update({
    'blast_sub': sub_drop,          # numpy: 62 -> 31 Hz over 1.8 s
    'hit_thump': thump,             # numpy: 95 -> 42 Hz, 0.6 s
})


if __name__ == '__main__':
    sys.exit(main())
