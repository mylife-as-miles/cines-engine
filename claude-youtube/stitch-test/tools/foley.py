"""Make the sewing-basket foley: every sound the embroidered world makes, cut from CC0 recordings (Freesound, fetched by
tools/fetch_cc0.py), rendered by earshot (designs learned from CC0 recordings, or coded) and synthesised in numpy.

  /home/user/leonxlnx/earshot/.venv/bin/python tools/foley.py cand [names...]
      -> audio/gen/cand_<name>__<variant>.wav and audio/gen/cand_plan.json: two to five candidates per sound
  /home/user/leonxlnx/earshot/.venv/bin/python tools/foley.py final [names...]
      -> audio/sfx/<name>.flac (48 kHz, 24-bit mono, peak -1 dBFS) and audio/sfx/plan.json, from the candidate named in
         audio/sfx/choice.json (chosen on tools/sfx_check.py's ranking of the candidates, see the README)

Adapted from claude-youtube/zine-test/tools/foley.py (its earshot wrappers, onset trim and finish). No listening model is
loaded here; tools/sfx_check.py listens. Every take is finished the same way: onset trimmed (first 1 ms frame within
40 dB of the peak, cut 3 ms early, 2 ms de-click), a raised-cosine fade-out, peak-normalised to -1 dBFS, and its
loudest 10 ms written to the plan as `peak_s` (the mixer aligns hits by it).

The sounds (each name is what tools/build_mix.py places):
  needle_1..3      a needle piercing linen in a hoop        thread_draw      the long "zzip" of a thread drawn through
  stitch_run_s/l   a quick run of stitches (pierce + pull)   snip             embroidery scissors snipping a thread
  hoop_tighten     the hoop's brass screw turned, the wood squeaking, the linen drawn taut
  thimble          a thimble tapped (twice)                  button_drop      a button dropped on a table, bouncing
  rustle           a soft fabric rustle                      step_1..4        footsteps on the stitched path
  bird             a small bird's chirp                       steam            a wisp of steam from a cup
  tick             a clock's tick (and tock)                  chime            the title's chime, a music box in the sting's key
  air              a quiet room-tone floor (stereo, 12 s seamless)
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
TMP = tempfile.mkdtemp(prefix='stitch_foley_')
TUNE_CENTS = 5.0            # the Lyria take sits +5 cents sharp of A = 440 (audio/score/check.json): pitched sounds follow it
NOTE = lambda name: 440.0 * 2 ** ((('C C# D D# E F F# G G# A A# B'.split().index(name[:-1]) + 12 * (int(name[-1]) + 1)) - 69) / 12) * 2 ** (TUNE_CENTS / 1200)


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


def peak_time(x, win=0.01):
    m = x if x.ndim == 1 else x.mean(axis=1); n = int(win * SR)
    e = np.convolve(m ** 2, np.ones(n) / n, 'same'); return float(np.argmax(e) / SR)


def event_at(x, t, pre=0.004, post=0.15, fout=0.05):
    """the event whose loudest 1 ms is nearest t (within 30 ms), from pre before it to post after"""
    i0, i1 = int((t - 0.03) * SR), int((t + 0.03) * SR); m = np.abs(x[i0:i1])
    k = i0 + int(np.argmax(m)); a = max(0, k - int(pre * SR)); return fade(x[a:k + int(post * SR)], 0.001, fout)


# ---------------------------------------------------------------- synthesis
def membrane(dur=0.09, f0=190.0, rng=None, level=1.0):
    """the hoop's linen as a drum skin: a few inharmonic membrane modes (1, 1.59, 2.14, 2.30) with short decays"""
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for r, a, tau in ((1.0, 1.0, 0.030), (1.59, 0.55, 0.018), (2.14, 0.35, 0.012), (2.30, 0.25, 0.010)):
        x += a * np.sin(2 * np.pi * f0 * r * t + (rng.uniform(0, 6) if rng is not None else 0)) * np.exp(-t / tau)
    return fade(x * level, 0.0008, 0.01)


def fibre_tick(rng, dur=0.012):
    """a needle point breaking through the weave: a 1-2 ms tick of bright noise and a few crackling fibres"""
    n = int(dur * SR); x = np.zeros(n)
    k = int(0.0015 * SR); x[:k] = hp(rng.standard_normal(k), 3500) * np.hanning(k)
    for _ in range(4):
        i = rng.integers(int(0.002 * SR), n - 40); x[i:i + 30] += hp(rng.standard_normal(30), 5000) * rng.uniform(0.15, 0.4)
    return x


def needle_synth(seed):
    rng = np.random.default_rng(seed)
    x = np.zeros(int(0.14 * SR))
    place(x, nz(fibre_tick(rng)), 0.0, 0.8)
    place(x, nz(membrane(0.12, rng.uniform(170, 230), rng)), 0.0008, 0.5)
    place(x, nz(bp(rng.standard_normal(int(0.03 * SR)), 900, 4000)) * np.linspace(1, 0, int(0.03 * SR)) ** 2, 0.004, 0.12)
    return x


def draw_synth(dur=0.75, seed=3):
    """a thread drawn through linen: friction noise grained by stick-slip at 90-260 Hz (rising with the hand's speed),
    a resonance that brightens as it speeds up, then the tug (the stitch snugging down, a soft skin thump)"""
    rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    speed = np.sin(np.pi * np.clip(u / 0.92, 0, 1)) ** 0.7
    f_slip = 90 + 170 * speed; ph = 2 * np.pi * np.cumsum(f_slip) / SR
    grains = (0.5 + 0.5 * np.sin(ph)) ** 6
    w = rng.standard_normal(n)
    body = bp(w, 700, 5200) * (0.25 + grains)
    out = np.zeros(n); hop = 1024
    for i in range(0, n, hop):                                   # a resonance that rises with the speed
        c = 1400 + 2600 * speed[i]; seg = body[max(0, i - 2048):i + hop]
        y = bp(seg, c / 1.5, min(c * 1.5, 20000))[-min(hop, n - i):]; out[i:i + len(y)] = y
    out = out * speed
    tug = membrane(0.1, 160, rng); x = np.zeros(n + len(tug)); x[:n] = nz(out) * 0.8; place(x, nz(tug) * 0.35, dur * 0.93)
    return fade(x, 0.03, 0.03)


def wisp(dur=1.6, seed=5):
    """steam from a cup: a soft breathy hiss, band-limited, curling slowly in level and colour"""
    rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    w = rng.standard_normal(n)
    a = bp(w, 2200, 7500); b = bp(w, 4500, 11000)
    curl = 0.5 + 0.5 * np.sin(2 * np.pi * (0.9 * t + 0.25 * np.sin(2 * np.pi * 0.37 * t)))
    x = a * (0.6 + 0.4 * curl) + 0.5 * b * (1 - curl)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.4
    return lp(x * env, 9000)


def felt_step(seed):
    """a stitched foot on linen: a soft padded thud (the cloth under it) with a short fabric scuff"""
    rng = np.random.default_rng(seed); n = int(0.16 * SR); t = np.arange(n) / SR
    thud = lp(rng.standard_normal(n), 420, 3) * np.exp(-t / 0.018)
    thud += 0.6 * np.sin(2 * np.pi * rng.uniform(95, 120) * t) * np.exp(-t / 0.025)
    scuff = bp(rng.standard_normal(n), 1500, 6000) * np.exp(-((t - 0.035) / 0.02) ** 2) * 0.25
    return fade(nz(thud) + scuff, 0.002, 0.03)


def air_floor(dur=12.0, seed=11):
    """a quiet room: two sides of noise, LP 900 / HP 60, a seamless loop (sound.md section 8's air floor)"""
    rng = np.random.default_rng(seed); n = int(dur * SR); xf = int(0.6 * SR)
    sides = []
    for _ in range(2):
        w = hp(lp(rng.standard_normal(n + xf), 900, 2), 60, 2)
        a, b = w[:n].copy(), w[n:n + xf]; r = np.sin(np.linspace(0, np.pi / 2, xf)) ** 2
        a[:xf] = a[:xf] * r + b * r[::-1]; sides.append(a)
    return np.stack(sides, axis=1)


def rows(parts, total=None):
    """a sequence: [(array, at_s, gain)] laid into one take"""
    end = max(at + len(x) / SR for x, at, g in parts); x = np.zeros(int((total or end + 0.05) * SR))
    for y, at, g in parts: place(x, y, at, g)
    return x


# ---------------------------------------------------------------- candidates
PIN_HITS = (1.46, 3.47, 6.05, 8.52, 10.40)          # cc0 456772 "Sewing Pin Through Fabric": the pierces
PULLS_188 = (0.155, 0.80, 1.29, 1.975, 2.345, 3.075) # cc0 188178 "Sewing/stitching up some fabric": the six pulls


def candidates(only=None):
    C = {}                                                        # name -> {variant: (array, source)}

    def want(name): return not only or any(name.startswith(o) for o in only)

    def add(name, v, x, src): C.setdefault(name, {})[v] = (x, src)
    pin = cc0(456772); pfr = cc0(188178); brd = cc0(563779)
    if want('needle'):
        for k, t in enumerate(PIN_HITS[:3], 1):
            add(f'needle_{k}', 'pin', event_at(pin, t, post=0.12), f'cc0 456772 (WavJunction.com, "Sewing Pin Through Fabric"), the pierce at {t} s')
            y = event_at(pin, t, post=0.12); place(y, nz(membrane(0.1, 200 + 15 * k, np.random.default_rng(k))) * np.abs(y).max() * 0.3, 0.002)
            add(f'needle_{k}', 'pin_skin', y, f'cc0 456772 pierce at {t} s + numpy membrane (the hoop\'s linen as a drum skin) at -10 dB')
            add(f'needle_{k}', 'synth', needle_synth(40 + k), 'numpy: a fibre tick, the linen membrane and a short scrape')
            add(f'needle_{k}', 'pin_soft', lp(event_at(pin, t, post=0.12), 6000), f'cc0 456772 pierce at {t} s, low-passed at 6 kHz')
    if want('thread_draw'):
        add('thread_draw', 'brd85', fade(brd[int(85.50 * SR):int(86.05 * SR)], 0.01, 0.05), 'cc0 563779 (joesgarage, "point broderie"), 85.50-86.05 s: one pull of the thread')
        add('thread_draw', 'brd22', fade(brd[int(22.55 * SR):int(23.10 * SR)], 0.01, 0.05), 'cc0 563779, 22.55-23.10 s: one pull of the thread')
        a = fade(brd[int(85.50 * SR):int(86.00 * SR)], 0.01, 0.03); b = fade(brd[int(86.27 * SR):int(86.72 * SR)], 0.01, 0.06)
        add('thread_draw', 'brd_long', rows([(a, 0.0, 1.0), (b, 0.40, 0.9)]), 'cc0 563779, two pulls of one stitch (85.50-86.00, 86.27-86.72 s) run into one long draw')
        add('thread_draw', 'pull409', fade(cc0(409164, 0.50, 1.05), 0.005, 0.08), 'cc0 409164 (alisss77, "pull the thread"), 0.50-1.05 s')
        add('thread_draw', 'synth', draw_synth(0.75), 'numpy: stick-slip friction noise rising with the speed of the draw, a resonance, the tug')
    if want('stitch_run'):
        pulls = [fade(pfr[int((t - 0.06) * SR):int((t + 0.10) * SR)], 0.004, 0.04) for t in PULLS_188]
        pierces = [event_at(pin, t, post=0.06, fout=0.03) for t in PIN_HITS]
        for nm, n_st in (('stitch_run_s', 4), ('stitch_run_l', 8)):
            sp = 1 / 6                                            # two frames at 12 fps a stitch
            add(nm, 'pfr', rows([(pulls[i % 6], i * sp, 1.0) for i in range(n_st)]), 'cc0 188178 pulls, one every 1/6 s (two frames at 12 fps)')
            add(nm, 'pin_pfr', rows([(pierces[i % 5], i * sp, 0.25) for i in range(n_st)] + [(pulls[i % 6], i * sp + 0.045, 1.0) for i in range(n_st)]),
                'cc0 456772 pierces at -12 dB, each followed 45 ms later by a cc0 188178 pull; one stitch every 1/6 s')
            brd_pulls = [fade(brd[int(a * SR):int((a + 0.17) * SR)], 0.004, 0.05) for a in (85.55, 86.30, 22.60, 23.27)]
            add(nm, 'pin_brd', rows([(pierces[i % 5], i * sp, 0.3) for i in range(n_st)] + [(brd_pulls[i % 4], i * sp + 0.04, 1.0) for i in range(n_st)]),
                'cc0 456772 pierces at -10 dB, each followed by the first 0.17 s of a cc0 563779 pull; one stitch every 1/6 s')
            rng = np.random.default_rng(n_st)
            add(nm, 'synth', rows([(needle_synth(60 + i), i * sp, 0.5) for i in range(n_st)] + [(cut_to(draw_synth(0.14, 70 + i), 0.16, 0.03), i * sp + 0.03, 1.0) for i in range(n_st)]),
                'numpy: synthetic pierces and short draws, one stitch every 1/6 s')
    if want('snip'):
        add('snip', 'es_snip0', es('scissors/snip', seed=0, st=3), 'earshot scissors/snip (coded), +3 st')
        add('snip', 'es_snip1', es('scissors/snip', seed=1, st=3), 'earshot scissors/snip (coded), seed 1, +3 st')
        add('snip', 'es_delete', es('delete/snip', seed=0, st=2), 'earshot delete/snip (built from a learned scissors recording), +2 st')
        sc = es('scissors/cut', seed=0)
        add('snip', 'es_cut1', vs(fade(sc[int(0.021 * SR):int(0.195 * SR)], 0.002, 0.03), 3), 'earshot scissors/cut (learned: BigSoundBank "Scissors"), its first stroke, +3 st')
    if want('hoop'):
        sq = cc0(520914)
        screw = fade(cc0(689920, 1.80, 3.05), 0.01, 0.12)
        sq1 = fade(sq[int(2.45 * SR):int(2.80 * SR)], 0.02, 0.06); sq2 = fade(sq[int(4.55 * SR):int(4.82 * SR)], 0.02, 0.06)
        add('hoop_tighten', 'screw_squeak', rows([(nz(screw), 0.0, 0.8), (nz(sq1), 0.15, 0.35), (nz(sq2), 0.75, 0.3)]),
            'cc0 689920 (Sadiquecat, "RC-N1 - Thumbscrew") 1.80-3.05 s, under two squeaks of cc0 520914 (jmarcosfer, "Wood-squeak") at -9/-10 dB')
        add('hoop_tighten', 'screw', screw, 'cc0 689920 thumbscrew turned, 1.80-3.05 s')
        add('hoop_tighten', 'squeaks', rows([(sq1, 0.0, 1.0), (sq2, 0.38, 0.9)]), 'cc0 520914 wood squeaks (2.45-2.80, 4.55-4.82 s)')
        e = es('screwdriver/screw', seed=0)
        add('hoop_tighten', 'es_screw', fade(e[int(0.8 * SR):int(2.1 * SR)], 0.02, 0.1), 'earshot screwdriver/screw (learned from CC0 recordings), 0.8-2.1 s')
    if want('thimble'):
        th = cc0(216761); hit = fade(event_at(th, 0.20, pre=0.003, post=0.20), 0.001, 0.12)
        add('thimble', 'cc0_2', rows([(hit, 0.0, 1.0), (hit, 0.16, 0.7)]), 'cc0 216761 (snikpohneb, "Thimble"), its first strike, twice (tap-tap)')
        add('thimble', 'cc0_1', hit, 'cc0 216761 first strike')
        tm = es('tick/metal', seed=0, st=4)
        add('thimble', 'es_metal2', rows([(tm, 0.0, 1.0), (tm, 0.16, 0.7)]), 'earshot tick/metal (coded), +4 st, twice')
    if want('button'):
        bt = cc0(97893)
        add('button_drop', 'cc0_a', fade(bt[int(0.95 * SR):int(2.05 * SR)], 0.003, 0.15), 'cc0 97893 (moxobna, "button_drop"), 0.95-2.05 s')
        add('button_drop', 'cc0_b', fade(bt[int(10.55 * SR):int(11.80 * SR)], 0.003, 0.15), 'cc0 97893, 10.55-11.80 s')
        add('button_drop', 'cc0_c', fade(bt[int(15.10 * SR):int(16.60 * SR)], 0.003, 0.15), 'cc0 97893, 15.10-16.60 s')
        add('button_drop', 'es_coin', vs(es('coin/drop', seed=0), 2), 'earshot coin/drop (coded), +2 st')
    if want('rustle'):
        add('rustle', 'ienba_a', fade(cc0(850705, 6.45, 7.70), 0.06, 0.25), 'cc0 850705 (IENBA, "Soft Fabric Rustle"), 6.45-7.70 s')
        add('rustle', 'ienba_b', fade(cc0(850705, 1.45, 2.70), 0.06, 0.25), 'cc0 850705, 1.45-2.70 s')
        add('rustle', 'ienba2', fade(cc0(850704, 1.0, 2.2), 0.06, 0.25), 'cc0 850704 (IENBA, "Soft Fabric Rustle 2"), 1.0-2.2 s')
        add('rustle', 'es_cloth', es('cloth/rustle', seed=0), 'earshot cloth/rustle (learned: Kenney rpg-audio cloth1, CC0)')
    if want('step'):
        walk = lambda takes: rows([(t, i * 0.42, 1.0) for i, t in enumerate(takes)])
        add('step_walk', 'lawn', walk([trim_onset(es('step/lawn', seed=s, events=1)) for s in range(4)]), 'earshot step/lawn (learned: Kenney footstep_grass_001, CC0), 4 takes')
        add('step_walk', 'powder', walk([trim_onset(es('step/powder', seed=s, events=1)) for s in range(4)]), 'earshot step/powder (learned: BigSoundBank "Footstep in the Snow #2", CC0)')
        add('step_walk', 'floor_lp', walk([lp(trim_onset(es('step/floorboard', seed=s, events=1)), 1800) for s in range(4)]), 'earshot step/floorboard (learned: BigSoundBank, CC0), low-passed at 1.8 kHz')
        add('step_walk', 'felt', walk([felt_step(s) for s in range(4)]), 'numpy: padded thuds with a fabric scuff')
    if want('bird'):
        for s in range(3):
            r = es('chirp/robin', seed=s); add('bird', f'robin{s}', cut_to(trim_onset(r), 0.75, 0.12), f'earshot chirp/robin (learned from CC0 recordings), seed {s}, first 0.75 s')
        add('bird', 'cc0', fade(cc0(233254, 0.15, 0.90), 0.01, 0.1), 'cc0 233254 (alegemaate, "Single Bird Chirp 2")')
    if want('steam'):
        add('steam', 'cc0_lp', fade(lp(cc0(234782, 0.10, 1.40), 6500), 0.25, 0.4), 'cc0 234782 (wubitog, "Steam/hiss"), low-passed at 6.5 kHz')
        add('steam', 'es_swell', lp(es('swell/air', seed=0, dur=1.6), 7000), 'earshot swell/air (learned from CC0 recordings), 1.6 s, low-passed at 7 kHz')
        add('steam', 'wisp', wisp(1.6), 'numpy: a soft curling hiss')
    if want('tick'):
        add('tick', 'es_tick2', rows([(es('clock/tick', seed=0), 0.0, 1.0), (vs(es('clock/tick', seed=1), -2), 0.5, 0.85)]), 'earshot clock/tick (coded), tick and a lower tock half a second apart')
        cm = trim_onset(es('clock/mechanical', seed=0))
        add('tick', 'es_mech', cut_to(cm, 0.95, 0.1), 'earshot clock/mechanical (learned from a CC0 recording)')
    if want('chime'):
        mb = lambda n, s=0: es('note/music_box', seed=s, pitch=NOTE(n))
        add('chime', 'mb_4th', rows([(mb('C#6'), 0.0, 0.8), (mb('F#6', 1), 0.11, 1.0)]), 'earshot note/music_box (coded): C#6 then F#6, +5 cents (the sting\'s key and tuning)')
        add('chime', 'mb_arp', rows([(mb('F#5'), 0.0, 0.7), (mb('A#5', 1), 0.07, 0.75), (mb('C#6', 2), 0.14, 0.8), (mb('F#6', 3), 0.21, 1.0)]), 'earshot note/music_box: F#5 A#5 C#6 F#6 rolled, +5 cents')
        add('chime', 'cel_mb', rows([(es('note/celesta', pitch=NOTE('F#5')), 0.0, 0.7), (mb('C#6'), 0.0, 0.6), (mb('F#6', 1), 0.09, 1.0)]), 'earshot note/celesta F#5 under music box C#6-F#6, +5 cents')
        add('chime', 'glock', rows([(es('note/glockenspiel', pitch=NOTE('C#6')), 0.0, 0.8), (es('note/glockenspiel', pitch=NOTE('F#6')), 0.1, 1.0)]), 'earshot note/glockenspiel (coded) C#6-F#6, +5 cents')
    if want('air'):
        add('air', 'floor', air_floor(), 'numpy: noise LP 900 / HP 60, two uncorrelated sides, 12 s seamless loop')
    # ---- round 2: the variants tried after the first ranking (audio/sfx/check_candidates.json)
    if want('needle'):
        for t in PIN_HITS:
            add('needle', f'pin{t}', event_at(pin, t, post=0.12), f'cc0 456772 (WavJunction.com, "Sewing Pin Through Fabric"), the pierce at {t} s')
            add('needle', f'pin{t}_slide', event_at(pin, t, post=0.38, fout=0.12), f'cc0 456772, the pierce at {t} s with the pin sliding through after it')
    if want('thread_draw'):
        p409 = fade(cc0(409164, 0.50, 1.05), 0.005, 0.08)
        add('thread_draw', 'pull409_vs', vs(p409, -4), 'cc0 409164 "pull the thread", 0.50-1.05 s, 4 semitones slower (a longer, heavier draw)')
        add('thread_draw', 'pull409_st', stretch(p409, 1.7), 'cc0 409164 "pull the thread", 0.50-1.05 s, stretched 1.7x with the pitch kept (rubberband)')
        add('thread_draw', 'pull409_brd', rows([(nz(p409), 0.0, 1.0), (nz(fade(brd[int(85.62 * SR):int(86.05 * SR)], 0.08, 0.05)), 0.22, 0.45)]),
            'cc0 409164 "pull the thread" with the end of a cc0 563779 pull (85.62-86.05 s) at -7 dB carrying it on')
    if want('stitch_run'):
        pulls = [fade(pfr[int((t - 0.06) * SR):int((t + 0.10) * SR)], 0.004, 0.04) for t in PULLS_188]
        for nm, n_st in (('stitch_run_s', 3), ('stitch_run_l', 5)):
            add(nm, 'pfr_q', rows([(pulls[i % 6], i * 0.25, 1.0) for i in range(n_st)]), 'cc0 188178 pulls, one every 0.25 s (three frames at 12 fps)')
            add(nm, 'pfr_orig', fade(pfr[int(0.05 * SR):int((0.05 + 0.62 * n_st) * SR)], 0.004, 0.08), 'cc0 188178 as recorded (one stitch every 0.6 s or so)')
    if want('snip'):
        for s in (1, 2): add('snip', f'es_delete{s}', es('delete/snip', seed=s), f'earshot delete/snip, seed {s}, at pitch')
        add('snip', 'es_delete0_0', es('delete/snip', seed=0), 'earshot delete/snip, seed 0, at pitch')
        sc = es('scissors/cut', seed=0)
        add('snip', 'es_cut2', fade(sc[int(0.195 * SR):int(0.462 * SR)], 0.002, 0.04), 'earshot scissors/cut (learned: BigSoundBank "Scissors"), its second stroke')
    if want('thimble'):
        th = cc0(216761); dry = fade(event_at(th, 0.20, pre=0.003, post=0.08), 0.001, 0.05)
        add('thimble', 'cc0_dry', dry, 'cc0 216761 "Thimble", the first strike cut to 80 ms')
        add('thimble', 'cc0_dry2', rows([(dry, 0.0, 1.0), (dry, 0.15, 0.75)]), 'cc0 216761, the first strike cut to 80 ms, twice')
        tw = rows([(es('tap/fingertip', seed=0), 0.0, 0.6), (es('tick/metal', seed=1, st=5), 0.0, 0.8)])
        add('thimble', 'tap_metal', tw, 'earshot tap/fingertip (learned) under tick/metal (coded) +5 st: a thimbled fingertip tapping wood')
    if want('button'):
        bt = cc0(97893)
        add('button_drop', 'cc0_a_short', fade(bt[int(0.95 * SR):int(1.50 * SR)], 0.003, 0.12), 'cc0 97893 "button_drop", 0.95-1.50 s (the drop and first bounces)')
        add('button_drop', 'cc0_c_short', fade(bt[int(15.10 * SR):int(15.75 * SR)], 0.003, 0.12), 'cc0 97893, 15.10-15.75 s')
    if want('rustle'):
        for s in (1, 2): add('rustle', f'es_cloth{s}', es('cloth/rustle', seed=s), f'earshot cloth/rustle (learned: Kenney rpg-audio, CC0), seed {s}')
        add('rustle', 'es_velvet', es('swipe/velvet', seed=0), 'earshot swipe/velvet (built from learned cloth)')
        add('rustle', 'es_swipecloth', es('swipe/cloth', seed=0), 'earshot swipe/cloth')
        for k, (a0, a1) in enumerate(((32.48, 33.68), (26.75, 27.95), (15.28, 16.48)), 1):     # earshot find's best windows
            add('rustle', f'cotton{k}', fade(cc0(481075, a0, a1), 0.08, 0.25), f'cc0 481075 (khenshom, "Foley - Cotton clothes rustling"), {a0}-{a1} s')
        add('rustle', 'ruffle', fade(cc0(641383, 4.49, 5.80), 0.05, 0.25), 'cc0 641383 (WhiteFire43, "Clothing Ruffle 01"), 4.49-5.80 s')
    if want('step'):
        walk = lambda takes, sp=0.5: rows([(t, i * sp, 1.0) for i, t in enumerate(takes)])
        add('step_walk', 'grass', walk([trim_onset(es('step/grass', seed=s, events=1)) for s in range(4)]), 'earshot step/grass, 4 takes')
        add('step_walk', 'wood', walk([trim_onset(es('step/wood', seed=s, events=1)) for s in range(4)]), 'earshot step/wood, 4 takes')
        add('step_walk', 'floor', walk([trim_onset(es('step/floorboard', seed=s, events=1)) for s in range(4)]), 'earshot step/floorboard (learned), 4 takes')
        add('step_walk', 'lawn_lp', walk([lp(trim_onset(es('step/lawn', seed=s, events=1)), 2500) for s in range(4)]), 'earshot step/lawn (learned), low-passed at 2.5 kHz')
        for s in range(4):                                       # the single takes the mix places, from the walk that passed
            add('step', f'floor{s}', trim_onset(es('step/floorboard', seed=s, events=1)), f'earshot step/floorboard (learned: BigSoundBank "Man Footsteps on the Wooden Floor" / "feet (slipper on floor)", CC0), seed {s}')
    if want('tick'):
        add('tick', 'ticktock', es('clock/ticktock', seed=0, dur=2.0), 'earshot clock/ticktock (coded), 2 s')
        cm = [cut_to(trim_onset(es('clock/mechanical', seed=s)), 0.3, 0.08) for s in range(2)]
        add('tick', 'mech4', rows([(cm[i % 2], i * 0.5, 1.0 if i % 2 == 0 else 0.8) for i in range(4)]), 'earshot clock/mechanical (learned: BigSoundBank "Clock"), four ticks half a second apart')
        add('tick', 'mech1', cm[0], 'earshot clock/mechanical (learned: BigSoundBank "Clock"), one tick')
        add('tick', 'tick4', rows([(es('clock/tick', seed=i), i * 0.5, 1.0 if i % 2 == 0 else 0.8) for i in range(4)]), 'earshot clock/tick (coded), four ticks half a second apart')
    return C


def stretch(x, factor):
    """time-stretch by factor (longer > 1) with the pitch kept: ffmpeg's rubberband filter"""
    import subprocess
    a = os.path.join(TMP, 'st_in.wav'); b = os.path.join(TMP, 'st_out.wav'); sf.write(a, x, SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', a, '-af', f'rubberband=tempo={1 / factor:.5f}:transients=crisp', b], check=True)
    return mono(b)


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
                y = finish(x, bed=(name == 'air'))
                f = os.path.join(GEN, f'cand_{name}__{v}.wav'); sf.write(f, y, SR, subtype='PCM_24')
                plan.setdefault(name, {})[v] = {'file': os.path.relpath(f, ROOT), 'source': src, 'dur_s': round(len(y) / SR, 3)}
                print(f'{name:14s} {v:12s} {len(y) / SR:5.2f} s  {src}')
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
            print(f"{name:14s} <- {ch['variant']:12s} {plan[name]['dur_s']:5.2f} s, peak at {plan[name]['peak_s']:.3f} s")
        json.dump(dict(sorted(plan.items())), open(pp, 'w'), indent=1)
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == '__main__':
    main()
