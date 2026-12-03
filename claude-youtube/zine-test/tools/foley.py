"""Make the zine's foley: every sound the ident's paper-and-ink world makes, in code, from earshot's designs (learned
from CC0 recordings), its recipes (layers of those designs, audio/sfx/recipes/*.json) and numpy synthesis.

  /home/user/leonxlnx/earshot/.venv/bin/python tools/foley.py [names...]
      -> audio/sfx/<name>.flac (48 kHz, 24-bit; mono, the crackle bed stereo), audio/sfx/plan.json

No listening model is loaded here (tools/sfx_check.py listens). Every take is finished the same way: onset trimmed
(first 1 ms frame within 40 dB of the peak, cut 3 ms early, 2 ms de-click), peak-normalised to -1 dBFS, a raised-cosine
fade-out, and its loudest moment written to the plan as `peak_s` (the mixer aligns hits by it).

The sounds (each `name` is what tools/build_mix.py places). Learned designs (earshot resynthesis of one CC0
recording each) were preferred wherever earshot heard them as the thing better than its coded designs:
  copier_pass      the photocopier making a copy: the copy key, the motor (a vacuum cleaner 9 semitones down, dull),
                   the scan carriage's stepper whine and the lamp's buzz (numpy), the light bar's sweep (numpy), the
                   copy sliding out (a page turned). Apex (the light) in the plan as apex_s.
  lid_slam(_2)     the copier's lid slammed down: a microwave door's plastic-and-metal latch, 4 semitones lower (and
                   at pitch). Requested by the Concepts agent.
  paper_slide_1..2 a sheet slid across the desk (a page turned).   scissors_snip_1..3, scissors_cut   single strokes, a cut.
  paper_tear_1..2  a sheet torn.                 tape_rip_1..2   sticky tape ripped off the roll.
  stamp_1..3       a rubber stamp thumped down (the third a self-inker's clack).
  marker_1..3      a felt marker squeaking a stroke (0.45, 0.45, 1.0 s).
  type_key_1..4    one typewriter key.           type_run_s/m/l  typing, 0.5 / 0.9 / 1.4 s.
  type_return      the carriage return with its bell.
  cassette_play / cassette_stop   the deck's keys.
  tape_stop / tape_start   the sting's own tape slowing to a halt / spinning up (the curves tools/build_mix.py applies).
  crackle_bed      vinyl crackle, 12 s seamless, stereo.     static_1..3   radio static bursts for the black flashes.
"""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from scipy import signal
from earshot import api

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'audio', 'sfx'); REC = os.path.join(OUT, 'recipes')
db = lambda x: 20 * np.log10(np.maximum(np.abs(x), 1e-12))
undb = lambda d: 10 ** (np.asarray(d) / 20)
TMP = tempfile.mkdtemp(prefix='foley_')


# ---------------------------------------------------------------- sources
def es(sound, seed=0, st=0, **kw):
    """one take of an earshot design, as a mono float array at 48 kHz; st: varispeed by semitones (pitch and length)"""
    if st: return vs(es(sound, seed, **kw), st)
    p = os.path.join(TMP, f"{sound.replace('/', '_')}_{seed}_{abs(hash(json.dumps(kw, sort_keys=True))) % 10**6}.wav")
    api.make(sound=sound, out=p, seed=seed, **kw)
    return mono(p)


def vs(x, st):
    """varispeed by st semitones (a tape played faster or slower: pitch and length together)"""
    import soxr
    return soxr.resample(x, SR, SR / 2 ** (st / 12))


def recipe(name):
    p = os.path.join(TMP, name + '.wav')
    api.make(want=name, recipe=os.path.join(REC, name + '.json'), out=p)
    return mono(p)


def bank(sound, seed=0, dur=None):
    p = os.path.join(TMP, sound.replace('/', '_') + '.wav')
    api.sfx_render(sound, p, seed=seed, dur=dur)
    return mono(p)


def mono(p):
    x, sr = sf.read(p, always_2d=True); x = x.mean(axis=1)
    if sr != SR:
        import soxr; x = soxr.resample(x, sr, SR)
    return x


def load_take(path):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64).reshape(-1, 2)


# ---------------------------------------------------------------- helpers
def place(dst, x, at):
    i = int(round(at * SR)); n = min(len(x), len(dst) - i)
    if n > 0: dst[i:i + n] += x[:n]
    return dst


def fade(x, fin=0.0, fout=0.0):
    x = x.copy()
    for n, up in ((int(fin * SR), True), (int(fout * SR), False)):
        if n > 1:
            r = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
            if up: x[:n] *= r if x.ndim == 1 else r[:, None]
            else: x[-n:] *= r[::-1] if x.ndim == 1 else r[::-1, None]
    return x


def bp(x, lo, hi, order=4):
    sos = signal.butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'); return signal.sosfilt(sos, x)


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, 'highpass', fs=SR, output='sos'), x)


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, 'lowpass', fs=SR, output='sos'), x)


def peak_norm(x, to=-1.0):
    return x * undb(to) / (np.abs(x).max() + 1e-12)


def onset_index(x):
    m = np.abs(x if x.ndim == 1 else x.max(axis=1)); f = int(0.001 * SR)
    fr = m[: len(m) // f * f].reshape(-1, f).max(axis=1)
    return max(0, int(np.argmax(fr > fr.max() * undb(-40))) * f - int(0.003 * SR))


def trim_onset(x):
    return fade(x[onset_index(x):].copy(), fin=0.002)


def cut_to(x, dur, fout=0.04):
    return fade(x[:int(dur * SR)], fout=fout)


def peak_time(x, win=0.01):
    """the loudest 10 ms window (s from the start)"""
    m = x if x.ndim == 1 else x.mean(axis=1); n = int(win * SR)
    e = np.convolve(m ** 2, np.ones(n) / n, 'same'); return float(np.argmax(e) / SR)


def first_event(x, dur):
    """the first stroke of a take that holds several: from its onset, dur s"""
    return cut_to(trim_onset(x), dur, 0.03)


# ---------------------------------------------------------------- synthesis
def stepper_whine(dur, rng):
    """the scan carriage's stepper motor: a buzzy tone at the step rate, accelerating to its scan speed, holding,
    then the fast return (higher) decelerating to a stop"""
    n = int(dur * SR); t = np.arange(n) / SR
    f = np.interp(t, [0, 0.22, 0.95, 1.0, 1.12, 1.38, dur], [150, 560, 600, 980, 900, 140, 0.1])
    f *= 1 + 0.004 * np.sin(2 * np.pi * 7.3 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 1.1 for k in (1, 2, 3, 5, 7, 9))
    x = bp(x, 180, 5200, 2) * np.interp(t, [0, 0.05, 0.95, 1.0, 1.3, 1.42, dur], [0, 1, 0.8, 1, 0.8, 0, 0])
    return x * 0.18


def lamp_buzz(dur, rng):
    """the exposure lamp's ballast buzz (120 Hz and its odd harmonics, a little rough)"""
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * 120 * k * t + rng.uniform(0, 6)) / k for k in (1, 3, 5, 7, 9, 11))
    x = np.tanh(2.5 * x) + 0.15 * rng.standard_normal(n) * (np.sin(2 * np.pi * 120 * t) > 0.6)
    return bp(x, 100, 4000, 2) * 0.12


def light_sweep(dur, rng):
    """the light bar travelling under the glass: an airy band of noise rising as it passes, swelling to the apex"""
    n = int(dur * SR); t = np.arange(n) / SR; w = rng.standard_normal(n)
    fc = np.interp(t, [0, dur], [700, 3800])
    out = np.zeros(n); hop = 512
    for i in range(0, n, hop):                                # a slowly moving band, block by block
        seg = w[max(0, i - 2048):i + hop]; c = fc[i]
        y = bp(seg, c / 1.6, min(c * 1.6, 20000), 2)[-min(hop, n - i):]
        out[i:i + len(y)] = y
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return out * env * 0.5


def static_burst(dur, seed):
    """radio static for a black flash: band-limited noise (a radio's 350 Hz-3.5 kHz), chopped in 6-25 ms grains,
    crackle impulses, a heterodyne whistle wandering 900-2600 Hz, soft-clipped; instant on, 12 ms off"""
    rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 350, 3500, 3)
    g = np.ones(n); i = 0
    while i < n:
        k = int(rng.uniform(0.006, 0.025) * SR); g[i:i + k] = rng.choice([1.0, 0.85, 0.55, 0.25, 1.0]); i += k
    g = np.convolve(g, np.ones(48) / 48, 'same')
    imp = np.zeros(n); idx = rng.integers(0, n, int(dur * 140)); imp[idx] = rng.choice([-1, 1], len(idx)) * rng.uniform(2, 6, len(idx))
    crack = bp(imp, 800, 7000, 2)
    fw = np.interp(t, np.linspace(0, dur, 5), rng.uniform(900, 2600, 5)) * (1 + 0.02 * np.sin(2 * np.pi * 31 * t))
    whistle = 0.25 * np.sin(2 * np.pi * np.cumsum(fw) / SR)
    y = np.tanh(1.8 * (x * g * 3 + crack + whistle))
    return fade(y, 0.001, 0.012)


def tape_speed(x, curve):
    """play x (stereo or mono) at a varying speed: curve(n) gives the speed per output sample (1 = normal); the
    read position is its running sum (a tape slowing or spinning up: pitch and tempo together)"""
    pos = np.cumsum(curve); pos -= pos[0]
    pos = np.clip(pos, 0, len(x) - 2); i = pos.astype(int); fr = pos - i
    if x.ndim == 1: return x[i] * (1 - fr) + x[i + 1] * fr
    return x[i] * (1 - fr)[:, None] + x[i + 1] * fr[:, None]


def stop_curve(n, shape=1.6):
    u = np.linspace(0, 1, n); return (1 - u) ** shape


def start_curve(n, shape=0.6):
    u = np.linspace(0, 1, n); return np.clip(u, 0, 1) ** shape


# ---------------------------------------------------------------- the sounds
def make_all(only=None):
    rng = np.random.default_rng(1983)
    S = {}                                                    # name -> (array, source, licence note)

    def want(name): return not only or any(name.startswith(o) for o in only)

    nz = lambda x: x / (np.abs(x).max() + 1e-12)
    if want('copier_pass'):                                   # earshot heard v3 of five builds as 98 % a photocopier
        d = 2.2; x = np.zeros(int(d * SR)); r2 = np.random.default_rng(7)
        place(x, nz(es('switch/push', seed=0, st=-4)) * 0.5, 0.0)                         # the copy key
        m = lp(es('vacuum/cleaner', seed=0, st=-9)[int(1.2 * SR):int(3.0 * SR)], 1800)   # the motor, low and dull
        place(x, fade(nz(m) * 0.45, 0.2, 0.35), 0.06)
        place(x, nz(light_sweep(0.85, r2)) * 0.55, 0.3)                                 # the light bar: apex 0.725 s
        place(x, nz(stepper_whine(1.5, r2)) * 0.06, 0.12)                               # the carriage's stepper
        place(x, nz(lamp_buzz(0.95, r2)) * fade(np.ones(int(0.95 * SR)), 0.06, 0.12) * 0.15, 0.25)
        place(x, nz(es('page/turn', seed=0)) * 0.5, 1.55)                               # the copy sliding out
        S['copier_pass'] = (x, 'earshot switch/push, vacuum/cleaner (-9 st, low-passed), page/turn + numpy light sweep, stepper whine, lamp buzz', {'apex_s': 0.725})
    if want('lid_slam'):                                      # a microwave door's plastic-and-metal latch, lower and heavier
        S['lid_slam'] = (es('microwave/close', seed=1, st=-4), 'earshot microwave/close (-4 st; BigSoundBank "Microwave oven, closing")', {})
        S['lid_slam_2'] = (es('microwave/close', seed=1), 'earshot microwave/close (BigSoundBank "Microwave oven, closing")', {})
    if want('paper_slide'):                                   # a page turned reads as paper; the designed slides read as cloth
        for k, sd in enumerate((0, 2), 1): S[f'paper_slide_{k}'] = (cut_to(es('page/turn', seed=sd), 0.6, 0.15), f'earshot page/turn (seed {sd}; BigSoundBank "Pages that Turn")', {})
    if want('scissors'):                                      # the three strokes of one recorded take, and a whole cut
        sc = es('scissors/cut', seed=0)
        for k, (a0, a1) in enumerate(((0.021, 0.195), (0.195, 0.462), (0.462, 0.80)), 1):
            S[f'scissors_snip_{k}'] = (fade(sc[int(a0 * SR):int(a1 * SR)], 0.002, 0.03), 'earshot scissors/cut (BigSoundBank "Scissors"), one stroke', {})
        S['scissors_cut'] = (es('scissors/cut', seed=2), 'earshot scissors/cut (BigSoundBank "Scissors")', {})
    if want('paper_tear'):
        S['paper_tear_1'] = (es('paper/rip', seed=2), 'earshot paper/rip (BigSoundBank "Torn paper #3")', {})
        S['paper_tear_2'] = (es('paper/rip', seed=0), 'earshot paper/rip (BigSoundBank "Torn paper #2")', {})
    if want('tape_rip'):                                      # the loudest 0.7 s of a pull off the roll
        for k, sd in enumerate((0, 2), 1):
            t = es('tape/roll', seed=sd); n = int(0.7 * SR); c = np.concatenate([[0.0], np.cumsum(t ** 2)]); i0 = int(np.argmax(c[n:] - c[:-n]))
            S[f'tape_rip_{k}'] = (fade(t[i0:i0 + n], 0.004, 0.12), f'earshot tape/roll (seed {sd}; BigSoundBank "Adhesive tape #2/#3"), its loudest 0.7 s', {})
    if want('stamp'):                                         # stamp/press alone read best (98 %); a low stapler is the self-inker
        S['stamp_1'] = (es('stamp/press', seed=0), 'earshot stamp/press', {})
        S['stamp_2'] = (es('stamp/press', seed=1), 'earshot stamp/press', {})
        S['stamp_3'] = (es('stapler/desk', seed=1, st=-5), 'earshot stapler/desk (-5 st; BigSoundBank "Office stapler"): a self-inking stamp\'s clack', {})
    if want('marker'):                                        # the squeakiest windows of the recorded marker
        for k, (seed, a0, d) in enumerate(((0, 0.5, 0.45), (2, 0.5, 0.45), (0, 0.5, 1.0)), 1):
            m = es('marker/whiteboard', seed=seed)
            S[f'marker_{k}'] = (fade(m[int(a0 * SR):int((a0 + d) * SR)], 0.01, 0.06), f'earshot marker/whiteboard (seed {seed}; BigSoundBank "Whiteboard marker"), {a0}-{a0 + d} s', {})
    if want('type'):
        keys = [first_event(es('typewriter/key', seed=k), 0.2) for k in range(6)]
        for k in range(4): S[f'type_key_{k + 1}'] = (keys[k], 'earshot typewriter/key (first strike)', {})
        for nm, d in (('type_run_s', 0.5), ('type_run_m', 0.9), ('type_run_l', 1.4)):
            x = np.zeros(int((d + 0.25) * SR)); t = 0.0; r = np.random.default_rng(int(d * 100))
            while t < d:
                place(x, keys[r.integers(0, 6)] * r.uniform(0.55, 1.0), t); t += r.uniform(0.055, 0.11)
            S[nm] = (x, 'earshot typewriter/key strikes, 9-18 a second', {})
        bell = cut_to(bank('fit/bell/small_bell', dur=0.9), 0.9, 0.3)
        ret = recipe('typewriter_return')
        x = np.zeros(int(1.5 * SR)); place(x, bell * 0.55, 0.0); place(x, ret, 0.08)
        S['type_return'] = (x, 'earshot fit/bell/small_bell + recipe typewriter_return (zip_tie/pull, drawer/wood, typewriter/key)', {})
    if want('cassette'):
        btn = recipe('cassette_button')
        S['cassette_play'] = (btn, 'recipe cassette_button (switch/push, stapler/desk, thump/soft)', {})
        S['cassette_stop'] = (cut_to(es('switch/push', seed=1, st=-7), 0.2, 0.05), 'earshot switch/push (-7 st), the press only', {})
    if want('tape_'):
        take = load_take(os.path.join(ROOT, 'audio', 'score', 'T1.mp3')).mean(axis=1)
        body = take[int(20.7 * SR):int(21.0 * SR)]
        n = int(0.5 * SR); stop = tape_speed(take[int(21.0 * SR):int(22.0 * SR)], stop_curve(n, 1.0))
        stop = lp(stop, 6000) * np.linspace(1, 0.3, n)
        x = np.concatenate([body, stop]); x = fade(x, 0.0, 0.02)
        S['tape_stop'] = (x, 'the sting (T1, Lyria) through a tape stop: speed 1 -> 0 over 0.5 s', {})
        n = int(0.3 * SR); st = tape_speed(take[int(30.0 * SR):int(31.0 * SR)], start_curve(n))
        x = np.concatenate([st, take[int(30.0 * SR) + int(np.sum(start_curve(n))):][:int(0.4 * SR)]]); x = fade(x, 0.005, 0.05)
        S['tape_start'] = (x, 'the sting (T1, Lyria) spinning up: speed 0 -> 1 over 0.3 s', {})
    if want('crackle'):
        p = os.path.join(TMP, 'crackle.wav')
        a = es('crackle/vinyl', seed=0, dur=12, loop=True); b = es('crackle/vinyl', seed=1, dur=12, loop=True)
        n = min(len(a), len(b)); x = np.stack([a[:n], b[:n]], axis=1)
        S['crackle_bed'] = (x, 'earshot crackle/vinyl (two seeds, left and right; seamless 12 s loop)', {'bed': True})
    if want('static'):
        for k, d in enumerate((0.19, 0.11, 0.26), 1): S[f'static_{k}'] = (static_burst(d, 70 + k), 'numpy: radio static burst', {})
    return S


def finish(x, meta):
    if meta.get('bed'): return peak_norm(x, -1.0)               # a loop keeps its seam: no trim, no fade
    i0 = onset_index(x); y = fade(x[i0:].copy(), fin=0.002)
    if 'apex_s' in meta: meta['apex_s'] = round(meta['apex_s'] - i0 / SR, 3)
    while np.abs(y[-int(0.01 * SR):]).max() < undb(-70) * np.abs(y).max() and len(y) > SR // 10: y = y[:-int(0.01 * SR)]
    return peak_norm(fade(y, fout=min(0.15, len(y) / SR * 0.12)), -1.0)


def main():
    only = sys.argv[1:] or None
    os.makedirs(OUT, exist_ok=True)
    plan_p = os.path.join(OUT, 'plan.json')
    plan = json.load(open(plan_p)) if os.path.exists(plan_p) else {}
    for name, (x, src, meta) in make_all(only).items():
        y = finish(x, meta)
        sf.write(os.path.join(OUT, name + '.flac'), y, SR, subtype='PCM_24')
        e = {'file': f'audio/sfx/{name}.flac', 'source': src, 'dur_s': round(len(y) / SR, 3),
             'peak_s': round(peak_time(y), 3), 'channels': 1 if y.ndim == 1 else y.shape[1]}
        e.update({k: v for k, v in meta.items() if k != 'bed'})
        if meta.get('bed'): e['bed'] = True
        plan[name] = e
        print(f"{name:16s} {e['dur_s']:5.2f} s  peak at {e['peak_s']:.3f} s  {src}")
    json.dump(dict(sorted(plan.items())), open(plan_p, 'w'), indent=1)
    import shutil; shutil.rmtree(TMP, ignore_errors=True)


if __name__ == '__main__':
    main()
