# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "soundfile"]
# ///
"""Mix the Pop Test ident's soundtrack: the Lyria sting cut to the picture, the cartoon foley on the page's own clock,
a quiet room floor; mastered to -14 LUFS and -2.0 dBTP; muxed onto the Look agent's render.

  python3 tools/ident_beats.py                     # the clock, read from src/SF_pop.html -> audio/ident_beats.json
  /home/user/leonxlnx/earshot/.venv/bin/python tools/build_mix.py [--video out/pop_ident_test.mp4]   (or `uv run`)
      -> audio/ident_mix.wav (10.000 s, 48 kHz stereo, 24-bit), audio/sting.wav (the music edit alone, mastered the
         same way), audio/stems/{music,fx,bed}.flac (after the master gain and limiter: they sum to the mix),
         audio/mix_report.json; with --video, the mux out/pop_ident_test_sound.mp4 (video copied, AAC 256k)

Adapted from claude-youtube/stitch-test/tools/build_mix.py (its loudness windows, true-peak limiter, effect levelling
against the music and the peak rule). Reads:
  audio/ident_beats.json  the beats (window.TL), x (window.TL_X) and letters_x: every time in cues.json and the sting
                          plan is a beat name plus an offset, so a re-timed page moves the music and every effect with it.
  audio/score_plan.json   `sting`: T1 stretched to 120 BPM, cut into pieces whose anchors land on beats.
  audio/cues.json         the effects and the bed.     audio/sfx/plan.json   each sound's file.

Levels: an effect's loudest 100 ms (K-weighted) is set at its class (dB) against the music's loudest 400 ms within 0.3 s
of it. Its sample peak may not pass the music's peak within 0.5 s less 3 dB (`peak_over` on a cue moves that ceiling:
the POP's is the music's peak itself), and a governor holds the sum of the effects to the same rule. Pan: constant
power from the screen x, at most +-0.3; a sound with [x0, x1] travels. Master: gain to -14 LUFS integrated, then a
look-ahead true-peak limiter (4x oversampled) at -2.0 dBTP, repeated until the loudness is -14.0 +- 0.05.
Loudness is ITU-R BS.1770-4 with the analogue-prototype K filter (as libebur128 and ffmpeg's ebur128; a -20 dBFS
997 Hz sine reads -20.00), the same meter as tools/listen_mix.py; ffmpeg's ebur128 cross-checks it in the report.
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d

SR = 48000
DUR = 10.0
FRAME = 1 / 24
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
A = lambda *p: os.path.join(ROOT, *p)
undb = lambda d: 10 ** (np.asarray(d) / 20)
db = lambda v: float(20 * np.log10(v + 1e-12))
TARGET_LUFS, CEIL_DBTP = -14.0, -2.0
PEAK_UNDER = 3.0          # an effect's sample peak stays this far under the music's peak within 0.5 s


# ------------------------------------------------------------------ measuring
def kfilters(sr=SR):
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    K = np.tan(np.pi * f0 / sr); Vh = 10 ** (G / 20); Vb = Vh ** 0.4996667741545416; a0 = 1 + K / Q + K * K
    b1 = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0]
    a1 = [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    f0, Q = 38.13547087602444, 0.5003270373238773
    K = np.tan(np.pi * f0 / sr); a0 = 1 + K / Q + K * K
    return [(b1, a1), ([1, -2, 1], [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0])]


KW = kfilters()


def kweight(x):
    for b, a in KW: x = signal.lfilter(b, a, x, axis=0)
    return x


def lufs(x):
    x = x.reshape(len(x), -1); y = kweight(x); n, h = int(0.4 * SR), int(0.1 * SR)
    z = np.array([np.mean(y[i:i + n] ** 2, axis=0).sum() for i in range(0, len(y) - n + 1, h)])
    L = lambda m: -0.691 + 10 * np.log10(m + 1e-20)
    z = z[L(z) > -70]
    if not len(z): return -70.0
    z = z[L(z) > L(z.mean()) - 10]
    return float(L(z.mean()))


def ms_window(x, win_s, pre=None):
    k = kweight(x) if pre is None else pre; p = (k ** 2).sum(axis=1) if k.ndim > 1 else k ** 2
    n = max(1, int(win_s * SR)); c = np.concatenate([[0.0], np.cumsum(p)])
    i = np.arange(len(p)); a = np.clip(i - n // 2, 0, len(p)); b = np.clip(i + n - n // 2, 0, len(p))
    return (c[b] - c[a]) / np.maximum(1, b - a)


def loud_curve(x, win_s): return -0.691 + 10 * np.log10(ms_window(np.atleast_2d(np.asarray(x).T).T, win_s) + 1e-12)
def loud_max(x, win_s=0.1): return float(np.max(loud_curve(x, win_s)))


def bright_curve(x, win_s=0.1, f=4000.0):
    """level of everything above f Hz (100 ms windows): where the mix is brightest"""
    hpx = signal.sosfiltfilt(signal.butter(4, f, 'highpass', fs=SR, output='sos'), np.atleast_2d(np.asarray(x).T).T, axis=0)
    return -0.691 + 10 * np.log10(ms_window(None, win_s, pre=hpx) + 1e-12)


def true_peaks(x, pad=256):
    up = signal.resample_poly(np.pad(x, ((pad, pad), (0, 0))), 4, 1, axis=0)
    pk = np.abs(up).max(axis=1).reshape(-1, 4).max(axis=1)
    return pk[pad:pad + len(x)]


def tp_limiter_gain(x, ceil_db, release_s=0.08, look_s=0.002):
    pk = true_peaks(x)
    need = np.minimum(1.0, undb(ceil_db) / (pk + 1e-12))
    if need.min() >= 1.0: return np.ones(len(x))
    hop = SR // 1000; nb = int(np.ceil(len(need) / hop))
    blk = np.pad(need, (0, nb * hop - len(need)), constant_values=1).reshape(nb, hop).min(axis=1)
    la = max(1, int(look_s * 1000)); blk = minimum_filter1d(blk, size=2 * la + 1, origin=0)
    a = np.exp(-1 / (release_s * 1000)); r = np.empty_like(blk); s = 1.0
    for i, v in enumerate(blk):
        s = v if v < s else a * s + (1 - a) * v; r[i] = s
    g = np.interp(np.arange(len(need)), np.arange(nb) * hop + hop / 2, r)
    g = np.minimum(g, minimum_filter1d(need, size=int(0.0015 * SR)))
    return np.minimum(uniform_filter1d(g, size=24), need)


def load(path, ch=2):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64).reshape(-1, ch).copy()


def ebur128(path):
    """ffmpeg's own meter, as a cross-check: integrated, LRA and true peak"""
    e = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    s = e[e.rfind('Summary:'):]; g = lambda k: float(re.search(k + r':\s+(-?[\d.]+)', s).group(1)) if re.search(k + r':\s+(-?[\d.]+)', s) else None
    return {'integrated_lufs': g('I'), 'lra_lu': g('LRA'), 'true_peak_dbtp': g('Peak')}


# ------------------------------------------------------------------ the ident's clock
def beat(spec, B):
    """a number, a beat name ('pop', 'letter3', 'dogSit') or [name, offset]"""
    if isinstance(spec, (int, float)): return float(spec)
    name, off = (spec[0], spec[1]) if isinstance(spec, list) else (spec, 0.0)
    return float(B['beats'][name]) + float(off)


def xof(v, B):
    if isinstance(v, (int, float)): return float(v)
    if isinstance(v, str) and v.startswith('letter'): return float(B['letters_x'][int(v[6:]) - 1])
    return float(B['x'][v])


# ------------------------------------------------------------------ the music edit
def onset(m, t, w=0.03):
    """the band's attack nearest t: the first 1 ms whose peak is 9 dB over the 3-12 ms before it and within 10 dB of the
    window's loudest; the steepest rise when none is"""
    h = SR // 1000; a = max(0, int((t - w) * SR) - 12 * h); b = int((t + w) * SR)
    e = 20 * np.log10(np.abs(m[a:b - (b - a) % h]).reshape(-1, h).max(axis=1) + 1e-9)
    top = e[12:].max(); best = None
    for i in range(12, len(e)):
        if e[i] - e[i - 12:i - 3].max() >= 9 and e[i] >= top - 10: best = i; break
    if best is None: best = 12 + int(np.argmax(np.diff(e[11:])))
    return (a + best * h) / SR - 0.001


def ramp(n, up=True):
    r = np.sin(np.linspace(0, np.pi / 2, max(1, n))) ** 2
    return (r if up else r[::-1])[:, None]


def stretch(x, factor):
    """time-stretch (longer > 1) with the pitch kept: ffmpeg's rubberband filter"""
    d = tempfile.mkdtemp(prefix='pop_mix_'); a, b = os.path.join(d, 'a.wav'), os.path.join(d, 'b.wav')
    sf.write(a, x, SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', a, '-af', f'rubberband=tempo={1 / factor:.8f}', b], check=True)
    return sf.read(b, always_2d=True)[0]


def sting(take, S, B):
    """the music on the ident clock (DUR s, stereo) and a log of the edit"""
    N = int(DUR * SR); out = np.zeros((N, 2)); log = []
    s = 0.5 / S['period_s'] * (S['stretch_to_bpm'] / 120.0)
    st = stretch(take, s); m = st.mean(axis=1)
    src = lambda b: (S['origin_s'] + S['period_s'] * b) * s                       # a source beat in the stretched take
    log.append(f"T1 stretched {s:.5f}x (pitch kept): {60 / S['period_s']:.2f} -> {S['stretch_to_bpm']:.0f} BPM")
    P = []
    for pc in S['pieces']:
        b0, b1 = pc['src_beats']
        anc = onset(m, pc['anchor_src'] * s, 0.04) if 'anchor_src' in pc else onset(m, src(pc['anchor_beat']))
        off = beat(pc['anchor_at'], B) - anc                                        # stretched take time -> ident time
        P.append({**pc, 'off': off, 'anc': anc, 'start': onset(m, src(b0)) + off, 'end_onset': (onset(m, src(b1)) + off) if b1 is not None else None})
    marks = []
    for k, p in enumerate(P):
        j0 = 0.0 if k == 0 else P[k]['J']
        if k + 1 < len(P):
            q = P[k + 1]; t_in = q['start']; t_out = p['end_onset'] if p['end_onset'] is not None else t_in
            q['J'] = min(t_in, t_out) - 0.008; q['join_gap_ms'] = round(1000 * (t_in - t_out), 1); j1 = q['J']
        else: j1 = DUR
        xf = int(0.006 * SR); i0 = int(round(j0 * SR)) - (xf if k else 0); i1 = min(N, int(round(j1 * SR)))
        a0 = i0 - int(round(p['off'] * SR)); seg = st[max(0, a0):a0 + (i1 - i0)].copy()
        if a0 < 0: seg = np.vstack([np.zeros((-a0, 2)), seg])
        seg = seg[:i1 - i0]
        if k: seg[:xf] *= np.sqrt(ramp(xf))                                       # equal power in
        else: seg[:int(0.002 * SR)] *= ramp(int(0.002 * SR))
        if k + 1 < len(P): seg[-xf:] *= np.sqrt(ramp(xf, False))                  # equal power out, ending at the join
        out[max(0, i0):max(0, i0) + len(seg)] += seg[max(0, -i0):]
        lo = (j0 - p['off']) / s; hi = (j1 - p['off']) / s
        log.append(f"{j0:6.3f}-{j1:6.3f}  T1 {lo:7.3f}-{hi:7.3f}  {p['name']}: anchor (T1 {p['anc'] / s:.3f}) on {p['anchor_at']} = {beat(p['anchor_at'], B):.3f}"
                   + (f"; join gap {p['join_gap_ms']} ms" if 'join_gap_ms' in p else ''))
        marks.append({'piece': p['name'], 'ident': [round(j0, 4), round(j1, 4)], 'T1': [round(lo, 4), round(hi, 4)], 'anchor_ident': round(p['anc'] + p['off'], 4)})
    f0, f1 = S['end_fade']; k0, k1 = int(f0 * SR), int(f1 * SR)
    out[k0:k1] *= ramp(k1 - k0, False); out[k1:] = 0
    log.append(f'fade {f0:.2f}-{f1:.2f} to silence with the picture')
    # where the band's attacks land on the ident clock (for the sync table)
    hits = {}
    for name, t in (('stop_1 (mm-hm)', 'mmhm1'), ('stop_2 (toss)', 'phoneToss'), ('stop_3 (POP)', 'pop'), ('stop_4 (head-turn)', 'headTurn'),
                    ('re-entry (dessert)', 'dessertSlide'), ('ending bar', 8.0), ('button (Mo sees)', 'moSee')):
        tt = beat(t, B); hits[name] = {'beat': round(tt, 4), 'attack': round(onset(out.mean(axis=1), tt, 0.04), 4)}
    return out, log, {'stretch': round(s, 6), 'pieces': marks, 'band_attacks': hits}


# ------------------------------------------------------------------ effects
def pan(x, p):
    p = np.clip(p, -0.3, 0.3); th = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(th) * np.sqrt(2), x * np.sin(th) * np.sqrt(2)], axis=1)


def xpan(x): return (float(x) / 1920 * 2 - 1) * 0.3


def peak_time(x, win=0.01):
    m = x if x.ndim == 1 else x.mean(axis=1); n = int(win * SR)
    return float(np.argmax(uniform_filter1d(m ** 2, n)) / SR)


def end_time(x):
    """the last moment the sound is within 20 dB of its peak level (10 ms windows)"""
    n = int(0.01 * SR); e = np.sqrt(np.maximum(uniform_filter1d(x ** 2, n), 0)); return float(np.nonzero(e > e.max() * 0.1)[0][-1] / SR)


def master(x):
    gain_db = TARGET_LUFS - lufs(x); g = np.ones(len(x))
    for _ in range(10):
        pre = x * undb(gain_db); g = tp_limiter_gain(pre, CEIL_DBTP); out = pre * g[:, None]
        L = lufs(out)
        if abs(L - TARGET_LUFS) <= 0.05: break
        gain_db += TARGET_LUFS - L
    return out, gain_db, g


def main():
    a = sys.argv[1:]
    video = A(a[a.index('--video') + 1]) if '--video' in a else None
    B = json.load(open(A('audio', 'ident_beats.json')))
    if '_stale' in B: raise SystemExit('audio/ident_beats.json is stale: run tools/ident_beats.py')
    plan = json.load(open(A('audio', 'score_plan.json')))
    cues = json.load(open(A('audio', 'cues.json')))
    sfx = json.load(open(A('audio', 'sfx', 'plan.json')))
    N = int(DUR * SR)

    take = load(A('audio', 'score', plan['sting']['take'] + '.mp3'))
    music, edit_log, edit = sting(take, plan['sting'], B)
    L_music = lufs(music); pk_music = np.abs(music).max()
    mcurve = loud_curve(music, 0.4); mpk = np.abs(music).max(axis=1)

    bed_spec = cues['bed']; bx = sf.read(A(sfx[bed_spec['sound']]['file']), always_2d=True)[0]
    bed = np.zeros((N, 2)); bed[:, 0] = np.resize(bx[:, 0], N); bed[:, 1] = np.resize(bx[:, -1], N)
    bed *= undb(L_music + bed_spec['rel_lu'] - lufs(bed))

    fx = np.zeros((N, 2)); rows = []; placed = []; ceil = np.full(N, 0.0)        # per-sample ceiling for the governor
    mp_local = np.maximum(maximum_filter1d(mpk, size=SR) * undb(-PEAK_UNDER), pk_music * undb(-6)); ceil[:] = mp_local
    for c in sorted(cues['cues'], key=lambda c: beat(c['at'], B)):
        e = sfx[c['sound']]; x = sf.read(A(e['file']), always_2d=True)[0].mean(axis=1)
        if c.get('lp'): x = signal.sosfiltfilt(signal.butter(2, c['lp'], 'lowpass', fs=SR, output='sos'), x)
        if c.get('shelf'):                                         # [f, dB]: lift everything above f (the POP's brightness)
            x = x + (undb(c['shelf'][1]) - 1) * signal.sosfiltfilt(signal.butter(2, c['shelf'][0], 'highpass', fs=SR, output='sos'), x)
        hpf = c.get('hp', cues.get('hp_default'))
        if hpf: x = signal.sosfiltfilt(signal.butter(2, hpf, 'highpass', fs=SR, output='sos'), x)
        if c.get('dur'):
            n = int(c['dur'] * SR); x = x[:n].copy(); f = min(int(0.03 * SR), n // 4); x[-f:] *= np.sin(np.linspace(np.pi / 2, 0, f)) ** 2
        t = beat(c['at'], B)
        off = {'peak': peak_time(x), 'start': 0.0, 'end': end_time(x)}[c.get('align', 'peak')]
        t0 = t - off; i0 = int(round(t0 * SR))
        if i0 < 0:
            x = x[-i0:].copy(); i0 = 0; f = min(int(0.03 * SR), len(x)); x[:f] *= np.sin(np.linspace(0, np.pi / 2, f)) ** 2
        x = x[:N - i0]
        if not len(x): continue
        rel = cues['classes'][c.get('class', 'story')]
        w0, w1 = max(0, int((t - 0.3) * SR)), min(N, int((t + 0.3) * SR))
        local = float(mcurve[w0:w1].max()) if w1 > w0 else -70
        quiet = local < L_music - 8
        ref = (L_music - 6) if quiet else local
        g_db = ref + rel - loud_max(x, 0.1)
        p0, p1 = max(0, int((t - 0.5) * SR)), min(N, int((t + 0.5) * SR))
        under = -c['peak_over'] if 'peak_over' in c else PEAK_UNDER
        loc_pk = db(mpk[p0:p1].max()) - under
        cap = max(loc_pk, db(pk_music) - 6) if quiet else loc_pk
        pk_fx = db(np.abs(x).max()) + g_db; capped = pk_fx > cap
        if capped: g_db -= pk_fx - cap
        if 'peak_over' in c:                                         # this cue's own ceiling for the governor
            ceil[i0:i0 + len(x)] = np.maximum(ceil[i0:i0 + len(x)], undb(cap) * 1.0)
        xs = c.get('x', 960)
        if isinstance(xs, list):
            pp = np.linspace(xpan(xof(xs[0], B)), xpan(xof(xs[1], B)), len(x)); th = (np.clip(pp, -0.3, 0.3) + 1) * np.pi / 4
            y = np.stack([x * np.cos(th), x * np.sin(th)], axis=1) * np.sqrt(2) * undb(g_db)
        else: y = pan(x * undb(g_db), xpan(xof(xs, B)))
        fx[i0:i0 + len(y)] += y; placed.append((i0, y))
        rows.append({'sound': c['sound'], 'at': c['at'], 't': round(t, 4), 'start': round(t0, 4), 'align': c.get('align', 'peak'), 'class': c.get('class'), 'rel_db': rel,
                     'gain_db': round(float(g_db), 1), 'peak_capped': bool(capped), 'quiet_music': bool(quiet), 'x': xs, 'why': c.get('why', '')})
    fx_pk = np.abs(fx).max(axis=1); need = np.minimum(1.0, ceil / (fx_pk + 1e-12))
    g_fx = np.minimum(uniform_filter1d(minimum_filter1d(need, size=int(0.03 * SR)), size=int(0.005 * SR)), need)
    fx = fx * g_fx[:, None]; fx_governed_db = round(float(-20 * np.log10(g_fx.min())), 2)

    out, gain_db, g = master(music + fx + bed)
    stems = {k: v * undb(gain_db) * g[:, None] for k, v in (('music', music), ('fx', fx), ('bed', bed))}
    st, sg, gs = master(music)

    os.makedirs(A('audio', 'stems'), exist_ok=True)
    sf.write(A('audio', 'ident_mix.wav'), out, SR, subtype='PCM_24')
    sf.write(A('audio', 'sting.wav'), st, SR, subtype='PCM_24')
    for k, v in stems.items(): sf.write(A('audio', 'stems', k + '.flac'), v, SR, subtype='PCM_24')

    mc = loud_curve(stems['music'], 0.4); mb = bright_curve(stems['music'])
    for r, (i0, y) in zip(rows, placed):                            # each effect on its own, as it plays in the master
        n = len(y); ym = y * undb(gain_db) * (g[i0:i0 + n] * g_fx[i0:i0 + n])[:, None]
        lc = loud_curve(ym, 0.1); bc = bright_curve(ym); k = int(np.argmax(lc)); i = i0 + k
        w0, w1 = max(0, i - int(0.3 * SR)), min(N, i + int(0.3 * SR))
        r['fx_loud_db'] = round(float(lc.max()), 1); r['fx_bright_db'] = round(float(bc.max()), 1)
        r['as_heard_db'] = round(float(lc.max() - mc[w0:w1].max()), 1) if mc[w0:w1].max() > -60 else None
        r['bright_over_music_db'] = round(float(bc.max() - mb[w0:w1].max()), 1)
    mixb = bright_curve(out); ib = int(np.argmax(mixb)); mixl = loud_curve(out, 0.1)
    brightest = {'mix_brightest_100ms_at_s': round(ib / SR, 3), 'mix_brightest_db': round(float(mixb[ib]), 1),
                 'pop_is_brightest_moment': bool(abs(ib / SR - beat('pop', B)) < 0.15),
                 'pop_is_brightest_effect': max(rows, key=lambda r: r['fx_bright_db'])['sound'] == 'big_pop',
                 'pop_is_loudest_effect': max(rows, key=lambda r: r['fx_loud_db'])['sound'] == 'big_pop',
                 'mix_loudest_100ms_at_s': round(int(np.argmax(mixl)) / SR, 3)}
    gr = -20 * np.log10(g); lim = []
    for i in np.argsort(gr)[::-1]:
        if gr[i] < 0.5 or len(lim) >= 6: break
        if all(abs(i / SR - l['t']) > 0.05 for l in lim):
            near = min(rows, key=lambda r: abs(r['t'] - i / SR)); lim.append({'t': round(i / SR, 3), 'db': round(float(gr[i]), 2), 'nearest_cue': near['sound'], 'cue_t': near['t']})
    tp = db(true_peaks(out).max()); mono = out.mean(axis=1)
    rep = {'file': 'audio/ident_mix.wav', 'duration_s': len(out) / SR, 'samples': len(out), 'sample_rate': SR, 'channels': 2,
           'integrated_lufs': round(lufs(out), 2), 'true_peak_dbtp': round(tp, 2), 'sample_peak_dbfs': round(db(np.abs(out).max()), 2),
           'ffmpeg_ebur128': ebur128(A('audio', 'ident_mix.wav')),
           'master_gain_db': round(float(gain_db), 2), 'limiter_max_db': round(float(gr.max()), 2), 'limiter_deepest': lim, 'fx_peak_governor_max_db': fx_governed_db,
           'mono_downmix_lufs': round(lufs(np.stack([mono, mono], 1)), 2), 'lr_correlation': round(float(np.corrcoef(out[:, 0], out[:, 1])[0, 1]), 3),
           'stems_lufs': {k: round(lufs(v), 2) for k, v in stems.items()}, 'brightness': brightest,
           'sting': {'file': 'audio/sting.wav', 'integrated_lufs': round(lufs(st), 2), 'limiter_max_db': round(float(-20 * np.log10(gs.min())), 2),
                     'true_peak_dbtp': round(db(true_peaks(st).max()), 2), 'edit': edit_log, **edit},
           'beats_from': B['page'], 'music_lufs_pre': round(L_music, 2), 'bed_re_music_lu': bed_spec['rel_lu'], 'cues': rows}
    json.dump(rep, open(A('audio', 'mix_report.json'), 'w'), indent=1)
    print('\n'.join(edit_log))
    for k, v in edit['band_attacks'].items(): print(f"  band {k:20s} beat {v['beat']:.3f}  attack {v['attack']:.3f}  ({1000 * (v['attack'] - v['beat']):+.0f} ms)")
    for r in rows:
        print(f"{r['t']:6.3f} {r['sound']:11s} {r['class']:8s} gain {r['gain_db']:6.1f}{' capped' if r['peak_capped'] else '':7s} as heard {r['as_heard_db']} dB, bright {r['fx_bright_db']} ({r['bright_over_music_db']:+} over music)")
    print(f"mix: {rep['integrated_lufs']} LUFS, {rep['true_peak_dbtp']} dBTP, {rep['duration_s']} s; ffmpeg {rep['ffmpeg_ebur128']}; limiter at most {rep['limiter_max_db']} dB; "
          f"fx governor {fx_governed_db} dB; limiter deepest {[(l['t'], l['db'], l['nearest_cue']) for l in lim]}; sting alone {rep['sting']['integrated_lufs']} LUFS "
          f"(limiter {rep['sting']['limiter_max_db']} dB) {rep['sting']['true_peak_dbtp']} dBTP; stems {rep['stems_lufs']}; {brightest}")
    if video and os.path.exists(video):
        dst = A('out', 'pop_ident_test_sound.mp4')
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', video, '-i', A('audio', 'ident_mix.wav'), '-map', '0:v:0', '-map', '1:a:0',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', dst], check=True)
        print('mux:', os.path.relpath(dst, ROOT))


if __name__ == '__main__':
    main()
