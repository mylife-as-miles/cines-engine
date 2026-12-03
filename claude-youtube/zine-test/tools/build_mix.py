# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "soundfile", "pyloudnorm"]
# ///
"""Mix the zine ident's soundtrack: the punk sting cut to the picture, the foley on the page's own clock, a crackle bed;
mastered to -14 LUFS and -2.0 dBTP. (Adapted from I Told One Person's build_mix.py: its K-weighting, loudness windows,
true-peak limiter and stem handling; there is no voice here, so effects are levelled against the music.)

  uv run tools/build_mix.py [--video out/zine_ident_test.mp4]
      -> audio/ident_mix.wav (10.0 s, 48 kHz stereo, 24-bit), audio/sting.wav (the music edit alone, mastered the same
         way), audio/stems/{music,fx,bed}.flac (after the master gain: they sum to the mix), audio/mix_report.json;
         with --video, a preview mux at out/sound/zine_ident_with_mix.mp4 (the picture copied, AAC 256k)

Reads:
  src/SF_zine.html     the IDENT table ([start, end, what] in seconds): every time below is [segment, local s], so a
                       re-timed cut moves the music edit and the effects with it. Repeated names count up (black#2).
  audio/score_plan.json `sting`: the music edit of the Lyria take T1 (start with a tape spin-up, tape stop into the
                       first black flash, resume on a downbeat crash, the last chord on the second flash, the stab on
                       the end card, a hard cut).
  audio/cues.json      the effects: sound, at, align (peak / start / apex), class or rel_db, x (pan), dur, duck.
  audio/sfx/plan.json  each sound's file and its loudest moment (peak_s, apex_s).

Levels: an effect's loudest 100 ms (K-weighted) is set rel_db against the music's loudest 400 ms within 0.3 s of it
(in a silence of the music, against the music's integrated loudness). Then a hard rule: the effect's sample peak may not
pass the music's sample peak around it (its loudest in +-0.5 s, less 1 dB; in a silence of the music, that or the
music's overall peak less 3 dB, whichever is lower) - the foley punches, but never over the band. Where effects overlap, a governor on their
sum holds its peaks 1 dB under the band's peak within 0.5 s. `duck` dips the music under a hero hit (15 ms attack, 60 ms hold,
180 ms release). Pan: constant power, x at most +-0.3; the music stays stereo, the bed is two uncorrelated sides.
Master: gain to -14 LUFS integrated, then a look-ahead true-peak limiter (4x oversampled) at -2.0 dBTP, repeated until
the loudness is -14.0 +- 0.05 (the AAC encode overshoots by up to 0.5 dB; -2.0 keeps an upload at or under -1.5).
"""
import json, os, re, subprocess, sys
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
import pyloudnorm as pyln

SR = 48000
DUR = 10.0
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
A = lambda *p: os.path.join(ROOT, *p)
undb = lambda d: 10 ** (np.asarray(d) / 20)
meter = pyln.Meter(SR)
KW = [([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]),
      ([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621])]
TARGET_LUFS, CEIL_DBTP = -14.0, -2.0


# ------------------------------------------------------------------ measuring (from I Told One Person's build_mix.py)
def kweight(x):
    for b, a in KW: x = signal.lfilter(b, a, x, axis=0)
    return x


def ms_window(x, win_s):
    k = kweight(x); p = (k ** 2).sum(axis=1) if k.ndim > 1 else k ** 2
    n = max(1, int(win_s * SR)); c = np.concatenate([[0.0], np.cumsum(p)])
    i = np.arange(len(p)); a = np.clip(i - n // 2, 0, len(p)); b = np.clip(i + n - n // 2, 0, len(p))
    return (c[b] - c[a]) / np.maximum(1, b - a)


def loud_curve(x, win_s):
    return -0.691 + 10 * np.log10(ms_window(np.atleast_2d(np.asarray(x).T).T, win_s) + 1e-12)


def loud_max(x, win_s=0.1):
    return float(np.max(loud_curve(x, win_s)))


def lufs(x):
    v = meter.integrated_loudness(x if x.ndim > 1 else x[:, None]); return float(v) if np.isfinite(v) else -70.0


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


# ------------------------------------------------------------------ the ident's clock
def ident_segments():
    """the page's IDENT table as {name: (t0, t1)}; repeated names become name#2, name#3 ..."""
    html = open(A('src', 'SF_zine.html'), encoding='utf-8').read()
    body = re.search(r'const IDENT\s*=\s*\[(.*?)\n\];', html, re.S).group(1)
    num = lambda s: float(eval(s, {'__builtins__': {}}, {})) if re.fullmatch(r'[\d\s./*+-]+', s.strip()) else None
    segs, seen = {}, {}
    for a, b, w in re.findall(r"\[\s*([^,\[\]]+?)\s*,\s*([^,\[\]]+?)\s*,\s*'(\w+)'\s*\]", body):
        seen[w] = seen.get(w, 0) + 1
        segs[w if seen[w] == 1 else f'{w}#{seen[w]}'] = (num(a), min(num(b), DUR))
    return segs


def at(spec, segs):
    if isinstance(spec, (int, float)): return float(spec)
    return segs[spec[0]][0] + float(spec[1])


# ------------------------------------------------------------------ the music edit
def onset_near(x, t, w=0.05):
    """the steepest 2 ms rise of the take's level within +-w of t (a hit's start), 3 ms early"""
    m = x.mean(axis=1); h = int(0.002 * SR); a = int((t - w) * SR); b = int((t + w) * SR)
    env = np.sqrt(uniform_filter1d(m[a:b] ** 2, h))[::h]; d = np.diff(20 * np.log10(env + 1e-6))
    return t - w + (int(np.argmax(d)) + 1) * h / SR - 0.003


def tape_speed(x, curve, src0):
    """read x from src0 at a varying speed (curve per output sample, 1 = normal): a tape slowing or spinning up"""
    pos = src0 * SR + np.concatenate([[0.0], np.cumsum(curve)[:-1]])
    i = np.clip(pos.astype(int), 0, len(x) - 2); fr = (pos - i)[:, None]
    return x[i] * (1 - fr) + x[i + 1] * fr


def ramp(n, up=True):
    r = np.sin(np.linspace(0, np.pi / 2, max(1, n))) ** 2
    return (r if up else r[::-1])[:, None]


def sting(take, plan, segs):
    """the music on the ident clock (DUR s, stereo) and a log of the edit"""
    N = int(DUR * SR); out = np.zeros((N, 2)); log = []
    S = lambda k: plan[k]
    lp = lambda y, f: signal.sosfiltfilt(signal.butter(2, f, 'lowpass', fs=SR, output='sos'), y, axis=0)
    # 1. the start: spin up from 0 over the black frames, the crash on the first picture
    t_in = at(S('start')['at'], segs); src_in = onset_near(take, S('start')['src'])
    t_stop_end = at(S('stop')['at'], segs); stop_len = S('stop')['len']; t_stop = t_stop_end - stop_len
    pre = int(round(t_in * SR))
    if S('start').get('tape_start') and pre > 0:
        u = np.linspace(0, 1, pre); curve = u ** 0.6; used = curve.sum() / SR
        y = tape_speed(take, curve, src_in - used); y = lp(y, 7000) * ramp(pre)
        out[:pre] = y; log.append(f'0.000-{t_in:.3f} tape spin-up into the crash (T1 {src_in - used:.3f}-{src_in:.3f})')
    n_body = int(round((t_stop - t_in) * SR)); a = int(round(src_in * SR))
    out[pre:pre + n_body] = take[a:a + n_body]
    log.append(f'{t_in:.3f}-{t_stop:.3f} T1 {src_in:.3f}-{src_in + n_body / SR:.3f}')
    # 2. the tape stop into the black flash
    n = int(round(stop_len * SR)); curve = (1 - np.linspace(0, 1, n)) ** S('stop').get('shape', 1.0)
    y = tape_speed(take, curve, (a + n_body) / SR)
    k = np.linspace(0, 1, n)[:, None]; y = y * (1 - 0.6 * k)                     # the motor losing its grip
    y = lp(y, 5000); y[-int(0.01 * SR):] *= ramp(int(0.01 * SR), False)
    out[pre + n_body:pre + n_body + n] = y
    log.append(f'{t_stop:.3f}-{t_stop_end:.3f} tape stop (speed 1 -> 0, T1 {src_in + n_body / SR:.3f}-{src_in + n_body / SR + curve.sum() / SR:.3f})')
    # 3. resume on a downbeat crash, to the second flash
    t_res = at(S('resume')['at'], segs); src_res = onset_near(take, S('resume')['src'])
    t_hold = at(S('hold')['at'], segs); src_hold = onset_near(take, S('hold')['src'])
    i0 = int(round(t_res * SR)); n = int(round((t_hold - t_res) * SR)); a = int(round(src_res * SR))
    y = take[a:a + n].copy(); y[:int(0.002 * SR)] *= ramp(int(0.002 * SR)); y[-int(0.005 * SR):] *= ramp(int(0.005 * SR), False)
    out[i0:i0 + n] += y; log.append(f'{t_res:.3f}-{t_hold:.3f} T1 {src_res:.3f}-{src_res + n / SR:.3f} (resume on a downbeat crash)')
    # 4. the last chord on the second flash, trimmed inside its ring, into the stab on the end card, cut with the picture
    t_stab = at(S('stab')['at'], segs); src_stab = onset_near(take, S('stab')['src'], 0.08)
    t_cut = at(S('cut')['at'], segs); keep = S('hold')['keep']; xf = int(S('hold')['xfade'] * SR)
    i0 = int(round(t_hold * SR)); n1 = int(round(keep * SR)); a = int(round(src_hold * SR))
    first = take[a:a + n1 + xf].copy(); first[:int(0.002 * SR)] *= ramp(int(0.002 * SR))
    n_rest = int(round((t_cut - t_hold) * SR)) - n1                                 # from the join to the cut
    b = int(round((src_stab - (t_stab - t_hold - keep)) * SR))                    # so the stab lands on t_stab
    rest = take[b:b + n_rest].copy()
    seg = np.zeros((n1 + n_rest, 2)); seg[:n1 + xf] += first * np.concatenate([np.ones((n1, 1)), ramp(xf, False)])
    rest[:xf] *= ramp(xf); seg[n1:] += rest
    fade = int(S('cut')['fade'] * SR); seg[-fade:] *= ramp(fade, False)
    out[i0:i0 + len(seg)] += seg[:N - i0]
    log.append(f'{t_hold:.3f}-{t_hold + keep:.3f} T1 {src_hold:.3f}-{src_hold + keep:.3f} (the last chord), '
               f'{t_hold + keep:.3f}-{t_cut:.3f} T1 {b / SR:.3f}-{b / SR + n_rest / SR:.3f} (the ring, the choke, the stab at {t_stab:.3f}); hard cut at {t_cut:.3f}')
    return out, log


# ------------------------------------------------------------------ effects
def pan(x, p):
    th = (np.clip(p, -0.3, 0.3) + 1) * np.pi / 4
    return np.stack([x * np.cos(th) * np.sqrt(2), x * np.sin(th) * np.sqrt(2)], axis=1)


def peak_time(x, win=0.01):
    m = x if x.ndim == 1 else x.mean(axis=1); n = int(win * SR)
    return float(np.argmax(uniform_filter1d(m ** 2, n)) / SR)


def main():
    a = sys.argv[1:]
    video = a[a.index('--video') + 1] if '--video' in a else None
    segs = ident_segments()
    plan = json.load(open(A('audio', 'score_plan.json')))
    cues = json.load(open(A('audio', 'cues.json')))
    sfx = json.load(open(A('audio', 'sfx', 'plan.json')))
    N = int(DUR * SR)

    take = load(A('audio', 'score', plan['sting']['take'] + '.mp3'))
    music, edit_log = sting(take, plan['sting'], segs)
    # the ducks under the hero hits first, so every effect is levelled against the music as it will be heard
    duck = np.zeros(N)
    for c in cues['cues']:
        if not c.get('duck'): continue
        ip = int(round(at(c['at'], segs) * SR)); d = np.zeros(N)
        att, hold, rel_s = int(0.015 * SR), int(0.06 * SR), int(0.18 * SR)
        seg = np.concatenate([np.linspace(0, 1, att), np.ones(hold), np.cos(np.linspace(0, np.pi / 2, rel_s)) ** 2])
        j0 = ip - att; lo, hi = max(0, j0), min(N, j0 + len(seg)); d[lo:hi] = seg[lo - j0:hi - j0] * c['duck']
        duck = np.maximum(duck, d)
    music_raw = music; music = music * undb(-duck)[:, None]
    L_music = lufs(music_raw); pk_music = np.abs(music).max()
    mcurve = loud_curve(music, 0.4); mpk = np.abs(music).max(axis=1)

    # the bed: two uncorrelated sides of the crackle loop
    bed_spec = cues['bed']; bx = sf.read(A(sfx[bed_spec['sound']]['file']), always_2d=True)[0]
    bed = np.zeros((N, 2)); bed[:, 0] = np.resize(bx[:, 0], N); bed[:, 1] = np.resize(np.roll(bx[:, -1], len(bx) // 3), N)
    bed *= undb(L_music + bed_spec['rel_lu'] - lufs(bed))

    fx = np.zeros((N, 2)); rows = []
    for c in cues['cues']:
        e = sfx[c['sound']]; x, sr = sf.read(A(e['file']), always_2d=True); x = x.mean(axis=1)
        if c.get('dur'):
            n = int(c['dur'] * SR); x = x[:n].copy(); f = min(int(0.03 * SR), n // 4); x[-f:] *= np.sin(np.linspace(np.pi / 2, 0, f)) ** 2
        t = at(c['at'], segs)
        off = {'peak': peak_time(x), 'apex': e.get('apex_s', peak_time(x)), 'start': 0.0}[c.get('align', 'peak')]
        t0 = t - off; i0 = int(round(t0 * SR))
        if i0 < 0: x = x[-i0:]; i0 = 0
        x = x[:N - i0]
        rel = c.get('rel_db', cues['classes'].get(c.get('class', 'story'), -6.0))
        w0, w1 = max(0, int((t - 0.3) * SR)), min(N, int((t + 0.3) * SR))
        local = float(mcurve[w0:w1].max()) if w1 > w0 else -70
        silent = local < L_music - 15
        ref = (L_music - 2) if silent else local
        g_db = ref + rel - loud_max(x, 0.1)
        p0, p1 = max(0, int((t - 0.5) * SR)), min(N, int((t + 0.5) * SR))
        loc_pk = 20 * np.log10(mpk[p0:p1].max() + 1e-9) - 1                         # the band's peak around it, less 1 dB
        cap = min(20 * np.log10(pk_music) - 3, loc_pk) if silent else loc_pk
        pk_fx = 20 * np.log10(np.abs(x).max() + 1e-12) + g_db; capped = pk_fx > cap
        if capped: g_db -= pk_fx - cap
        y = pan(x * undb(g_db), c.get('x', 0.0)); fx[i0:i0 + len(y)] += y
        rows.append({'sound': c['sound'], 't': round(t, 3), 'start': round(t0, 3), 'class': c.get('class'), 'rel_db': rel,
                     'gain_db': round(float(g_db), 1), 'peak_capped': bool(capped), 'x': c.get('x', 0.0), 'why': c.get('why', '')})
    # the rule on the sum: wherever effects overlap, their peaks stay 1 dB under the band's peak within 0.5 s
    mp_local = maximum_filter1d(mpk, size=SR) * undb(-1.0); fx_pk = np.abs(fx).max(axis=1)
    need = np.minimum(1.0, mp_local / (fx_pk + 1e-12))
    g_fx = np.minimum(uniform_filter1d(minimum_filter1d(need, size=int(0.03 * SR)), size=int(0.005 * SR)), need)
    fx = fx * g_fx[:, None]; fx_governed_db = round(float(-20 * np.log10(g_fx.min())), 2)

    # master: gain to -14 LUFS, true-peak limit at -2.0 dBTP, repeat until the loudness holds
    mix = music + fx + bed; gain_db = TARGET_LUFS - lufs(mix); g = np.ones(N)
    for _ in range(6):
        pre = mix * undb(gain_db); g = tp_limiter_gain(pre, CEIL_DBTP); out = pre * g[:, None]
        L = lufs(out)
        if abs(L - TARGET_LUFS) <= 0.05: break
        gain_db += TARGET_LUFS - L
    stems = {k: v * undb(gain_db) * g[:, None] for k, v in (('music', music), ('fx', fx), ('bed', bed))}

    # the sting alone, mastered the same way (no effects, no bed)
    sg = TARGET_LUFS - lufs(music_raw)
    for _ in range(6):
        p = music_raw * undb(sg); gs = tp_limiter_gain(p, CEIL_DBTP); st = p * gs[:, None]
        Ls = lufs(st)
        if abs(Ls - TARGET_LUFS) <= 0.05: break
        sg += TARGET_LUFS - Ls

    os.makedirs(A('audio', 'stems'), exist_ok=True)
    sf.write(A('audio', 'ident_mix.wav'), out, SR, subtype='PCM_24')
    sf.write(A('audio', 'sting.wav'), st, SR, subtype='PCM_24')
    for k, v in stems.items(): sf.write(A('audio', 'stems', k + '.flac'), v, SR, subtype='PCM_24')

    # the report: each effect as heard against the music around it
    mc = loud_curve(stems['music'], 0.4); fc = loud_curve(stems['fx'], 0.4)
    for r in rows:
        i = int(r['t'] * SR); w0, w1 = max(0, i - int(0.25 * SR)), min(N, i + int(0.25 * SR))
        r['as_heard_db'] = round(float(fc[w0:w1].max() - mc[w0:w1].max()), 1) if mc[w0:w1].max() > -50 else None
        fpk = np.abs(stems['fx'][w0:w1]).max(); mpk2 = np.abs(stems['music'][max(0, i - SR // 2):i + SR // 2]).max()
        r['fx_peak_re_music_peak_db'] = round(float(20 * np.log10((fpk + 1e-12) / (mpk2 + 1e-12))), 1) if mpk2 > 1e-4 else None
    tp = 20 * np.log10(true_peaks(out).max())
    mono = out.mean(axis=1)
    rep = {'file': 'audio/ident_mix.wav', 'duration_s': len(out) / SR, 'sample_rate': SR, 'channels': 2,
           'integrated_lufs': round(lufs(out), 2), 'true_peak_dbtp': round(float(tp), 2),
           'sample_peak_dbfs': round(float(20 * np.log10(np.abs(out).max())), 2),
           'lra_lu': round(float(meter.loudness_range(out)) if hasattr(meter, 'loudness_range') else -1, 2),
           'master_gain_db': round(float(gain_db), 2), 'fx_peak_governor_max_db': fx_governed_db, 'limiter_max_db': round(float(-20 * np.log10(g.min())), 2),
           'mono_downmix_lufs': round(lufs(np.stack([mono, mono], 1)), 2), 'lr_correlation': round(float(np.corrcoef(out[:, 0], out[:, 1])[0, 1]), 3),
           'sting': {'file': 'audio/sting.wav', 'integrated_lufs': round(lufs(st), 2), 'true_peak_dbtp': round(float(20 * np.log10(true_peaks(st).max())), 2), 'edit': edit_log},
           'segments': {k: [round(v[0], 4), round(v[1], 4)] for k, v in segs.items()},
           'music_lufs_pre': round(L_music, 2), 'bed_re_music_lu': bed_spec['rel_lu'], 'cues': rows}
    json.dump(rep, open(A('audio', 'mix_report.json'), 'w'), indent=1)
    print('\n'.join(edit_log))
    for r in rows:
        print(f"{r['t']:6.3f} {r['sound']:16s} gain {r['gain_db']:6.1f}{' (capped)' if r['peak_capped'] else '':9s} as heard {r['as_heard_db']} dB, peak re music {r['fx_peak_re_music_peak_db']} dB")
    print(f"mix: {rep['integrated_lufs']} LUFS, {rep['true_peak_dbtp']} dBTP, {rep['duration_s']} s; limiter at most {rep['limiter_max_db']} dB; "
          f"sting alone {rep['sting']['integrated_lufs']} LUFS {rep['sting']['true_peak_dbtp']} dBTP")
    if video and os.path.exists(video):
        os.makedirs(A('out', 'sound'), exist_ok=True); dst = A('out', 'sound', 'zine_ident_with_mix.mp4')
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', video, '-i', A('audio', 'ident_mix.wav'), '-map', '0:v:0', '-map', '1:a:0',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', dst], check=True)
        print('preview:', os.path.relpath(dst, ROOT))


if __name__ == '__main__':
    main()
