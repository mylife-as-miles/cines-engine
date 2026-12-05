# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "soundfile", "pyloudnorm"]
# ///
"""Mix the stitch ident's soundtrack: the Lyria sting cut to the picture, the sewing-basket foley on the page's own clock,
a quiet room floor; mastered to -14 LUFS and -2.0 dBTP.

  python3 tools/ident_beats.py                       # the clock, read from src/SF_stitch.html -> audio/ident_beats.json
  uv run tools/build_mix.py [--video out/stitch_ident_test.mp4]
      -> audio/ident_mix.wav (10.0 s, 48 kHz stereo, 24-bit), audio/sting.wav (the music edit alone, mastered the same
         way), audio/stems/{music,fx,bed}.flac (after the master gain and limiter: they sum to the mix),
         audio/mix_report.json; with a playable --video, a preview mux at out/sound/stitch_ident_with_mix.mp4

Adapted from claude-youtube/zine-test/tools/build_mix.py (its K-weighting, loudness windows, true-peak limiter, effect
levelling against the music and the peak rule). Reads:
  audio/ident_beats.json  the beats: every time in cues.json and the sting plan is a beat path plus an offset, so a
                          re-timed page moves the music's cadence and every effect with it (re-run ident_beats.py).
  audio/score_plan.json   `sting`: the edit of T1 (a start beat, a join on a bar line, the cadence on `final_at`).
  audio/cues.json         the effects, the walk and the bed.     audio/sfx/plan.json   each sound's file and peak.

Levels: an effect's loudest 100 ms (K-weighted) is set at its class (dB) against the music's loudest 400 ms within 0.3 s
of it (in the soft opening, against the music's integrated loudness less 6 dB). Its sample peak may not pass the music's
peak within 0.5 s less 3 dB (the music's overall peak less 6 dB where the music is quiet), and a governor holds the sum
of the effects to the same rule. Pan: constant power from the screen x, at most +-0.3; a sound with [x0, x1] travels.
Master: gain to -14 LUFS integrated, then a look-ahead true-peak limiter (4x oversampled) at -2.0 dBTP, repeated until
the loudness is -14.0 +- 0.05 (the AAC encode overshoots by up to 0.5 dB; -2.0 keeps an upload at or under -1.5).
"""
import json, os, subprocess, sys, tempfile
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
import pyloudnorm as pyln

SR = 48000
DUR = 10.0
FRAME = 1 / 24
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
A = lambda *p: os.path.join(ROOT, *p)
undb = lambda d: 10 ** (np.asarray(d) / 20)
meter = pyln.Meter(SR)
KW = [([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]),
      ([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621])]
TARGET_LUFS, CEIL_DBTP = -14.0, -2.0
PEAK_UNDER = 3.0          # an effect's sample peak stays this far under the music's peak within 0.5 s (intimate: no spikes)


# ------------------------------------------------------------------ measuring (from the zine's build_mix.py)
def kweight(x):
    for b, a in KW: x = signal.lfilter(b, a, x, axis=0)
    return x


def ms_window(x, win_s):
    k = kweight(x); p = (k ** 2).sum(axis=1) if k.ndim > 1 else k ** 2
    n = max(1, int(win_s * SR)); c = np.concatenate([[0.0], np.cumsum(p)])
    i = np.arange(len(p)); a = np.clip(i - n // 2, 0, len(p)); b = np.clip(i + n - n // 2, 0, len(p))
    return (c[b] - c[a]) / np.maximum(1, b - a)


def loud_curve(x, win_s): return -0.691 + 10 * np.log10(ms_window(np.atleast_2d(np.asarray(x).T).T, win_s) + 1e-12)
def loud_max(x, win_s=0.1): return float(np.max(loud_curve(x, win_s)))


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
def beat(spec, beats):
    """[path, offset] or a number: 'caption.t1', 'birds.0', 'walk.stop', 'title_done'"""
    if isinstance(spec, (int, float)): return float(spec)
    path, off = (spec[0], spec[1]) if isinstance(spec, list) else (spec, 0.0)
    v = beats
    for k in path.split('.'): v = v[int(k)] if isinstance(v, list) else v[k]
    return float(v) + float(off)


# ------------------------------------------------------------------ the music edit
def onset_near(x, t, w=0.05):
    """the steepest 2 ms rise of the take's level within +-w of t (a note's start), 3 ms early"""
    m = x.mean(axis=1); h = int(0.002 * SR); a = int((t - w) * SR); b = int((t + w) * SR)
    env = np.sqrt(uniform_filter1d(m[a:b] ** 2, h))[::h]; d = np.diff(20 * np.log10(env + 1e-6))
    return t - w + (int(np.argmax(d)) + 1) * h / SR - 0.003


def ramp(n, up=True):
    r = np.sin(np.linspace(0, np.pi / 2, max(1, n))) ** 2
    return (r if up else r[::-1])[:, None]


def stretch(x, factor):
    """time-stretch (longer > 1) with the pitch kept: ffmpeg's rubberband filter"""
    d = tempfile.mkdtemp(prefix='stitch_mix_'); a, b = os.path.join(d, 'a.wav'), os.path.join(d, 'b.wav')
    sf.write(a, x, SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', a, '-af', f'rubberband=tempo={1 / factor:.6f}', b], check=True)
    return sf.read(b, always_2d=True)[0]


def sting(take, S, beats):
    """the music on the ident clock (DUR s, stereo) and a log of the edit"""
    N = int(DUR * SR); out = np.zeros((N, 2)); log = []
    target = beat(S['final_at'], beats); final = onset_near(take, S['final_src'], 0.08)
    opts = []
    for st in S['starts']:
        for j in S['joins']:
            if j['head_end'] <= st['src'] + 0.5: continue
            land = (j['head_end'] - st['src']) + (S['final_src'] - j['tail'])
            opts.append((abs(land - target) > FRAME, abs(land - target) if abs(land - target) > FRAME else 0.0, -j['chroma'], st['beat'], st, j, land))
    opts.sort(key=lambda o: o[:4]); _, _, _, _, st, j, land = opts[0]
    src0 = onset_near(take, st['src']); head_end = onset_near(take, j['head_end']); tail0 = onset_near(take, j['tail'])
    head = take[int(src0 * SR):int(head_end * SR)].copy()
    lead = final - tail0                                            # tail start to the cadence
    want_head = target - lead; factor = want_head / (len(head) / SR)
    if abs(factor - 1) * len(head) / SR > FRAME / 2:
        if abs(factor - 1) > 0.05: raise SystemExit(f'the cadence cannot land on {target:.3f}: the head would need {factor:.3f}x')
        head = stretch(head, factor); log.append(f'head stretched {factor:.4f}x (pitch kept) to land the cadence')
    nh = len(head); fh = int(S.get('head_fade', 0.02) * SR)
    head[:int(0.003 * SR)] *= ramp(int(0.003 * SR)); head[-fh:] *= ramp(fh, False)
    out[:nh] += head[:N]
    t_join = nh / SR; i0 = nh - int(0.003 * SR); a = int((tail0 - 0.003) * SR)
    tail = take[a:a + (N - i0)].copy(); tail[:int(0.003 * SR)] *= ramp(int(0.003 * SR))
    out[i0:i0 + len(tail)] += tail
    f0, f1 = S['end_fade']; k0, k1 = int(f0 * SR), int(f1 * SR)
    out[k0:k1] *= ramp(k1 - k0, False); out[k1:] = 0
    t_final = t_join + (final - tail0)
    log.append(f'0.000-{t_join:.3f} T1 {src0:.3f}-{head_end:.3f} (from beat {st["beat"]} of the music-box bar; the ensemble enters at {onset_near(take, 5.294) - src0:.3f})')
    log.append(f'{t_join:.3f}-{DUR:.3f} T1 {tail0:.3f}-{tail0 + (DUR - t_join):.3f} (joined on a bar line, chroma {j["chroma"]}); the final chord (T1 {final:.3f}) at {t_final:.3f}, target {target:.3f}')
    log.append(f'fade {f0:.2f}-{f1:.2f} to silence with the picture')
    return out, log, {'t_join': round(t_join, 4), 't_final_chord': round(t_final, 4), 'target': round(target, 4), 'start_src': round(src0, 4),
                      'head_end_src': round(head_end, 4), 'tail_src': round(tail0, 4), 'final_src': round(final, 4), 'chroma': j['chroma']}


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


def main():
    a = sys.argv[1:]
    video = A(a[a.index('--video') + 1]) if '--video' in a else None
    B = json.load(open(A('audio', 'ident_beats.json'))); beats = B['beats']
    plan = json.load(open(A('audio', 'score_plan.json')))
    cues = json.load(open(A('audio', 'cues.json')))
    sfx = json.load(open(A('audio', 'sfx', 'plan.json')))
    N = int(DUR * SR)

    take = load(A('audio', 'score', plan['sting']['take'] + '.mp3'))
    music, edit_log, edit = sting(take, plan['sting'], beats)
    L_music = lufs(music); pk_music = np.abs(music).max()
    mcurve = loud_curve(music, 0.4); mpk = np.abs(music).max(axis=1)

    bed_spec = cues['bed']; bx = sf.read(A(sfx[bed_spec['sound']]['file']), always_2d=True)[0]
    bed = np.zeros((N, 2)); bed[:, 0] = np.resize(bx[:, 0], N); bed[:, 1] = np.resize(bx[:, -1], N)
    bed *= undb(L_music + bed_spec['rel_lu'] - lufs(bed))

    # the walk: one cue per foot contact, cycling the step takes
    W = cues['walk']; all_cues = list(cues['cues'])
    for k, s in enumerate(beats['walk']['steps']):
        all_cues.append({'sound': W['sounds'][k % len(W['sounds'])], 'at': s['t'], 'align': W['align'], 'class': W['class'], 'lp': W.get('lp'), 'hp': W.get('hp'),
                         'x': s['x'], 'why': f"foot contact {k + 1} ({s['foot']})"})

    fx = np.zeros((N, 2)); rows = []
    for c in sorted(all_cues, key=lambda c: beat(c['at'], beats)):
        e = sfx[c['sound']]; x = sf.read(A(e['file']), always_2d=True)[0].mean(axis=1)
        if c.get('lp'): x = signal.sosfiltfilt(signal.butter(2, c['lp'], 'lowpass', fs=SR, output='sos'), x)
        hpf = c.get('hp', cues.get('hp_default'))                 # no handling rumble under small sounds
        if hpf: x = signal.sosfiltfilt(signal.butter(2, hpf, 'highpass', fs=SR, output='sos'), x)
        if c.get('dur'):
            n = int(c['dur'] * SR); x = x[:n].copy(); f = min(int(0.03 * SR), n // 4); x[-f:] *= np.sin(np.linspace(np.pi / 2, 0, f)) ** 2
        t = beat(c['at'], beats)
        off = {'peak': peak_time(x), 'start': 0.0, 'end': end_time(x)}[c.get('align', 'peak')]
        t0 = t - off; i0 = int(round(t0 * SR))
        if i0 < 0:                                                  # begun before the picture: cut in with a 30 ms fade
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
        loc_pk = 20 * np.log10(mpk[p0:p1].max() + 1e-9) - PEAK_UNDER
        cap = max(loc_pk, 20 * np.log10(pk_music) - 6) if quiet else loc_pk
        pk_fx = 20 * np.log10(np.abs(x).max() + 1e-12) + g_db; capped = pk_fx > cap
        if capped: g_db -= pk_fx - cap
        xs = c.get('x', 960)
        if isinstance(xs, list):
            pp = np.linspace(xpan(xs[0]), xpan(xs[1]), len(x)); th = (np.clip(pp, -0.3, 0.3) + 1) * np.pi / 4
            y = np.stack([x * np.cos(th), x * np.sin(th)], axis=1) * np.sqrt(2) * undb(g_db)
        else: y = pan(x * undb(g_db), xpan(xs))
        fx[i0:i0 + len(y)] += y
        rows.append({'sound': c['sound'], 't': round(t, 3), 'start': round(t0, 3), 'align': c.get('align', 'peak'), 'class': c.get('class'), 'rel_db': rel,
                     'gain_db': round(float(g_db), 1), 'peak_capped': bool(capped), 'quiet_music': bool(quiet), 'x': xs, 'why': c.get('why', '')})
    mp_local = np.maximum(maximum_filter1d(mpk, size=SR) * undb(-PEAK_UNDER), pk_music * undb(-6)); fx_pk = np.abs(fx).max(axis=1)
    need = np.minimum(1.0, mp_local / (fx_pk + 1e-12))
    g_fx = np.minimum(uniform_filter1d(minimum_filter1d(need, size=int(0.03 * SR)), size=int(0.005 * SR)), need)
    fx = fx * g_fx[:, None]; fx_governed_db = round(float(-20 * np.log10(g_fx.min())), 2)

    mix = music + fx + bed; gain_db = TARGET_LUFS - lufs(mix); g = np.ones(N)
    for _ in range(8):
        pre = mix * undb(gain_db); g = tp_limiter_gain(pre, CEIL_DBTP); out = pre * g[:, None]
        L = lufs(out)
        if abs(L - TARGET_LUFS) <= 0.05: break
        gain_db += TARGET_LUFS - L
    stems = {k: v * undb(gain_db) * g[:, None] for k, v in (('music', music), ('fx', fx), ('bed', bed))}

    sg = TARGET_LUFS - lufs(music)
    for _ in range(8):
        p = music * undb(sg); gs = tp_limiter_gain(p, CEIL_DBTP); st = p * gs[:, None]
        Ls = lufs(st)
        if abs(Ls - TARGET_LUFS) <= 0.05: break
        sg += TARGET_LUFS - Ls

    os.makedirs(A('audio', 'stems'), exist_ok=True)
    sf.write(A('audio', 'ident_mix.wav'), out, SR, subtype='PCM_24')
    sf.write(A('audio', 'sting.wav'), st, SR, subtype='PCM_24')
    for k, v in stems.items(): sf.write(A('audio', 'stems', k + '.flac'), v, SR, subtype='PCM_24')

    mc = loud_curve(stems['music'], 0.4); fc = loud_curve(stems['fx'], 0.4)
    for r in rows:
        i = int(r['t'] * SR); w0, w1 = max(0, i - int(0.25 * SR)), min(N, i + int(0.25 * SR))
        r['as_heard_db'] = round(float(fc[w0:w1].max() - mc[w0:w1].max()), 1) if mc[w0:w1].max() > -60 else None
    gr = -20 * np.log10(g); lim = []                             # where the limiter works: its deepest moments, 50 ms apart
    for i in np.argsort(gr)[::-1]:
        if gr[i] < 0.5 or len(lim) >= 6: break
        if all(abs(i / SR - l['t']) > 0.05 for l in lim):
            near = min(rows, key=lambda r: abs(r['t'] - i / SR)); lim.append({'t': round(i / SR, 3), 'db': round(float(gr[i]), 2), 'nearest_cue': near['sound'], 'cue_t': near['t']})
    tp = 20 * np.log10(true_peaks(out).max()); mono = out.mean(axis=1)
    lra = float(meter.loudness_range(out)) if hasattr(meter, 'loudness_range') else None
    rep = {'file': 'audio/ident_mix.wav', 'duration_s': len(out) / SR, 'sample_rate': SR, 'channels': 2,
           'integrated_lufs': round(lufs(out), 2), 'true_peak_dbtp': round(float(tp), 2),
           'sample_peak_dbfs': round(float(20 * np.log10(np.abs(out).max())), 2), 'lra_lu': round(lra, 2) if lra is not None else None,
           'master_gain_db': round(float(gain_db), 2), 'limiter_max_db': round(float(-20 * np.log10(g.min())), 2), 'limiter_deepest': lim, 'fx_peak_governor_max_db': fx_governed_db,
           'mono_downmix_lufs': round(lufs(np.stack([mono, mono], 1)), 2), 'lr_correlation': round(float(np.corrcoef(out[:, 0], out[:, 1])[0, 1]), 3),
           'stems_lufs': {k: round(lufs(v), 2) for k, v in stems.items()},
           'sting': {'file': 'audio/sting.wav', 'integrated_lufs': round(lufs(st), 2), 'limiter_max_db': round(float(-20 * np.log10(gs.min())), 2), 'true_peak_dbtp': round(float(20 * np.log10(true_peaks(st).max())), 2),
                     'edit': edit_log, **edit},
           'beats_from': B['page'], 'music_lufs_pre': round(L_music, 2), 'bed_re_music_lu': bed_spec['rel_lu'], 'cues': rows}
    json.dump(rep, open(A('audio', 'mix_report.json'), 'w'), indent=1)
    print('\n'.join(edit_log))
    for r in rows:
        print(f"{r['t']:6.3f} {r['sound']:13s} {r['class']:8s} gain {r['gain_db']:6.1f}{' capped' if r['peak_capped'] else '':7s} as heard {r['as_heard_db']} dB")
    print(f"mix: {rep['integrated_lufs']} LUFS, {rep['true_peak_dbtp']} dBTP, LRA {rep['lra_lu']}, {rep['duration_s']} s; limiter at most {rep['limiter_max_db']} dB; "
          f"fx governor {fx_governed_db} dB; limiter deepest {[(l['t'], l['db'], l['nearest_cue']) for l in lim]}; sting alone {rep['sting']['integrated_lufs']} LUFS (limiter {rep['sting']['limiter_max_db']} dB) {rep['sting']['true_peak_dbtp']} dBTP; stems {rep['stems_lufs']}")
    if video and os.path.exists(video):
        ok = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=codec_name', '-of', 'csv=p=0', video], capture_output=True, text=True).stdout.strip()
        if ok:
            os.makedirs(A('out', 'sound'), exist_ok=True); dst = A('out', 'sound', 'stitch_ident_with_mix.mp4')
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', video, '-i', A('audio', 'ident_mix.wav'), '-map', '0:v:0', '-map', '1:a:0',
                            '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', dst], check=True)
            print('preview:', os.path.relpath(dst, ROOT))
        else: print('video not playable yet:', os.path.relpath(video, ROOT))


if __name__ == '__main__':
    main()
