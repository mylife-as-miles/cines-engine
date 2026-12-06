#!/usr/bin/env python3
"""Mix the Brain Dose Ep01 pilot (00:00 to the box snap and its black tail; 49.542 s = 1189 frames at 24 fps).

  /home/user/leonxlnx/earshot/.venv/bin/python tools/mix_ep01.py [--mux]
      -> audio/ep01_pilot_mix.wav (48 kHz stereo 24-bit, -14 LUFS, -2.0 dBTP), audio/stems/ep01_{vo,music,fx,bed}.flac
         (after the master: they sum to the mix), audio/mix_report.json; with --mux, out/ep01_pilot_0045.mp4 from Look's
         out/ep01_pilot_0045_picture.mp4 (video stream copied, AAC 256k)

Reads audio/mix_plan.json (the plan), design/cues.json (Look's cue list: the clock), audio/vo/{vo.wav,words.json},
audio/score/E1.mp3 and E2.mp3 (Lyria) and audio/sfx/*.flac (tools/foley_ep01.py). The meter, the true-peak limiter,
the voice chain, the music bus compressor and the master are the brain sample's (pop-test/tools/brain_mix.py and
build_mix.py: BS.1770-4 K-weighting; ffmpeg's ebur128 cross-checks).

Music: pieces of a take, each placed by an attack in the take (snapped to the real attack) on an event; `cut: dead`
stops it 2 ms after another sound's attack with a 3 ms fade (the switch); `splice_to` ends a piece on an attack and puts
that attack where the next piece's first attack falls (the next piece is placed first). Levelled as the brain sample:
under_voice_lu under the voice while he speaks, gap_swell_db up in pauses, ridden by `ride` of its own 3 s loudness;
`hold` spans keep the under-voice level (no swell).
Effects: the loudest 100 ms at the class against the voice (over_words_db more on a word), the sample peak at most
1 dB under the voice's peak (peak_over sets another margin); a limiter governor turns down any effect that drives the master limiter past 2 dB.
"""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__)); EP01 = os.path.dirname(HERE)
POP = os.path.join(os.path.dirname(os.path.dirname(EP01)), 'pop-test', 'tools')
sys.path.insert(0, POP)
import brain_mix as bx      # noqa: E402
from build_mix import SR, lufs, loud_curve, bright_curve, true_peaks, load, ebur128, onset, ramp, pan, peak_time, end_time, undb, db  # noqa: E402

A = lambda *p: os.path.join(EP01, *p)
FPS = 24
LIM_FX = 2.0
AAC_MAX = -2.0         # the delivered mp4's true peak, measured on the AAC encode itself
WAV_CEIL = -2.3        # the wav's true-peak ceiling to start from: AAC 256k overshoots it by 0.15-0.3 dB


def ev(spec, E):
    if isinstance(spec, (int, float)): return float(spec)
    name, off = (spec[0], spec[1]) if isinstance(spec, list) else (spec, 0.0)
    return float(E[name]) + float(off)


def attack(x, thr_db=-12.0):
    """the first 1 ms block within thr_db of the sound's loudest block: the main transient, not a scuff ahead of it"""
    h = SR // 1000; nb = max(1, len(x) // h)
    pk = 20 * np.log10(np.abs(x[:nb * h]).reshape(nb, h).max(axis=1) + 1e-9)
    return float(np.argmax(pk > pk.max() + thr_db) * h / SR)


def loop(x, n, xf_s=1.0, start=0):
    """a mono bed made n samples long, looped with an equal-power crossfade"""
    xf = int(xf_s * SR); out = np.zeros(n); x = np.roll(x, -start); pos = 0
    up = np.sin(np.linspace(0, np.pi / 2, xf)); dn = np.cos(np.linspace(0, np.pi / 2, xf))
    seg = x.copy(); seg[:xf] *= up; seg[-xf:] *= dn
    first = True
    while pos < n:
        s = x.copy() if first else seg
        if first: s[-xf:] *= dn
        k = min(len(s), n - pos); out[pos:pos + k] += s[:k]
        pos += len(s) - xf; first = False
    return out


def reverb_ir(R, seed):
    rng = np.random.default_rng(seed); n = int(R['rt60_s'] * 1.2 * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)) * np.exp(-6.91 * t / R['rt60_s'])[:, None]
    ir = bx.lp(bx.hp(ir, R['hp_hz']), R['lp_hz'])
    ir[:int(0.004 * SR)] *= ramp(int(0.004 * SR))
    ir = np.vstack([np.zeros((int(R['predelay_s'] * SR), 2)), ir])
    return ir / np.sqrt((ir ** 2).sum(axis=0, keepdims=True))


def unmasked(ym, i0, out, k):
    """how far the effect stands out of everything else at its loudest 100 ms: the largest margin, over third-octave
    bands from 400 Hz to 12.5 kHz, of the effect's band level over the rest of the mix's (> 0 dB: plainly heard;
    -6 to 0: heard by a listener who looks for it; under -10: masked)"""
    n = int(0.1 * SR); a0 = max(0, k - n // 2); seg = ym[a0:a0 + n].mean(axis=1)
    rest = out[i0 + a0:i0 + a0 + len(seg)].mean(axis=1) - seg
    if len(seg) < n // 2: return None, None
    w = np.hanning(len(seg)); F = np.fft.rfftfreq(len(seg), 1 / SR)
    P1, P0 = np.abs(np.fft.rfft(seg * w)) ** 2, np.abs(np.fft.rfft(rest * w)) ** 2
    best = (-99.0, None)
    for fc in 400 * 2 ** (np.arange(0, 15) / 3):
        b = (F >= fc / 2 ** (1 / 6)) & (F < fc * 2 ** (1 / 6))
        d = 10 * np.log10((P1[b].sum() + 1e-20) / (P0[b].sum() + 1e-20))
        if d > best[0]: best = (round(float(d), 1), int(round(fc)))
    return best


# ------------------------------------------------------------------ the music
def place_music(P, takes, E, N):
    """returns the music track, the log and where each piece sits; pieces with splice_to are placed after their target"""
    out = np.zeros((N, 2)); log = []; marks = {}
    order = sorted(P, key=lambda p: 'splice_to' in p)
    for p in order:
        tk = takes[p['take']]; m = tk.mean(axis=1)
        s0, s1 = p['src']
        if 'splice_to' in p:
            q = marks[p['splice_to']]
            end_att = float(onset(m, s1, 0.05))                    # the attack this piece stops on
            off = q['start_attack_tl'] - end_att                  # take time + off = timeline time
            t0 = max(0.0, s0 + off); t1 = end_att + off - 0.005
            anc = s0; at = s0 + off
        else:
            anc = float(onset(m, p['anchor_src'], 0.05)) if p.get('snap') else p['anchor_src']
            at = ev(p['at'], E); off = at - anc
            t0 = max(0.0, s0 + off); t1 = min(N / SR, s1 + off)
        i0, i1 = int(round(t0 * SR)), int(round(t1 * SR))
        a0 = i0 - int(round(off * SR))
        seg = tk[max(0, a0):max(0, a0) + (i1 - i0)].copy()
        if len(seg) < i1 - i0: seg = np.vstack([seg, np.zeros((i1 - i0 - len(seg), 2))])
        start_att = float(onset(m, s0, 0.05)) + off if s0 > 0.5 else None
        if start_att is not None:                                  # start 8 ms ahead of the first attack
            k = int(round((start_att - 0.008) * SR)) - i0
            if k > 0: seg[:k] = 0
            f = int(0.006 * SR); seg[max(0, k):max(0, k) + f] *= np.sqrt(ramp(f))
        else:
            f = int(p.get('fade_in_s', 0.006) * SR); seg[:f] *= np.sqrt(ramp(f))
        if 'splice_to' in p:                                       # 20 ms out, ending 5 ms ahead of the next attack
            f = int(0.020 * SR); seg[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None] ** 2
        if p.get('cut') == 'dead':
            tc = E['_cut_' + p['name']]; k = int(round(tc * SR)) - i0; f = int(0.003 * SR)
            seg[k:k + f] *= ramp(f, False); seg[k + f:] = 0
            t1 = tc + 0.003
        if p.get('fade_out'):
            f0, f1 = (ev(v, E) for v in p['fade_out']); k0, k1 = int(f0 * SR) - i0, int(f1 * SR) - i0
            if 0 <= k0 < len(seg):
                k1 = min(k1, len(seg)); seg[k0:k1] *= (np.cos(np.linspace(0, np.pi / 2, k1 - k0)) ** 2)[:, None]; seg[k1:] = 0
        out[i0:i0 + len(seg)] += seg[:N - i0]
        marks[p['name']] = {'take': p['take'], 'timeline': [round(t0, 3), round(t1, 3)], 'take_span': [round(t0 - off, 3), round(t1 - off, 3)],
                            'offset': round(off, 4), 'anchor_take': round(anc, 4), 'anchor_at': round(at, 4),
                            'start_attack_tl': start_att if start_att is not None else at}
        log.append(f"{t0:7.3f}-{t1:7.3f}  {p['name']}: {p['take']} {t0 - off:.3f}-{t1 - off:.3f} (offset {off:+.3f})"
                   + (f", spliced onto {p['splice_to']} at {t1 + 0.005:.3f}" if 'splice_to' in p else '')
                   + (f", cut dead at {E['_cut_' + p['name']]:.3f}" if p.get('cut') == 'dead' else '')
                   + (f", fade {p['fade_out']}" if p.get('fade_out') else ''))
    log.sort()
    return out, log, marks


# ------------------------------------------------------------------ the mix
def main():
    a = sys.argv[1:]
    bx.CEIL = WAV_CEIL                              # the governor and the master work to the wav's ceiling
    C = json.load(open(A('audio', 'mix_plan.json')))
    K = json.load(open(a[a.index('--cues') + 1] if '--cues' in a else A('design', 'cues.json')))   # --cues: a provisional clock, for tests
    words = json.load(open(A('audio', 'vo', 'words.json')))
    E = {c['id']: (c['frame'] / FPS if 'frame' in c else float(c['t'])) for c in K['cues']}   # exact frame times (t is rounded to 1 ms)
    for c in K['cuts']: E.setdefault('cut.' + c['shot'], c['frame'] / FPS)
    E['end'] = float(K['duration'])
    N = int(round(K['frames'] / FPS * SR))
    print(f"picture {K['frames']} frames = {N / SR:.4f} s; vo.wav", round(sf.info(A('audio', 'vo', 'vo.wav')).duration, 4), 's')
    # ---- voice
    vo_raw = load(A('audio', 'vo', 'vo.wav'), 1)[:, 0]
    vo_proc, V_info = bx.voice_chain(vo_raw, C['voice'])
    st = np.stack([vo_proc, vo_proc], 1)
    Lv = lufs(st); vpk = np.abs(vo_proc).max()
    V_info.update({'lufs_after_chain': round(Lv, 2), 'plr_after_chain_db': round(db(true_peaks(st).max()) - Lv, 1)})
    voice = np.zeros(N); n = min(N, len(vo_proc)); voice[:n] = vo_proc[:n]
    tail = vo_raw[N:] if len(vo_raw) > N else np.zeros(0)
    V_info['cut_from_vo_tail_peak_dbfs'] = round(db(np.abs(tail).max() + 1e-12), 1) if len(tail) else None
    voice2 = np.stack([voice, voice], 1)
    spans = [(w['t0'], w['t1']) for w in words]
    voiced = bx.activity(spans, N, pre=0.0, post=0.0)
    # ---- effects (placed first: the switch's real attack is where the music and the hush die)
    sfx = {}
    def snd(name):
        if name not in sfx: sfx[name] = sf.read(A('audio', 'sfx', name + '.flac'), always_2d=True)[0].mean(axis=1)
        return sfx[name]
    irs = {k: reverb_ir(R, i + 3) for i, (k, R) in enumerate(C['reverb'].items())}
    W = lambda c: max(0, int(np.floor(ev(c['at'], E) * FPS + 1e-6)))     # the drawing on screen at the cue
    cues = sorted(C['cues'], key=lambda c: ev(c['at'], E))
    gov = {}
    for _pass in range(4):
        fx = np.zeros((N, 2)); rows = []; placed = []
        for ci, c in enumerate(cues):
            x = snd(c['sound']).copy()
            if c.get('rate'):
                from fractions import Fraction
                fr = Fraction(1 / c['rate']).limit_denominator(16); x = signal.resample_poly(x, fr.numerator, fr.denominator)
            if c.get('lp'): x = bx.lp(x, c['lp'])
            hpf = c.get('hp', C.get('hp_default'))
            if hpf: x = bx.hp(x, hpf)
            t = ev(c['at'], E) + c.get('delay_s', 0.0)
            al = c.get('align', 'peak')
            off = {'peak': peak_time(x), 'start': 0.0, 'end': end_time(x), 'onset': attack(x)}[al]
            t0 = t - off; i0 = int(round(t0 * SR))
            if i0 < 0: x = x[-i0:].copy(); i0 = 0
            if c.get('until'):                                      # stop it on another cue, with a 15 ms fade
                n = max(1, int(round((ev(c['until'], E) - i0 / SR) * SR))); x = x[:n].copy(); f = min(int(0.015 * SR), n)
                x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
            if c.get('dur'):
                n = int(c['dur'] * SR); x = x[:n].copy(); f = min(int(0.03 * SR), n // 4); x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
            x = x[:N - i0]
            if not len(x): continue
            rel = C['classes'][c['class']] + c.get('trim_db', 0.0)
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
            if c['sound'] == 'switch': E['_switch_attack'] = t0 + attack(x)
        # ---- music
        for p in C['music']['pieces']:
            if p.get('cut') == 'dead': E['_cut_' + p['name']] = E['_switch_attack'] + 0.002
        takes = {k: load(A('audio', 'score', k + '.mp3')) for k in {p['take'] for p in C['music']['pieces']}}
        music, mlog, marks = place_music(C['music']['pieces'], takes, E, N)
        M = C['music']
        music, m_dyn = bx.bus_comp(music, **M['dyn'])
        Lm = lufs(music)
        stc = loud_curve(music, 3.0); live = stc > -60
        ride = np.where(live, np.clip(M['ride'] * (Lm - stc), -4, 4), 0.0)
        act = bx.activity(spans, N)
        target = np.full(N, Lv - M['under_voice_lu'] + M['gap_swell_db'])
        target[act] = Lv - M['under_voice_lu']
        for h0, h1, d, _why in M.get('hold', []):
            target[int(ev(h0, E) * SR):int(ev(h1, E) * SR)] = Lv - M['under_voice_lu'] + d
        gdb = bx.smooth_db(target) - Lm + ride
        for p in M['pieces']:
            if p.get('trim_db'):
                k0, k1 = (int(v * SR) for v in marks[p['name']]['timeline']); gdb[k0:k1 + int(0.05 * SR)] += p['trim_db']
        music = music * undb(gdb)[:, None]
        # ---- beds
        bed = np.zeros((N, 2)); bedlog = []
        for b in C['beds']:
            x = snd(b['sound']); i0 = int(round(ev(b['from'], E) * SR))
            i1 = int(round((E['_switch_attack'] + 0.002 if b.get('cut') == 'dead' else ev(b['to'], E)) * SR))
            L = loop(x, i1 - i0); R = loop(x, i1 - i0, start=len(x) // 2)
            y = np.stack([L, R], 1)
            y *= undb(Lv + b['rel_lu'] - lufs(y))
            f = int(0.003 * SR) if b.get('cut') == 'dead' else int(0.010 * SR); y[-f:] *= ramp(f, False)
            if b.get('fade_in_to'):
                k = int(round((ev(b['fade_in_to'], E) - ev(b['from'], E)) * SR)); y[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None] ** 2
            else:
                f = int(0.25 * SR); y[:f] *= np.sqrt(ramp(f))
            bed[i0:i1] += y
            bedlog.append(f"{i0 / SR:7.3f}-{i1 / SR:7.3f}  {b['sound']} at {b['rel_lu']} LU against the voice" + (', cut dead' if b.get('cut') == 'dead' else ''))
        out, gain_db, g = bx.master(voice2 + music + fx + bed)
        gr = -20 * np.log10(g); worst = 0.0
        for ci, i0, y in placed:
            k = i0 + int(np.argmax(np.abs(y).max(axis=1)))
            d = float(gr[max(0, k - 480):k + 480].max())
            lim = cues[ci].get('lim_fx', LIM_FX)                 # a transient on a loud word may be allowed deeper
            if d > lim and float(np.abs(y[max(0, k - i0 - 240):k - i0 + 240]).max()) * undb(gain_db) > 0.3 * undb(bx.CEIL):
                gov[ci] = gov.get(ci, 0.0) + (d - lim + 0.2); worst = max(worst, d)
        if worst == 0.0: break
    # ---- the delivery: the AAC encode overshoots the wav's true peak, so the ceiling comes down until the encode
    # itself (decoded, 4x oversampled, and ffmpeg's meter) is at or under AAC_MAX
    pre = voice2 + music + fx + bed; ceil = WAV_CEIL; enc = []
    p = A('audio', 'ep01_pilot_mix.wav'); m4a = A('out', 'ep01_pilot_audio.tmp.m4a'); os.makedirs(A('out'), exist_ok=True)
    for _try in range(8):
        bx.CEIL = ceil
        out, gain_db, g = bx.master(pre)
        sf.write(p, out, SR, subtype='PCM_24')
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', m4a], check=True)
        dec = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', m4a, '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], capture_output=True, check=True).stdout
        tp_dec = db(true_peaks(np.frombuffer(dec, np.float32).reshape(-1, 2).astype(np.float64)).max())
        tp_ff = ebur128(m4a)['true_peak_dbtp']
        enc.append({'wav_ceiling_dbtp': round(ceil, 2), 'aac_true_peak_dbtp': round(tp_dec, 2), 'aac_ffmpeg_peak_dbtp': tp_ff})
        print('   AAC check', enc[-1], flush=True)
        if max(tp_dec, tp_ff) <= AAC_MAX: break
        ceil -= 0.1                                 # small steps: the encoder's overshoot is not monotonic in level
    S = {k: v * undb(gain_db) * g[:, None] for k, v in (('vo', voice2), ('music', music), ('fx', fx), ('bed', bed))}
    # ---- measure
    vc = loud_curve(S['vo'], 0.4); mc = loud_curve(S['music'], 0.4)
    sp = voiced & (vc > -50)
    under = (vc - mc)[sp & (mc > -70)]
    fxm = S['fx'].mean(axis=1)
    for r, (ci, i0, y) in zip(rows, placed):
        ym = y * undb(gain_db) * g[i0:i0 + len(y)][:, None]
        lc = loud_curve(ym, 0.1); k = int(np.argmax(lc)); i = i0 + k
        w0, w1 = max(0, i - int(0.3 * SR)), min(N, i + int(0.3 * SR))
        r['fx_loud_db'] = round(float(lc.max()), 1)
        ref = max(float(vc[w0:w1].max()), float(mc[w0:w1].max()))
        r['over_voice_or_music_db'] = round(float(lc.max() - ref), 1) if ref > -60 else None
        ta = r['start'] + attack(ym.mean(axis=1)); r['attack_s'] = round(ta, 4)
        r['attack_frame'] = int(np.floor(ta * FPS + 0.01))           # 0.4 ms tolerance: placement is to the sample
        r['unmasked_db'], r['unmasked_band_hz'] = unmasked(ym, i0, out, k)
    mm = S['music'].mean(axis=1)
    band = {'E1 first attack': round(float(onset(mm, marks['museum']['anchor_at'], 0.05)), 4),
            'switch attack': round(E['_switch_attack'], 4), 'switch.click (picture)': E['switch.click'],
            'music last sound before the switch': round(float(np.nonzero(np.abs(mm[:int((E['_switch_attack'] + 0.05) * SR)]) > 1e-5)[0][-1] / SR), 4),
            'bed peak between the switch and the fold (dBFS)': round(db(np.abs(S['bed'][int((E['_switch_attack'] + 0.006) * SR):int(E['fold.1'] * SR)]).max() + 1e-12), 1),
            'E2 entry': marks['wardrobe A']['timeline'][0],
            'E2 splice attack (bar 14)': round(float(onset(mm, marks['wardrobe B']['start_attack_tl'], 0.05)), 4),
            'E2 final chord attack': round(float(onset(mm, marks['wardrobe B']['anchor_at'], 0.05)), 4),
            'box.snap (picture)': E['box.snap'], 'box attack': next(r['attack_s'] for r in rows if r['sound'] == 'box')}
    gr = -20 * np.log10(g); lim = []
    for i in np.argsort(gr)[::-1]:
        if gr[i] < 0.5 or len(lim) >= 8: break
        if all(abs(i / SR - l['t']) > 0.08 for l in lim):
            lim.append({'t': round(i / SR, 3), 'db': round(float(gr[i]), 2),
                        'what': max(S, key=lambda k: float(np.abs(S[k][max(0, i - 240):i + 240]).max()))})
    rep = {'about': 'tools/mix_ep01.py; plan audio/mix_plan.json; clock design/cues.json (Look, ' + K['page'] + ')',
           'duration_s': N / SR, 'samples': N, 'frames': K['frames'], 'integrated_lufs': round(lufs(out), 2),
           'true_peak_dbtp': round(db(true_peaks(out).max()), 2), 'master_gain_db': round(float(gain_db), 2),
           'limiter_max_db': round(float(gr.max()), 2), 'limiter_over_1db_ms': int((gr > 1.0).sum() / SR * 1000), 'limiter_deepest': lim,
           'stems_lufs': {k: round(lufs(v), 2) for k, v in S.items()},
           'voice_over_music_lu_while_speaking': {'median': round(float(np.median(under)), 1), 'p10': round(float(np.percentile(under, 10)), 1),
                                                  'p90': round(float(np.percentile(under, 90)), 1)},
           'mono_lufs': round(lufs(np.repeat(out.mean(axis=1, keepdims=True), 2, 1)), 2),
           'lr_correlation': round(float(np.corrcoef(out[:, 0], out[:, 1])[0, 1]), 3),
           'voice': V_info, 'music_dyn': m_dyn, 'music_edit': mlog, 'music_pieces': marks, 'beds': bedlog, 'band': band, 'cues': rows}
    rep['aac'] = {'encoder': 'ffmpeg aac 256k 48 kHz (the mp4 carries this encode, stream-copied)', 'max_dbtp': AAC_MAX, 'tries': enc}
    os.makedirs(A('audio', 'stems'), exist_ok=True)
    for k, v in S.items(): sf.write(A('audio', 'stems', f'ep01_{k}.flac'), v, SR, subtype='PCM_24')
    rep['file'] = os.path.relpath(p, EP01); rep['ffmpeg_ebur128'] = ebur128(p)
    print(f"== {rep['integrated_lufs']} LUFS, {rep['true_peak_dbtp']} dBTP, limiter {rep['limiter_max_db']} dB ({rep['limiter_over_1db_ms']} ms over 1 dB); "
          f"ffmpeg {rep['ffmpeg_ebur128']}; stems {rep['stems_lufs']}")
    print('   limiter deepest', [(l['t'], l['db'], l['what']) for l in lim])
    print('   voice over music while speaking', rep['voice_over_music_lu_while_speaking'], '| mono', rep['mono_lufs'], 'corr', rep['lr_correlation'])
    print('  ', '\n   '.join(mlog)); print('  ', '\n   '.join(bedlog)); print('   band', band)
    for r in rows:
        print(f"   {r['t']:7.3f} f{r['frame']:5d} {r['sound']:7s} {r['class']:7s} rel {r['rel_db']:6.1f}{' word' if r['on_word'] else '     '} gain {r['gain_db']:6.1f}"
              f"{' capped' if r['peak_capped'] else '       '}{' gov ' + str(r['governor_db']) if r['governor_db'] else ''} heard {r['fx_loud_db']:6.1f} "
              f"({r['over_voice_or_music_db']} vs voice/music)  attack {r['attack_s']:.3f} f{r['attack_frame']}  unmasked {r['unmasked_db']} dB at {r['unmasked_band_hz']} Hz")
    print('voice chain', V_info)
    json.dump(rep, open(A('audio', 'mix_report.json'), 'w'), indent=1, default=float)
    if '--mux' in a:
        pic = A('out', 'ep01_pilot_0045_picture.mp4'); dst = A('out', 'ep01_pilot_0045.mp4'); tmp = dst[:-4] + '.mux_tmp.mp4'
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', pic, '-i', m4a, '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy',
                        '-movflags', '+faststart', tmp], check=True)     # no -shortest: with stream copy it drops the last frames
        vmd5 = [subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-map', '0:v:0', '-c', 'copy', '-f', 'md5', '-'], capture_output=True,
                               text=True, check=True).stdout.strip() for f in (pic, tmp)]
        assert vmd5[0] == vmd5[1], 'the muxed video stream differs from the picture'
        os.replace(tmp, dst); print('mux', os.path.relpath(dst, EP01), 'from', os.path.relpath(pic, EP01))
        e = ebur128(dst); rep['mp4'] = {'file': os.path.relpath(dst, EP01), 'ffmpeg_ebur128': e}
        print('   mp4', e); json.dump(rep, open(A('audio', 'mix_report.json'), 'w'), indent=1, default=float)
    if os.path.exists(m4a): os.remove(m4a)


if __name__ == '__main__':
    main()
