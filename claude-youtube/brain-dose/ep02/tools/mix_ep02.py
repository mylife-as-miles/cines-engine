#!/usr/bin/env python3
"""Mix the whole of Brain Dose Ep02, "Is Your Past Really Controlling You?", from the cue sheets and the score plan: one pass.

  /home/user/leonxlnx/earshot/.venv/bin/python tools/mix_ep02.py [--make] [--fast]
      -> audio/ep02_mix.wav (48 kHz stereo 24-bit, the picture's length: design/acts.json's last frame),
         audio/mix_report.json (loudness, true peak, length, every cue -> sound, the skipped cues and why)
      --make  remake Ep02's own sounds (audio/sfx/*.flac); they are made anyway when missing
      --fast  one master pass, no limiter governor (a quick listen; never a delivery)

Reads, at mix time: audio/vo/vo.wav and words.json (never copied: a fix pass may replace them), design/acts.json and
whatever design/cues_act<n>.json exist (re-run when a sheet lands or changes), audio/sung/picks/*.wav.

Adapted from Ep01 (ep01/tools/mix_ep01_full.py and the pilot mixer it imports): the voice chain, the effect classes
against the voice (the loudest 100 ms at the class, over_words_db more on a word), the peak cap under the voice's peak,
looped beds with crossfades, the limiter governor, the true-peak master (-14 LUFS) and the BS.1770 meter. Added here:
- every `foley` cue is mapped to a sound by its `what` text (cue_rule); `song` cues place Nora's picks, each fitted to
  its syllable times by a pitch track (the fit's error per syllable is reported), and the plain six-note tones;
- the sound library is Ep01's audio/sfx (hits aligned by plan.json's peak_s); what Ep01 has nothing close to is made
  here, once, into Ep02's audio/sfx (earshot designs, no network, no paid generation; or numpy): see MADE;
- room tone (Ep01's bedroom room.flac) under the whole episode; the fan, the machine's motor and the lab tone are beds
  drawn from the cues, ducked while words are spoken.
- times in the score plan and VO_CLICKS are events (Clock): a number, "w:LINE:word[:end]" (the first word of LINE in
  audio/vo/words.json starting so; a number for the k-th word, -1 the last), "act:N:t0|t1", "take:KEY" (the take block),
  "cue:ID", or [event, offset]; so they follow the narration and the cue sheets when those are re-timed.
- the score (Composer): audio/score_plan.json `placement`, the Lyria takes in audio/score/ placed piece by piece; a piece
  longer than its take loops back by a whole number of bars (the jump whose chroma matches best, onset-aligned, 1.5 s
  equal-power crossfade; never stretched); pieces crossfade at act and section boundaries. The music bus is Ep01's
  (mix_ep01_full.py): bus compression, `under_voice_lu` under the voice while it speaks, `gap_swell_db` in the pauses,
  the 3 s ride, holds; then `outs` take it to silence under Nora's singing (she sings alone): every placed pick and plain
  tone makes its own out (auto_outs), and the plan adds the holds around them.
      --ceil X  the wav's true-peak ceiling in dBTP (default CEIL), to bring the AAC under -2.0 dBTP
"""
import glob, json, os, re, sys, tempfile, time
import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__)); EP02 = os.path.dirname(HERE)
EP01 = os.path.join(os.path.dirname(EP02), 'ep01')
sys.path.insert(0, os.path.join(EP01, 'tools'))
import mix_ep01_full as mf                              # noqa: E402  (patches build_mix.true_peaks to 20 s blocks)
from mix_ep01 import bx, SR, lufs, loud_curve, ebur128, pan, peak_time, undb, db, attack, loop, reverb_ir, load  # noqa: E402
import foley_ep01 as fe                                 # noqa: E402  (finish, mono: Ep01's way of finishing a sound)

A = lambda *p: os.path.join(EP02, *p)
S1 = lambda *p: os.path.join(EP01, 'audio', 'sfx', *p)
FPS = 24
CEIL = -2.3            # the wav's true-peak ceiling: under -2.0 dBTP, and the AAC 256k encode overshoots it by 0.15-0.3 dB
LIM_FX = 2.0           # an effect may drive the master limiter this deep, no deeper
VOICE = {'hp': 70, 'comp_ratio': 3.0, 'comp_below_p95_db': 7.0, 'attack_s': 0.004, 'release_s': 0.12, 'plr_db': 10.0,
         'deess': {'f': 4500, 'pct': 80, 'ratio': 1.0, 'max_db': 10}}            # Ep01's chain: the same narrator
CLASSES = {'hero': -4.0, 'story': -7.0, 'small': -12.0, 'texture': -19.0}        # an effect's loudest 100 ms, LU from the voice
OVER_WORDS_DB = -5.0   # more when the effect's loudest moment lands on a spoken word
VO_CLICKS = [(['w:N33:been:end', 0.194], 'a mouth click in the gap between "been" and "trying" (N33; 437.763 s in v3), -19.8 dBFS in the scored mix')]   # softened here, never in audio/vo
ROOM_HEAD_DB = 8.0     # the room tone is this much up from frame 0 to the first narrated word (a sound-first cold open), back over 1.5 s
AUTO_OUT = {'pre_s': 0.25, 'fade_s': 0.6, 'post_s': 0.3, 'back_s': 1.0}   # the score's silence around each placed pick / tone


def plain(s): return re.sub(r"[^a-z0-9']", '', s.lower())


class Clock:
    """events -> seconds on the episode clock (see the docstring)"""
    def __init__(self, words, acts, cues, take):
        self.words, self.acts, self.cues, self.take = words, {a_['act']: a_ for a_ in acts['acts']}, {c['id']: c['t'] for c in cues}, take or {}

    def __call__(self, spec):
        if spec is None or isinstance(spec, (int, float)): return spec
        if isinstance(spec, list): return self(spec[0]) + (float(spec[1]) if len(spec) > 1 else 0.0)
        kind, *rest = spec.split(':')
        if kind == 'w':
            line, w = rest[0], rest[1]; ws = [x for x in self.words if x['line'] == line]
            x = ws[int(w)] if re.fullmatch(r'-?\d+', w) else next(x for x in ws if plain(x['w']).startswith(plain(w)))
            return float(x['t1'] if rest[2:] == ['end'] else x['t0'])
        if kind == 'act': return float(self.acts[int(rest[0])][rest[1]])
        if kind == 'take': return float(self.take[rest[0]])
        if kind == 'cue': return float(self.cues[rest[0]])
        raise KeyError(spec)
HP_DEFAULT = 80
SUNG_TRIM_DB = -6.0    # Nora's sung picks, 6 dB down from their rel_lu (author, after preview 4c: 'reduce the song further')
BED_DUCK_DB = 4.0      # the fan / motor / lab beds dip this much while words are spoken
PAN_W = 0.25           # screen x 0-1920 -> pan -0.25..+0.25 (gentle)
REVERB = {'class': {'rt60_s': 0.7, 'predelay_s': 0.015, 'lp_hz': 6000, 'hp_hz': 200},
          'room': {'rt60_s': 0.45, 'predelay_s': 0.01, 'lp_hz': 6000, 'hp_hz': 250}}
SONG_AT = [0, 0.5, 1, 2, 2.5, 3, 4]                     # src/ep02_common.js EP.SONG.at, in beats (72 BPM)
SONG_LEN = [0.5, 0.5, 1, 0.5, 0.5, 1, 3]
SONG_NOTE = ['D4', 'E4', 'G4', 'A4', 'G4', 'E4', 'D4']
SONG_SYLL = ['lit', 'tle', 'boat', 'car', 'ry', 'me', 'home']
BEAT = 60 / 72
HZ = {'D4': 293.66, 'E4': 329.63, 'G4': 392.00, 'A4': 440.00}
MIDI = {'D4': 62, 'E4': 64, 'G4': 67, 'A4': 69}


# ------------------------------------------------------------------ Ep02's own sounds (only what Ep01 has nothing close to)
def _es(**kw):
    from earshot import api
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'x.wav'); api.make(out=p, mono=True, **kw); return fe.mono(p)


def _fade(y, fin=0.0, fout=0.0): return fe.fade(y, fin, fout)


def _motor():
    n = 12 * SR; t = np.arange(n) / SR; rng = np.random.default_rng(11)
    hum = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((100, 1.0), (200, 0.45), (300, 0.22), (400, 0.10), (500, 0.05)))
    tooth = 1 + 0.16 * np.sin(2 * np.pi * 2.5 * t)                     # the gear's slow tooth beat (30 in the loop)
    whine = 0.04 * np.sin(2 * np.pi * 733.25 * t) * (1 + 0.5 * np.sin(2 * np.pi * 0.25 * t))
    nz = bx.lp(rng.standard_normal(n), 350); nz *= 0.35 / np.sqrt((nz ** 2).mean())
    return (hum / np.sqrt((hum ** 2).mean()) * 0.5 * tooth + whine + nz)


def _lab():
    n = 10 * SR; t = np.arange(n) / SR
    return 0.5 * np.sin(2 * np.pi * 440 * t) + 0.35 * np.sin(2 * np.pi * 440.5 * t) + 0.12 * np.sin(2 * np.pi * 880 * t)


def _bus():
    n = int(4.6 * SR); t = np.arange(n) / SR; rng = np.random.default_rng(7); tc = 2.3
    env = np.exp(-0.5 * ((t - tc) / 0.8) ** 2)
    fac = 1 + 0.035 * -np.tanh((t - tc) / 0.5)                         # doppler, a bus is slow
    ph = 2 * np.pi * np.cumsum(46.0 * fac) / SR
    eng = sum(np.sin(k * ph) / k ** 1.2 for k in range(1, 14)); eng /= np.sqrt((eng ** 2).mean())
    rum = bx.lp(rng.standard_normal(n), 220); rum /= np.sqrt((rum ** 2).mean())
    tyre = bx.hp(bx.lp(rng.standard_normal(n), 2200), 500); tyre /= np.sqrt((tyre ** 2).mean())
    y = (0.5 * eng + 0.7 * rum + 0.25 * tyre * env ** 0.5) * env
    return bx.lp(y, 1300)                                               # heard through the closed window


def _ratchet():
    n = int(1.9 * SR); y = np.zeros(n); rng = np.random.default_rng(5); t = 0.0; k = 0
    while t < 1.75:
        a = 0.4 + 0.6 * t / 1.75; m = int(0.008 * SR); tt = np.arange(m) / SR
        click = rng.standard_normal(m) * np.exp(-tt / 0.0012) + 0.6 * np.sin(2 * np.pi * (2700 + 300 * t) * tt) * np.exp(-tt / 0.004)
        i = int(t * SR); y[i:i + m] += a * click[:n - i]; k += 1
        t += 0.11 * (0.42 ** (t / 1.75))                                 # the winding speeds up as the spring tightens
    return bx.hp(y, 1200)


def _beep():
    n = int(0.14 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 1046.5 * t) + 0.15 * np.sin(2 * np.pi * 2093 * t)
    return _fade(y, 0.006, 0.03)


def _tone(note):
    def f():
        f0 = HZ[note]; n = int(1.6 * SR); t = np.arange(n) / SR
        y = sum((1 / k ** 1.7) * np.sin(2 * np.pi * f0 * k * np.sqrt(1 + 0.0004 * k * k) * t) * np.exp(-t * (1.1 + 0.7 * k)) for k in range(1, 9))
        return _fade(y, 0.004, 0.05)
    return f


def _seal():
    st = _es(sound='stamp/press', seed=1); hk = sf.read(S1('hook.flac'))[0]
    if hk.ndim > 1: hk = hk.mean(axis=1)
    i = int(round((peak_time(st) - peak_time(hk)) * SR)); y = np.zeros(max(len(st), i + len(hk))); y[:len(st)] += st
    y[max(0, i):max(0, i) + len(hk)] += 0.55 * hk[max(0, -i):] / np.abs(hk).max() * np.abs(st).max()
    return y


def _kid_laugh():
    """one boy laughing, three bursts (CC0: Freesound 365632 by OBXJohn, 'Boy or Young Child Laughing', its HQ preview,
    1.15-2.50 s; fetched by tools/fetch_cc0_ep02.py into audio/gen, credited in audio/CREDITS.md)"""
    y, sr = sf.read(A('audio', 'gen', 'cc0_365632.wav'), always_2d=True); y = y.mean(axis=1)
    if sr != SR:
        import soxr; y = soxr.resample(y, sr, SR)
    y = bx.hp(y[int(1.15 * SR):int(2.50 * SR)], 120)
    return _fade(y, 0.01, 0.12)


def _print():
    y = _es(sound='fax/machine', seed=1); return _fade(y[:int(1.6 * SR)], 0.0, 0.25)


MADE = {   # name: (maker, bed?, what it is)
    'motor':        (_motor, True, "the Relief Machine's motor (numpy): a low 100 Hz hum and its harmonics, the gear's slow tooth beat, a faint whine"),
    'lab_tone':     (_lab, True, 'the quiet lab tone (numpy): A4 and a half-hertz-detuned A4, a slow beat'),
    'fan':          (lambda: _es(want='a small electric desk fan running, steady (loop)', dur=10, seed=1), True, "the bedroom's desk fan (earshot from words)"),
    'bus_pass':     (_bus, False, 'a bus passing outside the closed window (numpy): engine, rumble and tyres swelling and falling, doppler, through glass'),
    'ticket_print': (_print, False, "the machine's ticket printer (earshot fax/machine, first 1.6 s); each cue cuts it to its drawings"),
    'baby_cry':     (lambda: _es(sound='baby/cry', dur=2.5, seed=1), False, 'a newborn cries (earshot baby/cry)'),
    'class_laugh':  (lambda: _es(sound='laugh/crowd', seed=1), False, 'the class laughs, once (earshot laugh/crowd); no longer used: kid_laugh replaced it'),
    'kid_laugh':    (_kid_laugh, False, "one boy laughing, three bursts: CC0 recording (Freesound 365632, OBXJohn), cut 1.15-2.50 s; the one laugh, used at every laugh cue"),
    'phone_tap_1':  (lambda: _es(sound='tap/finger', seed=1), False, 'a thumb on a phone screen (earshot tap/finger)'),
    'phone_tap_2':  (lambda: _es(sound='tap/finger', seed=2), False, 'the second tap, another take (earshot tap/finger)'),
    'breath':       (lambda: _es(sound='gasp/breath', seed=1), False, 'a small close breath (earshot gasp/breath)'),
    'ratchet':      (_ratchet, False, 'the mainspring winding (numpy): a click train that speeds up and rises'),
    'seal_stamp':   (_seal, False, "the seal die (earshot stamp/press with Ep01's brass hook click on its peak)"),
    'rec_beep':     (_beep, False, 'a soft record beep (numpy, C6, 140 ms)'),
    **{f'tone_{n}': (_tone(n), False, f'a plain soft piano-like tone, {n} (numpy, eight partials)') for n in HZ},
}


def make_sounds(force):
    d = A('audio', 'sfx'); os.makedirs(d, exist_ok=True); pp = os.path.join(d, 'plan.json')
    plan = json.load(open(pp)) if os.path.exists(pp) else {}
    for name, (fn, bed, why) in MADE.items():
        out = os.path.join(d, name + '.flac')
        if os.path.exists(out) and not force and name in plan: continue
        y = fe.finish(np.asarray(fn(), float), bed)
        sf.write(out, y, SR, subtype='PCM_24')
        plan[name] = {'file': os.path.relpath(out, EP02), 'why': why, 'source': 'made locally: earshot or numpy (no network, no paid generation)',
                      'bed': bed, 'dur_s': round(len(y) / SR, 3), 'peak_s': round(peak_time(y), 3)}
        print('  made', name, plan[name]['dur_s'], 's', flush=True)
    json.dump(plan, open(pp, 'w'), indent=1)
    return plan


# ------------------------------------------------------------------ the library
PLAN = {}
_cache = {}


def sfx_path(name):
    p = A('audio', 'sfx', name + '.flac')
    return p if os.path.exists(p) else S1(name + '.flac')


def snd(name):
    if name not in _cache:
        x, sr = sf.read(sfx_path(name), always_2d=True); x = x.mean(axis=1)
        if sr != SR:
            import soxr; x = soxr.resample(x, sr, SR)
        _cache[name] = x
    return _cache[name]


def xpan(x): return float(np.clip((float(x) / 1920 * 2 - 1) * PAN_W, -PAN_W, PAN_W)) if x is not None else 0.0


def phone(x): return bx.lp(bx.hp(x, 450, 4), 3400, 4)


# ------------------------------------------------------------------ the cue sheet -> sounds
class Ctx:
    def __init__(self, cues, cuts):
        self.cues, self.cuts, self.n = cues, sorted(cuts), {}

    def alt(self, key, names):
        k = self.n.get(key, 0); self.n[key] = k + 1; return names[k % len(names)]

    def next_cue(self, t, pat, within=None, kinds=None):
        for c in self.cues:
            if c['t'] > t + 1e-6 and re.search(pat, (c['id'] + ' ' + c['what']).lower()) and (kinds is None or c['kind'] in kinds):
                if within is None or c['t'] - t <= within: return c['t']
                return None
        return None

    def next_cut(self, t):
        return next((u for u in self.cuts if u > t + 0.05), None)


def drawings(w, default=0.75):
    m = re.search(r'\((\d+) drawings\)', w)
    return int(m.group(1)) / 12 + 0.12 if m else default


def cue_rule(c, X):
    """a foley cue -> ([hits], why) | ('bed', why) | ('skip', why); a hit is {sound, at, cls, ...}"""
    s = (c['id'] + ' ' + c['what']).lower(); w = c['what'].lower(); t = c['t']; P = xpan(c.get('x'))
    H = lambda sound, **k: {'sound': sound, 'at': t, 'pan': P, **k}
    tel = bool(re.search(r'in the voice message|fills the voice message|from the phone|\(the message\)', w))
    if 'room tone' in w:
        return 'bed', 'the desk fan bed starts here (its ticks follow); room tone runs under the whole episode'
    if 'fan' in s and 'tick' in s:
        return [H(X.alt('fan', ['tick_1', 'tick_2']), cls='texture', trim=-3.0, hp=500)], "the fan's bent blade: Ep01's small paper ticks, alternating"
    if 'motor' in s and re.search(r'starts|runs', w):
        return 'bed', "the machine's motor bed (made: motor), to the cue where it stops"
    if 'low hum' in w:
        return 'bed', "the machine's motor bed, to the end of the shot"
    if 'lab tone' in w:
        return [H('popup_3', cls='small', trim=-4.0)], 'the display opens (Ep01 popup_3); the lab tone bed (made) runs to the display closing'
    if 'bus passes' in w:
        return [H('bus_pass', at=t + 1.0, cls='small', trim=-3.0, pan=[-PAN_W, PAN_W])], 'the bus (made), its peak 1 s after the light enters; panned left to right with the light'
    if 'baby' in w:
        return [H('baby_cry', cls='story', trim=-3.0 if tel else -2.0, dur=2.5, phone=tel, align='onset')], 'the baby (made)' + (', through the phone speaker' if tel else '')
    if 'laugh' in w:            # the one laugh: a single boy (CC0), a small room; the voice dips around it where they meet
        if 'returns' in w:
            return [H('kid_laugh', cls='story', trim=2.5, verb=['class', -6], align='onset', word=False)], \
                'the one laugh (CC0 boy) returns on "me" in the final take, a small room, clearly over the room but under her singing'
        if 'same laugh' in w:
            return [H('kid_laugh', cls='story', trim=2.0, verb=['class', -5], align='onset', lp=6500, duck_voice=4.0, word=False)], \
                'the same laugh in her head in the bedroom: a touch further away (more room, a little darker); the narration dips if they meet'
        if 'class laughs' in w:
            return [H('kid_laugh', cls='story', trim=-2.0, verb=['class', -6], align='onset')], \
                'the one laugh (CC0 boy) behind the bars, under the narration (a montage, not a beat of its own)'
        return [H('kid_laugh', cls='story', trim=4.0, verb=['class', -7], align='onset', duck_voice=4.0, word=False)], \
            'ONE child laughs on "me" in the classroom (CC0 boy), a short room echo, in the narration gap; the narration dips if they meet'
    if 'breath' in w:
        return [H('breath', cls='small', trim=-4.0, hp=200)], 'a small close breath (made)'
    if 'winds' in w:
        u = X.next_cue(t, r'release|lets go', within=4.0) or t + 1.6
        return [H('ratchet', cls='small', trim=-3.0, align='start', until=u)], f'the mainspring ratchet (made), until the release at {u:.3f}'
    if 'bars stand up' in w:
        return [H(['bounce', 'settle'][k % 2], at=t + 0.17 * k, cls='small', trim=-4.0 - k) for k in range(4)], \
            "soft card knocks, staggered: Ep01's bounce / settle x4"
    if re.search(r'knock', w):
        far = 'top bunk' in w
        return [H(X.alt('knock', ['thunk', 'bounce']), cls='small', trim=-5.0 if far else -2.0, lp=2500 if far else None, align='onset')], \
            "a heel on wooden slats: Ep01's thunk / bounce" + (', duller from the top bunk' if far else '')
    if 'presses record' in w or 'record:' in w:
        return [H(X.alt('tap', ['phone_tap_1', 'phone_tap_2']), cls='small', trim=-2.0, align='onset'),
                H('rec_beep', at=t + 0.06, cls='texture', trim=0.0, align='start')], 'a thumb tap (made) and a soft record beep (made)'
    if re.search(r'\btaps?\b|presses play|presses send|thumb', w) and 'light' not in w:
        return [H(X.alt('tap', ['phone_tap_1', 'phone_tap_2']), cls='small', trim=-4.0 if tel else -2.0, phone=tel, align='onset')], \
            'a thumb tap on the phone (made)' + (', heard through the phone speaker' if tel else '')
    if re.search(r'prints|paper zip', w):
        return [H('ticket_print', cls='small', trim=-1.0, dur=drawings(w), align='start')], f'the ticket printer (made), cut to its drawings ({drawings(w):.2f} s)'
    if 'stamp' in w:
        return [H('seal_stamp', cls='story', trim=-1.0)], 'the seal die (made: a stamp with a brass click on its peak)'
    if 'lets go' in w or re.search(r'\.release\.', c['id'] + '.'):
        return [H('whoosh_soft', cls='small', trim=-2.0)], "the spring lets go: Ep01's soft whoosh"
    if 'squeak' in w:
        return [H('cork_squeak', cls='texture', trim=2.0)], "one small squeak: Ep01's cork squeak, low"
    if 'tape' in w and 'unwind' in w:
        u = X.next_cue(t, r'tape.*stop|tape reaches', within=15.0) or t + 4.0
        return [H('trolley', cls='texture', trim=2.0, align='start', until=u, lp=5000)], f"the reel rolling out across the floor: Ep01's little trolley wheels, until {u:.3f}"
    if 'tape reaches' in w or ('tape' in s and 'stop' in s):
        return [H('bump', cls='small', trim=-3.0, align='onset')], "the tape stops against the desk: Ep01's trolley bump"
    if re.search(r'slide away|slides away', w):
        return [H('slide', cls='small', trim=-2.0)], "the desks slide away: Ep01's table slide"
    if re.search(r'desk slides|desks slides|row of school desks|school desk', w):
        return [H(X.alt('desk', ['scrape', 'chair']), cls='small', trim=-1.0)], "a school desk slides in on wooden legs: Ep01's scrape / chair"
    if re.search(r'brass step|shuffle step', w):
        return [H(X.alt('bstep', ['hook', 'settle']), cls='texture', trim=1.0)], "a small brass step: Ep01's hook click / lid settle, alternating"
    if re.search(r'footstep|steps aside|soft step', w):
        return [H(X.alt('step', ['sock_1', 'sock_2']), cls='texture', trim=2.0)], "a soft bare step: Ep01's sock steps"
    if 'latch' in w and 'two' in w:
        return [H('hook', cls='small', trim=-3.0), H('hook', at=t + 0.12, cls='small', trim=-5.0)], "the latch's two small ticks: Ep01's hook, twice"
    if 'two small ticks' in w:
        return [H('tick_1', cls='texture', trim=2.0), H('tick_2', at=t + 0.14, cls='texture', trim=1.0)], "two small ticks: Ep01's tick_1, tick_2"
    if re.search(r'swings open|hatch opens', w):
        return [H('hook', cls='small', trim=-4.0)], "a small door latch: Ep01's hook"
    if 'button' in w or re.search(r'^click:', w):
        return [H('switch', cls='small', trim=-3.0)], "a button click: Ep01's switch"
    if 'pencil' in w:
        return [H('tick_2', cls='small', trim=-2.0)], "a pencil tick: Ep01's tick_2"
    if 'record light' in w:
        return [H('switch', cls='small', trim=-7.0, lp=6000)], "a soft electric click: Ep01's switch, low"
    if re.search(r'plastic tick|lifted off|lifts the phone', w):
        return [H('hook', cls='small', trim=-4.0)], "a small plastic click: Ep01's hook, low"
    if 'click and hum' in w:
        return [H('hook', cls='small', trim=-2.0)], "the machine's click (Ep01 hook) and a short motor hum (bed)"
    if 'swivel' in w:
        return [H('shudder', cls='texture', trim=2.0, lp=3000)], "a soft brass turn: Ep01's shudder, darkened"
    if 'brass' in w:
        return [H('hook', cls='small', trim=-3.0)], "a small brass click: Ep01's hook"
    if re.search(r'feeds in|paper slide|slips in|slides towards|under the counter', w):
        return [H(X.alt('paper', ['paper_slide', 'card_2']), cls='small', trim=-3.0)], "paper sliding: Ep01's paper_slide / card"
    if re.search(r'paper flick|flips', w):
        return [H(X.alt('card', ['card_1', 'card_3']), cls='small', trim=-2.0)], "a paper flick: Ep01's card"
    if re.search(r'takes the ticket|free end', w):
        return [H('card_3', cls='small', trim=-3.0)], "the ticket taken: Ep01's card_3"
    if 'pocket' in w:
        return [H('paper_slide', cls='texture', trim=3.0, lp=3500)], "paper into cloth: Ep01's paper_slide, darkened"
    if 'holds the ticket' in w:
        return [H('card_1', cls='texture', trim=2.0)], "the ticket held out: Ep01's card, at texture level"
    if 'lands beside' in w:
        return [H('slap_3', cls='small', trim=-2.0)], "the book lands: Ep01's dull slap"
    if 'book' in s or 'slides in from' in w:
        return [H('slide', cls='small', trim=-2.0)], "the book slides in: Ep01's slide"
    if 'envelope' in w:
        return [H('slap_2', cls='small', trim=-2.0)], "the envelope falls: Ep01's envelope slap"
    if 'lid comes down' in w:
        return [H('box', cls='story', trim=-3.0)], "the box lid: Ep01's box shut"
    if 'rotates' in w:
        return [H('creak', cls='texture', trim=3.0, lp=4000, align='start', dur=2.6)], "a slow turn: Ep01's creak, darkened"
    if 'on to its back' in w:
        return [H('thunk', cls='small', trim=-4.0)], "it settles on its back: Ep01's thunk"
    if re.search(r'screens turn|turn back|hand reaches in', w):
        return [H('whoosh_soft', cls='texture', trim=2.0)], "a soft movement: Ep01's soft whoosh"
    if 'camera' in w:
        return [H('hat', cls='small', trim=-4.0)], "a small handling sound: Ep01's hat"
    if 'console slides' in w:
        return [H('slide', cls='small', trim=-2.0)], "the console slides along the counter: Ep01's slide"
    if 'closes' in w:
        return [H('fold', cls='texture', trim=2.0)], "it folds shut: Ep01's fold"
    if re.search(r'chair creak|gets up', w):
        return [H('creak', cls='small', trim=-4.0, skip_s=1.6)], "the chair creaks: Ep01's creak (its run-up trimmed)"
    if 'sits on the bed' in w or 'soft give' in w:
        return [H('cushion', cls='texture', trim=3.0, skip_s=1.4)], "a soft give: Ep01's cushion"
    if 'pillow' in w:
        return [H('pat', cls='texture', trim=3.0)], "the phone on the pillow: Ep01's soft pat"
    return 'skip', 'no sound in Ep01 or the made set fits this description'


def song_rule(c, X, take):
    w = c['what']; t = c['t']
    m = re.search(r'sung/picks/(\w+)', w)
    if m:
        name = m.group(1); syl = {'nora28_attempt1_carry_me': [3, 4, 5]}.get(name, [0, 1, 2, 3, 4, 5])
        tel = 'phone speaker' in w; kid = 'twelve' in w
        rel = -9.0 if tel else -3.0
        tg = [t + (SONG_AT[k] - SONG_AT[syl[0]]) * BEAT for k in syl]
        if c.get('syllables'):                          # the sheet's own syllable times win (v4's head starts mid-phrase: 'Lit' is before frame 0)
            syl = [SONG_SYLL.index(x['s'].lower()) for x in c['syllables']]; tg = [float(x['t']) for x in c['syllables']]
        return {'pick': name, 'syl': syl, 'targets': tg, 'phone': tel,
                'verb': ['class', -10] if kid else None, 'rel_lu': rel, 'pan': xpan(c.get('x')) * 0.5}, \
            f'{name}, fitted to the score from {t:.3f}' + (' through the phone speaker' if tel else '') + (' in a classroom' if kid else '')
    mm = re.search(r'\b(\w+) \(([A-G]\d)\)|\((\w+), ([A-G]\d)\)', w)
    if 'tone' in w and mm:
        syl, note = (mm.group(1), mm.group(2)) if mm.group(1) else (mm.group(3), mm.group(4))
        k = SONG_SYLL.index(syl.lower()) if syl.lower() in SONG_SYLL else 0
        ml = re.search(r'([\d.]+) s\b', w); dur = float(ml.group(1)) if ml else SONG_LEN[k] * BEAT
        u = X.next_cue(t, r'stamp', within=dur + 0.05, kinds=('foley',))
        return {'tone': note, 'at': t, 'dur': min(dur, u - t) if u else dur, 'pan': xpan(c.get('x'))}, \
            f'a plain soft tone {note} (made), {dur:.3f} s' + (f', cut by the stamp at {u:.3f}' if u else '')
    if take and re.search(r'\.take\.syl0$', c['id']):
        name = 'nora28_final'
        tg = take['syll'] if 'syll' in take else [x['t'] for x in take['syllables']]
        return {'pick': name, 'syl': list(range(7)), 'targets': tg, 'phone': False, 'verb': None, 'rel_lu': -1.0, 'pan': xpan(c.get('x')) * 0.3}, \
            'nora28_final: the whole line, fitted to the take block\'s seven syllables'
    if take and re.search(r'\.take\.', c['id']):
        return 'in_take', 'sung inside nora28_final (placed on the take block; see songs[].fit)'
    return 'skip', 'no pick or tone named'


# ------------------------------------------------------------------ fitting a pick to its syllables
def f0_track(y, hop=0.01, win=0.04):
    n, h = int(win * SR), int(hop * SR); w = np.hanning(n); thr = np.sqrt((y ** 2).mean()) * 0.25; out = []
    lo, hi = SR // 600, SR // 150
    for i in range(0, len(y) - n, h):
        s = y[i:i + n] * w
        if np.sqrt((s ** 2).mean()) < thr: out.append(0.0); continue
        ac = np.fft.irfft(np.abs(np.fft.rfft(s, 2 * n)) ** 2)[:n]
        k = lo + int(np.argmax(ac[lo:hi])); out.append(SR / k if ac[k] > 0.45 * ac[0] else 0.0)
    return np.array(out)


def syl_onsets(y, notes):
    f = f0_track(y); m = np.where(f > 0, 69 + 12 * np.log2(np.maximum(f, 1) / 440), np.nan)
    exp = [MIDI[n] for n in notes]; on = [None] * len(notes); j = -1
    for i in range(len(m) - 3):
        nx = j + 1
        if nx >= len(exp): break
        seg = m[i:i + 3]
        if np.all(np.isfinite(seg)) and np.all(np.abs(seg - exp[nx]) < 0.8):
            on[nx] = i * 0.01; j = nx
            if nx == 0:              # the first note: back up to where the voice starts
                k = i
                while k > 0 and f[k - 1] > 0: k -= 1
                on[0] = k * 0.01
    return on


# ------------------------------------------------------------------ the score
SCORE_XF = 1.5         # a loop join's equal-power crossfade, s


def _feats(m):
    """per 20 ms: unit chroma (CQT) and the onset envelope of a take (mono, SR)"""
    import librosa
    y = signal.resample_poly(m, 1, 2).astype(np.float32); sr = SR // 2; hop = 480
    C = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop); C /= np.linalg.norm(C, axis=0, keepdims=True) + 1e-9
    O = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    tempo = float(np.atleast_1d(librosa.beat.beat_track(onset_envelope=O, sr=sr, hop_length=hop)[0])[0])
    return C, O, tempo


def loop_jump(m, s0, s1, beats_per_bar, bpm, min_loop=16.0):
    """(sim, a, e): play the take to e (within 8 s before s1), then go on from a = e - whole bars (bar from the prompt's
    tempo, +-0.2 s for drift), the pair whose 2 s of chroma on both sides of the join match best; a then moves to the
    onset envelope's best match (+-60 ms) so the pulse carries through the join"""
    C, O, _ = _feats(m); hop = 0.02; W = int(2.0 / hop); bar = beats_per_bar * 60.0 / bpm
    def ctx(t):
        k = int(round(t / hop)); v = np.concatenate([C[:, max(0, k - W):k].mean(axis=1), C[:, k:k + W].mean(axis=1)]); return v / (np.linalg.norm(v) + 1e-9)
    best = (-9.0, None, None)
    for e in np.arange(max(s0 + min_loop, s1 - 8.0), s1, 0.1):
        ce = ctx(e)
        for k in range(int(np.ceil(min_loop / bar)), int((e - s0) / bar) + 1):
            for d in np.arange(-0.2, 0.201, 0.05):
                a = e - k * bar + d
                if a < s0 + 1.0: continue
                sim = float(ctx(a) @ ce)
                if sim > best[0]: best = (sim, float(a), float(e))
    sim, a, e = best
    if a is None: return best
    ke, w = int(round(e / hop)), int(1.5 / hop); oe = O[ke - w:ke + w]
    sc = [(float(np.dot(O[int(round(a / hop)) + j - w:int(round(a / hop)) + j + w], oe)), j) for j in range(-3, 4)]
    a += max(sc)[1] * hop
    return round(sim, 3), round(a, 3), round(e, 3)


def piece_audio(tk, p, n):
    """n samples of a take for one piece: from src on; past jump[1] it goes back to jump[0] (again and again)"""
    s0 = int(round(p['src'] * SR)); xf = int(SCORE_XF * SR); h = xf // 2
    if p.get('skip'):                                   # once, forward: play to skip[0], go on from skip[1] (past a bad stretch)
        e, a = (int(round(v * SR)) for v in p['skip'])
        up = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]; dn = np.cos(np.linspace(0, np.pi / 2, xf))[:, None]
        y = np.zeros((n + xf, 2)); s1 = tk[s0:e + h].copy(); s1[-xf:] *= dn; y[:len(s1)] += s1
        s2 = tk[a - h:a + n - (e - s0)].copy(); s2[:xf] *= up; st = e - s0 - h; L = min(len(s2), len(y) - st); y[st:st + L] += s2[:L]
        return y[:n]
    if 'jump' not in p or s0 + n <= int(p['jump'][1] * SR) + h:
        y = tk[s0:s0 + n].copy()
        return np.vstack([y, np.zeros((n - len(y), 2))]) if len(y) < n else y
    a, e = (int(round(v * SR)) for v in p['jump'])
    up = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]; dn = np.cos(np.linspace(0, np.pi / 2, xf))[:, None]
    y = np.zeros((n + xf, 2)); seg = tk[s0:e + h].copy(); seg[-xf:] *= dn; y[:len(seg)] += seg[:len(y)]
    pos = e - s0
    while pos < n:
        seg = tk[a - h:e + h].copy(); seg[:xf] *= up; seg[-xf:] *= dn
        st = pos - h; L = min(len(seg), len(y) - st); y[st:st + L] += seg[:L]; pos += e - a
    return y[:n]


def score_file(take, semis):
    """the take's mp3, or (semis != 0) its copy moved by that many semitones with the length kept (ffmpeg rubberband,
    made once: audio/score/<take>_<+n>st.flac). Lyria 3.5 does not keep the key it is asked for (Ep01's takes neither)."""
    src = A('audio', 'score', take + '.mp3')
    if not semis: return src
    dst = A('audio', 'score', f'{take}_{semis:+d}st.flac')
    if not os.path.exists(dst):
        import subprocess
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-af',
                        f'aresample={SR},rubberband=pitch={2 ** (semis / 12):.6f}:pitchq=quality:channels=together:transients=mixed',
                        '-c:a', 'flac', '-sample_fmt', 's32', dst], check=True)
    return dst


def score_layer(N, Lv, spans, acts, ev, auto_outs=()):
    """the music bus from audio/score_plan.json `placement` (times are Clock events) -> (music (N, 2), report)"""
    plan = json.load(open(A('audio', 'score_plan.json'))); P = plan.get('placement')
    if not P: return np.zeros((N, 2)), None
    takes, music, log = {}, np.zeros((N, 2)), []
    for p in P['pieces']:
        p = {**p, 'at_event': p['at'], 'to_event': p['to'], 'at': round(ev(p['at']), 3), 'to': round(min(N / SR, ev(p['to'])), 3)}
        if p['take'] not in takes: takes[p['take']] = load(score_file(p['take'], P.get('transpose', {}).get(p['take'], 0)))
        tk = takes[p['take']]; i0, i1 = int(round(p['at'] * SR)), min(N, int(round(p['to'] * SR))); n = i1 - i0
        if p.get('src_end') is not None and p.get('skip'):                              # end on the take's ending, past the skip
            p = {**p, 'src': round(p['skip'][0] - (n / SR - (p['src_end'] - p['skip'][1])), 3)}
            assert 0.0 <= p['src'] < p['skip'][0], f"{p['id']}: too long for its take with the skip"
        elif p.get('src_end') is not None: p = {**p, 'src': p['src_end'] - n / SR}         # end on the take's own ending
        assert p['src'] >= 0.0, f"{p['id']}: {n / SR:.2f} s is longer than its take before src_end" 
        if p.get('jump') == 'auto':
            sim, a, e = loop_jump(tk.mean(axis=1), p['src'], p.get('body_end', len(tk) / SR - 4.0), p.get('beats_per_bar', 4), p['bpm'])
            p = {**p, 'jump': [a, e], 'jump_sim': sim}
        y = piece_audio(tk, p, n)
        body = y[int(min(n, 2 * SR)):]
        y *= undb(-23.0 - lufs(body if len(body) > 4 * SR else y) + p.get('gain_db', 0.0))   # every piece at one loudness, then its trim
        fi, fo = int(p.get('fade_in_s', 0.05) * SR), int(p.get('fade_out_s', 0.05) * SR)
        if fi: y[:fi] *= (np.sin(np.linspace(0, np.pi / 2, fi)) ** 2)[:, None]
        if fo: y[-fo:] *= (np.cos(np.linspace(0, np.pi / 2, fo)) ** 2)[:, None]
        music[i0:i1] += y
        rows = {'id': p['id'], 'take': p['take'], 'timeline': [p['at'], round(i1 / SR, 3)], 'events': [p['at_event'], p['to_event']], 'take_from': round(p['src'], 3),
                'jump': p.get('jump'), 'jump_sim': p.get('jump_sim'), 'skip': p.get('skip'), 'loops': (int(np.ceil((n / SR - (p['jump'][1] - p['src'])) / (p['jump'][1] - p['jump'][0])))
                                                                                  if p.get('jump') and n / SR > p['jump'][1] - p['src'] else 0),
                'fade_in_s': p.get('fade_in_s'), 'fade_out_s': p.get('fade_out_s'), 'gain_db': p.get('gain_db', 0.0), 'what': p.get('what', '')}
        log.append(rows)
        print(f"  score {p['at']:7.2f}-{i1 / SR:7.2f}  {p['id']:10s} {p['take']} from {p['src']:.2f}" +
              (f", loops {p['jump'][1]:.2f} -> {p['jump'][0]:.2f} (sim {p.get('jump_sim')}) x{rows['loops']}" if rows['loops'] else '') +
              (f", skips {p['skip'][0]:.2f} -> {p['skip'][1]:.2f}" if p.get('skip') else ''), flush=True)
    del takes
    L = P['level']
    music, m_dyn = bx.bus_comp(music, **L['dyn'])
    Lm = lufs(music); stc = loud_curve(music, 3.0); live = stc > -60
    ride = np.where(live, np.clip(L['ride'] * (Lm - stc), -4, 4), 0.0)
    act = bx.activity(spans, N)
    target = np.full(N, Lv - L['under_voice_lu'] + L['gap_swell_db']); target[act] = Lv - L['under_voice_lu']
    holds = [[round(ev(h0), 3), round(ev(h1), 3), d, why] for h0, h1, d, why in P.get('hold', [])]
    for h0, h1, d, _why in holds:
        target[int(h0 * SR):int(h1 * SR)] = Lv - L['under_voice_lu'] + d
    gdb = bx.smooth_db(target) - Lm + ride; del target, ride, stc, live
    env = np.ones(N)
    outs = [{**{k: round(ev(o[k]), 3) for k in ('fade_from', 'silent_from', 'silent_to', 'back_by')}, 'why': o.get('why', '')} for o in P.get('outs', [])] + list(auto_outs)
    for o in outs:                                    # Nora sings alone: the music goes to silence, and comes back
        a0, a1, b0, b1 = (min(N, max(0, int(round(v * SR)))) for v in (o['fade_from'], o['silent_from'], o['silent_to'], o['back_by']))
        if a1 > a0: env[a0:a1] = np.minimum(env[a0:a1], np.cos(np.linspace(0, np.pi / 2, a1 - a0)) ** 2)
        env[a1:b0] = 0.0
        if b1 > b0: env[b0:b1] = np.minimum(env[b0:b1], np.sin(np.linspace(0, np.pi / 2, b1 - b0)) ** 2)
    music *= (undb(gdb) * env)[:, None]; del gdb, env
    return music, {'pieces': log, 'outs': outs, 'hold': holds, 'level': L, 'bus_dyn': m_dyn}


# ------------------------------------------------------------------ the mix
def main():
    a = sys.argv[1:]; fast = '--fast' in a; T0 = time.time()
    global PLAN
    PLAN = {**json.load(open(S1('plan.json'))), **make_sounds('--make' in a)}
    bx.CEIL = float(a[a.index('--ceil') + 1]) if '--ceil' in a else CEIL
    acts = json.load(open(A('design', 'acts.json')))
    N = int(round(acts['acts'][-1]['f1'] / FPS * SR))
    sheets, cues, cuts, take = [], [], [], None
    for p in sorted(glob.glob(A('design', 'cues_act*.json')), key=lambda p: int(re.search(r'act(\d+)', p).group(1))):
        K = json.load(open(p)); sheets.append({'file': os.path.relpath(p, EP02), 'act': K.get('act'), 'cues': len(K['cues']), 'vo': K.get('vo')})
        cues += K['cues']; cuts += [u['t'] for u in K.get('cuts', [])]
        if K.get('take'): take = K['take']
    cues.sort(key=lambda c: c['t'])
    words = json.load(open(A('audio', 'vo', 'words.json')))
    vo_info = sf.info(A('audio', 'vo', 'vo.wav')); vo_s = round(vo_info.duration, 3)
    stale = [f"{s['file']}: synced to {m.group(1)} s vo.wav, this one is {vo_s} s" for s in sheets
             for m in [re.search(r'([\d.]+) s,', s['vo'] or '')] if m and abs(float(m.group(1)) - vo_s) > 0.01]
    print(f'picture {N / SR:.3f} s; vo.wav {vo_s} s, {len(words)} words; {len(sheets)} cue sheets, {len(cues)} cues', flush=True)
    for s in stale: print('  STALE CLOCK:', s)
    # ---- voice
    vo_raw, sr = sf.read(A('audio', 'vo', 'vo.wav'), always_2d=True); vo_raw = vo_raw.mean(axis=1)
    if sr != SR:
        import soxr; vo_raw = soxr.resample(vo_raw, sr, SR)
    vo_proc, V_info = bx.voice_chain(vo_raw, VOICE)
    Lv = lufs(np.stack([vo_proc, vo_proc], 1)); vpk = float(np.abs(vo_proc).max())
    voice = np.zeros(N); n = min(N, len(vo_proc)); voice[:n] = vo_proc[:n]; del vo_raw, vo_proc
    spans = [(x['t0'], x['t1']) for x in words]
    voiced = bx.activity(spans, N, pre=0.0, post=0.0)
    print(f'  voice chain {V_info}, {Lv:.2f} LUFS ({time.time() - T0:.0f} s)', flush=True)
    ev = Clock(words, acts, cues, take or acts.get('take')); vfix = []
    for tc, why in VO_CLICKS:
        tc = ev(tc)            # a click: the loudest 1 ms within 30 ms of tc, 10 dB over the 40 ms around it -> 18 dB down for 10 ms
        a0 = int((tc - 0.03) * SR); seg = np.abs(voice[a0:a0 + int(0.06 * SR)]); k = a0 + int(np.argmax(seg))
        around = np.median(np.abs(voice[k - int(0.02 * SR):k + int(0.02 * SR)])) + 1e-9
        over = db(float(np.abs(voice[k]))) - db(float(around))
        if over < 10: vfix.append({'t': tc, 'found': False, 'why': why, 'over_db': round(over, 1)}); continue
        g = np.ones(int(0.014 * SR)); r = int(0.002 * SR); g[r:-r] = undb(-18.0)
        g[:r] = np.linspace(1, undb(-18.0), r); g[-r:] = np.linspace(undb(-18.0), 1, r)
        i0 = k - int(0.005 * SR); voice[i0:i0 + len(g)] *= g
        vfix.append({'t': tc, 'peak_s': round(k / SR, 4), 'over_db': round(over, 1), 'cut_db': -18.0, 'span_ms': 14, 'why': why})
    print('  voice clicks softened', vfix, flush=True)
    # ---- plan every cue
    X = Ctx(cues, cuts); hits, songs, beds, rows, skipped, ignored = [], [], [], [], [], {}
    for c in cues:
        k = c['kind']
        laugh_sync = k == 'sync' and re.search(r'\blaugh', c['what'].lower()) and not re.search(r"nothing|silence|no laugh|should be|sound's call", c['what'].lower())
        # "Sound's call" picture beats (v4: a1.grin.cut 7.17 on the word "laugh", a1.boy.ha 25.17 on "laughed") get no second laugh:
        # each would double the one just heard (2.08, 23.75) or sit on the narration's own word
        if k in ('cut', 'camera', 'sync') and not laugh_sync: ignored.setdefault(k, []).append(c['id']); continue
        r, why = (cue_rule(c, X) if k in ('foley', 'sync') else song_rule(c, X, take))
        row = {'id': c['id'], 't': c['t'], 'kind': k, 'what': c['what'], 'why': why}
        if r == 'skip': row['skipped'] = why; skipped.append(row)
        elif r in ('bed', 'in_take'): row['placed'] = r; rows.append(row)
        elif isinstance(r, dict): row['song'] = r; songs.append(row); rows.append(row)
        else:
            for h in r: h['cue'] = c['id']; hits.append(h)
            row['sounds'] = []; rows.append(row)
    byid = {r['id']: r for r in rows}
    # ---- beds: room tone everywhere; the fan, the motor and the lab tone from the cues
    T = lambda pat, kinds=None: [c for c in cues if re.search(pat, (c['id'] + ' ' + c['what']).lower()) and (kinds is None or c['kind'] in kinds)]
    beds.append({'sound': 'room', 'from': 0.0, 'to': N / SR, 'rel_lu': -40.0, 'fade_in_s': 0.01, 'fade_out_s': 2.0, 'duck': False, 'pan': 0.0,
                 'lift': [0.0, words[0]['t0'], ROOM_HEAD_DB, 1.5],
                 'why': "Ep01's bedroom room tone under the whole episode, low: the narration's silences never go dead; from frame 0, "
                        f"{ROOM_HEAD_DB:g} dB up until the first narrated word (the cold open starts on sound, not silence)"})
    ft = sorted([c['t'] for c in T(r'fan', ('foley',)) if 'tick' in c['id'] + c['what']] + [c['t'] for c in T(r'room tone', ('foley',))])
    grp = []
    for t in ft:
        if grp and t - grp[-1][1] <= 4.0: grp[-1][1] = t
        else: grp.append([t, t])
    for g0, g1 in grp:
        beds.append({'sound': 'fan', 'from': max(0.0, g0 - 0.5), 'to': min(N / SR, g1 + 0.6), 'rel_lu': -37.0, 'fade_in_s': 0.01 if g0 < 0.5 else 0.4, 'fade_out_s': 0.5,
                     'duck': True, 'pan': 0.12, 'lp': 3500, 'why': 'the desk fan (made) while its ticks are heard'})
    for c in T(r'motor', ('foley',)):
        if re.search(r'starts|runs', c['what'].lower()):
            u = X.next_cue(c['t'], r'motor stops') or next((a_['t1'] for a_ in acts['acts'] if a_['t0'] <= c['t'] < a_['t1']), N / SR)
            beds.append({'sound': 'motor', 'from': c['t'], 'to': u, 'rel_lu': -33.0, 'fade_in_s': 1.2 if 'start' in c['what'] else 0.05, 'fade_out_s': 1.5,
                         'duck': True, 'pan': 0.0, 'why': f"{c['id']}: the machine's motor (made), to {u:.3f}"})
    for c in T(r'low hum|click and hum', ('foley',)):
        u = (X.next_cut(c['t']) or c['t'] + 3.0) if 'low hum' in c['what'] else c['t'] + 2.5
        beds.append({'sound': 'motor', 'from': c['t'], 'to': u, 'rel_lu': -34.0, 'fade_in_s': 0.3, 'fade_out_s': 0.4, 'duck': True, 'pan': 0.0,
                     'why': f"{c['id']}: the machine's hum (made), to {u:.3f}"})
    for c in T(r'becomes a quiet lab tone|lab tone under'):
        if c['kind'] == 'sync':
            u = next((a_['t1'] for a_ in acts['acts'] if a_['t0'] <= c['t'] < a_['t1']), N / SR)
        else:
            u = X.next_cue(c['t'], r'display closes') or c['t'] + 10.0
        beds.append({'sound': 'lab_tone', 'from': c['t'], 'to': u, 'rel_lu': -38.0, 'fade_in_s': 1.0, 'fade_out_s': 0.6, 'duck': True, 'pan': 0.0,
                     'why': f"{c['id']}: the quiet lab tone (made), to {u:.3f}"})
    merged = []                                                     # overlapping spans of one bed become one span
    for b in sorted(beds, key=lambda b: (b['sound'], b['from'])):
        if merged and merged[-1]['sound'] == b['sound'] and b['from'] <= merged[-1]['to']:
            merged[-1]['to'] = max(merged[-1]['to'], b['to']); merged[-1]['why'] += '; ' + b['why']
        else: merged.append(dict(b))
    beds = merged
    bed = np.zeros((N, 2)); bed_d = np.zeros((N, 2)); bedlog = []
    for b in beds:
        x = snd(b['sound']); i0, i1 = int(round(b['from'] * SR)), min(N, int(round(b['to'] * SR)))
        if i1 - i0 < SR // 10: continue
        ref = np.stack([x, np.roll(x, len(x) // 2)], 1)
        if b.get('lp'): ref = bx.lp(ref, b['lp'])
        g = undb(Lv + b['rel_lu'] - lufs(ref)); del ref
        y = np.stack([loop(x, i1 - i0), loop(x, i1 - i0, start=len(x) // 2)], 1)
        if b.get('lp'): y = bx.lp(y, b['lp'])
        y *= g
        if b['pan']: th = (b['pan'] + 1) * np.pi / 4; y[:, 0] *= np.cos(th) * np.sqrt(2); y[:, 1] *= np.sin(th) * np.sqrt(2)
        f = min(int(b['fade_in_s'] * SR), (i1 - i0) // 2); y[:f] *= (np.sin(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
        f = min(int(b['fade_out_s'] * SR), (i1 - i0) // 2); y[-f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
        if b.get('lift'):                                  # [from, to, dB, ramp back s]
            l0, l1, ldb, lr = b['lift']; gl = np.zeros(i1 - i0); k0, k1 = int(l0 * SR) - i0, int(l1 * SR) - i0; r = int(lr * SR)
            gl[max(0, k0):k1] = ldb; gl[k1:k1 + r] = np.linspace(ldb, 0, len(gl[k1:k1 + r])); y *= undb(gl)[:, None]
        (bed_d if b['duck'] else bed)[i0:i1] += y
        bedlog.append({k: (round(v, 3) if isinstance(v, float) else v) for k, v in b.items()})
    duck = bx.smooth_db(np.where(bx.activity(spans, N, pre=0.15, post=0.3), -BED_DUCK_DB, 0.0))
    bed += bed_d * undb(duck)[:, None]; del bed_d, duck
    print(f'  {len(bedlog)} bed spans ({time.time() - T0:.0f} s)', flush=True)
    # ---- Nora: the picks, fitted to their syllables, and the plain tones
    irs = {k: reverb_ir(r, i + 3) for i, (k, r) in enumerate(REVERB.items())}

    def wet(y, v):
        ir = irs[v[0]]; wt = np.stack([signal.fftconvolve(y.mean(axis=1), ir[:, k]) for k in (0, 1)], 1)
        wt *= undb(v[1]) * np.sqrt((y ** 2).sum() / ((wt ** 2).sum() + 1e-20))
        return np.vstack([y, np.zeros((len(wt) - len(y), 2))]) + wt

    sing = np.zeros((N, 2)); songlog = []
    for r in songs:
        S = r['song']
        if 'pick' in S:
            y, sr = sf.read(A('audio', 'sung', 'picks', S['pick'] + '.wav'), always_2d=True); y = y.mean(axis=1)
            on = syl_onsets(y, [SONG_NOTE[k] for k in S['syl']])
            pairs = [(tg, o) for tg, o in zip(S['targets'], on) if o is not None]
            d_ = [tg - o for tg, o in pairs]; off = float((min(d_) + max(d_)) / 2) if pairs else S['targets'][0] - attack(y)   # minimax: the worst syllable as close as it can be
            fit = [{'syl': SONG_SYLL[k], 'target': round(tg, 3), 'sung': round(o + off, 3) if o is not None else None,
                    'err_ms': round((o + off - tg) * 1000) if o is not None else None} for k, tg, o in zip(S['syl'], S['targets'], on)]
            if S['phone']: y = phone(y)
            y = y * undb(Lv + S['rel_lu'] + SUNG_TRIM_DB - lufs(np.stack([y, y], 1)))
            st = pan(y, S['pan'])
            if S['verb']: st = wet(st, S['verb'])
            i0 = int(round(off * SR)); st = st[max(0, -i0):N - max(0, i0)]
            if i0 < 0: st = st.copy(); f = int(0.01 * SR); st[:f] *= (np.sin(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]   # cut in mid-phrase at frame 0
            i0 = max(0, i0)
            sing[i0:i0 + len(st)] += st
            r['sounds'] = [{'sound': f"audio/sung/picks/{S['pick']}.wav", 'start': round(off, 4), 'end': round(off + len(y) / SR, 3), 'rel_lu': S['rel_lu'],
                            'phone_speaker': S['phone'], 'verb': S['verb'], 'pan': round(S['pan'], 3)}]
            r['fit'] = fit; del r['song']
            songlog.append(f"{off:8.3f}  {S['pick']}  fit " + ' '.join(f"{f_['syl']}:{f_['err_ms']}" for f_ in fit))
        else:
            hits.append({'sound': 'tone_' + S['tone'], 'at': S['at'], 'cls': 'small', 'trim': -4.0, 'align': 'start', 'dur': S['dur'], 'pan': S['pan'],
                         'cue': r['id'], 'tone': True, 'word': False}); r['sounds'] = []; del r['song']
            # one level for all six (-16 LU from the voice), on a word or not: v4 runs them under "Wherever you are." and "four minutes" 
    # ---- the score, silent around every placed pick and plain tone
    auto = []
    for r in songs:
        for so in r.get('sounds', []): auto.append((so['start'], so['end'], r['id']))
    for h in hits:
        if h.get('tone'): auto.append((h['at'], h['at'] + h['dur'], h['cue']))
    auto.sort(); merged_o = []
    for t0, t1, cid in auto:
        if merged_o and t0 - AUTO_OUT['pre_s'] <= merged_o[-1]['silent_to'] + AUTO_OUT['back_s']:
            merged_o[-1]['silent_to'] = round(max(merged_o[-1]['silent_to'], t1 + AUTO_OUT['post_s']), 3); merged_o[-1]['why'] += ', ' + cid
        else: merged_o.append({'silent_from': round(t0 - AUTO_OUT['pre_s'], 3), 'silent_to': round(t1 + AUTO_OUT['post_s'], 3), 'why': 'auto: ' + cid})
    for o in merged_o:
        o['fade_from'] = round(o['silent_from'] - AUTO_OUT['fade_s'], 3); o['back_by'] = round(o['silent_to'] + AUTO_OUT['back_s'], 3)
    music, scorelog = score_layer(N, Lv, spans, acts, ev, merged_o)
    print(f'  score: {len(scorelog["pieces"]) if scorelog else 0} pieces, {len(scorelog["outs"]) if scorelog else 0} outs ({time.time() - T0:.0f} s)', flush=True)
    # ---- the narration dips around a laugh that meets it (the laugh is not turned down for the voice)
    for h in hits:
        if not h.get('duck_voice'): continue
        x = snd(h['sound']); t0 = h['at'] - attack(x); t1 = t0 + len(x) / SR + 0.25
        meet = [(max(t0, w0), min(t1, w1)) for w0, w1 in spans if w0 < t1 and w1 > t0]
        if not meet: vfix.append({'laugh': h['cue'], 'span': [round(t0, 3), round(t1, 3)], 'voice_dip_db': 0.0, 'why': 'no word meets it'}); continue
        d0, d1 = min(m[0] for m in meet) - 0.06, max(m[1] for m in meet) + 0.06
        env = np.zeros(N); i0, i1 = int(d0 * SR), int(d1 * SR); r = int(0.06 * SR); env[i0:i1] = 1.0
        env[i0 - r:i0] = np.linspace(0, 1, r); env[i1:i1 + r] = np.linspace(1, 0, r)
        voice *= undb(-h['duck_voice'] * env); del env
        vfix.append({'laugh': h['cue'], 'span': [round(t0, 3), round(t1, 3)], 'voice_dip_db': -h['duck_voice'], 'dip': [round(d0, 3), round(d1, 3)],
                     'words': [w['w'] for w in words if w['t0'] < t1 and w['t1'] > t0]})
    # ---- the hits, with the limiter governor
    hits.sort(key=lambda h: h['at']); gov = {}
    for _pass in range(1 if fast else 3):
        fx = np.zeros((N, 2)); placed = []
        for hi, h in enumerate(hits):
            x = snd(h['sound']).copy(); pk = PLAN.get(h['sound'], {}).get('peak_s')
            if h.get('skip_s'):
                x = x[int(h['skip_s'] * SR):].copy(); f = int(0.005 * SR); x[:f] *= np.sin(np.linspace(0, np.pi / 2, f)) ** 2; pk = None
            if h.get('phone'): x = phone(x); pk = None
            if h.get('lp'): x = bx.lp(x, h['lp'])
            hpf = h.get('hp', None if h.get('tone') else HP_DEFAULT)
            if hpf: x = bx.hp(x, hpf)
            al = h.get('align', 'peak')
            off = {'peak': pk if pk is not None else peak_time(x), 'start': 0.0, 'onset': attack(x)}[al]
            t0 = h['at'] - off; i0 = int(round(t0 * SR))
            if i0 < 0: x = x[-i0:].copy(); i0 = 0
            if h.get('until'):
                n_ = max(1, int(round((h['until'] - i0 / SR) * SR))); x = x[:n_].copy(); f = min(int(0.03 * SR), n_)
                x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
            if h.get('dur'):
                n_ = int(h['dur'] * SR); x = x[:n_].copy(); f = min(int(0.04 * SR), max(1, n_ // 4)); x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
            x = x[:N - i0]
            if len(x) < 10: continue
            rel = CLASSES[h['cls']] + h.get('trim', 0.0)
            lc = loud_curve(x, 0.1); kmax = int(np.argmax(lc)); tl = (i0 + kmax) / SR
            on_word = bool(voiced[max(0, int((tl - 0.1) * SR)):min(N, int((tl + 0.1) * SR))].any()) if 'word' not in h else bool(h['word'])
            if on_word: rel += OVER_WORDS_DB
            g_db = Lv + rel - float(lc.max()) - gov.get(hi, 0.0)
            cap = db(vpk) - 1.0; pk_fx = db(np.abs(x).max()) + g_db; capped = pk_fx > cap
            if capped: g_db -= pk_fx - cap
            pp = h.get('pan', 0.0)
            if isinstance(pp, list):
                th = (np.clip(np.linspace(pp[0], pp[1], len(x)), -0.3, 0.3) + 1) * np.pi / 4
                y = np.stack([x * np.cos(th), x * np.sin(th)], axis=1) * np.sqrt(2) * undb(g_db)
            else:
                y = pan(x * undb(g_db), pp)
            if h.get('verb'): y = wet(y, h['verb'])[:N - i0]
            fx[i0:i0 + len(y)] += y; placed.append((hi, i0, y))
            h['_row'] = {'sound': h['sound'], 'file': os.path.relpath(sfx_path(h['sound']), os.path.dirname(EP02)), 'at': round(h['at'], 4),
                         'start': round(t0, 4), 'align': al, 'class': h['cls'], 'rel_db': round(rel, 1), 'on_word': on_word, 'gain_db': round(float(g_db), 1),
                         'peak_capped': bool(capped), 'pan': pp if isinstance(pp, list) else round(pp, 3), 'governor_db': round(gov.get(hi, 0.0), 2),
                         **{k: h[k] for k in ('dur', 'until', 'lp', 'skip_s', 'phone', 'verb', 'duck_voice') if h.get(k)}}
        if fast: break
        out, gain_db, g = bx.master(np.stack([voice, voice], 1) + sing + fx + bed + music); del out
        gr = -20 * np.log10(g); worst = 0.0
        for hi, i0, y in placed:
            k = i0 + int(np.argmax(np.abs(y).max(axis=1))); d = float(gr[max(0, k - 480):k + 480].max())
            if d > LIM_FX and float(np.abs(y[max(0, k - i0 - 240):k - i0 + 240]).max()) * undb(gain_db) > 0.3 * undb(CEIL):
                gov[hi] = gov.get(hi, 0.0) + (d - LIM_FX + 0.2); worst = max(worst, d)
        print(f'  governor pass {_pass + 1}: worst {worst:.2f} dB, {len(gov)} effects turned down ({time.time() - T0:.0f} s)', flush=True)
        if worst == 0.0: break
    for h in hits:
        if '_row' in h:
            r = byid[h['cue']]; r.setdefault('sounds', []).append(h['_row'])
    # ---- the master
    out, gain_db, g = bx.master(np.stack([voice, voice], 1) + sing + fx + bed + music)
    assert len(out) == N
    p = A('audio', 'ep02_mix.wav'); sf.write(p, out, SR, subtype='PCM_24')
    gr = -20 * np.log10(g)
    S = {k: v * undb(gain_db) * g[:, None] for k, v in (('vo', np.stack([voice, voice], 1)), ('sung', sing), ('fx', fx), ('beds', bed), ('score', music))}
    del fx, bed, sing, music
    laughs = []                          # each laugh against what plays with it: its loudest 100 ms and the others' there
    for h in hits:
        if h['sound'] != 'kid_laugh' or '_row' not in h: continue
        a0 = int(h['_row']['start'] * SR); a1 = a0 + len(snd('kid_laugh')); k = a0 + int(np.argmax(loud_curve(S['fx'][a0:a1], 0.1)))
        lv = {n: round(float(loud_curve(S[n][max(0, k - int(0.05 * SR)):k + int(0.05 * SR)], 0.1).max()), 1) for n in ('fx', 'vo', 'sung', 'score', 'beds')}
        laughs.append({'cue': h['cue'], 'at': h['at'], 'peak_t': round(k / SR, 3), 'loudness_100ms': lv,
                       'laugh_over_voice_db': round(lv['fx'] - lv['vo'], 1), 'laugh_over_singing_db': round(lv['fx'] - lv['sung'], 1)})
    print('   laughs', laughs, flush=True)
    if scorelog:
        vc, mc = loud_curve(S['vo'], 0.4), loud_curve(S['score'], 0.4); sp = bx.activity(spans, N, pre=0.0, post=0.0) & (mc > -70)
        under = (vc - mc)[sp]
        scorelog['voice_over_score_lu_while_speaking'] = {'median': round(float(np.median(under)), 1), 'p10': round(float(np.percentile(under, 10)), 1)}
        scorelog['score_lufs_by_act'] = {a_['act']: round(lufs(S['score'][int(a_['t0'] * SR):int(a_['t1'] * SR)]), 2) for a_ in acts['acts']}
        scorelog['silent_under_song_peak_dbfs'] = {f"{o['silent_from']}-{o['silent_to']}": round(db(float(np.abs(S['score'][max(0, int(o['silent_from'] * SR)):max(1, int(o['silent_to'] * SR))]).max()) + 1e-12), 1)
                                                   for o in scorelog['outs']}   # sample peak of the score stem inside each out: -240 is silence
        del vc, mc, sp, under
    by_act = {a_['act']: round(lufs(out[int(a_['t0'] * SR):int(a_['t1'] * SR)]), 2) for a_ in acts['acts']}
    gaps = ~bx.activity(spans, N, pre=0.05, post=0.05); gap_level = loud_curve(out, 0.4)[gaps]
    placed_rows = [r for r in rows if r.get('sounds') or r.get('placed')]
    rep = {'about': 'tools/mix_ep02.py: the whole soundtrack from design/cues_act*.json; vo, words and picks read at mix time; the score from audio/score_plan.json placement (audio/score/*.mp3)',
           'fast_preview': fast, 'file': os.path.relpath(p, EP02), 'sample_rate': SR, 'channels': 2, 'samples': N, 'duration_s': N / SR,
           'integrated_lufs': round(lufs(out), 2), 'true_peak_dbtp': round(db(mf.true_peaks(out).max()), 2), 'ceiling_dbtp': bx.CEIL,
           'master_gain_db': round(float(gain_db), 2), 'limiter_max_db': round(float(gr.max()), 2), 'limiter_over_1db_ms': int((gr > 1.0).sum() / SR * 1000),
           'ffmpeg_ebur128': ebur128(p), 'stems_lufs': {k: round(lufs(v), 2) for k, v in S.items()}, 'by_act_lufs': by_act,
           'quietest_gap_400ms_lufs': round(float(np.percentile(gap_level, 1)), 1),
           'vo': {'file': 'audio/vo/vo.wav', 'duration_s': vo_s, 'words': len(words), 'lufs_after_chain': round(Lv, 2), 'chain': V_info},
           'sheets': sheets, 'stale_clock': stale,
           'counts': {'cues': len(cues), 'foley_and_song': len(rows) + len(skipped), 'placed': len(placed_rows), 'skipped': len(skipped),
                      'hits': sum(len(r.get('sounds', [])) for r in rows), 'ignored_by_brief': {k: len(v) for k, v in ignored.items()}},
           'score': scorelog, 'voice_fixes': vfix, 'laughs': laughs, 'songs': songlog, 'beds': bedlog, 'cues': rows, 'skipped': skipped, 'ignored_by_brief': ignored,
           'made_sounds': {k: v for k, v in PLAN.items() if k in MADE}}
    json.dump(rep, open(A('audio', 'mix_report.json'), 'w'), indent=1, default=float)
    print(f"== {rep['integrated_lufs']} LUFS, {rep['true_peak_dbtp']} dBTP, {N / SR:.3f} s; limiter {rep['limiter_max_db']} dB "
          f"({rep['limiter_over_1db_ms']} ms over 1 dB); ffmpeg {rep['ffmpeg_ebur128']}")
    print('   stems', rep['stems_lufs'], '| by act', by_act, '| quietest gap', rep['quietest_gap_400ms_lufs'])
    print('   cues', rep['counts']); print('  ', '\n   '.join(songlog))
    for r in skipped: print('   SKIPPED', r['id'], r['skipped'])
    print(f'   done in {time.time() - T0:.0f} s')


if __name__ == '__main__':
    main()
