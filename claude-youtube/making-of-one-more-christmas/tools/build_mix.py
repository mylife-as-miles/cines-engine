# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "soundfile"]
# ///
"""Mix How We Make Films with Claude: the narration, the music beds, the effects and the films' own sound, mastered for
YouTube. (The series' mixer, I Told One Person's tools/build_mix.py, made to carry 18 minutes: every long buffer is
float32 and processed in chunks, loudness is measured from 10 ms K-weighted powers, the limiter works at a 1 kHz control
rate; music beds walk a path through their take, joined at bar-line splices; the film clips' own sound is a fourth
stem and the music stops under it.)

  uv run tools/build_mix.py [--sheet out/cuesheet.json] [--inserts out/inserts.json] [--no-fx] [--name making_mix]
      -> out/mix/<name>.wav (48 kHz stereo, 24-bit), out/mix/stems/{voice,music,fx,clips}.flac, out/mix/report.json
  (no uv: /root/leonxlnx/earshot/.venv/bin/python tools/build_mix.py ...)

Reads out/cuesheet.json (tools/cuesheet.js: the sequences' named cues on the clock; without it, or with --no-fx, no
effects), out/inserts.json (tools/inserts.js: the film clips laid into the picture; those with audio true play their
own sound), audio/score_plan.json and audio/score/bars.json (each music bed's take, key shift, level, sections and
bar-line splices: tools/score_prep.py), audio/sound_map.json (the music timeline by chapter, every cue's sound and level,
the mix settings), audio/vo/words.json and lines.json (the narration clock). Nothing is placed by hand.

1. Voice: out/vo/narration.wav (high-pass 70 Hz, a gentle 2:1 compressor on the loudest syllables). Its integrated
   loudness Lv is the reference every other level is set against.
2. Music: the sound map's timeline, chapter by chapter. Each segment plays a bed (a take moved into E-flat major,
   out/mix/takes/) along its path: the take's clean sections joined by bar-line splices (a 140 ms equal-power
   crossfade that ends just before the downbeat), wrapping back into the take's full section when it runs out. A
   segment with src starts its bed there; otherwise the bed carries on from where it last stopped. Either way it starts
   on the downbeat that lands on the segment's first word. Segments that meet crossfade (crossfade_s, centred on the
   turn); a gap is a stop-down. The closing bed is aligned so the take's end lands on the last frame.
3. Film clips: each insert with audio true is cut from its source at srcIn for t1 - t0, with 25 ms fades (or the clip's fade), on its own
   stem. Its level: the clip's own gated loudness (the BS.1770 relative gate leaves out its pauses, so a line of
   dialogue reads as the line) is brought to the narration's loudness as it plays in the mix (Lv + 3 dB, the voice being
   in both channels), plus the insert's gain dB. A clip with no line in it (room tone, a held look) is not pushed up to
   a voice's level: its boost is capped at 6 dB over what the whole source film's integrated loudness would give it.
   The music stops under it: a segment it falls in is split, fading out by the clip's first frame and coming back on
   a downbeat at its last (inserts closer than merge_gap_s are one stop-down; a return shorter than min_return_s is
   dropped).
4. Ducking: speech regions from the narration's envelope (pauses under 1.2 s merged). In each the music is held under
   the voice's level there by the bed's under_voice_db (or the segment's under_db), with a 0.35 s attack and 0.9 s
   release; elsewhere the bed plays at its own level. Under the voice the music takes a 3 dB presence dip at 2.5 kHz.
   The cue sheet's silences are stop-downs like the clips' (the music fades out in 0.12 s by the silence's start and
   comes back on a downbeat at its end); its ducks lower the music.
5. Effects: each cue's sound at rel_db re Lv (its loudest 100 ms, K-weighted), peak- or start-aligned, panned by the
   cue's x (at most +-0.3). The report gives each as heard: its loudest 400 ms against the voice's 3 s loudness.
6. Master: gain to -14 LUFS integrated and a look-ahead true-peak limiter at mix.true_peak_ceiling_dbtp (-2.2 dBTP: an
   AAC 256 kbps encode of a -2.0 master measured exactly -1.50 dBTP, so 0.2 dB more keeps the encode under -1.5). The
   limiter's gain is applied to every stem too, so the stems sum to the mix.
"""
import json, os, re, subprocess, sys
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d

SR = 48000; HOP = 480; RATE = 100                     # control rate: 10 ms
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'out', 'mix')
undb = lambda d: 10 ** (np.asarray(d, dtype=np.float64) / 20)
SOS_K = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1.0, -1.69065929318241, 0.73248077421585],
                  [1.0, -2.0, 1.0, 1.0, -1.99004745483398, 0.99007225036621]])     # BS.1770 K-weighting at 48 kHz
CH = SR * 20                                                                           # chunk: 20 s (a multiple of HOP and of 48)


# ---------------------------------------------------------------- loudness from 10 ms powers
def hop_pow(x):
    """K-weighted mean square per 10 ms hop, summed over channels (chunked, filter state carried)"""
    x2 = x if x.ndim == 2 else x[:, None]; n = len(x2) // HOP; out = np.zeros(n)
    for c in range(x2.shape[1]):
        zi = np.zeros((2, 2))
        for a in range(0, n * HOP, CH):
            b = min(n * HOP, a + CH)
            y, zi = signal.sosfilt(SOS_K, x2[a:b, c].astype(np.float64), zi=zi)
            out[a // HOP:b // HOP] += (y.reshape(-1, HOP) ** 2).mean(axis=1)
    return out


def lufs_hops(P):
    """BS.1770 integrated loudness from 10 ms powers: 400 ms blocks every 100 ms, absolute and relative gates"""
    P = np.asarray(P, dtype=np.float64)
    if len(P) < 40: return float(-0.691 + 10 * np.log10(P.mean() + 1e-12)) if len(P) else -70.0
    c = np.concatenate([[0.0], np.cumsum(P)]); i = np.arange(0, len(P) - 39, 10)
    blk = (c[i + 40] - c[i]) / 40; L = -0.691 + 10 * np.log10(blk + 1e-12)
    g = blk[L > -70]
    if not len(g): return -70.0
    rel = -0.691 + 10 * np.log10(g.mean()) - 10
    g2 = blk[(L > -70) & (L > rel)]
    return float(-0.691 + 10 * np.log10(g2.mean())) if len(g2) else -70.0


def lufs(x): return lufs_hops(hop_pow(x)) if len(x) >= 40 * HOP else loud_max(x, 0.1)


def run_db(P, win_s):
    """centred running loudness (dB, LUFS-like) of 10 ms powers over win_s"""
    n = max(1, int(round(win_s * RATE))); c = np.concatenate([[0.0], np.cumsum(P)]); i = np.arange(len(P))
    a = np.clip(i - n // 2, 0, len(P)); b = np.clip(i + n - n // 2, 0, len(P))
    return -0.691 + 10 * np.log10((c[b] - c[a]) / np.maximum(1, b - a) + 1e-12)


def ms_window(x, win_s):
    """sample-level K-weighted running mean square (short sounds only)"""
    k = signal.sosfilt(SOS_K, x, axis=0); p = (k ** 2).sum(axis=1) if k.ndim > 1 else k ** 2
    n = max(1, int(win_s * SR)); c = np.concatenate([[0.0], np.cumsum(p)])
    i = np.arange(len(p)); a = np.clip(i - n // 2, 0, len(p)); b = np.clip(i + n - n // 2, 0, len(p))
    return (c[b] - c[a]) / np.maximum(1, b - a)


def loud_max(x, win_s=0.1):
    """the loudest win_s window, K-weighted, in LUFS-like dB (how loud a short sound is)"""
    x = np.asarray(x, dtype=np.float64)
    return float(-0.691 + 10 * np.log10(np.max(ms_window(x if x.ndim > 1 else x[:, None], win_s)) + 1e-12))


def apply_ctrl(x, ctrl, rate=RATE):
    """multiply x in place by a control curve sampled at `rate` (linear interpolation, chunked)"""
    step = SR / rate
    for a in range(0, len(x), CH):
        b = min(len(x), a + CH); g = np.interp(np.arange(a, b) / step, np.arange(len(ctrl)), ctrl).astype(np.float32)
        if x.ndim > 1: x[a:b] *= g[:, None]
        else: x[a:b] *= g


# ---------------------------------------------------------------- io
def load(path, ch=2, af=None, ss=None, t=None):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error'] + (['-ss', f'{ss:.4f}'] if ss is not None else []) + (['-t', f'{t:.4f}'] if t is not None else []) + \
          ['-i', path] + (['-af', af] if af else []) + ['-vn', '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()


def source_lufs(path):
    """a source film's integrated loudness (ffmpeg ebur128 over the whole file), cached in out/mix/source_lufs.json"""
    cp = os.path.join(OUT, 'source_lufs.json'); C = json.load(open(cp)) if os.path.exists(cp) else {}
    key = f'{os.path.relpath(path, ROOT)}|{os.path.getmtime(path):.0f}'
    if key not in C:
        r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', path, '-vn', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        i = r.rfind('Integrated loudness'); j = r.find('I:', i); C[key] = float(r[j + 2:].split()[0])
        json.dump(C, open(cp, 'w'), indent=1)
    return C[key]


def raised(n, up=True):
    r = np.sin(np.linspace(0, np.pi / 2, max(1, n))) ** 2
    return r if up else r[::-1]


# ---------------------------------------------------------------- the clock
_W = None


def words():
    global _W
    if _W is None:
        w = json.load(open(os.path.join(ROOT, 'audio', 'vo', 'words.json')))['words']
        _W = (w, [re.sub(r"[^a-z0-9']", '', x['w'].lower().replace('’', "'")) for x in w])
    return _W


def anchor_t(a, T):
    """None = 0; 'END' = the last frame; a number = seconds; {ch} = that chapter's first word; {ch, at} = a phrase
    spoken in that chapter; {at, near} = the phrase nearest `near` s; plus off seconds"""
    if a is None: return 0.0
    if a == 'END': return T
    if isinstance(a, (int, float)): return float(a)
    w, nm = words(); off = float(a.get('off', 0.0))
    if 'at' not in a:
        ts = [x['t0'] for x in w if x.get('chapter') == a['ch']]
        if not ts:
            if 'else' in a: return anchor_t(a['else'], T)
            raise SystemExit(f'sound_map: no words of chapter {a["ch"]} in audio/vo/words.json')
        return min(ts) + off
    p = [re.sub(r"[^a-z0-9']", '', x.lower()) for x in a['at'].split()]
    hits = [i for i in range(len(w) - len(p) + 1) if nm[i:i + len(p)] == p and (('ch' not in a) or w[i].get('chapter') == a['ch'])]
    if 'near' in a: hits = [i for i in hits if abs(w[i]['t0'] - a['near']) < 4.0]
    if not hits:
        if 'else' in a: return anchor_t(a['else'], T)                 # e.g. a chapter with no "Copy this": run on to the next
        raise SystemExit(f'sound_map: phrase {a!r} not found')
    i = min(hits, key=lambda i: abs(w[i]['t0'] - a.get('near', w[i]['t0'])))
    return float(w[i]['t0']) + off


# ---------------------------------------------------------------- music: a bed's path through its take
class Path:
    """A bed's take as an endless path: its clean sections in order, joined at the bar-line splices of
    audio/score/bars.json, then wrapping back into the loop section. Path time tau -> take seconds; downbeats on the path."""

    def __init__(self, bed, bars, x):
        self.x = x; self.dur = len(x) / SR
        secs = bed.get('sections') or [[0.0, self.dur]]
        joins = [j for j in bars.get('joins', []) if not j.get('wrap')]; wrap = next((j for j in bars.get('joins', []) if j.get('wrap')), None)
        runs = []; start = secs[0][0]
        for k, j in enumerate(joins):
            runs.append([start, j['from_s']]); start = j['to_s']
        runs.append([start, wrap['from_s'] if wrap else min(secs[-1][1], self.dur)])
        self.first = runs; self.wrap = wrap
        if wrap:                                                    # the cycle after a wrap: from wrap.to through the remaining runs
            k = next(i for i, (a, b) in enumerate(runs) if a - 1e-6 <= wrap['to_s'] < b)
            self.cycle = [[wrap['to_s'], runs[k][1]]] + [list(r) for r in runs[k + 1:]]
        else:
            self.cycle = None
        self.down = np.array(bars.get('downbeats', []))
        self.runs = []; tau = 0.0                                   # [tau0, take0, take1] long enough for any video
        seq = list(self.first)
        while tau < 4000:
            for a, b in seq:
                self.runs.append((tau, a, b)); tau += b - a
            if not self.cycle: break
            seq = self.cycle
        self.length = tau

    def tau_of_take(self, s):
        """path time of take second s on the first pass (or the next run start after it)"""
        for t0, a, b in self.runs:
            if a - 1e-6 <= s < b: return t0 + (s - a)
            if s < a: return t0
        return self.runs[-1][0]

    def take_of_tau(self, tau):
        for t0, a, b in self.runs:
            if t0 - 1e-9 <= tau < t0 + (b - a): return a + (tau - t0)
        return None

    def downbeats(self):
        out = []
        for t0, a, b in self.runs:
            d = self.down[(self.down >= a - 1e-6) & (self.down < b)]
            out.extend((t0 + d - a).tolist())
        return np.array(out)

    def render(self, tau0, n, xf_s):
        """n samples from path time tau0; each splice crosses over in xf_s (equal power), ending 10 ms before its downbeat"""
        out = np.zeros((n, 2), np.float32); xf = int(xf_s * SR); pre = int(0.01 * SR); tau1 = tau0 + n / SR
        fin = np.sin(np.linspace(0, np.pi / 2, xf)).astype(np.float32)[:, None]; fout = fin[::-1].copy()
        for k, (t0, a, b) in enumerate(self.runs):
            t1 = t0 + (b - a)
            if t1 <= tau0 or t0 >= tau1: continue
            jin = k > 0 and t0 > tau0 + 1e-6                        # this run starts inside the render: it crosses in
            jout = k + 1 < len(self.runs) and t1 < tau1 - 1e-6      # the next run crosses in at its end
            if jin: s_take = a - (xf + pre) / SR; o0 = int(round((t0 - tau0) * SR)) - xf - pre
            else: s_take = a + (tau0 - t0); o0 = 0
            e_take = b - pre / SR if jout else b
            i0 = int(round(s_take * SR)); i1 = int(round(e_take * SR))
            seg = self.x[max(0, i0):min(len(self.x), i1)].copy()
            if i0 < 0: seg = np.vstack([np.zeros((-i0, 2), np.float32), seg])
            if jin and len(seg) >= xf: seg[:xf] *= fin
            if jout and len(seg) >= xf: seg[-xf:] *= fout
            lo = max(0, o0); hi = min(n, o0 + len(seg))
            if hi > lo: out[lo:hi] += seg[lo - o0:hi - o0]
        return out


def music_segments(M, T, inserts, silences, report):
    """the timeline's segments on the clock, split around the film clips that play their own sound and the cue
    sheet's silences (stop-downs the sequences ask for): the music fades out by the stop's start and comes back on a
    downbeat at its end"""
    MX = M['mix']; cs = MX['clip_stop']; tl = M['beds']['music']['timeline']
    segs = []
    w_, _ = words(); have = {x.get('chapter') for x in w_}; skipped = []
    for k, s in enumerate(tl):
        f = s.get('from')
        if isinstance(f, dict) and f.get('ch') and f['ch'] not in have: skipped.append(f['ch']); continue   # a chapter not voiced (yet)
        segs.append(dict(s, t0=anchor_t(f, T), t1=anchor_t(s.get('until', 'END'), T), idx=k))
    report['music_segments_skipped'] = skipped
    stops = []                                                     # [t0, t1, kind, fade-out s]; clips merged when close
    for it in sorted([i for i in inserts if i.get('audio')], key=lambda i: i['t0']):
        if stops and it['t0'] - stops[-1][1] < cs['merge_gap_s']: stops[-1][1] = max(stops[-1][1], it['t1'])
        else: stops.append([it['t0'], it['t1'], 'clip', cs['fade_out_s']])
    for x in silences: stops.append([x['t0'], x['t1'], 'silence', MX.get('silence_fade_out_s', 0.12)])
    stops.sort()
    report['music_stopdowns'] = [[round(a, 3), round(b, 3), k] for a, b, k, _ in stops]
    out = []
    for s in segs:
        pieces = [dict(s)]
        for a, b, kind, fo in stops:
            nxt = []
            for p in pieces:
                if b <= p['t0'] or a >= p['t1']: nxt.append(p); continue
                before = a - p['t0'] >= 1.5
                if before:                                            # the part before fades out by the stop's start
                    nxt.append(dict(p, t1=a, fo=fo, until_clip=kind))
                if p['t1'] - b >= cs['min_return_s']:                 # and comes back on a downbeat at its end
                    q = dict(p, t0=b, fi=cs['fade_in_s'], after_clip=kind)
                    if before: q.pop('src', None); q['snap'] = True   # (carrying on; a segment that only starts later keeps its src)
                    nxt.append(q)
            pieces = nxt
        out.extend(pieces)
    out.sort(key=lambda s: s['t0'])
    xf = MX['crossfade_s']
    for i, sp in enumerate(out):
        prev = out[i - 1] if i else None; nxt = out[i + 1] if i + 1 < len(out) else None
        meets_prev = prev is not None and abs(prev['t1'] - sp['t0']) < 0.1
        meets_next = nxt is not None and abs(nxt['t0'] - sp['t1']) < 0.1
        if sp.get('fi') is None: sp['fi'] = xf if meets_prev else 0.15
        if sp.get('fo') is None: sp['fo'] = 0.0 if sp['t1'] >= T - 0.01 else (xf if meets_next else 0.5)
        sp['a'] = max(0.0, sp['t0'] - (sp['fi'] / 2 if meets_prev else min(sp['fi'], 0.15)))   # a crossfade is centred on the turn
        sp['b'] = min(T, sp['t1'] + (sp['fo'] / 2 if meets_next else 0.0))                      # a stop-down fades out by t1
        sp['fo_ends_at_t1'] = not meets_next
    return out


# ---------------------------------------------------------------- dynamics
def compress(x, thr_db, ratio, att, rel, rate=1000):
    """gentle feed-forward compressor at a 1 kHz control rate (10 ms RMS detector); applied in place"""
    hop = SR // rate; n = len(x) // hop
    p = (x[: n * hop].astype(np.float64) ** 2).reshape(n, hop).mean(axis=1); p = uniform_filter1d(p, size=10)
    lv = 10 * np.log10(p + 1e-12); gr = -np.maximum(0, lv - thr_db) * (1 - 1 / ratio)
    aa, ar = np.exp(-1 / (att * rate)), np.exp(-1 / (rel * rate)); g = np.empty_like(gr); s = 0.0
    for i, v in enumerate(gr):
        c = aa if v < s else ar; s = c * s + (1 - c) * v; g[i] = s
    apply_ctrl(x, undb(np.concatenate([g, g[-1:]])), rate)
    return float(gr.min())


def tp_limiter(x, gain, ceil_db, release_s=0.08, look_ms=2):
    """per-ms gain (and its block ceiling) holding (x * gain)'s true peak (4x oversampled) at ceil_db"""
    nb = int(np.ceil(len(x) / 48)); pk = np.zeros(nb); pad = 256
    for a in range(0, len(x), CH):
        lo, hi = max(0, a - pad), min(len(x), a + CH + pad); b = min(len(x), a + CH)
        up = signal.resample_poly(x[lo:hi].astype(np.float64) * gain, 4, 1, axis=0)
        sp = np.abs(up).max(axis=1)[: 4 * (hi - lo)].reshape(-1, 4).max(axis=1)[a - lo:a - lo + (b - a)]
        m = len(sp) // 48 * 48; blk = sp[:m].reshape(-1, 48).max(axis=1)
        if m < len(sp): blk = np.append(blk, sp[m:].max())
        pk[a // 48:a // 48 + len(blk)] = blk
    need = np.minimum(1.0, undb(ceil_db) / (pk + 1e-12))
    if need.min() >= 1.0: return np.ones(nb), need
    la = minimum_filter1d(need, size=2 * look_ms + 1)
    a_ = np.exp(-1 / (release_s * 1000)); r = np.empty_like(la); s = 1.0
    for i, v in enumerate(la):
        s = v if v < s else a_ * s + (1 - a_) * v; r[i] = s
    return np.minimum(r, need), need


def limiter_curve(r, need, a, b):
    """the per-sample gain for samples a..b from the per-ms curve: interpolated, smoothed, never over the block ceiling"""
    i = np.arange(a, b); g = np.interp(i, np.arange(len(r)) * 48 + 24, r)
    g = uniform_filter1d(g, size=24); return np.minimum(g, need[i // 48]).astype(np.float32)


def speech_regions(v, merge_s, thr_db=-45.0):
    n = len(v) // HOP
    db = 10 * np.log10((v[: n * HOP].astype(np.float64) ** 2).reshape(n, HOP).mean(axis=1) + 1e-12)
    act = maximum_filter1d((db > thr_db).astype(np.uint8), 7) > 0
    regs = []; i = 0
    while i < n:
        if act[i]:
            j = i
            while j < n and act[j]: j += 1
            regs.append([i * 0.01, j * 0.01]); i = j
        else: i += 1
    merged = []
    for a, b in regs:
        if merged and a - merged[-1][1] < merge_s: merged[-1][1] = b
        else: merged.append([a, b])
    return [(round(a, 2), round(b, 2)) for a, b in merged if b - a > 0.15]


def normalise(cs):
    g = lambda d, a, b: d[a] if a in d else d[b]
    return {'total': float(cs['total']), 'seqs': cs.get('seqs', []),
            'beds': [{'name': b['name'], 'seq': b.get('seq', ''), 't0': float(g(b, 't0g', 't0')), 't1': float(g(b, 't1g', 't1')), 'p': b.get('p') or {}} for b in cs.get('beds', [])],
            'cues': [{'name': c['name'], 'seq': c.get('seq', ''), 't': float(g(c, 'tg', 't')), 'p': c.get('p') or {}, 'word': c.get('word') or '',
                      'x': c.get('x', (c.get('p') or {}).get('x'))} for c in cs.get('cues', [])],
            'silences': [{'t0': float(g(x, 't0g', 't0')), 't1': float(g(x, 't1g', 't1'))} for x in cs.get('silences', [])],
            'ducks': [{'t0': float(g(x, 't0g', 't0')), 't1': float(g(x, 't1g', 't1')), 'level': x['level']} for x in cs.get('ducks', [])]}


def main():
    A = sys.argv[1:]
    name = A[A.index('--name') + 1] if '--name' in A else 'omc_mix'
    cs_path = os.path.abspath(A[A.index('--sheet') + 1]) if '--sheet' in A else os.path.join(ROOT, 'out', 'cuesheet.json')
    nofx = '--no-fx' in A or not os.path.exists(cs_path)
    M = json.load(open(os.path.join(ROOT, 'audio', 'sound_map.json'))); MX = M['mix']
    plan = json.load(open(os.path.join(ROOT, 'audio', 'score_plan.json')))
    bp = os.path.join(ROOT, 'audio', 'score', 'bars.json')                     # takes' bar lines (none for a bed on the video clock)
    bars = json.load(open(bp))['beds'] if os.path.exists(bp) else {}
    lines = json.load(open(os.path.join(ROOT, 'audio', 'vo', 'lines.json')))['lines']
    vpath = os.path.join(ROOT, 'out', 'vo', 'narration.wav')
    vdur = sf.info(vpath).frames / sf.info(vpath).samplerate
    T = vdur + MX['end_screen_s']                                    # the video: the narration and its end screen
    empty = {'total': T, 'seqs': [], 'beds': [], 'cues': [], 'silences': [], 'ducks': []}
    stale = None
    if os.path.exists(cs_path):
        cs = normalise(json.load(open(cs_path)))
        if abs(cs['total'] - T) > 0.1:                               # made on another narration: its times cannot be trusted
            stale = f"{os.path.relpath(cs_path, ROOT)} is {cs['total']:.2f} s long, the narration and end screen {T:.2f} s: ignored (run node tools/cuesheet.js)"
            print('WARNING:', stale); cs = empty
    else:
        cs = empty
    if nofx: cs['cues'] = []
    ip = os.path.abspath(A[A.index('--inserts') + 1]) if '--inserts' in A else os.path.join(ROOT, 'out', 'inserts.json')
    Ij = json.load(open(ip)) if os.path.exists(ip) else {'inserts': []}
    if Ij.get('total') and abs(float(Ij['total']) - T) > 0.1:
        raise SystemExit(f"{ip} is for a {Ij['total']:.2f} s video, the narration and end screen {T:.2f} s: run node tools/inserts.js")
    inserts = Ij['inserts']
    for it in inserts:                                              # sources whose sound is never played
        if it.get('audio') and any(k in it['src'] for k in MX.get('never_play_audio_from', [])):
            it['audio'] = False; it['audio_refused'] = True
    N = int(round(T * SR)); nc = N // HOP + 1; tt = np.arange(nc) / RATE
    report = {'cuesheet': os.path.relpath(cs_path, ROOT) if (os.path.exists(cs_path) and not stale) else None, 'cuesheet_stale': stale, 'effects_included': not nofx,
              'inserts': os.path.relpath(ip, ROOT) if os.path.exists(ip) else None, 'total': T}
    os.makedirs(os.path.join(OUT, 'stems'), exist_ok=True)

    # ---------------- 1. voice ----------------
    vc = MX['voice']
    v = load(vpath, 1)[:, 0]
    raw_lufs = lufs(v)
    v = signal.sosfilt(signal.butter(2, vc['hp_hz'], 'highpass', fs=SR, output='sos'), v).astype(np.float32)
    max_gr = compress(v, vc['comp_threshold_dbfs'], vc['comp_ratio'], vc['comp_attack_s'], vc['comp_release_s'])
    voice = np.zeros(N, np.float32); e0 = min(N, len(v)); voice[:e0] = v[:e0]; del v
    Pv = hop_pow(voice); Lv = lufs_hops(Pv)
    Lv2 = Lv + 10 * np.log10(2)        # the voice as it plays in the mix (the same in both channels): what clips are levelled to
    report['voice'] = {'raw_lufs': round(raw_lufs, 2), 'treated_lufs': round(Lv, 2), 'comp_max_gr_db': round(max_gr, 1)}
    print(f'voice {raw_lufs:.1f} -> {Lv:.1f} LUFS (comp {max_gr:.1f} dB)', flush=True)

    # ---------------- 2. music ----------------
    music = np.zeros((N, 2), np.float32); placed = []; paths = {}; pos = {}
    segs = music_segments(M, T, inserts, cs.get('silences', []), report)
    under = np.full(nc, float(MX['music_under_voice_db']))
    for sp in segs:
        bed = sp.get('bed')
        if not bed: continue
        e = plan['beds'][bed]
        if e.get('clock') == 'video':                                # a bed written on the video's own clock (tools/score_bed.py):
            if bed not in paths:                                     # each segment plays the bed's own seconds a..b, so it never drifts
                fp = os.path.join(ROOT, e['file'])
                if not os.path.exists(fp): raise SystemExit(f'{fp} missing: run {e.get("made_by", "its score script")}')
                x = sf.read(fp, dtype='float32')[0]
                if x.ndim == 1: x = np.repeat(x[:, None], 2, axis=1)
                x *= np.float32(undb(Lv + e['level_db'] - lufs(x)))
                paths[bed] = x
            x = paths[bed]; a, b = sp['a'], sp['b']; n = int(round((b - a) * SR)); i0 = int(round(a * SR))
            if n <= 0: continue
            seg = np.zeros((n, 2), np.float32); src_ = x[i0:i0 + n]; seg[:len(src_)] = src_
            env = np.ones(n, np.float32); nfi = min(n // 2, int(sp['fi'] * SR)); nfo = min(n // 2, int(sp['fo'] * SR))
            if nfi: env[:nfi] *= raised(nfi).astype(np.float32)
            if nfo: env[-nfo:] *= raised(nfo, False).astype(np.float32)
            seg *= (env * np.float32(undb(sp.get('gain_db', 0))))[:, None]
            i1 = min(N, i0 + n); music[i0:i1] += seg[: i1 - i0]
            u = float(sp.get('under_db', e.get('under_voice_db', MX['music_under_voice_db'])))
            under[int(a * RATE):int(b * RATE) + 1] = u
            placed.append({'bed': bed, 'clock': 'video', 'seg': sp['idx'], 't0': round(sp['t0'], 2), 't1': round(sp['t1'], 2), 'a': round(a, 2), 'b': round(b, 2),
                           'fi': sp['fi'], 'fo': sp['fo'], 'under_db': u,
                           'stop': ('until ' + sp['until_clip']) if sp.get('until_clip') else (('after ' + sp['after_clip']) if sp.get('after_clip') else None)})
            continue
        if bed not in paths:
            fp = os.path.join(ROOT, bars[bed]['file'])
            if not os.path.exists(fp): raise SystemExit(f'{fp} missing: run tools/score_prep.py')
            x = sf.read(fp, dtype='float32')[0]
            if x.ndim == 1: x = np.repeat(x[:, None], 2, axis=1)
            x *= np.float32(undb(Lv + e['level_db'] - lufs(x)))
            paths[bed] = Path(e, bars[bed], x)
        P = paths[bed]; db_ = P.downbeats()
        a, b = sp['a'], sp['b']; n = int(round((b - a) * SR)); lead = sp['t0'] - a
        if n <= 0: continue
        if e.get('align') == 'end' and b >= T - 0.01:
            tau0 = P.tau_of_take(e['end_s']) - (T - a); how = 'aligned to the end'
        else:
            if sp.get('src') is not None: want = P.tau_of_take(float(sp['src'])); how = f"fresh from {sp['src']} s"
            else: want = pos.get(bed, 0.0); how = 'carried on'
            if sp.get('snap', True) and len(db_):
                cand = db_[db_ - lead >= want - 1e-6]                 # the first downbeat at or after `want` lands on the turn
                tau0 = float(cand[0]) - lead if len(cand) else want - lead
            else:
                tau0 = want - lead
        seg = P.render(tau0, n, MX['splice_xf_s']) if tau0 >= 0 else np.vstack([np.zeros((int(round(-tau0 * SR)), 2), np.float32), P.render(0.0, n - int(round(-tau0 * SR)), MX['splice_xf_s'])])[:n]
        pos[bed] = tau0 + n / SR
        env = np.ones(n, np.float32); nfi = min(n // 2, int(sp['fi'] * SR)); nfo = min(n // 2, int(sp['fo'] * SR))
        if nfi: env[:nfi] *= raised(nfi).astype(np.float32)
        if nfo: env[-nfo:] *= raised(nfo, False).astype(np.float32)
        seg *= (env * np.float32(undb(sp.get('gain_db', 0))))[:, None]
        L_pre = lufs(seg) if (sp.get('lp_hz') or sp.get('hp_hz') or sp.get('shelf_db')) else None
        if sp.get('lp_hz'): seg = signal.sosfiltfilt(signal.butter(2, sp['lp_hz'], 'lowpass', fs=SR, output='sos'), seg, axis=0).astype(np.float32)
        if sp.get('hp_hz'): seg = signal.sosfiltfilt(signal.butter(1, sp['hp_hz'], 'highpass', fs=SR, output='sos'), seg, axis=0).astype(np.float32)
        if sp.get('shelf_db'):                                       # a high shelf (RBJ), zero-phase: half the gain each pass
            A_ = 10 ** (sp['shelf_db'] / 2 / 40); w0 = 2 * np.pi * sp.get('shelf_hz', 5000) / SR; al = np.sin(w0) / 2 * np.sqrt(2); c_ = np.cos(w0); r_ = 2 * np.sqrt(A_) * al
            bq = np.array([A_ * ((A_ + 1) + (A_ - 1) * c_ + r_), -2 * A_ * ((A_ - 1) + (A_ + 1) * c_), A_ * ((A_ + 1) + (A_ - 1) * c_ - r_)])
            aq = np.array([(A_ + 1) - (A_ - 1) * c_ + r_, 2 * ((A_ - 1) - (A_ + 1) * c_), (A_ + 1) - (A_ - 1) * c_ - r_])
            seg = signal.filtfilt(bq / aq[0], aq / aq[0], seg, axis=0).astype(np.float32)
        if L_pre is not None: seg *= np.float32(undb(L_pre - lufs(seg)))   # the colour changes, the loudness does not (the ducker sets that)
        i0 = int(round(a * SR)); i1 = min(N, i0 + n); music[i0:i1] += seg[: i1 - i0]
        u = float(sp.get('under_db', e.get('under_voice_db', MX['music_under_voice_db'])))
        under[int(a * RATE):int(b * RATE) + 1] = u
        sp['tau0'] = tau0
        splices = [round(a + (t0r - tau0), 3) for t0r, _, _ in P.runs if t0r > 0 and tau0 < t0r < tau0 + n / SR]
        placed.append({'bed': bed, 'take': e['take'], 'seg': sp['idx'], 't0': round(sp['t0'], 2), 't1': round(sp['t1'], 2), 'a': round(a, 2), 'b': round(b, 2),
                       'fi': sp['fi'], 'fo': sp['fo'], 'how': how, 'path_s': [round(tau0, 2), round(tau0 + n / SR, 2)],
                       'take_s_at_turn': (lambda q: None if q is None else round(q, 2))(P.take_of_tau(tau0 + lead)), 'under_db': u,
                       'stop': ('until ' + sp['until_clip']) if sp.get('until_clip') else (('after ' + sp['after_clip']) if sp.get('after_clip') else None), 'splices_at': splices})
    report['music'] = placed
    # take seconds heard per bed (which passages repeat, and how far apart)
    print(f'music: {len(placed)} spans', flush=True)

    # ---------------- 3. film clips' own sound ----------------
    clips = np.zeros((N, 2), np.float32); cliplog = []
    never = MX.get('never_play_audio_from', [])
    for it in inserts:
        made = None
        if it.get('audio_refused'): report.setdefault('clip_audio_refused', []).append({'name': it['name'], 'src': it['src'], 't0': it['t0']})
        if not it.get('audio'):
            # a picture-only clip may carry the film's own made sound instead (its effects alone, never its music):
            # the sound map's made_sound entries, by source, source seconds and video seconds
            for ms in M.get('made_sound', []):
                if it['src'].endswith(ms['src']) and ms['from_s'] <= float(it.get('srcIn', 0)) < ms['to_s'] and ms['when'][0] <= it['t0'] < ms['when'][1]:
                    made = ms; break
            if not made: continue
        d = it['t1'] - it['t0']; src = os.path.join(ROOT, it['src']); n = int(round(d * SR))
        if made:                                                     # its layers, each from its own second (or srcIn + offset_s)
            y = np.zeros((n, 2), np.float32)
            for ly in made['layers']:
                ss = float(ly['from_s']) if 'from_s' in ly else float(it.get('srcIn', 0)) + float(ly['offset_s'])
                z = load(os.path.join(ROOT, ly['file']), 2, ss=ss, t=d)[:n]; y[:len(z)] += z * np.float32(undb(ly.get('gain_db', 0)))
            fi_, fo_ = int(made.get('fade_in_s', 0.12) * SR), int(made.get('fade_out_s', 0.12) * SR)
        else:
            y = load(src, 2, ss=float(it.get('srcIn', 0)), t=d)
            fd = it.get('fade', MX['clip_fade_s']); fd = fd if isinstance(fd, (list, tuple)) else [fd, fd]   # the clip's own fade, else 25 ms
            fi_, fo_ = int(float(fd[0]) * SR), int(float(fd[1]) * SR)
        n = min(len(y), n); y = y[:n]
        if n > fi_ + fo_:
            if fi_: y[:fi_] *= raised(fi_)[:, None].astype(np.float32)
            if fo_: y[-fo_:] *= raised(fo_, False)[:, None].astype(np.float32)
        L = lufs(y); Ls = source_lufs(src); cap = Lv2 - Ls + MX.get('clip_boost_cap_db', 6.0)
        if made: g = undb(Lv2 + float(made['level_re_voice_db']) - L)      # a designed level, so the cold open reads as one
        else: g = undb(min(Lv2 - L, cap) + float(it.get('gain', 0)))
        i0 = int(round(it['t0'] * SR)); i1 = min(N, i0 + n); clips[i0:i1] += (y[: i1 - i0] * np.float32(g))
        cliplog.append({'name': it['name'], 'made_sound': [ly['file'] for ly in made['layers']] if made else None, 'seq': it.get('seq'), 'shot': it.get('shot'), 't0': it['t0'], 't1': it['t1'], 'srcIn': it.get('srcIn', 0),
                        'src': it['src'], 'clip_lufs_native': round(L, 1), 'source_film_lufs': round(Ls, 1), 'gain_db': it.get('gain', 0), 'applied_db': round(20 * np.log10(g), 1), 'capped': bool(Lv2 - L > cap),
                        'level_re_voice_in_mix_db': round(lufs(y * np.float32(g)) - Lv2, 1)})
    report['clips'] = cliplog
    if cliplog: print(f'clips: {len(cliplog)} with their own sound', flush=True)

    # ---------------- 4. ducking ----------------
    regs = speech_regions(voice, MX['speech_gap_merge_s'])
    Pm = hop_pow(music); Pm = np.pad(Pm, (0, max(0, nc - len(Pm))))[:nc]
    lm = np.maximum(run_db(Pm, 3.0), run_db(Pm, 1.0))
    under = uniform_filter1d(under, size=RATE)
    Pv_ = np.pad(Pv, (0, max(0, nc - len(Pv))))[:nc]
    duck = np.zeros(nc); wsp = np.zeros(nc); att, rel = MX['duck_attack_s'], MX['duck_release_s']
    for r0, r1 in regs:
        i0, i1 = int(r0 * RATE), min(nc, int(r1 * RATE) + 1)
        lv_r = lufs_hops(Pv_[i0:i1])
        target = lv_r - under
        lo = max(0, int((r0 - att) * RATE)); hi = min(nc, int((r1 + rel) * RATE) + 1)
        w = np.zeros(nc); w[i0:i1] = 1
        if i0 > lo: w[lo:i0] = raised(i0 - lo)
        if hi > i1: w[i1:hi] = raised(hi - i1, False)
        d = np.minimum(0, target - lm); d[:lo] = 0; d[hi:] = 0
        if hi > lo:
            d[lo:i0] = d[i0] if i0 < nc else 0; d[i1:hi] = d[i1 - 1] if i1 > 0 else 0
        duck = np.minimum(duck, w * d); wsp = np.maximum(wsp, w)
    duck = uniform_filter1d(duck, size=int(0.5 * RATE)); ctrl = undb(duck)
    for x in cs.get('ducks', []):
        lvl = float(undb(float(x['level']))) if float(x['level']) <= 0 else float(x['level'])
        ctrl = np.minimum(ctrl, np.interp(tt, [x['t0'] - 0.3, x['t0'], x['t1'], x['t1'] + 0.3], [1, lvl, lvl, 1]))
    mute = np.ones(nc)
    for x in cs.get('silences', []):
        mute = np.minimum(mute, np.interp(tt, [x['t0'] - 0.05, x['t0'], x['t1'], x['t1'] + 0.02], [1, 0, 0, 1]))
    apply_ctrl(music, ctrl * mute)
    # presence dip under the voice (zero-phase, chunked with overlap)
    if MX.get('presence_dip_db'):
        A_ = 10 ** (-MX['presence_dip_db'] / 2 / 40); w0 = 2 * np.pi * MX['presence_hz'] / SR; al = np.sin(w0) / (2 * 0.7); c_ = np.cos(w0)
        bq = np.array([1 + al * A_, -2 * c_, 1 - al * A_]); aq = np.array([1 + al / A_, -2 * c_, 1 - al / A_]); bq, aq = bq / aq[0], aq / aq[0]
        wsp_s = uniform_filter1d(wsp, size=int(0.5 * RATE)); pad = SR
        for a in range(0, N, CH):
            lo, hi = max(0, a - pad), min(N, a + CH + pad); b = min(N, a + CH)
            if wsp_s[a // HOP:b // HOP + 1].max() <= 0: continue
            dp = signal.filtfilt(bq, aq, music[lo:hi].astype(np.float64), axis=0)[a - lo:a - lo + (b - a)]
            wv = np.interp(np.arange(a, b) / HOP, np.arange(nc), wsp_s)[:, None]
            music[a:b] = (music[a:b] + (dp - music[a:b]) * wv).astype(np.float32)
    # a little more width where the beds are well correlated (side raised; the mono fold is unchanged)
    if MX.get('music_side_db'):
        n = N // HOP; m2 = music[: n * HOP].reshape(n, HOP, 2).astype(np.float64)
        lr = (m2[:, :, 0] * m2[:, :, 1]).mean(axis=1); ll = (m2[:, :, 0] ** 2).mean(axis=1); rr = (m2[:, :, 1] ** 2).mean(axis=1); del m2
        k = int(0.4 * RATE); corr = uniform_filter1d(lr, k) / np.sqrt(uniform_filter1d(ll, k) * uniform_filter1d(rr, k) + 1e-18)
        g = 1 + (undb(MX['music_side_db']) - 1) * np.clip((corr - 0.3) / 0.4, 0, 1)
        g = g * (1 - 0.4 * np.clip((0.1 - corr) / 0.4, 0, 1)); g = uniform_filter1d(g, size=20); g = np.pad(g, (0, nc - len(g)), mode='edge')
        for a in range(0, N, CH):
            b = min(N, a + CH); gs = np.interp(np.arange(a, b) / HOP, np.arange(nc), g).astype(np.float32)
            mid = (music[a:b, 0] + music[a:b, 1]) / 2; side = (music[a:b, 0] - music[a:b, 1]) / 2 * gs
            music[a:b, 0] = mid + side; music[a:b, 1] = mid - side
    # a faint air floor so no moment is digitally dead
    rng = np.random.default_rng(5); sos_f = signal.butter(2, [60, 900], 'bandpass', fs=SR, output='sos')
    fl0 = signal.sosfilt(sos_f, rng.standard_normal((30 * SR, 2)), axis=0); gfl = undb(MX['air_floor_lufs'] - lufs(fl0))
    zi = np.zeros((sos_f.shape[0], 2, 2))
    for a in range(0, N, CH):
        b = min(N, a + CH); fl, zi = signal.sosfilt(sos_f, rng.standard_normal((b - a, 2)), axis=0, zi=zi)
        music[a:b] += (fl * gfl * np.interp(np.arange(a, b) / HOP, np.arange(nc), mute)[:, None]).astype(np.float32)
    report['ducking'] = {'speech_regions': len(regs), 'max_duck_db': round(float(duck.min()), 1)}
    print(f'ducking: {len(regs)} speech regions, max duck {duck.min():.1f} dB', flush=True)

    # ---------------- 5. effects ----------------
    fx = np.zeros((N, 2), np.float32); occ = {}; fxlog = []; fcache = {}; last = {}; dropped = []; missing = set()
    nv = len(voice) // HOP
    talking = 10 * np.log10((voice[: nv * HOP].astype(np.float64) ** 2).reshape(nv, HOP).mean(axis=1) + 1e-12) > -45

    def snd(fname):
        if fname not in fcache:
            fp = os.path.join(ROOT, 'audio', 'sfx', fname + '.flac')
            if not os.path.exists(fp): missing.add('file ' + fname); fcache[fname] = None
            else: y = sf.read(fp, dtype='float64')[0]; y = y.mean(axis=1) if y.ndim > 1 else y; fcache[fname] = (y, loud_max(y, 0.1))
        return fcache[fname]

    fxbeds = []
    for b in sorted(cs['beds'], key=lambda b: b['t0']):
        m = M['beds'].get(M.get('bed_aliases', {}).get(b['name'], b['name']), 'missing')
        if m == 'missing': missing.add('bed ' + b['name']); continue
        if not (isinstance(m, dict) and 'file' in m): continue
        r = snd(m['file'])
        if not r: continue
        y = r[0]; a, z = b['t0'], b['t1']; n = int(round((z - a) * SR))
        if n <= 0: continue
        def loop(y0, off, n):
            out = np.zeros(n); p = 0; s = off; xf = SR
            while p < n:
                seg = y0[s:]; k = min(len(seg), n - p); piece = seg[:k].copy()
                if p > 0: piece[:min(xf, k)] *= np.sqrt(np.linspace(0, 1, min(xf, k)))
                if p + k < n: piece[-min(xf, k):] *= np.sqrt(np.linspace(1, 0, min(xf, k))); out[p:p + k] += piece; p += k - min(xf, k); s = 0
                else: out[p:p + k] += piece; p += k
            return out
        L_ = loop(y, 0, n); R_ = loop(y, int(len(y) * float(m.get('right_offset', 0.43))), n)
        env = np.ones(n); nfi, nfo = min(n // 2, int(float(m.get('fi', 1.5)) * SR)), min(n // 2, int(float(m.get('fo', 1.0)) * SR))
        if nfi: env[:nfi] *= raised(nfi)
        if nfo: env[-nfo:] *= raised(nfo, False)
        g = undb(Lv + float(m['rel_db']) + float(b['p'].get('gain_db', 0) or 0) - lufs(y))
        i0 = int(round(a * SR)); i1 = min(N, i0 + n)
        fx[i0:i1, 0] += (L_[: i1 - i0] * env[: i1 - i0] * g).astype(np.float32); fx[i0:i1, 1] += (R_[: i1 - i0] * env[: i1 - i0] * g).astype(np.float32)
        fxbeds.append({'bed': b['name'], 'file': m['file'], 't0': round(a, 2), 't1': round(z, 2), 'rel_db': m['rel_db']})
    v3 = run_db(Pv_, 3.0)
    v20 = 10 * np.log10(uniform_filter1d((voice[: nv * HOP].astype(np.float64) ** 2).reshape(nv, HOP).mean(axis=1), 2) + 1e-12)
    vpk = maximum_filter1d(np.abs(voice[: nv * HOP]).reshape(nv, HOP).max(axis=1), 300)
    nudges = []; seqn = {}
    for c in sorted(cs['cues'], key=lambda c: c['t']):
        nm_ = M['aliases'].get(c['name'], c['name']); e = M['cues'].get(nm_, 'missing')
        if e == 'missing': missing.add('cue ' + c['name']); continue
        if e is None: continue
        if c['t'] - last.get(nm_, -9) < MX['same_cue_min_gap_s']: dropped.append([c['name'], c['t']]); continue
        last[nm_] = c['t']; k = occ[nm_] = occ.get(nm_, -1) + 1; p = c.get('p', {}) or {}
        wd = re.sub(r"[^a-z0-9']", '', c.get('word', '').lower())
        for var in e.get('variants', []):
            if (var.get('if_kind') and p.get('kind') == var['if_kind']) or (var.get('if_word') and re.match(var['if_word'], wd)) or \
               (var.get('if_seq') and c.get('seq') == var['if_seq']):
                e = dict(e, **{kk: vv for kk, vv in var.items() if not kk.startswith('if_')}); e.pop('cycle', None) if 'file' in var else None; break
        if e.get('mute'): dropped.append([c['name'], c['t'], 'muted by a variant']); continue
        if e.get('keep_every', 1) > 1:                                 # thinned: one of every n in its sequence
            kq = (c['name'], c.get('seq')); seqn[kq] = seqn.get(kq, -1) + 1
            if seqn[kq] % int(e['keep_every']): dropped.append([c['name'], c['t'], 'thinned']); continue
        if 'steps' in e:
            nst = int(p.get('n', e['n'])); gap = float(p.get('gap', e['gap']))
            if p.get('spread') and nst > 1 and 'gap' not in p: gap = float(p['spread']) / (nst - 1)
            parts = []
            for j in range(nst):
                r = snd(e['steps'][j % len(e['steps'])])
                if r: parts.append((j * gap, r[0] * (1.0 if j % 2 else 0.85)))
            if not parts: continue
            y = np.zeros(int((parts[-1][0] + 0.3) * SR) + max(len(z) for _, z in parts))
            for t0, z in parts: y[int(t0 * SR):int(t0 * SR) + len(z)] += z
            ly = loud_max(y, 0.1); fname = '+'.join(e['steps'])
        else:
            fname = e['cycle'][k % len(e['cycle'])] if 'cycle' in e else e['file']
            r = snd(fname)
            if not r: continue
            y, ly = r
            if 'per_n_s' in e and (p.get('n') or e.get('n')):
                want = int(int(p.get('n') or e['n']) * e['per_n_s'] * SR)
                if want > len(y):
                    reps = int(np.ceil(want / len(y))) + 1; y = np.tile(y, reps)
                y = y[:want].copy(); f = min(len(y) // 3, int(0.08 * SR)); y[-f:] *= raised(f, False)
        g = undb(Lv + e['rel_db'] + float(p.get('gain_db', 0) or 0) + float(p.get('level', 0) or 0) - ly)
        mm = uniform_filter1d(y ** 2, size=int(0.002 * SR)); pk = int(np.argmax(mm)); t_at = c['t']
        asp = p.get('after_speech', e.get('after_speech'))
        if asp:
            i = int(t_at * 100)
            while i < len(talking) and talking[i] and (i - int(t_at * 100)) < float(asp) * 100: i += 1
            if i < len(talking) and not talking[i]: t_at = i / 100
        t_at += float(e.get('offset_s', 0.0))
        s = int(round(t_at * SR)) - (pk if e.get('align', 'start') == 'peak' else 0)
        if e.get('class') == 'impact' and MX.get('impact_nudge_s'):
            i_hit = int((s + pk) / SR * 100); lo_, hi_ = MX['impact_nudge_s']
            if 0 <= i_hit < len(v20) and v20[i_hit] > v3[min(nc - 1, i_hit)] - 3:
                cand = np.arange(max(0, i_hit + int(lo_ * 100)), min(len(v20), i_hit + int(hi_ * 100) + 1))
                j = int(cand[np.argmin(v20[cand])])
                if v20[i_hit] - v20[j] > 6:
                    s += (j - i_hit) * SR // 100; nudges.append([c['name'], round(c['t'], 2), round((j - i_hit) / 100, 2)]); t_at += (j - i_hit) / 100
        x_on = c.get('x')
        if p.get('pan') is not None: pan = float(p['pan'])
        elif x_on is not None: pan = (float(x_on) / (MX['screen_width_px'] if float(x_on) > 1.5 else 1.0) - 0.5) * 2 * MX['pan_max']
        else: pan = float(e.get('pan', 0.0))
        pan = float(np.clip(pan, -MX['pan_max'], MX['pan_max'])); th = (pan + 1) * np.pi / 4
        a0, a1 = max(0, s), min(N, s + len(y))
        if a1 <= a0: continue
        fx[a0:a1, 0] += (y[a0 - s:a1 - s] * g * np.cos(th) * np.sqrt(2)).astype(np.float32)
        fx[a0:a1, 1] += (y[a0 - s:a1 - s] * g * np.sin(th) * np.sqrt(2)).astype(np.float32)
        ih = min(nc - 1, int((s + pk) / SR * RATE))
        heard = loud_max(y * g, 0.4) - max(float(v3[ih]), Lv - 10)
        peak_re = 20 * np.log10(np.max(np.abs(y)) * g + 1e-12) - 20 * np.log10(max(vpk[min(len(vpk) - 1, max(0, int((s + pk) / SR * 100)))], 0.05) + 1e-12)
        fxlog.append({'cue': c['name'], 'seq': c.get('seq'), 'file': fname, 't': round(c['t'], 3), 'placed_t': round(t_at, 3), 'word': c.get('word'), 'pan': round(pan, 2),
                      'rel_db': e['rel_db'] + float(p.get('gain_db', 0) or 0) + float(p.get('level', 0) or 0),
                      'heard_re_voice_db': round(heard, 1), 'peak_re_voice_peak_db': round(float(peak_re), 1), 'class': e.get('class', 'pop')})
    by = {}
    for f_ in fxlog: by.setdefault(f_['class'], []).append(f_['heard_re_voice_db'])
    heard_sum = {k: {'n': len(v), 'median': round(float(np.median(v)), 1), 'min': round(float(np.min(v)), 1), 'max': round(float(np.max(v)), 1)} for k, v in by.items()}
    report['effects'] = {'placed': len(fxlog), 'cues_in_sheet': len(cs['cues']), 'beds': fxbeds, 'impacts_nudged_off_a_syllable': nudges,
                         'heard_re_voice_db_by_class': heard_sum, 'dropped': dropped, 'cues': fxlog}
    print(f'effects: {len(fxlog)} placed', flush=True)

    # ---------------- 6. master ----------------
    stems = {'voice': voice, 'music': music, 'fx': fx, 'clips': clips}
    mix = np.zeros((N, 2), np.float32)
    for k, x in stems.items():
        if x.ndim == 1: mix += x[:, None]
        else: mix += x
    gain_db = MX['target_lufs'] - lufs(mix); r = need = None
    for it in range(3):
        r, need = tp_limiter(mix, float(undb(gain_db)), MX['true_peak_ceiling_dbtp'])
        P = np.zeros(N // HOP)
        for a in range(0, N, CH):                                                 # loudness of the limited mix
            b = min(N, a + CH); y = mix[a:b] * (np.float32(undb(gain_db)) * limiter_curve(r, need, a, b))[:, None]
            P[a // HOP:a // HOP + (b - a) // HOP] = hop_pow(y)[: (b - a) // HOP]   # (chunk edges restart the K filter: negligible)
        L = lufs_hops(P); gain_db += MX['target_lufs'] - L
        print(f'master pass {it + 1}: {L:.2f} LUFS -> gain {gain_db:+.2f} dB, limiter {20 * np.log10(r.min()):.2f} dB', flush=True)
    r, need = tp_limiter(mix, float(undb(gain_db)), MX['true_peak_ceiling_dbtp'])
    G = np.float32(undb(gain_db))
    out_wav = os.path.join(OUT, name + '.wav')
    with sf.SoundFile(out_wav, 'w', SR, 2, 'PCM_24') as fo:
        for a in range(0, N, CH):
            b = min(N, a + CH); fo.write(mix[a:b] * (G * limiter_curve(r, need, a, b))[:, None])
    del mix
    Pst = {}
    for k, x in stems.items():
        with sf.SoundFile(os.path.join(OUT, 'stems', k + '.flac'), 'w', SR, 2, 'PCM_24', format='FLAC') as fo:
            for a in range(0, N, CH):
                b = min(N, a + CH); gc = G * limiter_curve(r, need, a, b)
                y = (x[a:b, None] * gc[:, None]).repeat(2, axis=1) if x.ndim == 1 else x[a:b] * gc[:, None]
                fo.write(np.clip(y, -1, 1))
        Pst[k] = hop_pow(x)
    # ---------------- 7. measure ----------------
    rr = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', out_wav, '-af', 'ebur128=peak=true+sample', '-f', 'null', '-'], capture_output=True, text=True).stderr
    def grab(key, after):
        i = rr.rfind(after); j = rr.find(key, i); return float(rr[j + len(key):].split()[0])
    meas = {'integrated_lufs': grab('I:', 'Integrated loudness'), 'lra_lu': grab('LRA:', 'Loudness range'),
            'true_peak_dbtp': grab('Peak:', 'True peak'), 'sample_peak_dbfs': grab('Peak:', 'Sample peak'),
            'master_gain_db': round(gain_db, 2), 'limiter_max_gr_db': round(float(20 * np.log10(r.min())), 2),
            'limiter_ms_over_1db': int(np.sum(r < undb(-1)))}
    # music under the voice, per chapter and per bed: 3 s windows inside speech, past the duck ramps
    vs = run_db(2 * Pst['voice'], 3.0); ms_ = run_db(Pst['music'], 3.0); m_ = min(len(vs), len(ms_)); vs, ms_ = vs[:m_], ms_[:m_]
    inside = np.zeros(m_, bool)
    for r0, r1 in regs: inside[int(r0 * RATE) + 100:max(int(r0 * RATE) + 100, int(r1 * RATE) - 100)] = True
    musicon = run_db(Pst['music'], 1.0)[:m_] > Lv - 40                      # where a bed plays (not a stop-down)
    diff = ms_ - vs; ok = inside & musicon
    meas['music_minus_voice_in_speech_db'] = {'median': round(float(np.median(diff[ok])), 1), 'p95': round(float(np.percentile(diff[ok], 95)), 1)}
    per_ch = {}
    for ln in lines:
        w = ok.copy(); w[:int(ln['start'] * RATE)] = False; w[int(ln['end'] * RATE):] = False
        if w.sum() > RATE: per_ch[ln['id']] = round(float(np.median(diff[w])), 1)
    meas['music_minus_voice_by_chapter_db'] = per_ch
    per_bed = {}
    for spn in placed:
        w = ok.copy(); w[:int(spn['t0'] * RATE)] = False; w[int(spn['t1'] * RATE):] = False
        if w.sum() > RATE: per_bed.setdefault(spn['bed'], []).append(diff[w])
    meas['music_minus_voice_by_bed_db'] = {k: round(float(np.median(np.concatenate(v))), 1) for k, v in per_bed.items()}
    def part_lufs(t0, t1):
        y = sf.read(out_wav, start=int(t0 * SR), stop=int(t1 * SR), dtype='float32')[0]; return round(lufs(y), 1)
    meas['end_screen_lufs'] = part_lufs(T - MX['end_screen_s'], T)
    meas['cold_open_lufs'] = part_lufs(0.0, 11.9)
    meas['voice_lufs_in_mix'] = round(lufs_hops(2 * Pst['voice'] * float(undb(gain_db)) ** 2), 1)
    report['master'] = meas; report['missing'] = sorted(missing)
    report['speech_regions'] = regs
    json.dump(report, open(os.path.join(OUT, 'report.json'), 'w'), indent=1)
    print(f"master: {meas['integrated_lufs']} LUFS, TP {meas['true_peak_dbtp']} dBTP, sample peak {meas['sample_peak_dbfs']} dBFS, LRA {meas['lra_lu']} LU; "
          f"gain {gain_db:+.2f} dB, limiter max {meas['limiter_max_gr_db']} dB")
    print(f"music re voice in speech: median {meas['music_minus_voice_in_speech_db']['median']} dB (p95 {meas['music_minus_voice_in_speech_db']['p95']}); by bed {meas['music_minus_voice_by_bed_db']}")
    print(f"end screen {meas['end_screen_lufs']} LUFS; voice in mix {meas['voice_lufs_in_mix']} LUFS")
    if missing: print('MISSING:', ', '.join(sorted(missing)))
    if heard_sum: print('effects as heard re voice: ' + ', '.join(f"{k} median {v['median']} dB ({v['min']} to {v['max']}, n {v['n']})" for k, v in heard_sum.items()))
    print(f'wrote out/mix/{name}.wav, out/mix/stems/{{voice,music,fx,clips}}.flac, out/mix/report.json')


if __name__ == '__main__':
    main()
