"""Make the Pop Test's cartoon foley: every sound the flat, cheeky world makes, cut from CC0 recordings (Freesound,
fetched by tools/fetch_cc0.py), rendered by earshot (designs learned from CC0 recordings, or coded) and synthesised in
numpy.

  /home/user/leonxlnx/earshot/.venv/bin/python tools/foley.py cand [names...]
      -> audio/gen/cand_<name>__<variant>.wav and audio/gen/cand_plan.json: two to six candidates per sound
  /home/user/leonxlnx/earshot/.venv/bin/python tools/foley.py final [names...]
      -> audio/sfx/<name>.flac (48 kHz, 24-bit mono, peak -1 dBFS) and audio/sfx/plan.json, from the candidate named in
         audio/sfx/choice.json (chosen on tools/sfx_check.py's ranking of the candidates, see audio/README.md)

Adapted from claude-youtube/stitch-test/tools/foley.py (its earshot wrapper, onset trim, finish and plan). No listening
model is loaded here; tools/sfx_check.py listens. Every take is finished the same way: onset trimmed (first 1 ms frame
within 40 dB of the peak, cut 3 ms early, 2 ms de-click), a raised-cosine fade-out, peak-normalised to -1 dBFS, and its
loudest 10 ms written to the plan as `peak_s` (the mixer aligns hits by it). Beds (`roll`, `hum`, `air`) keep their
start and are only normalised.

Pitched sounds sit in the sting's key: the Lyria take is in C major, +1 cent (audio/score/check.json). The letter pops
climb C major's pentatonic scale, the boop is on G5, the boing on G3, the three fade shimmers on C, G and C (round 1's
ding was retuned onto E6).

The sounds (each name is what audio/cues.json places):
Round 2 of the ident (Sunday lunch, design/LOOK.md): the table's sounds, below the round-1 list, which is kept as a
library (the skate and the lift are gone from the ident):
  cutlery       cutlery on plates, a 3 s bed               clink        a fork tapping a plate
  fork_scrape   a fork scraping a plate                     fork_stab    a fork spearing food off a plate
  chair         a wooden chair creaking                     fade_1..3    a soft shimmer for each step of the fade to outline
  big_pop       the POP back into colour                    head_turn    five heads turning at once, a swish stack
  crunch        the dog crunching a potato                  bowl_drop    the phone dropped into the fruit bowl
  slide         a dish slid across the table                suck         Dex's squash before the POP, a breath in
Round 3 (the coordinator): the fades are colour draining, not chimes: fade_1..3 are one soft downward swish, a step
lower each time (`soft_down`).

Round 1:
  roll          skateboard wheels rolling (a 4 s bed)         push       a sneaker's push scuff on the street
  whoosh        a smear-frame whoosh (short, fast)             tap        the foot back on the deck
  ollie         the tail snapped on the ground                 land       a landing: a deck clack and a body thump
  exit          the skater whooshing out of frame              drop_in    the skater dropping in from the top
  hum           the lift's motor hum (a bed)                   clunk      the lift lurching: a heavy metal clunk
  scratch       a record scratch                               ohh        the crowd's "ohh!": a group gasp into a group ooh
  bark          the dog's bark                                 yip        the dog's small happy yip
  crisp_1..3    a crisp landing on the floor                   bag        the crisp bag landing, a crinkle and a thump
  phone         the phone hitting the floor and buzzing        catch      a phone caught, a soft slap
  boop          the headphones landing on the dog's head       sparkle    a sparkle
  ding          the lift's ding                                pop_1..10  the title's letters, a pop each, climbing
  thud          the title's shadow stack popping out           boing      the final pose's wiggle
  air           a quiet room-tone floor (stereo, 12 s seamless)
"""
import json, os, shutil, sys, tempfile
import numpy as np, soundfile as sf
from scipy import signal
from earshot import api

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'audio', 'sfx'); GEN = os.path.join(ROOT, 'audio', 'gen')
db = lambda x: 20 * np.log10(np.maximum(np.abs(x), 1e-12))
undb = lambda d: 10 ** (np.asarray(d) / 20)
TMP = tempfile.mkdtemp(prefix='pop_foley_')
TUNE_CENTS = 1.0            # the Lyria take sits +1 cent sharp of A = 440 (audio/score/check.json): pitched sounds follow it
NOTE = lambda name: 440.0 * 2 ** ((('C C# D D# E F F# G G# A A# B'.split().index(name[:-1]) + 12 * (int(name[-1]) + 1)) - 69) / 12) * 2 ** (TUNE_CENTS / 1200)
LETTER_NOTES = ['C5', 'D5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6', 'G6', 'A6']     # "small" then "chaos", up C major's pentatonic
BEDS = ('roll', 'hum', 'air', 'cutlery')


# ---------------------------------------------------------------- sources
def cc0(fid, a=None, b=None):
    """a CC0 recording (audio/gen/cc0_<id>.wav, from tools/fetch_cc0.py), or its a..b s"""
    x, sr = sf.read(os.path.join(GEN, f'cc0_{fid}.wav')); x = x if x.ndim == 1 else x.mean(axis=1)
    if a is None: return x.copy()
    return x[int(a * SR):int(b * SR)].copy()


def es(sound, seed=0, st=0, **kw):
    """one take of an earshot design, mono at 48 kHz; st: varispeed by semitones (pitch and length together)"""
    if st: return vs(es(sound, seed, **kw), st)
    p = os.path.join(TMP, f"{sound.replace('/', '_')}_{seed}_{abs(hash(json.dumps(kw, sort_keys=True))) % 10**6}.wav")
    api.make(sound=sound, out=p, seed=seed, **kw)
    return mono(p)


def vs(x, st):
    import soxr
    return soxr.resample(x, SR, SR / 2 ** (st / 12))


def mono(p):
    x, sr = sf.read(p, always_2d=True); x = x.mean(axis=1)
    if sr != SR:
        import soxr; x = soxr.resample(x, sr, SR)
    return x


# ---------------------------------------------------------------- helpers
def place(dst, x, at, g=1.0):
    i = int(round(at * SR)); n = min(len(x), len(dst) - i)
    if n > 0: dst[i:i + n] += x[:n] * g
    return dst


def fade(x, fin=0.0, fout=0.0):
    x = x.copy()
    for n, up in ((int(fin * SR), True), (int(fout * SR), False)):
        n = min(n, len(x))
        if n > 1:
            r = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
            if up: x[:n] *= r if x.ndim == 1 else r[:, None]
            else: x[-n:] *= r[::-1] if x.ndim == 1 else r[::-1, None]
    return x


def bp(x, lo, hi, order=2): return signal.sosfilt(signal.butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def hp(x, f, order=2): return signal.sosfilt(signal.butter(order, f, 'highpass', fs=SR, output='sos'), x)
def lp(x, f, order=2): return signal.sosfilt(signal.butter(order, f, 'lowpass', fs=SR, output='sos'), x)
def nz(x): return x / (np.abs(x).max() + 1e-12)
def peak_norm(x, to=-1.0): return x * undb(to) / (np.abs(x).max() + 1e-12)


def onset_index(x):
    m = np.abs(x if x.ndim == 1 else x.max(axis=1)); f = int(0.001 * SR)
    fr = m[: len(m) // f * f].reshape(-1, f).max(axis=1)
    return max(0, int(np.argmax(fr > fr.max() * undb(-40))) * f - int(0.003 * SR))


def trim_onset(x): return fade(x[onset_index(x):].copy(), fin=0.002)
def cut_to(x, dur, fout=0.04): return fade(x[:int(dur * SR)], fout=fout)
def seg(x, a, b, fin=0.004, fout=0.04): return fade(x[int(a * SR):int(b * SR)].copy(), fin, fout)


def peak_time(x, win=0.01):
    m = x if x.ndim == 1 else x.mean(axis=1); n = int(win * SR)
    e = np.convolve(m ** 2, np.ones(n) / n, 'same'); return float(np.argmax(e) / SR)


def event_at(x, t, pre=0.004, post=0.15, fout=0.05, w=0.03):
    """the event whose loudest 1 ms is nearest t (within w), from pre before it to post after"""
    i0, i1 = max(0, int((t - w) * SR)), int((t + w) * SR); m = np.abs(x[i0:i1])
    k = i0 + int(np.argmax(m)); a = max(0, k - int(pre * SR)); return fade(x[a:k + int(post * SR)], 0.001, fout)


def rows(parts, total=None):
    """a sequence: [(array, at_s, gain)] laid into one take"""
    end = max(at + len(x) / SR for x, at, g in parts); x = np.zeros(int((total or end + 0.05) * SR))
    for y, at, g in parts: place(x, y, at, g)
    return x


def retune(x, f_now, f_want):
    """varispeed x so a partial at f_now lands on f_want"""
    return vs(x, 12 * np.log2(f_want / f_now))


def glide(x, st0, st1):
    """varispeed with the pitch gliding from st0 to st1 semitones across the sound (a tape slowing down)"""
    n = len(x); r = 2 ** (np.linspace(st0, st1, n) / 12); p = np.cumsum(r); p = p[p < n - 1]
    return np.interp(p, np.arange(n), x)


def deflate(f0=2400.0, dur=0.5, fall=1.6, seed=31):
    """a tiny deflate: breathy noise through a resonant band whose centre falls `fall` octaves, swelling in for 25 ms
    and dying away as the air runs out"""
    rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    fc = f0 * 2 ** (-fall * (t / dur) ** 0.8); w = rng.standard_normal(n); y = np.zeros(n); hop = 256
    for i in range(0, n, hop):                                   # a time-varying band-pass, block by block
        f = fc[i]; sos = signal.butter(2, [f / 1.35, min(f * 1.35, SR / 2 - 100)], 'bandpass', fs=SR, output='sos')
        y[i:i + hop] = signal.sosfilt(sos, w[max(0, i - 2048):i + hop])[-len(y[i:i + hop]):]
    env = np.minimum(1, t / 0.025) * np.exp(-t / (0.45 * dur))
    return fade(y * env, 0.002, 0.08)


# ---------------------------------------------------------------- synthesis
def boing(f0=196.0, dur=0.75, wob=12.0, seed=1):
    """a cartoon spring: a plucked tone that starts a fifth sharp and falls onto f0 with a fast wobble (the
    'doi-oi-oing'), a twang of odd partials, and a soft attack thump"""
    rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    glide = f0 * (1 + 0.5 * np.exp(-t / 0.035))
    vib = 1 + 0.06 * np.exp(-t / 0.35) * np.sin(2 * np.pi * wob * t)
    ph = 2 * np.pi * np.cumsum(glide * vib) / SR
    tone = np.sin(ph) + 0.45 * np.sin(3 * ph + 0.3) * np.exp(-t / 0.15) + 0.22 * np.sin(5 * ph) * np.exp(-t / 0.08)
    env = np.exp(-t / 0.28) * (1 - np.exp(-t / 0.003))
    thump = lp(rng.standard_normal(n), 300, 2) * np.exp(-t / 0.012) * 0.6
    return fade(nz(tone * env) + nz(thump) * 0.25, 0.001, 0.08)


def lift_hum(dur=4.0, seed=7):
    """a lift moving: a motor's 100 Hz hum with its harmonics, slow beating, air in the shaft and a faint whine"""
    rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    hum = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f, a in ((100, 1.0), (200, 0.5), (300, 0.3), (400, 0.12)))
    hum *= 1 + 0.15 * np.sin(2 * np.pi * 0.7 * t)
    shaft = bp(rng.standard_normal(n), 120, 900, 2) * 0.9
    whine = np.sin(2 * np.pi * (612 + 4 * np.sin(2 * np.pi * 0.3 * t)) * t) * 0.04
    rumble = lp(rng.standard_normal(n), 70, 2) * 2.0
    return fade(nz(hum) * 0.5 + nz(shaft) * 0.35 + whine + nz(rumble) * 0.25, 0.08, 0.08)


def metal_clunk(seed=3):
    """the lift jolting on its rails: a heavy low impact with a few inharmonic steel-panel modes"""
    rng = np.random.default_rng(seed); n = int(0.6 * SR); t = np.arange(n) / SR
    body = lp(rng.standard_normal(n), 220, 2) * np.exp(-t / 0.05)
    modes = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / d) for f, a, d in
                ((92, 1.0, 0.12), (233, 0.6, 0.09), (417, 0.45, 0.07), (688, 0.3, 0.05), (1210, 0.18, 0.03)))
    click = hp(rng.standard_normal(n), 1500) * np.exp(-t / 0.004) * 0.3
    return fade(nz(body) + nz(modes) * 0.8 + click, 0.001, 0.1)


def crisp_tick(seed):
    """a potato crisp landing on a hard floor: two or three tiny brittle cracks in 25 ms and a whisper of a tick"""
    rng = np.random.default_rng(seed); n = int(0.07 * SR); x = np.zeros(n)
    for k in range(rng.integers(2, 4)):
        i = int(rng.uniform(0, 0.022) * SR); m = int(rng.uniform(0.0015, 0.004) * SR)
        x[i:i + m] += bp(rng.standard_normal(m), 1800, 9000) * np.hanning(m) * rng.uniform(0.5, 1.0)
    return fade(x, 0.0005, 0.02)


def shimmer(notes, dur=0.6, seed=5, fall=True):
    """a soft glassy shimmer: a few high sine partials on `notes` (Hz), each with its own fast tremolo, swelling in for
    40 ms and dying away, over a breath of high air; with `fall` the cluster sinks a semitone as it fades (colour leaving)"""
    rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    bend = 2 ** (-(t / dur) / 12) if fall else np.ones(n)
    x = np.zeros(n)
    for k, f in enumerate(notes):
        trem = 0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(9, 15) * t + rng.uniform(0, 6))
        ph = 2 * np.pi * np.cumsum(f * bend * (1 + 0.002 * k)) / SR
        x += np.sin(ph + rng.uniform(0, 6)) * trem * (0.8 ** k)
    env = (1 - np.exp(-t / 0.04)) * np.exp(-t / (dur * 0.35))
    air = hp(rng.standard_normal(n), 6000) * np.exp(-t / (dur * 0.25)) * 0.08
    return fade(nz(x) * env + air, 0.002, 0.06)


def air_floor(dur=12.0, seed=11):
    """a quiet room: two sides of noise, LP 900 / HP 60, a seamless loop (sound.md section 8's air floor)"""
    rng = np.random.default_rng(seed); n = int(dur * SR); xf = int(0.6 * SR)
    sides = []
    for _ in range(2):
        w = hp(lp(rng.standard_normal(n + xf), 900, 2), 60, 2)
        a, b = w[:n].copy(), w[n:n + xf]; r = np.sin(np.linspace(0, np.pi / 2, xf)) ** 2
        a[:xf] = a[:xf] * r + b * r[::-1]; sides.append(a)
    return np.stack(sides, axis=1)


# ---------------------------------------------------------------- candidates
SKATE_PUSHES = ((42.01, 42.62), (38.51, 39.09), (29.49, 30.04), (49.01, 49.52))   # cc0 478165: earshot find's best push scuffs
SKATE_ROLLS = ((58.93, 62.93), (54.87, 58.87), (50.80, 54.80))                      # cc0 478165: its steadiest rolling


def candidates(only=None):
    C = {}

    def want(name): return not only or any(name.startswith(o) for o in only)

    def add(name, v, x, src): C.setdefault(name, {})[v] = (x, src)
    if want('roll'):
        sk = cc0(478165)
        for k, (a, b) in enumerate(SKATE_ROLLS):
            add('roll', f'street{k}', seg(sk, a, b, 0.05, 0.1), f'cc0 478165 (bspiller5, "BPS-SKATEBOARDING RIDING-City Street-Pushing-Fast-Long Strides-1"), {a}-{b} s')
        add('roll', 'es_roll', cut_to(es('skateboard/roll', seed=0), 4.0, 0.1), 'earshot skateboard/roll (learned from CC0 recordings), seed 0, first 4 s')
        add('roll', 'es_roll1', cut_to(es('skateboard/roll', seed=1), 4.0, 0.1), 'earshot skateboard/roll, seed 1, first 4 s')
        add('roll', 'slow', seg(cc0(740125), 0.3, 4.3, 0.05, 0.1), 'cc0 740125 (FOSSarts, "skateboard rolling slow 2"), 0.3-4.3 s')
    if want('push'):
        sk = cc0(478165)
        for k, (a, b) in enumerate(SKATE_PUSHES):
            add('push', f'street{k}', seg(sk, a, b, 0.004, 0.08), f'cc0 478165, a push at {a}-{b} s')
        add('push', 'es_scuff', rows([(trim_onset(es('step/concrete', seed=0)), 0.0, 0.8), (trim_onset(es('slide/sweep', seed=0)), 0.02, 1.0)]),
            'earshot step/concrete (learned) under slide/sweep: a shoe planted and dragged')
        add('push', 'es_sweep', trim_onset(es('slide/sweep', seed=1)), 'earshot slide/sweep (one dry broom stroke), seed 1')
    if want('whoosh'):
        add('whoosh', 'fast_crisp', es('whoosh_fast/crisp', seed=0, dur=0.35), 'earshot whoosh_fast/crisp (coded), 0.35 s')
        add('whoosh', 'fast_tight', es('whoosh_fast/tight', seed=0), 'earshot whoosh_fast/tight (coded)')
        add('whoosh', 'send', es('send/swoosh', seed=0), 'earshot send/swoosh (a thin stick swung fast)')
        add('whoosh', 'stick', es('whoosh/fast', seed=0), 'earshot whoosh/fast (learned: a stick cutting the air)')
        add('whoosh', 'dash', es('dash/air', seed=0), 'earshot dash/air (a fast whoosh falling in pitch)')
    if want('exit'):
        add('exit', 'pass', es('whoosh/pass', seed=0, dur=0.8), 'earshot whoosh/pass (an object flying past, falling pitch), 0.8 s')
        add('exit', 'out', es('swoosh/out', seed=0), 'earshot swoosh/out (starts full and fades away)')
        add('exit', 'whip', es('whoosh_fast/whip', seed=0), 'earshot whoosh_fast/whip')
        add('exit', 'dash', es('dash/air', seed=1, dur=0.6), 'earshot dash/air, seed 1, 0.6 s')
    if want('drop_in'):
        add('drop_in', 'swoosh_in', es('swoosh/in', seed=0), 'earshot swoosh/in (a whoosh that rises and stops: something arriving)')
        add('drop_in', 'soft', es('whoosh/soft', seed=0), 'earshot whoosh/soft')
        add('drop_in', 'fast_rev', es('whoosh_fast/reverse', seed=0), 'earshot whoosh_fast/reverse (rising into the landing)')
    if want('tap'):
        add('tap', 'tick_wood', es('tick/wood', seed=0, st=-3), 'earshot tick/wood (coded), 3 semitones down')
        add('tap', 'knock_table', cut_to(trim_onset(es('knock/table', seed=0, events=1)), 0.15, 0.05), 'earshot knock/table (learned), one knock')
        add('tap', 'step_wood', cut_to(trim_onset(es('step/wood', seed=0, events=1)), 0.15, 0.05), 'earshot step/wood (learned), the heel')
    if want('ollie'):
        a = cc0(515229); b = cc0(568406); c = cc0(105076)
        add('ollie', 'nolimit', event_at(a, 0.05, post=0.25, w=0.05), 'cc0 515229 (nolimitkid, "skateboard ollie"), the pop at 0.05 s')
        add('ollie', 'sheyvan', event_at(b, 0.0, post=0.25, w=0.05), 'cc0 568406 (Sheyvan, "Skateboard Ollie Interior 1"), the pop at 0.0 s')
        add('ollie', 'mbezzola', event_at(c, 0.30, post=0.2, w=0.05), 'cc0 105076 (mbezzola, "Skateboard_Ollie_Pop_Shove-It"), the pop at 0.3 s')
        add('ollie', 'es_chop', es('complete/chop', seed=0), 'earshot complete/chop (one firm chop on a wooden board)')
        add('ollie', 'es_clapper', es('clapperboard/clap', seed=0), 'earshot clapperboard/clap (learned)')
    if want('land'):
        a = cc0(515229); b = cc0(568406)
        add('land', 'nolimit', event_at(a, 0.55, post=0.35, w=0.06), 'cc0 515229 (nolimitkid, "skateboard ollie"), the landing at 0.55 s')
        add('land', 'sheyvan', event_at(b, 0.35, post=0.4, w=0.05), 'cc0 568406 (Sheyvan, "Skateboard Ollie Interior 1"), the landing at 0.35 s')
        add('land', 'nolimit_thump', rows([(event_at(a, 0.55, post=0.35, w=0.06), 0.0, 1.0), (trim_onset(es('land/soft', seed=0)), 0.004, 0.6)]),
            'cc0 515229 landing with earshot land/soft (a body thump) under it at -4 dB')
        add('land', 'es_concrete', es('land/concrete', seed=0), 'earshot land/concrete (learned: someone landing a jump on concrete)')
    if want('hum'):
        add('hum', 'synth', lift_hum(4.0), 'numpy: a 100 Hz motor hum with harmonics, shaft air, a faint whine')
        add('hum', 'synth_dark', lp(lift_hum(4.0, seed=8), 600), 'numpy: the same, low-passed at 600 Hz')
    if want('clunk'):
        add('clunk', 'trunk', es('car_trunk/slam', seed=0), 'earshot car_trunk/slam (a heavy hollow thud)')
        add('clunk', 'shield', es('shield/block', seed=0, st=-4), 'earshot shield/block (a dull metallic thunk), 4 semitones down')
        add('clunk', 'synth', metal_clunk(), 'numpy: a low impact with inharmonic steel-panel modes')
        add('clunk', 'trunk_metal', rows([(es('car_trunk/slam', seed=1), 0.0, 1.0), (metal_clunk(4), 0.0, 0.5)]), 'earshot car_trunk/slam seed 1 with the numpy steel modes at -6 dB')
    if want('scratch'):
        for s in range(4):
            add('scratch', f'es{s}', es('record/scratch', seed=s), f'earshot record/scratch (learned from CC0 recordings), seed {s}')
    if want('ohh'):
        ooh = cc0(870650); gp = cc0(349692)
        o1 = fade(ooh[int(0.22 * SR):int(2.3 * SR)], 0.03, 0.4)
        g1 = fade(gp[int(0.78 * SR):int(1.5 * SR)], 0.005, 0.12)
        add('ohh', 'group_ooh', o1, 'cc0 870650 (CHallSmith, "Group Ooh 1"), 0.22-2.3 s')
        add('ohh', 'gasp_ooh', rows([(g1, 0.0, 0.8), (o1, 0.12, 1.0)]), 'cc0 349692 (Mikes-MultiMedia, "gasp shock group") 0.78-1.5 s, then cc0 870650 "Group Ooh 1" 0.12 s later')
        add('ohh', 'gasp_group', g1, 'cc0 349692 "gasp shock group", 0.78-1.5 s')
        add('ohh', 'gasp_ooh_up', rows([(vs(g1, 2), 0.0, 0.8), (vs(o1, 2), 0.1, 1.0)]), 'the gasp and the ooh, both 2 semitones up (smaller, more cartoon)')
        add('ohh', 'crowd_gasp', seg(cc0(763993), 0.95, 2.7, 0.02, 0.3), 'cc0 763993 (ShangusBurger, "CRWDReac_Crowd Gasping In Surprise, Voiced 02"), 0.95-2.7 s')
        st = rows([(trim_onset(es('gasp/breath', seed=s, st=p)), d, g) for s, p, d, g in ((0, 0, 0.0, 1.0), (1, 3, 0.02, 0.8), (2, -3, 0.035, 0.8), (3, 6, 0.05, 0.6), (4, -5, 0.01, 0.7))])
        add('ohh', 'es_gasp_stack', st, 'earshot gasp/breath (learned), five takes at -5, -3, 0, +3, +6 semitones, staggered over 50 ms: a cartoon gasp stack')
    if want('bark'):
        for s in range(3): add('bark', f'es{s}', trim_onset(es('dog/bark', seed=s, events=1)), f'earshot dog/bark (learned), seed {s}')
    if want('yip'):
        for s in range(3): add('yip', f'es{s}', cut_to(trim_onset(es('dog/small', seed=s, events=1)), 0.35, 0.08), f'earshot dog/small (learned), seed {s}, one yap')
    if want('crisp'):
        for k in range(1, 4):
            add(f'crisp_{k}', 'synth', crisp_tick(30 + k), 'numpy: two or three tiny brittle cracks')
            add(f'crisp_{k}', 'bite', cut_to(hp(trim_onset(es('apple/bite', seed=k, st=7)), 1500), 0.06, 0.02), f'earshot apple/bite (learned), seed {k}, 7 semitones up, its first crunch')
    if want('bag'):
        cp = es('crisp_packet/rustle', seed=0)
        add('bag', 'packet_thump', rows([(trim_onset(es('thump/soft', seed=0)), 0.0, 0.7), (cut_to(trim_onset(cp), 0.35, 0.1), 0.0, 1.0)]), 'earshot crisp_packet/rustle (learned), its first 0.35 s, over thump/soft')
        add('bag', 'packet', cut_to(trim_onset(cp), 0.4, 0.12), 'earshot crisp_packet/rustle, first 0.4 s')
        add('bag', 'packet1', cut_to(trim_onset(es('crisp_packet/rustle', seed=1)), 0.4, 0.12), 'earshot crisp_packet/rustle seed 1, first 0.4 s')
    if want('phone'):
        vib = es('phone/vibrate', seed=0)
        add('phone', 'vibrate', cut_to(trim_onset(vib), 0.75, 0.08), 'earshot phone/vibrate (learned: a phone vibrating on a table), first 0.75 s')
        add('phone', 'clack_vibrate', rows([(trim_onset(es('tick/wood', seed=2, st=-5)), 0.0, 0.7), (cut_to(trim_onset(vib), 0.7, 0.08), 0.09, 1.0)]),
            'earshot tick/wood -5 st (the phone hitting the floor), then phone/vibrate 90 ms later')
        add('phone', 'vibrate1', cut_to(trim_onset(es('phone/vibrate', seed=1)), 0.75, 0.08), 'earshot phone/vibrate seed 1, first 0.75 s')
    if want('catch'):
        add('catch', 'clap_lp', lp(trim_onset(es('clap/hands', seed=0)), 1800), 'earshot clap/hands, low-passed at 1.8 kHz: a muffled slap')
        add('catch', 'punch_up', cut_to(trim_onset(es('hit/punch', seed=0, st=7)), 0.12, 0.04), 'earshot hit/punch, 7 semitones up, 0.12 s')
        add('catch', 'tap_soft', es('tap/soft', seed=0), 'earshot tap/soft')
    if want('boop'):
        add('boop', 'ui_boop', es('ui_pop/boop', seed=0), 'earshot ui_pop/boop (coded)')
        add('boop', 'pro_boop', es('pro_pop/boop', seed=0), 'earshot pro_pop/boop (coded)')
        add('boop', 'bubble', es('note/bubble', seed=0, pitch=NOTE('G5')), 'earshot note/bubble (coded) on G5')
    if want('sparkle'):
        add('sparkle', 'gem_c7', es('gem/sparkle', seed=0, pitch=NOTE('C7')), 'earshot gem/sparkle (coded glockenspiel run) on C7')
        add('sparkle', 'burst', es('sparkle/burst', seed=0), 'earshot sparkle/burst')
        add('sparkle', 'twinkle', es('like/twinkle', seed=0), 'earshot like/twinkle (three quick high notes)')
    if want('ding'):
        d = es('elevator/ding', seed=0)
        add('ding', 'lift_e6', retune(d, 1327.1, NOTE('E6')), 'earshot elevator/ding (learned from a CC0 recording), retuned from 1327 Hz onto E6')
        add('ding', 'lift', d, 'earshot elevator/ding as rendered (E6 +11 cents)')
        add('ding', 'desk', es('bell/desk', seed=0), 'earshot bell/desk (a reception desk bell)')
    if want('pop'):
        for k, nm in enumerate(LETTER_NOTES, 1):
            add(f'pop_{k}', 'pluck', es('pop/pluck', seed=k, pitch=NOTE(nm)), f'earshot pop/pluck (coded: a soft pop with a short plucked note) on {nm}')
            add(f'pop_{k}', 'bubble', es('note/bubble', seed=k, pitch=NOTE(nm)), f'earshot note/bubble (coded) on {nm}')
            m = trim_onset(es('pop/mouth', seed=0)); add(f'pop_{k}', 'mouth', vs(m, (k - 1) * 1.2), f'earshot pop/mouth (a lip pop), {(k - 1) * 1.2:.1f} semitones up')
    if want('thud'):
        add('thud', 'appear', es('thump/appear', seed=0), 'earshot thump/appear (a short soft low thump)')
        add('thud', 'sack', es('drop/sack', seed=0), 'earshot drop/sack (a heavy bag dropped)')
        add('thud', 'boom_short', es('boom/short', seed=0), 'earshot boom/short')
        add('thud', 'cut_kick', es('cut_hit/kick', seed=0), 'earshot cut_hit/kick (a short sub hit with a kick)')
    if want('boing'):
        sp = es('jump/spring', seed=0)
        add('boing', 'spring_g3', vs(sp, 12 * np.log2(NOTE('G3') / 204.3)), 'earshot jump/spring (coded), varispeed from 204 Hz onto G3')
        add('boing', 'spring1', vs(es('jump/spring', seed=1), 12 * np.log2(NOTE('G3') / 204.3)), 'earshot jump/spring seed 1 onto G3')
        add('boing', 'synth_g3', boing(NOTE('G3')), 'numpy: a plucked tone falling a fifth onto G3 with a 12 Hz wobble')
        add('boing', 'synth_g4', boing(NOTE('G4'), wob=9.0), 'numpy: the same on G4, a 9 Hz wobble')
    if want('air'):
        add('air', 'floor', air_floor(), 'numpy: noise LP 900 / HP 60, two uncorrelated sides, 12 s seamless loop')
    # ---- round 2: the variants tried after the first ranking (audio/sfx/check_candidates.json)
    if want('ollie') or want('land'):
        a = cc0(515229); k = cc0(515230); o = cc0(348321); dr = cc0(740121)
        pops = {'nolimit': event_at(a, 0.032, post=0.25, w=0.02), 'kickflip': event_at(k, 0.032, post=0.25, w=0.02)}
        lands = {'nolimit': event_at(a, 0.501, post=0.35, w=0.03), 'kickflip': event_at(k, 0.448, post=0.35, w=0.03)}
        if want('ollie'):
            add('ollie', 'kickflip', pops['kickflip'], 'cc0 515230 (nolimitkid, "skateboard kickflip"), the pop at 0.03 s')
            add('ollie', 'blackneon', event_at(o, 1.588, post=0.25, w=0.03), 'cc0 348321 (BlackNeon1234, "Ollie.wav"), the pop at 1.59 s')
            for pn, p in pops.items():          # the context check: pop and landing 1/3 s apart, as the page draws them
                for ln, l in lands.items():
                    add('ollie_pair', f'{pn}+{ln}', rows([(p, 0.0, 1.0), (l, 1 / 3, 1.0)]), f'context check: the {pn} pop, then the {ln} landing 1/3 s later')
        if want('land'):
            add('land', 'kickflip', lands['kickflip'], 'cc0 515230 (nolimitkid, "skateboard kickflip"), the landing at 0.45 s')
            add('land', 'nolimit_501', lands['nolimit'], 'cc0 515229 (nolimitkid, "skateboard ollie"), the landing at 0.50 s')
            add('land', 'drop', event_at(dr, 0.288, post=0.4, w=0.03), 'cc0 740121 (FOSSarts, "skateboard drop 1"), the landing at 0.29 s')
    if want('hum'):
        add('hum', 'travel', seg(cc0(341196), 3.5, 7.5, 0.08, 0.08), 'cc0 341196 (Yoyodaman234, "elevator travel 7b"), 3.5-7.5 s')
        add('hum', 'moving', seg(cc0(634358), 0.0, 4.0, 0.08, 0.08), 'cc0 634358 (jchamusantana, "Elevator Sounds - Elevator Moving"), 0-4 s')
        add('hum', 'quiet', seg(cc0(867597), 21.0, 25.0, 0.08, 0.08), 'cc0 867597 (JoanCalsina, "Subtle quiet elevator ride"), 21-25 s')
    if want('clunk'):
        add('clunk', 'moving', seg(cc0(634358), 1.52, 2.45, 0.003, 0.15), 'cc0 634358 "Elevator Sounds - Elevator Moving", the clunk at 1.52-2.45 s')
        add('clunk', 'travel', seg(cc0(341196), 3.85, 4.45, 0.003, 0.12), 'cc0 341196 "elevator travel 7b", 3.85-4.45 s')
        add('clunk', 'rumbling', seg(cc0(556696), 0.11, 0.97, 0.003, 0.15), 'cc0 556696 (NachtmahrTV, "Rumbling Elevator"), 0.11-0.97 s')
        add('clunk', 'quiet_stop', seg(cc0(867597), 24.21, 25.45, 0.003, 0.15), 'cc0 867597 "Subtle quiet elevator ride", the stop at 24.21 s')
    if want('ding'):
        add('ding', 'c6', seg(cc0(467299), 0.0, 2.0, 0.001, 0.3), 'cc0 467299 (XfiXy8, "Elevator Ding.wav"), 0-2 s: C6 (+2 cents)')
        add('ding', 'qvantor', cc0(879807), 'cc0 879807 (Qvantor, "Elevator Ding"): E6')
        add('ding', 'colin_c5', retune(cc0(588718), 550.0, NOTE('C5')), 'cc0 588718 (collierhs_colinlib, "Elevator Ding"), retuned from 550 Hz onto C5')
    if want('thud'):
        add('thud', 'hurt', es('hurt/thud', seed=0), 'earshot hurt/thud (a dull muffled thud)')
        add('thud', 'door', es('thump/door', seed=0), 'earshot thump/door (a door falling shut, deep and short)')
        add('thud', 'sack_lp', lp(es('drop/sack', seed=1), 500), 'earshot drop/sack seed 1, low-passed at 500 Hz')
    if want('tap'):
        add('tap', 'book', es('thump/book', seed=0), 'earshot thump/book (a heavy book closed, short and low)')
        add('tap', 'hollow', es('knock/hollow', seed=0, st=-5), 'earshot knock/hollow, 5 semitones down')
    if want('scatter'):
        for s in (0, 1):
            add('scatter_crisps', f'synth{s}', rows([(crisp_tick(50 + 7 * s + i), i / 12, 0.6 + 0.4 * ((i * 5 + s) % 3) / 2) for i in range(6)]),
                'context check: six numpy crisp ticks a drawing apart, as the crisps land')
    # ---- round 2 of the ident (Sunday lunch): the table's sounds
    if want('cutlery'):
        ct = cc0(798366)
        for k, (a, b) in enumerate(((4.5, 7.5), (10.5, 13.5), (0.0, 3.0))):
            add('cutlery', f'ultra{k}', seg(ct, a, b, 0.08, 0.2), f'cc0 798366 (Ultra-Edward, "Cutlery"), {a}-{b} s')
        add('cutlery', 'es_sets', rows([(es('cutlery/plate', seed=s), at, g) for s, at, g in ((0, 0.0, 0.7), (1, 0.9, 0.5), (2, 1.7, 0.8), (3, 2.4, 0.5))], total=3.0),
            'earshot cutlery/plate (learned), four set-downs over 3 s')
    if want('clink'):
        ct = cc0(798366); kf = cc0(764659)
        add('clink', 'kf121', event_at(kf, 1.27, post=0.35, w=0.07), 'cc0 764659 (getwecked, "knife and fork"), the clink at 1.21-1.36 s')
        for t in (18.5, 12.4, 7.25):
            add('clink', f'ultra{t}', event_at(ct, t, post=0.35, w=0.25), f'cc0 798366 "Cutlery", the clink nearest {t} s')
        add('clink', 'es_ceramic', es('plate/ceramic', seed=0), 'earshot plate/ceramic (a ceramic plate knocked lightly)')
    if want('fork_scrape'):
        add('fork_scrape', 'katzen', seg(cc0(444565), 1.0, 2.35, 0.01, 0.12), 'cc0 444565 (+katzen+, "scraping-fork"), 1.0-2.35 s')
        add('fork_scrape', 'meyer30', seg(cc0(439586), 30.4, 31.2, 0.01, 0.1), 'cc0 439586 (WilliamJMeyer, "FOLEY_Scraping fork on plate"), 30.4-31.2 s')
        add('fork_scrape', 'meyer24', seg(cc0(439586), 23.82, 24.51, 0.01, 0.1), 'cc0 439586, 23.82-24.51 s')
    if want('fork_stab'):
        st = cc0(463902)
        for a in (4.0, 2.5, 1.0):
            add('fork_stab', f'buzz{a}', seg(st, a, a + 1.0, 0.004, 0.12), f'cc0 463902 (buzzatsea, "fork stabbing food eating clinking plate"), {a}-{a + 1.0} s')
    if want('chair'):
        add('chair', 'purdy', seg(cc0(159645), 0.04, 1.9, 0.01, 0.15), 'cc0 159645 (rightpurdy, "CHAIR,_WOODEN_SQUEAKS2"), 0.04-1.9 s')
        add('chair', 'purdy2', seg(cc0(159645), 3.4, 5.23, 0.01, 0.15), 'cc0 159645, 3.4-5.23 s')
        add('chair', 'unkle', seg(cc0(276473), 0.73, 1.52, 0.01, 0.12), 'cc0 276473 (unkleceeg, "Chair creaking back and forth 01"), 0.73-1.52 s')
        add('chair', 'es_floor', es('floor/creak', seed=0), 'earshot floor/creak (an oak floor creaking)')
    if want('fade'):
        steps = (('G6', 'D7'), ('E6', 'B6'), ('C6', 'G6'))                       # the three steps sink down the C major chord
        for k, (n1, n2) in enumerate(steps, 1):
            add(f'fade_{k}', 'shimmer', shimmer([NOTE(n1), NOTE(n2), NOTE(n1) * 2], 0.6, seed=60 + k), f'numpy: a glassy shimmer on {n1}+{n2}, sinking a semitone as it fades')
            tp = es('teleport/out', seed=k, st=-2 * (k - 1))
            add(f'fade_{k}', 'teleport_out', tp, f'earshot teleport/out (a whoosh sucked inward ending in a soft pop), {-2 * (k - 1)} semitones')
            add(f'fade_{k}', 'shimmer_air', rows([(shimmer([NOTE(n1), NOTE(n2)], 0.55, seed=70 + k), 0.0, 1.0), (lp(es('whoosh/soft', seed=k), 5000), 0.0, 0.35)]),
                f'numpy shimmer on {n1}+{n2} over earshot whoosh/soft at -9 dB')
        add('fade_1', 'heal_rev', es('heal/glow', seed=0)[::-1].copy(), 'earshot heal/glow (a soft rising shimmer) played backwards: a falling shimmer')
    if want('big_pop'):
        add('big_pop', 'cork', es('cork/bottle', seed=0), 'earshot cork/bottle (a cork pulled with a hollow pop)')
        add('big_pop', 'party', es('party_popper/pop', seed=0), 'earshot party_popper/pop (a sharp pop with a puff)')
        add('big_pop', 'teleport_in', es('teleport/in', seed=0), 'earshot teleport/in (a sparkle appearing with a soft pop)')
        add('big_pop', 'cork_burst', rows([(trim_onset(es('cork/bottle', seed=1)), 0.0, 1.0), (trim_onset(es('sparkle/burst', seed=1)), 0.02, 0.35), (trim_onset(es('thump/soft', seed=1)), 0.0, 0.5)]),
            'earshot cork/bottle over thump/soft (-6 dB), with sparkle/burst (-9 dB) 20 ms after: a cartoon POP with colour bursting back')
        add('big_pop', 'balloon', es('balloon/burst', seed=0), 'earshot balloon/burst')
    if want('head_turn'):
        add('head_turn', 'swish', es('swish/fast', seed=0), 'earshot swish/fast (something thin cutting the air)')
        add('head_turn', 'tight', es('whoosh_fast/tight', seed=1), 'earshot whoosh_fast/tight, seed 1')
        add('head_turn', 'whip', es('whip/swish', seed=0), 'earshot whip/swish')
        add('head_turn', 'stack', rows([(trim_onset(es('swish/fast', seed=s, st=p)), d, g) for s, p, d, g in ((0, 0, 0.0, 1.0), (1, 2, 0.012, 0.7), (2, -2, 0.02, 0.7), (3, 4, 0.03, 0.5), (4, -4, 0.008, 0.6))]),
            'earshot swish/fast, five takes at -4..+4 semitones within 30 ms: five heads turning at once')
    if want('crunch'):
        add('crunch', 'bonvivant', seg(cc0(456366), 0.22, 1.1, 0.004, 0.1), 'cc0 456366 (Bon_Vivant_Pictures, "Dog Crunching Crackers"), 0.22-1.1 s')
        add('crunch', 'bonvivant2', seg(cc0(456366), 2.1, 2.95, 0.004, 0.1), 'cc0 456366, 2.1-2.95 s')
        add('crunch', 'mew', seg(cc0(265637), 1.0, 1.9, 0.004, 0.1), 'cc0 265637 (mewpudding101, "Small dog eating crackers"), 1.0-1.9 s')
        add('crunch', 'es_bite', es('apple/bite', seed=0), 'earshot apple/bite (learned: a crunchy bite into an apple)')
    if want('crunch'):                                           # round 2b, after the first ranking
        tr = cc0(352223)
        for a, b in ((55.75, 56.75), (41.95, 42.95), (1.6, 2.4)):
            add('crunch', f'coffee{a}', seg(tr, a, b, 0.004, 0.1), f'cc0 352223 (coffee_kin, "Dog Eating Individual Treats - Crunch Crunch Crunch"), {a}-{b} s')
        add('crunch', 'es_bite_low', lp(es('apple/bite', seed=1, st=-4), 5000), 'earshot apple/bite seed 1, 4 semitones down, low-passed at 5 kHz: a bigger, softer chomp')
    if want('fade'):                                             # round 2b: falling gestures rather than chimes
        for k, nt in enumerate(('G5', 'E5', 'C5'), 1):
            add(f'fade_{k}', 'close_drop', es('close/drop', seed=k, pitch=NOTE(nt)), f'earshot close/drop (two soft notes falling a fifth) from {nt}')
            st = (0, -5, -12)[k - 1]                             # its notes are C, D, E: down a fourth and an octave stay in C major
            ma = lp(es('sparkle/magic', seed=k, dur=1.0)[:int(0.9 * SR)], 7000); ma = vs(ma, st) if st else ma
            add(f'fade_{k}', 'magic_fall', fade(ma * np.exp(-np.arange(len(ma)) / SR / 0.25), 0.01, 0.1),
                f'earshot sparkle/magic (its notes C, D, E), 0.9 s, {-st} semitones down, low-passed at 7 kHz, dying away over 0.25 s')
            add(f'fade_{k}', 'air_fall', cut_to(es('downlifter/air_fall', seed=k), 0.6, 0.15), 'earshot downlifter/air_fall (a sinking filtered sweep), first 0.6 s')
    if want('fade'):                 # round 3 (the coordinator): colour draining, not a chime; one family stepping down
        STEP = (0, -3, -6)                                       # semitones: each step lower (and a little longer)
        for k, st in enumerate(STEP, 1):
            add(f'fade_{k}', 'swoosh_out', vs(es('swoosh/out', seed=0), st) if st else es('swoosh/out', seed=0),
                f'earshot swoosh/out (a whoosh that starts full and fades away) seed 0, {-st} semitones down')
            add(f'fade_{k}', 'dash_air', lp(vs(es('dash/air', seed=0), st) if st else es('dash/air', seed=0), 9000),
                f'earshot dash/air (a short whoosh of air dropping in pitch) seed 0, {-st} semitones down, low-passed at 9 kHz')
            add(f'fade_{k}', 'deflate', deflate(2600 * 2 ** (st / 12), 0.42 + 0.04 * k, 1.6, seed=31),
                f'numpy: a tiny deflate, breathy noise in a band falling 1.6 octaves from {2600 * 2 ** (st / 12):.0f} Hz')
            sw = lp(glide(es('whoosh/soft', seed=1), 0, -7), 7000)
            add(f'fade_{k}', 'soft_down', vs(sw, st) if st else sw,
                f'earshot whoosh/soft seed 1, gliding down 7 semitones as it passes, low-passed at 7 kHz, {-st} semitones down')
            ra = lp(trim_onset(es('whoosh/airy', seed=0))[::-1].copy(), 6000)
            add(f'fade_{k}', 'rev_swell', vs(ra, st - 2) if st - 2 else ra,
                f'earshot whoosh/airy seed 0 reversed (a breath swelling in to the step), low-passed at 6 kHz, {2 - st} semitones down')
            add(f'fade_{k}', 'zip_down', vs(es('pro_zip/down_warm', seed=0), st - 5),
                f'earshot pro_zip/down_warm (a warm falling synth sweep) seed 0, {5 - st} semitones down')
    if want('suck'):                 # round 3: Dex's squash before the POP, a breath in
        add('suck', 'es0', es('suck/in', seed=0), 'earshot suck/in (a short inward suck of air) seed 0')
        add('suck', 'es1', es('suck/in', seed=1), 'earshot suck/in seed 1')
        add('suck', 'es0_up', vs(es('suck/in', seed=0), 4), 'earshot suck/in seed 0, 4 semitones up (smaller, quicker)')
    if want('bowl_drop'):
        ap = cc0(149418); ph = cc0(412185)
        add('bowl_drop', 'apples', event_at(ap, 0.35, post=0.6, w=0.15), 'cc0 149418 (kvgarlic, "ApplesDroppingThudinaForest"), the first thud')
        add('bowl_drop', 'phone', seg(ph, 0.08, 0.6, 0.002, 0.1), 'cc0 412185 (busymaxvictor, "CroppedPhonedropping"), 0.08-0.6 s')
        add('bowl_drop', 'phone_apples', rows([(lp(seg(ph, 0.08, 0.6, 0.002, 0.1), 3000), 0.0, 0.8), (event_at(ap, 0.35, post=0.6, w=0.15), 0.01, 1.0)]),
            'cc0 412185 phone drop, low-passed at 3 kHz, onto the cc0 149418 apple thud: a phone landing in fruit')
    if want('slide'):
        add('slide', 'paper', es('slide/paper', seed=0), 'earshot slide/paper (a sheet sliding across a desk)')
        add('slide', 'plate_set', es('plate/set', seed=0), 'earshot plate/set (a plate set down on a table)')
        add('slide', 'sweep_plate', rows([(trim_onset(es('slide/sweep', seed=2)), 0.0, 0.8), (trim_onset(es('plate/ceramic', seed=1)), 0.28, 0.6)]),
            'earshot slide/sweep, then plate/ceramic as it stops: a dish slid across and set')
    return C


def finish(x, bed=False):
    if bed: return peak_norm(x, -1.0)
    i0 = onset_index(x); y = fade(x[i0:].copy(), fin=0.002)
    while len(y) > SR // 10 and np.abs(y[-int(0.01 * SR):]).max() < undb(-70) * np.abs(y).max(): y = y[:-int(0.01 * SR)]
    return peak_norm(fade(y, fout=min(0.15, len(y) / SR * 0.12)), -1.0)


def main():
    a = sys.argv[1:]; mode = a[0] if a else 'cand'; only = a[1:] or None
    os.makedirs(OUT, exist_ok=True); os.makedirs(GEN, exist_ok=True)
    if mode == 'cand':
        cp = os.path.join(GEN, 'cand_plan.json'); plan = json.load(open(cp)) if os.path.exists(cp) else {}
        for name, vs_ in candidates(only).items():
            for v, (x, src) in vs_.items():
                y = finish(x, bed=name in BEDS)
                f = os.path.join(GEN, f'cand_{name}__{v}.wav'); sf.write(f, y, SR, subtype='PCM_24')
                plan.setdefault(name, {})[v] = {'file': os.path.relpath(f, ROOT), 'source': src, 'dur_s': round(len(y) / SR, 3)}
                print(f'{name:10s} {v:14s} {len(y) / SR:5.2f} s  {src}')
        json.dump(plan, open(cp, 'w'), indent=1)
    elif mode == 'final':
        cand = json.load(open(os.path.join(GEN, 'cand_plan.json')))
        choice = json.load(open(os.path.join(OUT, 'choice.json')))
        pp = os.path.join(OUT, 'plan.json'); plan = json.load(open(pp)) if os.path.exists(pp) else {}
        for name, ch in choice.items():
            if name.startswith('_') or (only and not any(name.startswith(o) for o in only)): continue
            e = cand[ch.get('from', name)][ch['variant']]; x, sr = sf.read(os.path.join(ROOT, e['file']))
            sf.write(os.path.join(OUT, name + '.flac'), x, SR, subtype='PCM_24')
            plan[name] = {'file': f'audio/sfx/{name}.flac', 'variant': ch['variant'], 'source': e['source'], 'why': ch.get('why', ''),
                          'dur_s': round(len(x) / SR, 3), 'peak_s': round(peak_time(x), 3), 'channels': 1 if x.ndim == 1 else x.shape[1]}
            print(f"{name:10s} <- {ch['variant']:14s} {plan[name]['dur_s']:5.2f} s, peak at {plan[name]['peak_s']:.3f} s")
        json.dump(dict(sorted(plan.items())), open(pp, 'w'), indent=1)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == '__main__':
    main()
