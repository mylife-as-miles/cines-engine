#!/usr/bin/env python3
"""Mix the whole of Brain Dose Ep01: acts 1-5 on the picture's clock, to -14 LUFS and at most -2.0 dBTP on the AAC.

  /home/user/leonxlnx/earshot/.venv/bin/python tools/mix_ep01_full.py [--mux] [--fast]
      -> audio/ep01_full_mix.wav (48 kHz stereo 24-bit; gitignored), audio/ep01_full_mix.flac (the master, for git),
         audio/stems/ep01_full_{vo,music,fx,bed}.flac (after the master: they sum to the mix), audio/mix_report_ep01.json;
         with --mux, out/ep01_full.mp4 from Look's out/ep01_full_picture.mp4 (video stream copied, AAC 256k)
      --fast: one governor pass and no AAC loop (a quick listen while the plan is written; never a delivery)

The clock is design/acts.json and the acts' locked cue sheets, design/cues_act1-5.json (Look, Look B): act 1's ids are
the pilot's, acts 2-5's carry their prefix (a2. ... a5.). An event can also be a word: "w:P10_1:ten" is the start of the
first word of line P10_1 that begins "ten" (":end" for its end), from audio/vo/words.json.

Act 1 is the pilot's own plan, audio/mix_plan.json, as it stands (its cues, music pieces, beds and reverb); its "cut.black"
and "end" become the act's cut into section 3 and act1_tail_s after it (the plan's `pilot`). Acts 2-5 are
audio/mix_plan_ep01.json. Everything else is the pilot mixer's (tools/mix_ep01.py and pop-test's brain_mix/build_mix):
the voice chain, the effect classes against the voice, the limiter governor, the music bus and its ride under the
voice, the true-peak master and the AAC loop. Added here:
- music pieces are placed one by one and may carry their own lp / hp / verb (a distant or a hall version of a take),
  fade_in [from, to], fade_out [from, to], gain_db, and cut_at (an event, or "attack:NAME" for a cue's marked attack);
- music `duck`: [event, before_s, after_s, depth_db, why] dips the music around a sound that must read (the bells);
- music `hold`: [from, to, dB, why] keeps the under-voice level (no swell in the pause), or sets another;
- effect cues may `repeat` ({n, every, sounds, step_db, alt_db, pan_step}), `mark` their attack for a dead cut, and
  `skip_s` a long run-up in the sound (the laundry's heap lands 2.4 s into its file);
- align "main" puts the sound's main transient (the attack of its loudest 10 ms) on the cue, for a sound whose quieter
  run-up should play before the frame (the cork's twist before the pop); every cue's report row carries main_s /
  main_frame beside attack_s / attack_frame;
- the plan's `clock_checked` {act: why} turns a sheet's vo-length note into a checked note (a sheet synced to an older
  vo.wav whose words in that act did not move); anything else stale is printed and reported as STALE CLOCK.
- beds take fade_in_s / fade_out_s, lp, and cut_at like the music.
"""
import json, os, re, subprocess, sys, unicodedata
import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__)); EP01 = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import mix_ep01 as m1                                   # noqa: E402  (the pilot mixer: helpers and constants)
from mix_ep01 import bx, SR, lufs, loud_curve, load, ebur128, onset, ramp, pan, peak_time, end_time, undb, db, attack, loop, reverb_ir, unmasked  # noqa: E402
import build_mix                                        # noqa: E402

A = lambda *p: os.path.join(EP01, *p)
FPS = 24
LIM_FX = m1.LIM_FX
AAC_MAX = m1.AAC_MAX
WAV_CEIL = m1.WAV_CEIL

_tp = build_mix.true_peaks


def true_peaks(x, pad=256, block=SR * 20):
    """build_mix.true_peaks in 20 s blocks (each padded with its neighbours' samples): the same numbers in a fraction of
    the memory on a 7.7-minute stereo mix"""
    if len(x) <= 2 * block: return _tp(x, pad)
    out = np.empty(len(x))
    for a in range(0, len(x), block):
        b = min(len(x), a + block); a0, b0 = max(0, a - pad), min(len(x), b + pad)
        out[a:b] = _tp(x[a0:b0], pad)[a - a0:a - a0 + b - a]
    return out


build_mix.true_peaks = true_peaks                       # the limiter (build_mix.tp_limiter_gain) calls it by name


def main_attack(x, pre=0.06):
    """the attack of a sound's loudest 10 ms: its main transient after any quieter run-up (the cork's twist before
    the pop); align "main" puts this on the cue, where align "onset" puts the first attack within 12 dB of the peak"""
    p = peak_time(x); a = max(0, int((p - pre) * SR)); b = min(len(x), int((p + 0.01) * SR))
    return a / SR + attack(x[a:b])


def plain(s): return ''.join(c for c in unicodedata.normalize('NFKD', s.lower()) if c.isalnum() or c in "'-")


class Clock(dict):
    """event -> seconds; "w:LINE:word[:end]" resolves on demand from words.json"""
    def __init__(self, words): super().__init__(); self.words = words

    def __missing__(self, k):
        if isinstance(k, str) and k.startswith('w:'):
            _, line, w, *edge = k.split(':')
            x = next(x for x in self.words if x['line'] == line and plain(x['w']).startswith(w))
            return float(x['t1'] if edge and edge[0] == 'end' else x['t0'])
        raise KeyError(k)


def ev(spec, E):
    if isinstance(spec, (int, float)): return float(spec)
    name, off = (spec[0], spec[1]) if isinstance(spec, list) else (spec, 0.0)
    return float(E[name]) + float(off)


def clock(words):
    acts = json.load(open(A('design', 'acts.json')))
    E = Clock(words); sheets = []; stale = []
    vo_s = round(sf.info(A('audio', 'vo', 'vo.wav')).duration, 2)
    for a in acts['acts']:
        K = json.load(open(A('design', f"cues_act{a['act']}.json")))
        sheets.append({'act': a['act'], 'f0': K.get('f0'), 'f1': K.get('f1'), 'vo': K.get('vo'), 'provisional': K.get('provisional')})
        if (K.get('f0'), K.get('f1')) != (a['f0'], a['f1']): stale.append(f"act {a['act']}: sheet frames {K.get('f0')}-{K.get('f1')}, acts.json {a['f0']}-{a['f1']}")
        m = re.search(r'([\d.]+) s\)', K.get('vo', ''))
        if a['act'] > 1 and m and abs(float(m.group(1)) - vo_s) > 0.01: stale.append(f"act {a['act']}: synced to a {m.group(1)} s vo.wav, this one is {vo_s} s")
        for c in K['cues']: E[c['id']] = c['frame'] / FPS if 'frame' in c else float(c['t'])
        if a['act'] == 1:
            for c in K['cuts']: E.setdefault('cut.' + c['shot'], c['frame'] / FPS)
    E['end'] = acts['acts'][-1]['f1'] / FPS
    return E, acts, sheets, stale


def pilot_part(P, C):
    """the pilot's plan for act 1, its 'cut.black' and 'end' renamed to the act's cut and the E2 chord's fade into act 2"""
    def ren(v):
        if isinstance(v, str): return {'cut.black': 'act1.cut', 'end': 'act1.tail'}.get(v, v)
        if isinstance(v, list): return [ren(x) for x in v]
        if isinstance(v, dict): return {k: ren(x) for k, x in v.items()}
        return v
    P = ren(P)
    cues = P['cues']
    for c in cues:
        if c['sound'] == 'switch': c['mark'] = 'switch'
    for p in P['music']['pieces']:
        if p.get('cut') == 'dead': p['cut_at'] = 'attack:switch'
        p.update(C['pilot'].get('pieces', {}).get(p['name'], {}))
    for b in P['beds']:
        if b.get('cut') == 'dead': b['cut_at'] = 'attack:switch'
    return P


def expand(cues):
    out = []
    for c in cues:
        r = c.get('repeat')
        if not r: out.append(c); continue
        base = c['at'] if isinstance(c['at'], list) else ([c['at'], 0.0] if isinstance(c['at'], str) else ['_zero', c['at']])
        snds = r.get('sounds', [c['sound']])
        for k in range(r['n']):
            d = {kk: v for kk, v in c.items() if kk != 'repeat'}
            d['sound'] = snds[k % len(snds)]; d['at'] = [base[0], base[1] + k * r['every']]
            d['trim_db'] = c.get('trim_db', 0.0) + r.get('step_db', 0.0) * k + (r.get('alt_db', 0.0) if k % 2 else 0.0)
            if 'pan_step' in r: d['pan'] = float(np.clip(c.get('pan', 0.0) + r['pan_step'] * k, -0.3, 0.3))
            d['why'] = (c.get('why', '') + f' ({k + 1} of {r["n"]})').strip()
            out.append(d)
    return out


def cut_time(spec, E):
    if isinstance(spec, str) and spec.startswith('attack:'): return E['_attack_' + spec[7:]] + 0.002
    return ev(spec, E)


def filt(y, p, irs):
    if p.get('hp'): y = bx.hp(y, p['hp'])
    if p.get('lp'): y = bx.lp(y, p['lp'])
    if p.get('verb'):
        ir = irs[p['verb'][0]]; dry = undb(p['verb'][2]) if len(p['verb']) > 2 else 1.0
        wet = np.stack([signal.fftconvolve(y.mean(axis=1), ir[:, k]) for k in (0, 1)], 1)
        wet *= undb(p['verb'][1]) * np.sqrt((y ** 2).sum() / ((wet ** 2).sum() + 1e-20))
        y = np.vstack([y * dry, np.zeros((len(wet) - len(y), 2))]) + wet
    return y


# ------------------------------------------------------------------ the music, piece by piece
def place_piece(p, tk, E, N, marks):
    """tools/mix_ep01.py's place_music for one piece (splice_to, snap, the 8 ms lead-in, cut dead, fade_out), plus
    fade_in [from, to], gain_db and cut_at; returns (i0, seg, log line)"""
    m = tk.mean(axis=1); s0, s1 = p['src']
    if 'splice_to' in p:
        q = marks[p['splice_to']]
        end_att = float(onset(m, s1, 0.05)); off = q['start_attack_tl'] - end_att
        t0 = max(0.0, s0 + off); t1 = end_att + off - 0.005; anc = s0; at = s0 + off
    else:
        anc = float(onset(m, p['anchor_src'], 0.05)) if p.get('snap') else p['anchor_src']
        at = ev(p['at'], E); off = at - anc
        t0 = max(0.0, s0 + off); t1 = min(N / SR, s1 + off)
    i0, i1 = int(round(t0 * SR)), int(round(t1 * SR))
    a0 = i0 - int(round(off * SR))
    seg = tk[max(0, a0):max(0, a0) + (i1 - i0)].copy()
    if len(seg) < i1 - i0: seg = np.vstack([seg, np.zeros((i1 - i0 - len(seg), 2))])
    start_att = float(onset(m, s0, 0.05)) + off if (s0 > 0.5 and not p.get('fade_in_s')) else None
    if start_att is not None:
        k = int(round((start_att - 0.008) * SR)) - i0
        if k > 0: seg[:k] = 0
        f = int(0.006 * SR); seg[max(0, k):max(0, k) + f] *= np.sqrt(ramp(f))
    else:
        f = int(p.get('fade_in_s', 0.006) * SR); seg[:f] *= np.sqrt(ramp(f))
    if p.get('fade_in'):
        f0, f1 = (ev(v, E) for v in p['fade_in']); k0, k1 = int(f0 * SR) - i0, int(f1 * SR) - i0
        seg[:max(0, k0)] = 0
        if k1 > max(0, k0): seg[max(0, k0):k1] *= (np.sin(np.linspace(0, np.pi / 2, k1 - max(0, k0))) ** 2)[:, None]
    if 'splice_to' in p:
        f = int(0.020 * SR); seg[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None] ** 2
    tc = None
    if p.get('cut') == 'dead':
        tc = cut_time(p['cut_at'], E); k = int(round(tc * SR)) - i0; f = int(0.003 * SR)
        seg[k:k + f] *= ramp(f, False); seg[k + f:] = 0; seg = seg[:k + f]; t1 = tc + 0.003
    if p.get('fade_out'):
        f0, f1 = (ev(v, E) for v in p['fade_out']); k0, k1 = int(f0 * SR) - i0, int(f1 * SR) - i0
        if 0 <= k0 < len(seg):
            k1 = min(k1, len(seg)); seg[k0:k1] *= (np.cos(np.linspace(0, np.pi / 2, k1 - k0)) ** 2)[:, None]; seg = seg[:k1]
            t1 = min(t1, f1)
    if p.get('gain_db'): seg = seg * undb(p['gain_db'])
    marks[p['name']] = {'take': p['take'], 'timeline': [round(t0, 3), round(t1, 3)], 'take_span': [round(t0 - off, 3), round(t1 - off, 3)],
                        'offset': round(off, 4), 'anchor_take': round(anc, 4), 'anchor_at': round(at, 4),
                        'start_attack_tl': start_att if start_att is not None else at}
    line = (f"{t0:7.3f}-{t1:7.3f}  {p['name']}: {p['take']} {t0 - off:.3f}-{t1 - off:.3f} (offset {off:+.3f})"
            + (f", spliced onto {p['splice_to']}" if 'splice_to' in p else '') + (f", cut dead at {tc:.3f}" if tc is not None else '')
            + (f", fade {p['fade_out']}" if p.get('fade_out') else '') + (f", lp {p['lp']}" if p.get('lp') else '')
            + (f", verb {p['verb']}" if p.get('verb') else ''))
    return i0, seg, line


def music_track(pieces, E, N, irs):
    takes = {}
    out = np.zeros((N, 2)); log = []; marks = {}
    for p in sorted(pieces, key=lambda p: 'splice_to' in p):
        if p['take'] not in takes: takes[p['take']] = load(A('audio', 'score', p['take'] + '.mp3'))
        i0, seg, line = place_piece(p, takes[p['take']], E, N, marks)
        seg = filt(seg, p, irs)[:N - i0]
        out[i0:i0 + len(seg)] += seg; log.append(line)
    log.sort()
    return out, log, marks


# ------------------------------------------------------------------ the mix
def main():
    a = sys.argv[1:]; fast = '--fast' in a
    bx.CEIL = WAV_CEIL
    C = json.load(open(A('audio', 'mix_plan_ep01.json')))
    words = json.load(open(A('audio', 'vo', 'words.json')))
    E, acts, sheets, stale = clock(words)
    E['_zero'] = 0.0
    act1 = acts['acts'][0]; E['act1.cut'] = act1['f1'] / FPS; E['act1.tail'] = E['act1.cut'] + C['pilot']['act1_tail_s']
    P = pilot_part(json.load(open(A('audio', 'mix_plan.json'))), C)
    N = int(round(acts['acts'][-1]['f1'] / FPS * SR))
    print(f"picture {acts['acts'][-1]['f1']} frames = {N / SR:.4f} s; vo.wav", round(sf.info(A('audio', 'vo', 'vo.wav')).duration, 4), 's', flush=True)
    ok = {int(k): v for k, v in C.get('clock_checked', {}).items()}
    checked = [f"{s} -- checked: {ok[int(s.split(':')[0].split()[1])]}" for s in stale if int(s.split(':')[0].split()[1]) in ok]
    stale = [s for s in stale if int(s.split(':')[0].split()[1]) not in ok]
    for s in checked: print('  clock note:', s, flush=True)
    for s in stale: print('  STALE CLOCK:', s, flush=True)
    # ---- voice
    vo_raw = load(A('audio', 'vo', 'vo.wav'), 1)[:, 0]
    vo_proc, V_info = bx.voice_chain(vo_raw, C['voice'])
    Lv = lufs(np.stack([vo_proc, vo_proc], 1)); vpk = np.abs(vo_proc).max()
    V_info.update({'lufs_after_chain': round(Lv, 2)})
    voice = np.zeros(N); n = min(N, len(vo_proc)); voice[:n] = vo_proc[:n]
    tail = vo_raw[N:] if len(vo_raw) > N else np.zeros(0)
    V_info['cut_from_vo_tail_peak_dbfs'] = round(db(np.abs(tail).max() + 1e-12), 1) if len(tail) else None
    del vo_raw
    spans = [(w['t0'], w['t1']) for w in words]
    voiced = bx.activity(spans, N, pre=0.0, post=0.0)
    # ---- effects
    sfx = {}
    def snd(name):
        if name not in sfx: sfx[name] = sf.read(A('audio', 'sfx', name + '.flac'), always_2d=True)[0].mean(axis=1)
        return sfx[name]
    R = dict(P['reverb']); R.update(C['reverb'])
    irs = {k: reverb_ir(r, i + 3) for i, (k, r) in enumerate(R.items())}
    W = lambda c: max(0, int(np.floor(ev(c['at'], E) * FPS + 1e-6)))
    cues = sorted(expand(P['cues']) + expand(C['cues']), key=lambda c: ev(c['at'], E))
    classes = dict(P['classes']); classes.update(C['classes'])
    gov = {}
    for _pass in range(1 if fast else 4):
        fx = np.zeros((N, 2)); rows = []; placed = []
        for ci, c in enumerate(cues):
            x = snd(c['sound']).copy()
            if c.get('skip_s'):                    # drop a long run-up (the sound's own lead-in before its event), 5 ms in
                x = x[int(c['skip_s'] * SR):].copy(); f = int(0.005 * SR); x[:f] *= np.sin(np.linspace(0, np.pi / 2, f)) ** 2
            if c.get('rate'):
                from fractions import Fraction
                fr = Fraction(1 / c['rate']).limit_denominator(16); x = signal.resample_poly(x, fr.numerator, fr.denominator)
            if c.get('lp'): x = bx.lp(x, c['lp'])
            hpf = c.get('hp', C.get('hp_default'))
            if hpf: x = bx.hp(x, hpf)
            t = ev(c['at'], E) + c.get('delay_s', 0.0)
            al = c.get('align', 'peak')
            off = {'peak': peak_time(x), 'start': 0.0, 'end': end_time(x), 'onset': attack(x), 'main': main_attack(x)}[al]
            t0 = t - off; i0 = int(round(t0 * SR))
            if i0 < 0: x = x[-i0:].copy(); i0 = 0
            if c.get('until'):
                n = max(1, int(round((ev(c['until'], E) - i0 / SR) * SR))); x = x[:n].copy(); f = min(int(0.015 * SR), n)
                x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
            if c.get('dur'):
                n = int(c['dur'] * SR); x = x[:n].copy(); f = min(int(0.03 * SR), n // 4); x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
            x = x[:N - i0]
            if not len(x): continue
            rel = classes[c['class']] + c.get('trim_db', 0.0)
            lc = loud_curve(x, 0.1); kmax = int(np.argmax(lc)); tl = (i0 + kmax) / SR
            on_word = bool(voiced[max(0, int((tl - 0.1) * SR)):min(N, int((tl + 0.1) * SR))].any()) if 'word' not in c else bool(c['word'])
            if on_word: rel += C['over_words_db']
            g_db = Lv + rel - float(lc.max()) - gov.get(ci, 0.0)
            cap = db(vpk) + c.get('peak_over', -1.0)
            pk_fx = db(np.abs(x).max()) + g_db; capped = pk_fx > cap
            if capped: g_db -= pk_fx - cap
            pp = c.get('pan', 0.0)
            if isinstance(pp, list):
                th = (np.clip(np.linspace(pp[0], pp[1], len(x)), -0.3, 0.3) + 1) * np.pi / 4
                y = np.stack([x * np.cos(th), x * np.sin(th)], axis=1) * np.sqrt(2) * undb(g_db)
            else:
                y = pan(x * undb(g_db), pp)
            if c.get('verb'):
                ir = irs[c['verb'][0]]
                wet = np.stack([signal.fftconvolve(y.mean(axis=1), ir[:, k]) for k in (0, 1)], 1)
                wet *= undb(c['verb'][1]) * np.sqrt((y ** 2).sum() / ((wet ** 2).sum() + 1e-20))
                y = np.vstack([y, np.zeros((len(wet) - len(y), 2))]) + wet
                y = y[:N - i0]
            fx[i0:i0 + len(y)] += y; placed.append((ci, i0, y))
            rows.append({'sound': c['sound'], 'at': c['at'], 't': round(t, 4), 'frame': W(c), 'start': round(t0, 4), 'align': al,
                         'class': c['class'], 'rel_db': rel, 'on_word': on_word, 'gain_db': round(float(g_db), 1), 'peak_capped': bool(capped),
                         'pan': pp, 'verb': c.get('verb'), 'governor_db': round(gov.get(ci, 0.0), 2), 'why': c.get('why', '')})
            if c.get('mark'): E['_attack_' + c['mark']] = t0 + attack(x)
        # ---- music
        M = C['music']
        music, mlog, marks = music_track(P['music']['pieces'] + M['pieces'], E, N, irs)
        music, m_dyn = bx.bus_comp(music, **M['dyn'])
        Lm = lufs(music)
        stc = loud_curve(music, 3.0); live = stc > -60
        ride = np.where(live, np.clip(M['ride'] * (Lm - stc), -4, 4), 0.0)
        act = bx.activity(spans, N)
        target = np.full(N, Lv - M['under_voice_lu'] + M['gap_swell_db'])
        target[act] = Lv - M['under_voice_lu']
        for h0, h1, d, _why in P['music'].get('hold', []) + M.get('hold', []):
            target[int(ev(h0, E) * SR):int(ev(h1, E) * SR)] = Lv - M['under_voice_lu'] + d
        gdb = bx.smooth_db(target) - Lm + ride
        for p in P['music']['pieces'] + M['pieces']:
            if p.get('trim_db'):
                k0, k1 = (int(v * SR) for v in marks[p['name']]['timeline']); gdb[k0:k1 + int(0.05 * SR)] += p['trim_db']
        ducks = []
        for at, pre, post, depth, _why in M.get('duck', []):
            t = ev(at, E); k0, k1 = int((t - pre) * SR), int((t + post) * SR); r = int(0.06 * SR)
            env = np.zeros(N); env[k0:k1] = 1.0
            env[k0 - r:k0] = np.linspace(0, 1, r); env[k1:k1 + r] = np.linspace(1, 0, r)
            gdb -= depth * env; ducks.append([round(t, 3), round(t - pre, 3), round(t + post, 3), depth])
        music = music * undb(gdb)[:, None]
        # ---- beds
        bed = np.zeros((N, 2)); bedlog = []
        for b in P['beds'] + C['beds']:
            x = snd(b['sound']); i0 = int(round(ev(b['from'], E) * SR))
            i1 = int(round((cut_time(b['cut_at'], E) if b.get('cut') == 'dead' else ev(b['to'], E)) * SR))
            L = loop(x, i1 - i0); Rr = loop(x, i1 - i0, start=len(x) // 2)
            y = np.stack([L, Rr], 1)
            if b.get('lp'): y = bx.lp(y, b['lp'])
            if b.get('hp'): y = bx.hp(y, b['hp'])
            y *= undb(Lv + b['rel_lu'] - lufs(y))
            if b.get('cut') == 'dead': f = int(0.003 * SR); y[-f:] *= ramp(f, False)
            else:
                f = int(b.get('fade_out_s', 0.010) * SR); y[-f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
            if b.get('fade_in_to'):
                k = int(round((ev(b['fade_in_to'], E) - ev(b['from'], E)) * SR)); y[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None] ** 2
            else:
                f = int(b.get('fade_in_s', 0.25) * SR); y[:f] *= np.sin(np.linspace(0, np.pi / 2, f))[:, None] ** 2
            bed[i0:i1] += y
            bedlog.append(f"{i0 / SR:7.3f}-{i1 / SR:7.3f}  {b['sound']} at {b['rel_lu']} LU against the voice" + (', cut dead' if b.get('cut') == 'dead' else ''))
        voice2 = np.stack([voice, voice], 1)
        if fast: break
        out, gain_db, g = bx.master(voice2 + music + fx + bed); del out
        gr = -20 * np.log10(g); worst = 0.0
        for ci, i0, y in placed:
            k = i0 + int(np.argmax(np.abs(y).max(axis=1)))
            d = float(gr[max(0, k - 480):k + 480].max())
            lim = cues[ci].get('lim_fx', LIM_FX)
            if d > lim and float(np.abs(y[max(0, k - i0 - 240):k - i0 + 240]).max()) * undb(gain_db) > 0.3 * undb(bx.CEIL):
                gov[ci] = gov.get(ci, 0.0) + (d - lim + 0.2); worst = max(worst, d)
        print(f'  governor pass {_pass + 1}: worst {worst:.2f} dB, {len(gov)} effects turned down', flush=True)
        if worst == 0.0: break
    # ---- the delivery: the ceiling comes down until the AAC encode itself is at or under AAC_MAX
    pre = voice2 + music + fx + bed; del voice2
    ceil = WAV_CEIL; enc = []
    p = A('audio', 'ep01_full_mix.wav'); m4a = A('out', 'ep01_full_audio.tmp.m4a'); os.makedirs(A('out'), exist_ok=True)
    for _try in range(1 if fast else 8):
        bx.CEIL = ceil
        out, gain_db, g = bx.master(pre)
        sf.write(p, out, SR, subtype='PCM_24')
        if fast: break
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', m4a], check=True)
        dec = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', m4a, '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], capture_output=True, check=True).stdout
        tp_dec = db(true_peaks(np.frombuffer(dec, np.float32).reshape(-1, 2).astype(np.float64)).max()); del dec
        tp_ff = ebur128(m4a)['true_peak_dbtp']
        enc.append({'wav_ceiling_dbtp': round(ceil, 2), 'aac_true_peak_dbtp': round(tp_dec, 2), 'aac_ffmpeg_peak_dbtp': tp_ff})
        print('   AAC check', enc[-1], flush=True)
        if max(tp_dec, tp_ff) <= AAC_MAX: break
        ceil -= 0.1
    del pre
    S = {k: v * undb(gain_db) * g[:, None] for k, v in (('vo', np.stack([voice, voice], 1)), ('music', music), ('fx', fx), ('bed', bed))}
    del music, fx, bed
    # ---- measure
    vc = loud_curve(S['vo'], 0.4); mc = loud_curve(S['music'], 0.4)
    sp = voiced & (vc > -50)
    under = (vc - mc)[sp & (mc > -70)]
    for r, (ci, i0, y) in zip(rows, placed):
        ym = y * undb(gain_db) * g[i0:i0 + len(y)][:, None]
        lc = loud_curve(ym, 0.1); k = int(np.argmax(lc)); i = i0 + k
        w0, w1 = max(0, i - int(0.3 * SR)), min(N, i + int(0.3 * SR))
        r['fx_loud_db'] = round(float(lc.max()), 1)
        ref = max(float(vc[w0:w1].max()), float(mc[w0:w1].max()))
        r['over_voice_or_music_db'] = round(float(lc.max() - ref), 1) if ref > -60 else None
        ta = r['start'] + attack(ym.mean(axis=1)); r['attack_s'] = round(ta, 4)
        r['attack_frame'] = int(np.floor(ta * FPS + 0.01))
        tm = r['start'] + main_attack(ym.mean(axis=1)); r['main_s'] = round(tm, 4)       # its main transient, after any run-up
        r['main_frame'] = int(np.floor(tm * FPS + 0.01))
        r['unmasked_db'], r['unmasked_band_hz'] = unmasked(ym, i0, out, k)
    gr = -20 * np.log10(g); lim = []
    for i in np.argsort(gr)[::-1][:20000]:
        if gr[i] < 0.5 or len(lim) >= 12: break
        if all(abs(i / SR - l['t']) > 0.08 for l in lim):
            lim.append({'t': round(i / SR, 3), 'db': round(float(gr[i]), 2),
                        'what': max(S, key=lambda k: float(np.abs(S[k][max(0, i - 240):i + 240]).max()))})
    by_act = {}
    for a_ in acts['acts']:
        k0, k1 = int(a_['t0'] * SR), int(a_['t1'] * SR)
        by_act[a_['act']] = {'lufs': round(lufs(out[k0:k1]), 2), 'music_lufs': round(lufs(S['music'][k0:k1]), 2),
                             'voice_over_music_median_lu': round(float(np.median((vc - mc)[k0:k1][(sp & (mc > -70))[k0:k1]])), 1)
                             if (sp & (mc > -70))[k0:k1].any() else None}
    rep = {'about': 'tools/mix_ep01_full.py; plans audio/mix_plan.json (act 1) and audio/mix_plan_ep01.json; clock design/acts.json + cues_act1-5.json',
           'fast_preview': fast, 'stale_clock': stale, 'clock_checked': checked, 'sheets': sheets,
           'duration_s': N / SR, 'samples': N, 'frames': acts['acts'][-1]['f1'], 'integrated_lufs': round(lufs(out), 2),
           'true_peak_dbtp': round(db(true_peaks(out).max()), 2), 'master_gain_db': round(float(gain_db), 2),
           'limiter_max_db': round(float(gr.max()), 2), 'limiter_over_1db_ms': int((gr > 1.0).sum() / SR * 1000), 'limiter_deepest': lim,
           'stems_lufs': {k: round(lufs(v), 2) for k, v in S.items()}, 'by_act': by_act,
           'voice_over_music_lu_while_speaking': {'median': round(float(np.median(under)), 1), 'p10': round(float(np.percentile(under, 10)), 1),
                                                  'p90': round(float(np.percentile(under, 90)), 1)},
           'mono_lufs': round(lufs(np.repeat(out.mean(axis=1, keepdims=True), 2, 1)), 2),
           'lr_correlation': round(float(np.corrcoef(out[:, 0], out[:, 1])[0, 1]), 3),
           'voice': V_info, 'music_dyn': m_dyn, 'music_edit': mlog, 'music_pieces': marks, 'music_ducks': ducks, 'beds': bedlog, 'cues': rows}
    rep['aac'] = {'encoder': 'ffmpeg aac 256k 48 kHz (the mp4 carries this encode, stream-copied)', 'max_dbtp': AAC_MAX, 'tries': enc}
    os.makedirs(A('audio', 'stems'), exist_ok=True)
    if not fast:
        for k, v in S.items(): sf.write(A('audio', 'stems', f'ep01_full_{k}.flac'), v, SR, subtype='PCM_24')
        sf.write(A('audio', 'ep01_full_mix.flac'), out, SR, subtype='PCM_24')
    rep['file'] = os.path.relpath(p, EP01); rep['ffmpeg_ebur128'] = ebur128(p)
    print(f"== {rep['integrated_lufs']} LUFS, {rep['true_peak_dbtp']} dBTP, limiter {rep['limiter_max_db']} dB ({rep['limiter_over_1db_ms']} ms over 1 dB); "
          f"ffmpeg {rep['ffmpeg_ebur128']}; stems {rep['stems_lufs']}")
    print('   by act', by_act)
    print('   limiter deepest', [(l['t'], l['db'], l['what']) for l in lim])
    print('   voice over music while speaking', rep['voice_over_music_lu_while_speaking'], '| mono', rep['mono_lufs'], 'corr', rep['lr_correlation'])
    print('  ', '\n   '.join(mlog)); print('  ', '\n   '.join(bedlog))
    for r in rows:
        print(f"   {r['t']:7.3f} f{r['frame']:5d} {r['sound']:13s} {r['class']:7s} rel {r['rel_db']:6.1f}{' word' if r['on_word'] else '     '} gain {r['gain_db']:6.1f}"
              f"{' capped' if r['peak_capped'] else '       '}{' gov ' + str(r['governor_db']) if r['governor_db'] else ''} heard {r['fx_loud_db']:6.1f} "
              f"({r['over_voice_or_music_db']} vs voice/music)  unmasked {r['unmasked_db']} dB at {r['unmasked_band_hz']} Hz")
    json.dump(rep, open(A('audio', 'mix_report_ep01.json'), 'w'), indent=1, default=float)
    if '--mux' in a and not fast:
        pic = A('out', 'ep01_full_picture.mp4'); dst = A('out', 'ep01_full.mp4'); tmp = dst[:-4] + '.mux_tmp.mp4'
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', pic, '-i', m4a, '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy',
                        '-movflags', '+faststart', tmp], check=True)     # no -shortest: with stream copy it drops the last frames
        vmd5 = [subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-map', '0:v:0', '-c', 'copy', '-f', 'md5', '-'], capture_output=True,
                               text=True, check=True).stdout.strip() for f in (pic, tmp)]
        assert vmd5[0] == vmd5[1], 'the muxed video stream differs from the picture'
        os.replace(tmp, dst); print('mux', os.path.relpath(dst, EP01), 'from', os.path.relpath(pic, EP01))
        e = ebur128(dst); rep['mp4'] = {'file': os.path.relpath(dst, EP01), 'ffmpeg_ebur128': e}
        print('   mp4', e); json.dump(rep, open(A('audio', 'mix_report_ep01.json'), 'w'), indent=1, default=float)
    if os.path.exists(m4a): os.remove(m4a)


if __name__ == '__main__':
    main()
