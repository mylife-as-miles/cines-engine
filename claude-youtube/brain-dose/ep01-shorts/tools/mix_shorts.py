#!/usr/bin/env python3
"""Mix a Brain Dose Short on its picture's clock, to -14 LUFS and at most -2.0 dBTP on the AAC, then hear it.

  $EP tools/mix_shorts.py short01 [--mux] [--listen] [--fast]
      -> short01/audio/short01_mix.wav (48 kHz stereo 24-bit; gitignored), short01_mix.flac (the master, for git),
         short01/audio/stems/short01_{vo,music,fx,bed}.flac (after the master: they sum to the mix), mix_report.json;
         --mux: short01/out/short01.mp4 from the director's short01/out/short01_picture.mp4 (video stream copied,
                AAC 256k; the plan's "picture" / "mp4" name other files)
         --listen: short01/audio/listen_report.json (below); on the mp4 when it exists (--only-listen: no new mix)
         --fast: one governor pass and no AAC loop (a quick listen while the plan is written; never a delivery)
         --out DIR: a dry run: the mix, stems, reports, the AAC and any mp4 go to DIR, and nothing in shortNN/ is written

$EP is the earshot venv python. Run from claude-youtube/brain-dose/ep01-shorts.

The clock is the director's sheet, shortNN/design/cues.json: {"fps": 24, "frames": N, "cues": [{"id", "frame" (or "t")}],
"cuts": [{"frame", "shot"}]}, as Ep01's act sheets. An event in the plan is a cue id, [id, offset s], seconds, or a word
of the recorded narration: "w:S1_3:berger" is the start of the first word of line S1_3 that begins "berger" (":end" for
its end), from shortNN/audio/vo/words.json (tools/vo_shorts.py assemble). Short 04: a cue whose "at" ends in "*" is one
cue for every sheet cue id that begins with the rest, in time order, and "within": [from, to] keeps those in that span
("s04.belt.click.*": every ratchet click the director's sheet has, however many and however fast). Shorts 07-08: a bed's
"offset_s" (seconds or an event) starts its loop that far into the sound, so a bed can carry on from where an earlier
piece of it stopped; "ends_on_src": s places the loop so the bed's last sample is the one just before s in the sound
(0: the end of the Short runs on into a bed that starts the Short at 0, so the loop to frame 0 is seamless);
"same_gain_as": k gives a bed the gain of bed k (an index in "beds") instead of its own loudness match, so the pieces of
one continuous bed join with no step; "cyclic_to": event (with "cyclic_xf_s") crossfades what follows the bed's head
into the head's start, so the head [from, event) loops on itself seamlessly while running on as it is into the rest
of the bed (Short 07's two-second clip, whose copies play back to back and loop into frame 0); "replay": [{"src":
[from, to], "at": event, "stems": ["bed", "fx"]}] copies those stems of a span, sample for sample, onto a later span
(Short 07 replays its first 48 frames with their own room tone).

The plan is shortNN/audio/mix_plan.json, in Ep01's format (audio/mix_plan_ep01.json): voice chain, effect classes against
the voice (hero -4, story -7, small -12, texture -19; -5 more over words), cues (align peak / onset / start / end /
main; skip_s, dur, until, delay_s, lp, hp, verb, pan, trim_db, word, repeat), music pieces from Ep01's paid score
(ep01/audio/score: E1, E2, R1-R5; no new request), music hold and duck, beds, reverbs. Everything is Ep01's mixer
(ep01/tools/mix_ep01_full.py, imported: the music placement, repeats, events, the true-peak blocks; and mix_ep01.py /
pop-test's brain_mix + build_mix: the voice chain, the bus, the limiter governor at 2 dB an effect, the master and the
AAC loop). A sound is looked up in the Shorts' library (audio/sfx, tools/foley_shorts.py) and then in Ep01's.

The listen checks (--listen), as Ep01's episode checks: Whisper on the mix against the Short's lines; earshot's forced
choice for each story and hero effect ("<what is around it> and <the effect>" against the same alone and with a drum
hit); and, on the mp4: frames and lengths, the video stream's MD5 against the picture, the decoded AAC's loudness and
true peak (4x oversampled), the AAC's lag against the WAV at each story and hero effect, and earshot's timeline of the
mp4 (its own audio and picture cuts) with every onset- or main-aligned effect as a cue.
"""
import json, os, re, subprocess, sys
import numpy as np
import soundfile as sf
from scipy import signal

SH = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
EP01 = os.path.normpath(os.path.join(SH, '..', 'ep01'))
sys.path.insert(0, os.path.join(EP01, 'tools'))
import mix_ep01_full as mf                    # noqa: E402  (also sets build_mix.true_peaks to its blocked version)
from mix_ep01 import bx, SR, lufs, loud_curve, load, ebur128, ramp, pan, peak_time, end_time, undb, db, attack, loop, reverb_ir, unmasked  # noqa: E402

FPS = 24
SHORTS = ('short01', 'short02', 'short03', 'short04', 'short05', 'short06', 'short07', 'short08')
WHAT = {   # for the forced choice: what each story or hero sound should be heard as
    'unroll': 'a long strip of paper unrolling across a floor', 'key': 'a key turned in a stiff lock',
    'glass_lift': 'a glass case lifted off its base', 'case_down': 'a glass case set down with a small clink',
    'stamp': 'a rubber stamp thumped onto paper', 'slam': 'a big rubber stamp slammed down hard on a desk',
    'slap_1': 'a sheet of paper slapped down on a desk', 'lace_1': 'a shoelace pulled through', 'lace_2': 'a shoelace pulled through',
    'bow': 'a shoelace bow pulled tight', 'dome': 'a glass dome set down', 'clink_1': 'two glasses clinking',
    'teacup': 'a teacup set down on its saucer', 'phone_ring': 'a phone ringing', 'buzz': 'a phone vibrating',
    'book_open': 'a book being opened', 'book_land': 'a book landing on a pile', 'cloud_down': 'a soft descending whoosh',
    'thunk': 'a heavy wooden block landing', 'bounce': 'a cardboard box landing', 'laundry': 'a soft bag dropped on the floor',
    'clock_tick': 'a clock ticking once', 'clock_tt': 'a clock ticking', 'tick_1': 'a small tick', 'pupil_slip': 'a tiny cartoon slip',
    'shuffle': 'a deck of cards shuffled', 'bubble_snap': 'a speech bubble popping into place', 'flip': 'a paper card flipping',
    'unroll_2': 'a long strip of paper unrolling across a floor', 'zip': 'a sheet of paper whipped away',
    'glass_tap': 'a fingertip tapping on glass', 'whip': 'a sleeve snapped back', 'shoes_down': 'a pair of shoes set down on a floor',
    'tissue': 'shoes lifted out of tissue paper', 'creak': 'a wooden bench creaking', 'step_shoe': 'a footstep in leather shoes',
    'scurry': 'tiny feet scurrying', 'zip_in': 'a quick comic zip with a ping', 'drawer': 'a drawer pulled open',
    'whoosh_soft': 'a soft short whoosh', 'cork_squeak': 'a small rubbery squeak', 'pen': 'a pen scribbling',
    'card_1': 'a paper card flicked', 'pat': 'a paper card landing softly', 'sip': 'a sip of tea', 'birds': 'birdsong',
    # Short 04
    'cup_rattle': 'a teacup rattling on its saucer', 'door_click': 'a door closing with a latch click',
    'visitor_step': 'a footstep on a wooden floor', 'visitor_step_2': 'a footstep on a wooden floor',
    'conv_click': 'a mechanical ratchet click', 'conv_stop': 'a machine winding down and stopping',
    'sphere_set': 'a soft thump on a table', 'pluck_C4': 'a plucked string note',
    # Shorts 05 and 06
    'hook': 'a small brass clasp clicking', 'wood_clack': 'a flat wooden clack', 'fold': 'a sheet of paper folded',
    'pencil_click': 'a mechanical pencil clicked', 'chime': 'a clock chiming once', 'tick_2': 'a small tick',
    'card_2': 'a paper card flicked', 'card_3': 'a paper card flicked',
    # Shorts 07 and 08
    'phone_buzz': 'a phone vibrating on a table', 'paper_flick': 'a sheet of paper flicked over', 'dry_click': 'a small dry click',
    'cup_scrape': 'a cup scraped across a table', 'latch': 'a door handle turned and its latch clicking',
    'type_key': 'a typewriter key struck', 'piano_note': 'a single piano note', 'crust': 'a crusty loaf of bread cracking',
    'creak_short': 'a short wooden creak', 'hall_tick': 'a clock ticking once', 'mouse_click': 'a computer mouse clicked',
    'coin': 'a coin dropped onto a pile of coins'}


def plan_path(short):
    """--plan FILE (relative to ep01-shorts) picks another plan, e.g. a version kept for comparison; else the Short's own"""
    a = sys.argv
    return os.path.join(SH, a[a.index('--plan') + 1]) if '--plan' in a else os.path.join(SH, short, 'audio', 'mix_plan.json')


def paths(short, C=None):
    B = lambda *p: os.path.join(SH, short, *p)
    x = (C or {}).get('suffix', '')           # a plan's "suffix" names every output apart: short03_alt_score_mix.flac, out/short03_alt_score_clean.mp4
    P = {'plan': plan_path(short), 'cues': B('design', 'cues.json'), 'vo': B('audio', 'vo', 'vo.wav'),
         'words': B('audio', 'vo', 'words.json'), 'wav': B('audio', f'{short}{x}_mix.wav'), 'flac': B('audio', f'{short}{x}_mix.flac'),
         'stems': B('audio', 'stems' + x), 'report': B('audio', f'mix_report{x}.json'), 'listen': B('audio', f'listen_report{x}.json'),
         'm4a': B('audio', f'{short}{x}_aac.tmp.m4a'), 'picture': B('out', f'{short}_picture.mp4'), 'mp4': B('out', f'{short}{x}_clean.mp4')}
    # the mix's home is out/shortNN_clean.mp4: the uncaptioned delivery, its video identical to the picture. out/shortNN.mp4
    # belongs to Captions (burned in over shortNN_part.mkv, with the AAC stream-copied from _clean), so nothing here writes it
    for k in ('picture', 'mp4'):
        if C and C.get(k): P[k] = B(C[k])
    if '--out' in sys.argv:                   # a dry run: every output in DIR; the inputs (plan, sheet, narration, picture) as they are
        d = os.path.abspath(sys.argv[sys.argv.index('--out') + 1]); os.makedirs(d, exist_ok=True)
        for k in ('wav', 'flac', 'stems', 'report', 'listen', 'm4a', 'mp4'): P[k] = os.path.join(d, os.path.basename(P[k]))
    return P


def each(cues, E):
    """a cue at "<prefix>*" becomes one cue per sheet cue id that starts with <prefix>, in time order (Short 04's belt
    clicks); "within": [from, to] keeps only those in that span (the replay run, the reframe run). Every other cue is
    passed on as it is"""
    out = []
    for c in cues:
        at = c.get('at')
        if not (isinstance(at, str) and at.endswith('*')): out.append(c); continue
        ids = sorted((k for k in E if isinstance(k, str) and k.startswith(at[:-1])), key=lambda k: E[k])
        if c.get('within'):
            a, b = (mf.ev(v, E) for v in c['within']); ids = [k for k in ids if a <= E[k] < b]
        assert ids, f'no cue in the sheet begins {at[:-1]}'
        for n, k in enumerate(ids):
            d = {kk: v for kk, v in c.items() if kk != 'within'}; d['at'] = k
            d['why'] = (c.get('why', '') + f' ({n + 1} of {len(ids)})').strip(); out.append(d)
    return out


def sfx_path(name):
    for d in (os.path.join(SH, 'audio', 'sfx'), os.path.join(EP01, 'audio', 'sfx')):
        p = os.path.join(d, name + '.flac')
        if os.path.exists(p): return p
    raise FileNotFoundError(f'no sound {name} in the Shorts\' library or Ep01\'s')


def music_track(pieces, E, N, irs):
    """Ep01's music_track, plus pieces from a file of this production ("file", relative to ep01-shorts: a score made here)"""
    takes = {}; out = np.zeros((N, 2)); log = []; marks = {}
    for p in sorted(pieces, key=lambda p: 'splice_to' in p):
        key = p.get('file') or p['take']
        if key not in takes:
            takes[key] = load(os.path.join(SH, p['file'])) if p.get('file') else load(os.path.join(EP01, 'audio', 'score', p['take'] + '.mp3'))
        i0, seg, line = mf.place_piece(p, takes[key], E, N, marks)
        seg = mf.filt(seg, p, irs)[:N - i0]
        out[i0:i0 + len(seg)] += seg; log.append(line)
    log.sort()
    return out, log, marks


def clock(P, words):
    K = json.load(open(P['cues'])); assert K.get('fps', FPS) == FPS, 'the sheet is not at 24 fps'
    E = mf.Clock(words); E['_zero'] = 0.0
    for c in K.get('cues', []): E[c['id']] = c['frame'] / FPS if 'frame' in c else float(c['t'])
    for c in K.get('cuts', []): E.setdefault('cut.' + str(c.get('shot', c.get('id', c['frame']))), c['frame'] / FPS)
    frames = int(K['frames']); E['end'] = frames / FPS
    stale = []
    vo_s = round(sf.info(P['vo']).duration, 2)
    m = re.search(r'([\d.]+) s\)', str(K.get('vo', '')))
    if m and abs(float(m.group(1)) - vo_s) > 0.01: stale.append(f'the sheet is synced to a {m.group(1)} s vo.wav; this one is {vo_s} s')
    return E, K, frames, stale


def mix(short):
    a = sys.argv[1:]; fast = '--fast' in a
    C = json.load(open(paths(short)['plan'])); P = paths(short, C)
    bx.CEIL = mf.WAV_CEIL
    words = json.load(open(P['words']))
    E, K, frames, stale = clock(P, words)
    N = int(round(frames / FPS * SR))
    print(f'{short}: picture {frames} frames = {N / SR:.4f} s; vo.wav {sf.info(P["vo"]).duration:.4f} s', flush=True)
    for s in stale: print('  STALE CLOCK:', s, flush=True)
    # ---- voice
    vo_raw = load(P['vo'], 1)[:, 0]
    vo_proc, V_info = bx.voice_chain(vo_raw, C['voice'])
    Lv = lufs(np.stack([vo_proc, vo_proc], 1)); vpk = np.abs(vo_proc).max(); V_info['lufs_after_chain'] = round(Lv, 2)
    voice = np.zeros(N); n = min(N, len(vo_proc)); voice[:n] = vo_proc[:n]
    tail = vo_raw[N:]; V_info['cut_from_vo_tail_peak_dbfs'] = round(db(np.abs(tail).max() + 1e-12), 1) if len(tail) else None
    assert not len(tail) or np.abs(tail).max() < undb(-60), 'the narration runs past the picture'
    spans = [(w['t0'], w['t1']) for w in words]
    voiced = bx.activity(spans, N, pre=0.0, post=0.0)
    # ---- effects (Ep01's loop, one sheet)
    sfx = {}
    def snd(name):
        if name not in sfx: sfx[name] = sf.read(sfx_path(name), always_2d=True)[0].mean(axis=1)
        return sfx[name]
    irs = {k: reverb_ir(r, i + 3) for i, (k, r) in enumerate(C.get('reverb', {}).items())}
    W = lambda c: max(0, int(np.floor(mf.ev(c['at'], E) * FPS + 1e-6)))
    cues = sorted(mf.expand(each(C['cues'], E)), key=lambda c: mf.ev(c['at'], E))
    classes = C['classes']; gov = {}
    for _pass in range(1 if fast else 4):
        fx = np.zeros((N, 2)); rows = []; placed = []
        for ci, c in enumerate(cues):
            x = snd(c['sound']).copy()
            if c.get('skip_s'):
                x = x[int(c['skip_s'] * SR):].copy(); f = int(0.005 * SR); x[:f] *= np.sin(np.linspace(0, np.pi / 2, f)) ** 2
            if c.get('rate'):                     # varispeed, as Ep01's: below 1 is slower and bigger
                from fractions import Fraction
                fr = Fraction(1 / c['rate']).limit_denominator(16); x = signal.resample_poly(x, fr.numerator, fr.denominator)
            if c.get('lp'): x = bx.lp(x, c['lp'])
            hpf = c.get('hp', C.get('hp_default'))
            if hpf: x = bx.hp(x, hpf)
            t = mf.ev(c['at'], E) + c.get('delay_s', 0.0)
            al = c.get('align', 'peak')
            off = {'peak': peak_time(x), 'start': 0.0, 'end': end_time(x), 'onset': attack(x), 'main': mf.main_attack(x)}[al]
            t0 = t - off; i0 = int(round(t0 * SR))
            if i0 < 0: x = x[-i0:].copy(); i0 = 0
            if c.get('until'):
                n = max(1, int(round((mf.ev(c['until'], E) - i0 / SR) * SR))); x = x[:n].copy(); f = min(int(0.015 * SR), n)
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
                y = np.vstack([y, np.zeros((len(wet) - len(y), 2))]) + wet; y = y[:N - i0]
            fx[i0:i0 + len(y)] += y; placed.append((ci, i0, y))
            rows.append({'sound': c['sound'], 'at': c['at'], 't': round(t, 4), 'frame': W(c), 'start': round(t0, 4), 'align': al,
                         'class': c['class'], 'rel_db': rel, 'on_word': on_word, 'gain_db': round(float(g_db), 1), 'peak_capped': bool(capped),
                         'pan': pp, 'verb': c.get('verb'), 'governor_db': round(gov.get(ci, 0.0), 2), 'why': c.get('why', '')})
            if c.get('mark'): E['_attack_' + c['mark']] = t0 + attack(x)
        # ---- music (Ep01's score, placed piece by piece)
        M = C['music']
        if M.get('pieces'):
            music, mlog, marks = music_track(M['pieces'], E, N, irs)
            music, m_dyn = bx.bus_comp(music, **M['dyn'])
            Lm = lufs(music)
            stc = loud_curve(music, 3.0); live = stc > -60
            ride = np.where(live, np.clip(M['ride'] * (Lm - stc), -4, 4), 0.0)
            act = bx.activity(spans, N)
            target = np.full(N, Lv - M['under_voice_lu'] + M['gap_swell_db']); target[act] = Lv - M['under_voice_lu']
            for h0, h1, d, _why in M.get('hold', []):
                target[int(mf.ev(h0, E) * SR):int(mf.ev(h1, E) * SR)] = Lv - M['under_voice_lu'] + d
            gdb = bx.smooth_db(target) - Lm + ride
            for p in M['pieces']:
                if p.get('trim_db'):
                    k0, k1 = (int(v * SR) for v in marks[p['name']]['timeline']); gdb[k0:k1 + int(0.05 * SR)] += p['trim_db']
            ducks = []
            for at, pre, post, depth, _why in M.get('duck', []):
                t = mf.ev(at, E); k0, k1 = int((t - pre) * SR), int((t + post) * SR); r = int(0.06 * SR)
                env = np.zeros(N); env[k0:k1] = 1.0; env[max(0, k0 - r):k0] = np.linspace(0, 1, k0 - max(0, k0 - r)); env[k1:k1 + r] = np.linspace(1, 0, len(env[k1:k1 + r]))
                gdb -= depth * env; ducks.append([round(t, 3), round(t - pre, 3), round(t + post, 3), depth])
            music = music * undb(gdb)[:, None]
        else:
            music, mlog, marks, m_dyn, ducks = np.zeros((N, 2)), [], {}, None, []
        # ---- beds
        bed = np.zeros((N, 2)); bedlog = []; bed_gain = []
        for b in C.get('beds', []):
            x = snd(b['sound']); i0 = int(round(mf.ev(b['from'], E) * SR))
            i1 = int(round((mf.cut_time(b['cut_at'], E) if b.get('cut') == 'dead' else mf.ev(b['to'], E)) * SR))
            o = int(round(mf.ev(b['offset_s'], E) * SR)) if b.get('offset_s') else 0   # Short 07: a bed that carries on from where it was
            if 'ends_on_src' in b:                # Short 07: the bed's last sample is the one just before this point of the sound,
                o = int(round(b['ends_on_src'] * SR)) - (i1 - i0)   # so the end runs on into a bed that starts there (the loop to frame 0)
                assert i1 - i0 <= len(x) - SR, 'ends_on_src needs a bed shorter than one pass of its loop'
            y = np.stack([loop(x, i1 - i0, start=o % len(x)), loop(x, i1 - i0, start=(o + len(x) // 2) % len(x))], 1)
            if b.get('cyclic_to'):                # Short 07: the bed's head [from, cyclic_to) made a seamless cycle: its first
                P_ = int(round((mf.ev(b['cyclic_to'], E) - mf.ev(b['from'], E)) * SR))   # cyclic_xf_s crossfade from what
                X_ = int(round(b.get('cyclic_xf_s', 0.5) * SR))   # follows the head into the head's own start, so the head's
                assert P_ + X_ <= len(y)          # end runs on into its start (and, as it is, into the rest of the bed)
                w = np.linspace(0, np.pi / 2, X_)[:, None]
                y[:X_] = y[:X_] * np.sin(w) + y[P_:P_ + X_] * np.cos(w)
            if b.get('lp'): y = bx.lp(y, b['lp'])
            if b.get('hp'): y = bx.hp(y, b['hp'])
            # "same_gain_as": k (an earlier bed's index) takes that bed's gain, not its own loudness match, so a bed that
            # carries on from another (offset_s, ends_on_src) joins it with no step in level
            g = bed_gain[b['same_gain_as']] if 'same_gain_as' in b else undb(Lv + b['rel_lu'] - lufs(y))
            bed_gain.append(g); y *= g
            if b.get('cut') == 'dead': f = int(0.003 * SR); y[-f:] *= ramp(f, False)
            else: f = int(b.get('fade_out_s', 0.010) * SR); y[-f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
            if b.get('fade_in_to'):
                k = int(round((mf.ev(b['fade_in_to'], E) - mf.ev(b['from'], E)) * SR)); y[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None] ** 2
            else:
                f = int(b.get('fade_in_s', 0.25) * SR); y[:f] *= np.sin(np.linspace(0, np.pi / 2, f))[:, None] ** 2
            bed[i0:i1] += y
            bedlog.append(f"{i0 / SR:7.3f}-{i1 / SR:7.3f}  {b['sound']} at {b['rel_lu']} LU against the voice" + (', cut dead' if b.get('cut') == 'dead' else ''))
        # ---- replays (Short 07: "Reuse the same 48 frames ... Keep the crop, light, sound and blink identical"): the
        # beds and effects of a span of the mix copied sample for sample onto a later span (the voice and music are not)
        for r in C.get('replay', []):
            a0, a1 = (int(round(mf.ev(v, E) * SR)) for v in r['src']); c0 = int(round(mf.ev(r['at'], E) * SR)); n = min(a1 - a0, N - c0)
            for st in r.get('stems', ['bed', 'fx']):
                arr = {'bed': bed, 'fx': fx}[st]; arr[c0:c0 + n] = arr[a0:a0 + n]
            bedlog.append(f"{c0 / SR:7.3f}-{(c0 + n) / SR:7.3f}  replay of {a0 / SR:.3f}-{(a0 + n) / SR:.3f} ({', '.join(r.get('stems', ['bed', 'fx']))}), sample for sample")
        voice2 = np.stack([voice, voice], 1)
        if fast: break
        out, gain_db, g = bx.master(voice2 + music + fx + bed); del out
        gr = -20 * np.log10(g); worst = 0.0
        for ci, i0, y in placed:
            k = i0 + int(np.argmax(np.abs(y).max(axis=1)))
            d = float(gr[max(0, k - 480):k + 480].max()); lim = cues[ci].get('lim_fx', mf.LIM_FX)
            if d > lim and float(np.abs(y[max(0, k - i0 - 240):k - i0 + 240]).max()) * undb(gain_db) > 0.3 * undb(bx.CEIL):
                gov[ci] = gov.get(ci, 0.0) + (d - lim + 0.2); worst = max(worst, d)
        print(f'  governor pass {_pass + 1}: worst {worst:.2f} dB, {len(gov)} effects turned down', flush=True)
        if worst == 0.0: break
    # ---- the delivery: the ceiling comes down until the AAC encode itself is at or under AAC_MAX
    pre = voice2 + music + fx + bed; ceil = mf.WAV_CEIL; enc = []
    for _try in range(1 if fast else 8):
        bx.CEIL = ceil
        out, gain_db, g = bx.master(pre)
        sf.write(P['wav'], out, SR, subtype='PCM_24')
        if fast: break
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', P['wav'], '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', P['m4a']], check=True)
        dec = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', P['m4a'], '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], capture_output=True, check=True).stdout
        tp_dec = db(mf.true_peaks(np.frombuffer(dec, np.float32).reshape(-1, 2).astype(np.float64)).max())
        tp_ff = ebur128(P['m4a'])['true_peak_dbtp']
        enc.append({'wav_ceiling_dbtp': round(ceil, 2), 'aac_true_peak_dbtp': round(tp_dec, 2), 'aac_ffmpeg_peak_dbtp': tp_ff})
        print('   AAC check', enc[-1], flush=True)
        if max(tp_dec, tp_ff) <= mf.AAC_MAX: break
        ceil -= 0.1
    S = {k: v * undb(gain_db) * g[:, None] for k, v in (('vo', voice2), ('music', music), ('fx', fx), ('bed', bed))}
    # ---- measure
    vc = loud_curve(S['vo'], 0.4); mc = loud_curve(S['music'], 0.4)
    sp = voiced & (vc > -50); under = (vc - mc)[sp & (mc > -70)]
    for r, (ci, i0, y) in zip(rows, placed):
        ym = y * undb(gain_db) * g[i0:i0 + len(y)][:, None]
        lc = loud_curve(ym, 0.1); k = int(np.argmax(lc)); i = i0 + k
        w0, w1 = max(0, i - int(0.3 * SR)), min(N, i + int(0.3 * SR))
        r['fx_loud_db'] = round(float(lc.max()), 1)
        ref = max(float(vc[w0:w1].max()), float(mc[w0:w1].max()))
        r['over_voice_or_music_db'] = round(float(lc.max() - ref), 1) if ref > -60 else None
        ta = r['start'] + attack(ym.mean(axis=1)); r['attack_s'] = round(ta, 4); r['attack_frame'] = int(np.floor(ta * FPS + 0.01))
        tm = r['start'] + mf.main_attack(ym.mean(axis=1)); r['main_s'] = round(tm, 4); r['main_frame'] = int(np.floor(tm * FPS + 0.01))
        r['unmasked_db'], r['unmasked_band_hz'] = unmasked(ym, i0, out, k)
    gr = -20 * np.log10(g); lim = []
    for i in np.argsort(gr)[::-1][:20000]:
        if gr[i] < 0.5 or len(lim) >= 12: break
        if all(abs(i / SR - l['t']) > 0.08 for l in lim):
            lim.append({'t': round(i / SR, 3), 'db': round(float(gr[i]), 2),
                        'what': max(S, key=lambda k: float(np.abs(S[k][max(0, i - 240):i + 240]).max()))})
    off_frame = [r for r in rows if r['align'] in ('onset', 'main') and (r['main_frame'] if r['align'] == 'main' else r['attack_frame']) != r['frame']]
    rep = {'about': f'tools/mix_shorts.py {short}; plan {os.path.relpath(P["plan"], SH)}; clock {os.path.relpath(P["cues"], SH)}',
           'fast_preview': fast, 'stale_clock': stale, 'duration_s': N / SR, 'samples': N, 'frames': frames,
           'integrated_lufs': round(lufs(out), 2), 'true_peak_dbtp': round(db(mf.true_peaks(out).max()), 2), 'master_gain_db': round(float(gain_db), 2),
           'limiter_max_db': round(float(gr.max()), 2), 'limiter_over_1db_ms': int((gr > 1.0).sum() / SR * 1000), 'limiter_deepest': lim,
           'stems_lufs': {k: round(lufs(v), 2) for k, v in S.items()},
           'voice_over_music_lu_while_speaking': ({'median': round(float(np.median(under)), 1), 'p10': round(float(np.percentile(under, 10)), 1),
                                                   'p90': round(float(np.percentile(under, 90)), 1)} if len(under) else None),
           'mono_lufs': round(lufs(np.repeat(out.mean(axis=1, keepdims=True), 2, 1)), 2),
           'lr_correlation': round(float(np.corrcoef(out[:, 0], out[:, 1])[0, 1]), 3),
           'voice': V_info, 'music_dyn': m_dyn, 'music_edit': mlog, 'music_pieces': marks, 'music_ducks': ducks, 'beds': bedlog,
           'off_frame': [{'at': r['at'], 'sound': r['sound'], 'frame': r['frame'], 'attack_frame': r['attack_frame'], 'main_frame': r['main_frame']} for r in off_frame],
           'cues': rows,
           'aac': {'encoder': 'ffmpeg aac 256k 48 kHz (the mp4 carries this encode, stream-copied)', 'max_dbtp': mf.AAC_MAX, 'tries': enc}}
    if not fast:
        os.makedirs(P['stems'], exist_ok=True)
        for k, v in S.items(): sf.write(os.path.join(P['stems'], f'{short}_{k}.flac'), v, SR, subtype='PCM_24')
        sf.write(P['flac'], out, SR, subtype='PCM_24')
    rep['file'] = os.path.relpath(P['wav'], SH); rep['ffmpeg_ebur128'] = ebur128(P['wav'])
    print(f"== {rep['integrated_lufs']} LUFS, {rep['true_peak_dbtp']} dBTP, limiter {rep['limiter_max_db']} dB ({rep['limiter_over_1db_ms']} ms over 1 dB); "
          f"ffmpeg {rep['ffmpeg_ebur128']}; stems {rep['stems_lufs']}")
    print('   limiter deepest', [(l['t'], l['db'], l['what']) for l in lim])
    print('   voice over music while speaking', rep['voice_over_music_lu_while_speaking'], '| mono', rep['mono_lufs'], 'corr', rep['lr_correlation'])
    print('   off-frame onset/main cues:', len(off_frame))
    for line in mlog + bedlog: print('  ', line)
    for r in rows:
        print(f"   {r['t']:7.3f} f{r['frame']:4d} {r['sound']:13s} {r['class']:7s} rel {r['rel_db']:6.1f}{' word' if r['on_word'] else '     '} gain {r['gain_db']:6.1f}"
              f"{' capped' if r['peak_capped'] else '       '}{' gov ' + str(r['governor_db']) if r['governor_db'] else ''} unmasked {r['unmasked_db']} dB")
    json.dump(rep, open(P['report'], 'w'), indent=1, default=float)
    if '--mux' in a and not fast:
        tmp = P['mp4'][:-4] + '.mux_tmp.mp4'
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', P['picture'], '-i', P['m4a'], '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy',
                        '-movflags', '+faststart', tmp], check=True)     # no -shortest: with stream copy it drops the last frames
        vmd5 = [md5(f) for f in (P['picture'], tmp)]
        assert vmd5[0] == vmd5[1], 'the muxed video stream differs from the picture'
        os.replace(tmp, P['mp4']); print('mux', os.path.relpath(P['mp4'], SH), 'from', os.path.relpath(P['picture'], SH))
        rep['mp4'] = {'file': os.path.relpath(P['mp4'], SH), 'ffmpeg_ebur128': ebur128(P['mp4'])}
        print('   mp4', rep['mp4']); json.dump(rep, open(P['report'], 'w'), indent=1, default=float)
    if os.path.exists(P['m4a']): os.remove(P['m4a'])
    return rep


def md5(f, stream='0:v:0'):
    return subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-map', stream, '-c', 'copy', '-f', 'md5', '-'],
                          capture_output=True, text=True, check=True).stdout.strip()


def remux(short, src=None):
    """a picture fix that moved no cue: put the delivered AAC, stream-copied (never re-encoded, so the loudness and peak
    stay as measured), on the current picture, into out/shortNN_clean.mp4. The AAC comes from _clean itself, or from src"""
    C = json.load(open(plan_path(short))); P = paths(short, C); src = src or P['mp4']
    frames = json.load(open(P['cues']))['frames']
    pv = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets',
                             '-of', 'csv=p=0', P['picture']], capture_output=True, text=True, check=True).stdout)
    assert pv == frames, f'the picture has {pv} frames, the cue sheet {frames}: a length change needs a re-mix, not a remux'
    tmp = P['mp4'][:-4] + '.mux_tmp.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', P['picture'], '-i', src, '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy',
                    '-movflags', '+faststart', tmp], check=True)
    assert md5(tmp) == md5(P['picture']), 'the muxed video stream differs from the picture'
    assert md5(tmp, '0:a:0') == md5(src, '0:a:0'), 'the AAC stream changed'
    os.replace(tmp, P['mp4'])
    rep = json.load(open(P['report'])); rep['mp4'] = {'file': os.path.relpath(P['mp4'], SH), 'ffmpeg_ebur128': ebur128(P['mp4']),
                                                       'remuxed_from': os.path.relpath(src, SH), 'video_md5': md5(P['mp4'])}
    json.dump(rep, open(P['report'], 'w'), indent=1, default=float)
    print('remux', rep['mp4'], flush=True)


# ------------------------------------------------------------------ hearing it
def context(stems, t):
    i0, i1 = int(max(0, t - 0.3) * SR), int((t + 0.3) * SR)
    lv = {k: loud_curve(v[i0:i1], 0.1).max() if i1 > i0 else -99 for k, v in stems.items()}
    if lv.get('vo', -99) > lv.get('music', -99) - 6 and lv.get('vo', -99) > -40: return 'a man talking calmly'
    if lv.get('music', -99) > -45: return 'quiet music'
    return 'a quiet room'


def mp4_checks(P, rep):
    probe = lambda f, s: json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', s, '-count_packets', '-show_entries',
                                                    'stream=codec_name,nb_read_packets,duration,sample_rate,channels,bit_rate',
                                                    '-of', 'json', f], capture_output=True, text=True, check=True).stdout)['streams'][0]
    v, a = probe(P['mp4'], 'v:0'), probe(P['mp4'], 'a:0')
    m = {'file': os.path.relpath(P['mp4'], SH), 'video_frames': int(v['nb_read_packets']), 'video_s': float(v['duration']),
         'audio': f"{a['codec_name']} {a['sample_rate']} Hz {a['channels']} ch {round(int(a.get('bit_rate', 0)) / 1000)} kb/s", 'audio_s': float(a['duration']),
         'picture_frames': int(probe(P['picture'], 'v:0')['nb_read_packets'])}
    m['video_md5'], m['picture_md5'] = md5(P['mp4']), md5(P['picture']); m['video_identical'] = m['video_md5'] == m['picture_md5']
    y, w = load(P['mp4']), load(P['wav'])
    m['integrated_lufs'] = round(lufs(y), 2); m['true_peak_dbtp'] = round(float(db(mf.true_peaks(y).max())), 2); m['ffmpeg_ebur128'] = ebur128(P['mp4'])
    lags = []
    for c in rep['cues']:
        if c['class'] not in ('story', 'hero'): continue
        i0 = int((c['attack_s'] - 0.05) * SR); n = int(0.25 * SR)
        if i0 < 480 or i0 + n + 480 > min(len(y), len(w)): continue
        d = int(np.argmax(np.correlate(y[i0 - 480:i0 + n + 480].mean(axis=1), w[i0:i0 + n].mean(axis=1), mode='valid'))) - 480
        lags.append({'at': c['at'], 'sound': c['sound'], 't': c['attack_s'], 'lag_samples': d})
    m['aac_lag_samples'] = {'events': len(lags), 'max_abs': max((abs(l['lag_samples']) for l in lags), default=None),
                            'nonzero': [l for l in lags if l['lag_samples']]}
    print('mp4:', {k: v for k, v in m.items() if k != 'aac_lag_samples'}, '| lag', {k: v for k, v in m['aac_lag_samples'].items() if k != 'nonzero'}, flush=True)
    return m


def listen(short):
    from earshot import api
    sys.path.insert(0, os.path.join(SH, 'tools'))
    import vo_shorts as V                     # Ep01's word rules (and 2016 said as "twenty sixteen")
    C = json.load(open(paths(short)['plan'])); P = paths(short, C)
    rep = json.load(open(P['report'])); res = {'about': f'tools/mix_shorts.py {short} --listen on {os.path.relpath(P["wav"], SH)}'}
    r = V.vo.transcribe(V.vo.load(P['wav'], 16000))
    ref = [w for l in V.lines(short) for w in V.norm_words(l['text'])]
    errs, ops = V.vo.word_errors(ref, V.norm_words(r['text']))
    res['whisper'] = {'word_errors': errs, 'words': len(ref), 'ops': ops, 'heard': r['text'].strip()}
    print('whisper:', errs, 'of', len(ref), ops, flush=True); V.vo._ASR.clear()
    stems = {k: load(os.path.join(P['stems'], f'{short}_{k}.flac')) for k in ('vo', 'music', 'fx', 'bed')}
    res['effects'] = []
    for c in rep['cues']:
        what = c.get('what') or WHAT.get(c['sound'])
        if c['class'] not in ('story', 'hero') or not what: continue
        ctx = context(stems, c['t'])
        s0 = max(0.0, c['start'] - 0.05); s1 = min(rep['duration_s'], max(c['t'] + 0.45, s0 + 0.6))
        m = api.match(P['wav'], f'{ctx} and {what}', alts=[f'{ctx} alone', f'{ctx} and a drum hit'], start=s0, end=s1)
        e = {'sound': c['sound'], 'at': c['at'], 't': c['t'], 'frame': c['frame'], 'attack_frame': c['attack_frame'], 'context': ctx,
             'unmasked_db': c['unmasked_db'], 'p': round(m['p_vs_alts'], 3), 'z': round(m['z'], 2), 'alts': {x['query']: round(x['p'], 3) for x in m['alts']}}
        res['effects'].append(e)
        print(f"{c['sound']:12s} {str(c['at']):22s} {c['t']:6.2f}s over '{ctx}': {100 * e['p']:.0f} % (z {e['z']:+.1f}), unmasked {c['unmasked_db']} dB", flush=True)
    if os.path.exists(P['mp4']):
        res['mp4'] = mp4_checks(P, rep)
        sheet = {'fps': FPS, 'events': [{'f': c['frame'], 'kind': 'foley', 'id': f"{c['at'] if isinstance(c['at'], str) else c['at'][0]}:{c['sound']}"}
                                        for c in rep['cues'] if c['align'] in ('onset', 'main')]}
        tl = api.timeline(P['mp4'], cues=sheet)
        res['timeline'] = tl.get('summary') if isinstance(tl, dict) else str(tl)
        if isinstance(tl, dict):
            for k in ('sync', 'cuts'):
                if k in tl: res[k] = tl[k]
        print(str(res['timeline'])[:2000])
    else:
        res['timeline'] = f'not run: {os.path.relpath(P["mp4"], SH)} does not exist yet'
    json.dump(res, open(P['listen'], 'w'), indent=1, default=str)


if __name__ == '__main__':
    short = sys.argv[1]; assert short in SHORTS, f'one of {SHORTS}'
    if '--remux' in sys.argv:                   # --remux [--from out/shortNN.mp4]: the picture changed, no cue moved
        a = sys.argv; remux(short, os.path.join(SH, short, a[a.index('--from') + 1]) if '--from' in a else None); sys.exit()
    if not ('--listen' in sys.argv and '--only-listen' in sys.argv): mix(short)
    if '--listen' in sys.argv: listen(short)
