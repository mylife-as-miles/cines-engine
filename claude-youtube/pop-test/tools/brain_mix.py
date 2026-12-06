#!/usr/bin/env python3
"""Mix the Brain Dose sample (16:9, 50.25 s since round 4) and its Short (9:16, 12 s): narrator, calm bed, foley, room floor.

  python3 tools/brain_beats.py                                  # the clocks, from src/SF_pop.html -> audio/brain_beats.json
  /home/user/leonxlnx/earshot/.venv/bin/python tools/brain_mix.py [--only sample|short] [--mux]
      -> audio/brain_mix.wav (50.250 s) and audio/short_mix.wav (12.000 s), 48 kHz stereo 24-bit, -14 LUFS, -2.0 dBTP;
         audio/stems/brain_{vo,music,fx,bed}.flac and short_{...}.flac (after the master: they sum to the mix);
         audio/brain_mix_report.json; with --mux, the sample mix onto out/brain_sample_bright.mp4 and
         out/brain_sample_editorial.mp4 (in place: video stream copied, AAC 256k) and the Short's onto out/brain_short_*.mp4;
      --only builds one of the two and leaves the other's wav, stems and report entry as they are (round 4: the
      sample only; the Short keeps its round-3 mix, with the round-3 murmur kept as audio/sfx/murmur_r3.flac)

Reads audio/brain_cues.json (the plan), audio/brain_beats.json, audio/vo/{vo.wav,words.json,lines.json},
audio/score_plan.json (T2) and audio/sfx/plan.json. Shares the meter, the true-peak limiter, onset() and pan with
tools/build_mix.py (BS.1770-4 K-weighting; a -20 dBFS 997 Hz sine reads -20.00; ffmpeg's ebur128 cross-checks).

The voice: high-pass, a 3:1 compressor (block peaks, 4 ms attack, 120 ms release, threshold 7 dB under its 95th
percentile) and a true-peak limiter that sets its peak-to-loudness ratio to 12 dB, so the master limiter barely works.
The music: T2 cut into pieces (an anchor in the take on an event; the re-entry snapped to the band's attack), set
`under_voice_lu` under the voice's integrated loudness while he speaks, `gap_swell_db` up in pauses (attack 0.45 s
ahead of the word, release 1.1 s), `gag_db` in the scripted gag pauses, `no_voice_lu` under the voice's level where
there is no voice at all; ridden by `ride` of its own 3 s loudness so its sections sit evenly.
Effects: the loudest 100 ms at the class against the voice (over_words_db more when it lands on a word), the sample
peak at most the voice's peak (peak_over for the POP); constant-power pan from screen x, at most +-0.3.
"""
import json, os, subprocess, sys, tempfile
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build_mix as bm      # noqa: E402
from build_mix import SR, lufs, loud_curve, loud_max, bright_curve, true_peaks, tp_limiter_gain, load, ebur128, onset, ramp, pan, peak_time, end_time, undb, db  # noqa: E402,F401

A = lambda *p: os.path.join(ROOT, *p)
FPS = 24
TARGET, CEIL = -14.0, -2.0
LIM_FX = 2.0           # an effect may drive the master limiter this deep, no deeper


# ------------------------------------------------------------------ helpers
def ev(spec, E):
    if isinstance(spec, (int, float)): return float(spec)
    name, off = (spec[0], spec[1]) if isinstance(spec, list) else (spec, 0.0)
    return float(E[name]) + float(off)


def xof(v, X):
    if isinstance(v, (int, float)): return float(v)
    x = X[v]
    return float(np.mean(x)) if isinstance(x, list) else float(x)


def hp(x, f, order=2): return signal.sosfiltfilt(signal.butter(order, f, 'highpass', fs=SR, output='sos'), x, axis=0)
def lp(x, f, order=2): return signal.sosfiltfilt(signal.butter(order, f, 'lowpass', fs=SR, output='sos'), x, axis=0)


def murmur(M):
    """Dex's own closed-mouth 'mm-hm' (round 4): synthesised by tools/murmur.py (source-filter, 190-260 Hz, a pitch the
    narrator never reaches), nothing taken from the narrator; read here from the file it writes"""
    y = sf.read(A(M['file']), always_2d=True)[0].mean(axis=1)
    return y / np.abs(y).max() * 0.5


def voice_chain(v, V):
    """high-pass, 3:1 compression on 1 ms block peaks, then a true-peak limiter at loudness + plr_db"""
    v = hp(v, V['hp'], 2)
    h = SR // 1000; nb = len(v) // h
    pk = 20 * np.log10(np.abs(v[:nb * h]).reshape(nb, h).max(axis=1) + 1e-9)
    voiced = pk > pk.max() - 40
    thr_c = np.percentile(pk[voiced], 95) - V['comp_below_p95_db']
    over = pk - thr_c; knee = 6.0
    gr = np.where(over <= -knee / 2, 0.0, np.where(over >= knee / 2, over * (1 - 1 / V['comp_ratio']),
                  (1 - 1 / V['comp_ratio']) * (over + knee / 2) ** 2 / (2 * knee)))
    aa = np.exp(-1 / (V['attack_s'] * 1000)); ar = np.exp(-1 / (V['release_s'] * 1000))
    s = 0.0; out = np.empty(nb)
    for i, g in enumerate(gr):
        s = aa * s + (1 - aa) * g if g > s else ar * s + (1 - ar) * g
        out[i] = s
    gain = undb(-np.interp(np.arange(len(v)), np.arange(nb) * h + h / 2, out))
    v = v * gain
    # de-esser: the sibilance band (above 4.5 kHz) pulled down where it stands out of the voice's own usual level
    D = V.get('deess')
    ds = {}
    if D:
        hf = hp(v, D['f'], 4)
        e = 10 * np.log10(uniform_filter1d(hf ** 2, int(0.005 * SR)) + 1e-14)
        sp = 10 * np.log10(uniform_filter1d(v ** 2, int(0.005 * SR)) + 1e-14) > 10 * np.log10(np.mean(v ** 2) + 1e-14) - 20
        thr = np.percentile(e[sp], D['pct'])
        red = np.clip((e - thr) * D['ratio'], 0, D['max_db'])
        red = uniform_filter1d(maximum_filter1d(red, int(0.004 * SR)), int(0.004 * SR))
        v = v - hf * (1 - undb(-red))
        ds = {'deess_max_db': round(float(red.max()), 1), 'deess_ms_over_3db': int((red > 3).sum() / SR * 1000)}
    st = np.stack([v, v], 1)
    L = lufs(st)
    g = tp_limiter_gain(st, L + V['plr_db'], release_s=0.06)
    v = v * g
    return v, {**ds, 'comp_threshold_dbfs': round(float(thr_c), 1), 'comp_max_gr_db': round(float(out.max()), 1),
               'limiter_max_db': round(float(-20 * np.log10(g.min())), 2)}


def bus_comp(x, ratio, below_p95, att, rel, plr):
    """stereo-linked compressor on 1 ms block peaks, then a true-peak limiter at loudness + plr (the bed's piano attacks)"""
    h = SR // 1000; nb = len(x) // h
    pk = 20 * np.log10(np.abs(x[:nb * h]).max(axis=1).reshape(nb, h).max(axis=1) + 1e-9)
    live = pk > pk.max() - 40
    thr = np.percentile(pk[live], 95) - below_p95
    over = pk - thr; knee = 6.0
    gr = np.where(over <= -knee / 2, 0.0, np.where(over >= knee / 2, over * (1 - 1 / ratio), (1 - 1 / ratio) * (over + knee / 2) ** 2 / (2 * knee)))
    aa = np.exp(-1 / (att * 1000)); ar = np.exp(-1 / (rel * 1000)); s = 0.0; out = np.empty(nb)
    for i, g in enumerate(gr):
        s = aa * s + (1 - aa) * g if g > s else ar * s + (1 - ar) * g
        out[i] = s
    x = x * undb(-np.interp(np.arange(len(x)), np.arange(nb) * h + h / 2, out))[:, None]
    g = tp_limiter_gain(x, lufs(x) + plr, release_s=0.08)
    return x * g[:, None], {'comp_max_gr_db': round(float(out.max()), 1), 'limiter_max_db': round(float(-20 * np.log10(g.min())), 2)}


def activity(spans, N, pre=0.35, post=0.50, merge=0.0):
    a = np.zeros(N, bool)
    for t0, t1 in spans:
        a[max(0, int((t0 - pre) * SR)):min(N, int((t1 + post) * SR))] = True
    return a


def smooth_db(target, att=0.45, rel=1.1):
    """smooth a dB curve on a 10 ms grid: falls ahead in `att` (the dips are already widened ahead), rises in `rel`"""
    h = SR // 100; nb = int(np.ceil(len(target) / h))
    t = np.pad(target, (0, nb * h - len(target)), mode='edge').reshape(nb, h).min(axis=1)
    out = np.empty(nb); s = t[0]
    ka, kr = np.exp(-1 / (att * 100 / 3)), np.exp(-1 / (rel * 100 / 3))
    for i, v in enumerate(t):
        s = ka * s + (1 - ka) * v if v < s else kr * s + (1 - kr) * v
        out[i] = s
    return np.interp(np.arange(len(target)), np.arange(nb) * h + h / 2, out)


def music_edit(take, pieces, E, N):
    out = np.zeros((N, 2)); log = []; marks = []
    m = take.mean(axis=1)
    for p in pieces:
        at = ev(p['at'], E)
        anc = onset(m, p['anchor_src'], 0.05) if p.get('snap') else p['anchor_src']
        off = at - anc                                   # take time + off = timeline time
        s0, s1 = p['src']
        t0 = max(0.0, s0 + off) if not p.get('snap') else at - 0.008
        t1 = min(N / SR, s1 + off)
        i0, i1 = int(round(t0 * SR)), int(round(t1 * SR))
        a0 = i0 - int(round(off * SR))
        seg = take[a0:a0 + (i1 - i0)].copy()
        if len(seg) < i1 - i0: seg = np.vstack([seg, np.zeros((i1 - i0 - len(seg), 2))])
        fi = int(0.006 * SR); seg[:fi] *= np.sqrt(ramp(fi))
        if p.get('fade_out'):
            f0, f1 = (ev(v, E) for v in p['fade_out']); k0, k1 = int(f0 * SR) - i0, int(f1 * SR) - i0
            if 0 <= k0 < len(seg):
                k1 = min(k1, len(seg)); seg[k0:k1] *= ramp(k1 - k0, False); seg[k1:] = 0
        out[i0:i1] += seg
        log.append(f"{t0:7.3f}-{t1:7.3f}  {p['name']}: T2 {t0 - off:.3f}-{t1 - off:.3f}, anchor T2 {anc:.3f} on {p['at']} = {at:.3f}"
                   + (f", fade {ev(p['fade_out'][0], E):.3f}-{ev(p['fade_out'][1], E):.3f} ({p['fade_out']})" if p.get('fade_out') else ''))
        marks.append({'piece': p['name'], 'timeline': [round(t0, 3), round(t1, 3)], 'T2': [round(t0 - off, 3), round(t1 - off, 3)],
                      'anchor_T2': round(float(anc), 4), 'anchor_at': round(at, 4), 'offset': round(off, 4)})
    return out, log, marks


def master(x):
    gain_db = TARGET - lufs(x); g = np.ones(len(x))
    for _ in range(12):
        pre = x * undb(gain_db); g = tp_limiter_gain(pre, CEIL); out = pre * g[:, None]
        L = lufs(out)
        if abs(L - TARGET) <= 0.02: break
        gain_db += TARGET - L
    return out, gain_db, g


# ------------------------------------------------------------------ one mix
def mix_one(kind, C, B, words, lines, take, sfx, vo_raw, vo_proc, V_info):
    P = C[kind]; E = B[P['events']]; X = B[P['x']]; W = P['width']
    N = int(round(P['duration'] * SR))
    xpan = lambda x: (float(x) / W * 2 - 1) * 0.3
    # ---- voice
    voice = np.zeros(N); spans = []; vo_meta = {}; wlist = []
    if not P.get('vo'):
        vo_meta = {'none': 'no narration: the gags, the murmur and the bed carry it'}
    elif 'line' in P['vo']:
        L = next(l for l in lines['lines'] if l['id'] == P['vo']['line'])
        wd = next(w for w in words if w['line'] == P['vo']['line'] and w['w'].lower().startswith(P['vo']['word']))
        off = ev(P['vo']['word_at'], E) - wd['t0']
        a0, a1 = int(L['t0'] * SR), int(L['t1'] * SR); i0 = int(round((L['t0'] + off) * SR))
        voice[i0:i0 + (a1 - a0)] = vo_proc[a0:a1]
        spans = [(w['t0'] + off, w['t1'] + off) for w in words if w['line'] == P['vo']['line']]
        vo_meta = {'line': L['id'], 'at': round(L['t0'] + off, 3), 'offset': round(off, 3), 'word': wd['w'], 'word_at': round(wd['t0'] + off, 3)}
        wlist = [{'w': w['w'], 't0': round(w['t0'] + off, 3), 't1': round(w['t1'] + off, 3)} for w in words if w['line'] == P['vo']['line']]
    else:
        n = min(N, len(vo_proc)); voice[:n] = vo_proc[:n]
        spans = [(w['t0'], w['t1']) for w in words]
        wlist = words
        vo_meta = {'file': P['vo']['file'], 'at': 0.0}
    voice2 = np.stack([voice, voice], 1)
    Lv = lufs(np.stack([vo_proc, vo_proc], 1))            # the narrator's own level: the reference for everything
    # ---- music
    music, mlog, marks = music_edit(take, P['music_pieces'], E, N)
    M = C['music']
    music, m_dyn = bus_comp(music, **M['dyn'])
    Lm = lufs(music)
    st = loud_curve(music, 3.0); live = st > -60
    ride = np.where(live, np.clip(M['ride'] * (Lm - st), -4, 4), 0.0)
    act = activity(spans, N)
    voiced_any = activity(spans, N, pre=0.0, post=0.0)
    target = np.full(N, Lv - M['under_voice_lu'] + M['gap_swell_db'])
    target[act] = Lv - M['under_voice_lu']
    gags = []
    if kind == 'sample':
        for l in lines['lines']:
            if 'pause_after' in l:
                g0, g1 = l['pause_after']['t0'], l['pause_after']['t1']; gags.append((g0, g1))
                target[int(g0 * SR):int(g1 * SR)] = Lv - M['under_voice_lu'] + M['gag_db']
    if not spans:                                         # no narration at all: the bed carries it
        target[:] = Lv - M['no_voice_lu']
    elif kind == 'short':                                 # no voice after the line: the bed carries the gags
        k = int((max(t1 for _, t1 in spans) + 1.2) * SR); target[k:] = Lv - M['no_voice_lu']
    gdb = smooth_db(target) - Lm + ride
    for dk in P.get('music_duck', []):                    # [event, depth dB, hold s, release s]: room for a hit
        t = ev(dk[0], E); a0, a1, a2 = int((t - 0.01) * SR), int((t + dk[2]) * SR), int((t + dk[2] + dk[3]) * SR)
        gdb[a0:a1] -= dk[1]; gdb[a1:a2] -= dk[1] * np.linspace(1, 0, a2 - a1)
    music = music * undb(gdb)[:, None]
    # ---- bed (room floor)
    bx = sf.read(A(sfx[C['bed']['sound']]['file']), always_2d=True)[0]
    bed = np.zeros((N, 2)); bed[:, 0] = np.resize(bx[:, 0], N); bed[:, 1] = np.resize(bx[:, -1], N)
    bed *= undb(Lv + C['bed']['rel_lu'] - lufs(bed))
    # ---- effects
    vpk = np.abs(vo_proc).max()
    gov = {}                                              # per-cue trims from the limiter governor (dB)
    for _pass in range(4):
      fx = np.zeros((N, 2)); rows = []; placed = []; pci = []
      for ci, c in enumerate(sorted(P['cues'], key=lambda c: ev(c['at'], E))):
          src = A(sfx[c['sound']]['file']) if c['sound'] in sfx else A('audio', 'sfx', c['sound'] + '.flac')
          x = MURMUR if c['sound'] == 'murmur' else sf.read(src, always_2d=True)[0].mean(axis=1)
          if c.get('lp'): x = lp(x, c['lp'])
          if c.get('shelf'): x = x + (undb(c['shelf'][1]) - 1) * hp(x, c['shelf'][0])
          hpf = c.get('hp', C.get('hp_default'))
          if hpf: x = hp(x, hpf)
          if c.get('dur'):
              n = int(c['dur'] * SR); x = x[:n].copy(); f = min(int(0.03 * SR), n // 4); x[-f:] *= np.sin(np.linspace(np.pi / 2, 0, f)) ** 2
          t = ev(c['at'], E)
          off = {'peak': peak_time(x), 'start': 0.0, 'end': end_time(x)}[c.get('align', 'peak')]
          t0 = t - off; i0 = int(round(t0 * SR))
          if i0 < 0:
              x = x[-i0:].copy(); i0 = 0
          x = x[:N - i0]
          if not len(x): continue
          rel = C['classes'][c['class']] + c.get('trim_db', 0.0)
          lc = loud_curve(x, 0.1); kmax = int(np.argmax(lc)); tl = (i0 + kmax) / SR
          on_word = bool(voiced_any[max(0, int((tl - 0.1) * SR)):min(N, int((tl + 0.1) * SR))].any())
          if on_word: rel += C['over_words_db']
          g_db = Lv + rel - float(lc.max()) - gov.get(ci, 0.0)
          cap = db(vpk) + (c.get('peak_over', -1.0))
          pk_fx = db(np.abs(x).max()) + g_db; capped = pk_fx > cap
          if capped: g_db -= pk_fx - cap
          xs = c.get('x', W / 2)
          if isinstance(xs, list):
              pp = np.linspace(xpan(xof(xs[0], X)), xpan(xof(xs[1], X)), len(x)); th = (np.clip(pp, -0.3, 0.3) + 1) * np.pi / 4
              y = np.stack([x * np.cos(th), x * np.sin(th)], axis=1) * np.sqrt(2) * undb(g_db)
          else:
              y = pan(x * undb(g_db), xpan(xof(xs, X)))
          fx[i0:i0 + len(y)] += y; placed.append((i0, y)); pci.append(ci)
          rows.append({'sound': c['sound'], 'at': c['at'], 't': round(t, 4), 'frame': int(np.floor(t * FPS + 0.01)), 'start': round(t0, 4),
                       'class': c['class'], 'rel_db': rel, 'on_word': on_word, 'gain_db': round(float(g_db), 1), 'peak_capped': bool(capped),
                       'x': xs, 'governor_db': round(gov.get(ci, 0.0), 2), 'why': c.get('why', '')})
      out, gain_db, g = master(voice2 + music + fx + bed)
      gr = -20 * np.log10(g); worst = 0.0
      for ci, (i0, y) in zip(pci, placed):                  # an effect that drives the limiter past LIM_FX dB gives way
          k = i0 + int(np.argmax(np.abs(y).max(axis=1)))
          d = float(gr[max(0, k - 480):k + 480].max())
          if d > LIM_FX and float(np.abs(y[max(0, k - i0 - 240):k - i0 + 240]).max()) * undb(gain_db) > 0.3 * undb(CEIL):
              gov[ci] = gov.get(ci, 0.0) + (d - LIM_FX + 0.2); worst = max(worst, d)
      if worst == 0.0: break
    S = {k: v * undb(gain_db) * g[:, None] for k, v in (('vo', voice2), ('music', music), ('fx', fx), ('bed', bed))}
    # ---- measure
    vc = loud_curve(S['vo'], 0.4); mc = loud_curve(S['music'], 0.4)
    sp = voiced_any & (vc > -50)
    under = (vc - mc)[sp & (mc > -70)]
    for r, (i0, y) in zip(rows, placed):
        n = len(y); ym = y * undb(gain_db) * g[i0:i0 + n][:, None]
        lc = loud_curve(ym, 0.1); k = int(np.argmax(lc)); i = i0 + k
        w0, w1 = max(0, i - int(0.3 * SR)), min(N, i + int(0.3 * SR))
        r['fx_loud_db'] = round(float(lc.max()), 1); r['fx_bright_db'] = round(float(bright_curve(ym).max()), 1)
        ref = max(float(vc[w0:w1].max()), float(mc[w0:w1].max()))
        r['over_voice_or_music_db'] = round(float(lc.max() - ref), 1) if ref > -60 else None
        r['attack_s'] = round(onset(S['fx'].mean(axis=1), r['t'] if r['sound'] not in ('suck',) else r['t'] - 0.15, 0.06), 4)
    mixb = bright_curve(out); ib = int(np.argmax(mixb))
    pop_t = ev('pop', E)
    gr = -20 * np.log10(g); lim = []
    for i in np.argsort(gr)[::-1]:
        if gr[i] < 0.5 or len(lim) >= 8: break
        if all(abs(i / SR - l['t']) > 0.08 for l in lim):
            lim.append({'t': round(i / SR, 3), 'db': round(float(gr[i]), 2),
                        'what': max(S, key=lambda k: float(np.abs(S[k][max(0, i - 240):i + 240]).max()) / max(float(g[i]), 1e-9))})
    tp = db(true_peaks(out).max())
    rep = {'duration_s': N / SR, 'samples': N, 'integrated_lufs': round(lufs(out), 2), 'true_peak_dbtp': round(tp, 2),
           'master_gain_db': round(float(gain_db), 2), 'limiter_max_db': round(float(gr.max()), 2),
           'limiter_over_1db_ms': int((gr > 1.0).sum() / SR * 1000), 'limiter_deepest': lim,
           'stems_lufs': {k: round(lufs(v), 2) for k, v in S.items()},
           'voice_over_music_lu_while_speaking': {'median': round(float(np.median(under)), 1), 'p10': round(float(np.percentile(under, 10)), 1),
                                                  'p90': round(float(np.percentile(under, 90)), 1)} if len(under) else None,
           'brightest_100ms_at_s': round(ib / SR, 3), 'brightest_db': round(float(mixb[ib]), 1),
           'pop_bright_db': round(float(mixb[max(0, int((pop_t - 0.15) * SR)):int((pop_t + 0.15) * SR)].max()), 1), 'pop_at_s': pop_t, 'pop_is_brightest_moment': bool(abs(ib / SR - pop_t) < 0.15),
           'pop_is_brightest_effect': max(rows, key=lambda r: r['fx_bright_db'])['sound'] == 'big_pop',
           'mono_lufs': round(lufs(np.repeat(out.mean(axis=1, keepdims=True), 2, 1)), 2),
           'lr_correlation': round(float(np.corrcoef(out[:, 0], out[:, 1])[0, 1]), 3),
           'voice': {**vo_meta, **V_info}, 'music_dyn': m_dyn, 'music_edit': mlog, 'music_pieces': marks, 'gag_windows': gags, 'cues': rows}
    # the band's attacks where they matter
    mm = S['music'].mean(axis=1); band = {}
    for p in marks:
        band[p['piece'] + ' (anchor)'] = round(float(onset(mm, p['anchor_at'], 0.04)), 4) if p['anchor_at'] > 0.1 else p['anchor_at']
    if kind == 'sample':
        fc = marks[-1]['offset'] + 60.082
        band['final chord'] = round(float(onset(mm, fc, 0.05)), 4)
        here = next(w for w in words if w['w'].lower().startswith('here') and w['line'] == 'B08')
        band['"here." onset'] = here['t0']; band['dessertSlide'] = ev('dessertSlide', E)
    else:
        band['final chord'] = round(float(onset(mm, marks[-1]['offset'] + 60.082, 0.05)), 4)
    rep['band'] = band
    return out, S, rep, wlist


def mux(video, wav):
    """in place: the video stream copied, this mix as AAC 256k (any earlier audio replaced)"""
    tmp = video[:-4] + '.mux_tmp.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', video, '-i', wav, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, video)


MURMUR = None


def main():
    global MURMUR
    a = sys.argv[1:]
    C = json.load(open(A('audio', 'brain_cues.json')))
    B = json.load(open(A('audio', 'brain_beats.json')))
    words = json.load(open(A('audio', 'vo', 'words.json')))
    lines = json.load(open(A('audio', 'vo', 'lines.json')))
    sfx = json.load(open(A('audio', 'sfx', 'plan.json')))
    take = load(A('audio', 'score', C['music']['take'] + '.mp3'))
    MURMUR = murmur(C['murmur'])
    kinds = [k for k in ('sample', 'short') if '--only' not in a or a[a.index('--only') + 1] == k]
    vo_raw = load(A('audio', 'vo', 'vo.wav'), 1)[:, 0]
    vo_proc, V_info = voice_chain(vo_raw, C['voice'])
    st = np.stack([vo_proc, vo_proc], 1)
    V_info.update({'lufs_after_chain': round(lufs(st), 2), 'plr_after_chain_db': round(db(true_peaks(st).max()) - lufs(st), 1)})
    old = json.load(open(A('audio', 'brain_mix_report.json'))) if os.path.exists(A('audio', 'brain_mix_report.json')) else {}
    report = {'about': 'tools/brain_mix.py; plan audio/brain_cues.json; clocks audio/brain_beats.json (' + B['page'] + ')',
              'bed_choice': C['music']['why']}
    for k in ('sample', 'short'):                         # --only: the other mix and its report stay as they were
        if k not in kinds and k in old: report[k] = old[k]
    os.makedirs(A('audio', 'stems'), exist_ok=True)
    outs = {}
    for kind, name in (('sample', 'brain_mix'), ('short', 'short_mix')):
        if kind not in kinds: continue
        out, S, rep, wl = mix_one(kind, C, B, words, lines, take, sfx, vo_raw, vo_proc, V_info)
        p = A('audio', name + '.wav'); sf.write(p, out, SR, subtype='PCM_24')
        pre = 'brain' if kind == 'sample' else 'short'
        for k, v in S.items(): sf.write(A('audio', 'stems', f'{pre}_{k}.flac'), v, SR, subtype='PCM_24')
        rep['file'] = os.path.relpath(p, ROOT); rep['ffmpeg_ebur128'] = ebur128(p)
        report[kind] = rep; outs[kind] = p
        print(f"== {kind}: {rep['integrated_lufs']} LUFS, {rep['true_peak_dbtp']} dBTP, limiter {rep['limiter_max_db']} dB "
              f"({rep['limiter_over_1db_ms']} ms over 1 dB); ffmpeg {rep['ffmpeg_ebur128']}; stems {rep['stems_lufs']}")
        print('   limiter deepest', [(l['t'], l['db'], l['what']) for l in rep['limiter_deepest']])
        print('   voice over music while speaking', rep['voice_over_music_lu_while_speaking'], '| brightest', rep['brightest_100ms_at_s'], rep['brightest_db'], 'pop bright', rep['pop_bright_db'],
              'pop', rep['pop_at_s'], rep['pop_is_brightest_moment'], rep['pop_is_brightest_effect'], '| mono', rep['mono_lufs'], 'corr', rep['lr_correlation'])
        print('  ', '\n   '.join(rep['music_edit'])); print('   band', rep['band'])
        for r in rep['cues']:
            print(f"   {r['t']:7.3f} f{r['frame']:5d} {r['sound']:10s} {r['class']:7s} rel {r['rel_db']:6.1f}{' word' if r['on_word'] else '     '} gain {r['gain_db']:6.1f}"
                  f"{' capped' if r['peak_capped'] else '       '} heard {r['fx_loud_db']:6.1f} ({r['over_voice_or_music_db']} vs voice/music)  attack {r['attack_s']:.3f}")
    print('voice chain', V_info)
    json.dump(report, open(A('audio', 'brain_mix_report.json'), 'w'), indent=1, default=float)
    if '--mux' in a:
        for v in ('out/brain_sample_bright.mp4', 'out/brain_sample_editorial.mp4'):
            if 'sample' in outs: mux(A(v), outs['sample']); print('mux', v)
        for v in ('out/brain_short_bright.mp4', 'out/brain_short_editorial.mp4'):
            if 'short' in outs and os.path.exists(A(v)): mux(A(v), outs['short']); print('mux', v)


if __name__ == '__main__':
    main()
