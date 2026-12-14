#!/usr/bin/env python3
"""BGS fight score renderer: a list of notes -> a 48 kHz stereo WAV, from the recorded and made sounds in the bank
(built by score_bank.py). Adapted from TWELVE's tools/score_render.py (cines-engine, ai-film/twelve). Free, local.

    python -I tools/score/score_render.py <events.json> <out.wav> [--stems DIR] [--bank BANK/bank.json]

events.json:
  {"sr": 48000, "length_s": 12.0, "seed": 12,
   "events": [{"t": 2.0, "dur": 0.4, "inst": "vln_spic", "midi": 62, "vel": 0.7, "pan": -0.3}, ...],
   "beds": [{"inst": "cym_swell", "peak_at": 5.6, "rise": 1.8, "gain_db": -6}, ...],
   "automation": [{"inst": "ALL", "points": [[0, 0], [9.5, 0], [10.5, -120]]}],
   "reverb": {"default": "hall", "dry_insts": ["sub_hit"]}}

Changed from TWELVE's: every key of a sampled instrument may hold several recordings per dynamic layer (round
robins), chosen per note by the note's own seeded random generator; unpitched percussion (taiko, bass drum, cymbals,
gong, snare, woodblock) takes an optional `tune` in semitones instead of a note; `cym_swell` events are placed by
their peak (`peak_at`, with `rise` the seconds of crescendo wanted before it); `sub_hit` and `riser` are synthesised
(a riser ends at t + dur); the default room is the bright hall. The output is not limited here (score_master.py
masters it); only if its true peak would pass 0 dBTP is the whole mix turned down to -1 dBTP.

Events (notes). Required: t, dur, inst, midi (not for unpitched percussion or swells). Optional:
  vel 0..1 (default 0.5): level (amplitude vel^1.5) and which recording (the layers' thresholds); strings and brass
      with lp_vel also darken a little at low vel
  attack, release (s); gain_db, pan (-1..1), width (0..1), reverb_send, dry, lp_hz, hp_hz, tune (semitones)
  rr (int): force a round robin; otherwise chosen by the note's random generator
"""
import argparse, fnmatch, json, math, os, sys, time

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score_dsp as D                                                    # noqa: E402

SCRATCH = os.environ.get('SCORE_SCRATCH', '/tmp/claude-0/-home-user/95fff3c4-43c8-5b0b-9d7b-75c96eb3ae8e/scratchpad/score')
DEFAULT_BANK = os.path.join(os.environ.get('SCORE_BANK', os.path.join(SCRATCH, 'bank')), 'bank.json')
SR = D.SR


class Bank:
    def __init__(self, path):
        self.path = path
        self.dir = os.path.dirname(os.path.abspath(path))
        self.b = json.load(open(path))
        self.ins = self.b['instruments']
        self._cache = {}

    def spec(self, inst):
        if inst not in self.ins:
            raise SystemExit('score_render: unknown instrument %r (bank has: %s)' % (inst, ', '.join(sorted(self.ins))))
        return self.ins[inst]

    def audio(self, rel):
        if rel not in self._cache:
            self._cache[rel] = D.read(os.path.join(self.dir, rel))
        return self._cache[rel]

    def sample(self, inst, midi, vel, rng, rr=None):
        sp = self.spec(inst)
        smp = sp['samples']
        keys = sorted(smp, key=lambda k: (abs(float(k) - midi), float(k)))
        entry = smp[keys[0]]
        tag = next((t for t, thr in sp['layers'] if vel <= thr), sp['layers'][-1][0])
        variants = entry['layers'].get(tag) or next(iter(entry['layers'].values()))
        if isinstance(variants, dict):
            variants = [variants]
        i = int(rr) % len(variants) if rr is not None else int(rng.integers(len(variants)))
        meta = variants[i]
        root = meta['root_midi'] + meta.get('tune_cents', 0.0) / 100.0
        loop = tuple(meta['loop_s']) if meta.get('loop_s') else None
        return D.Sample(self.audio(meta['file']), root, loop, meta.get('release_at_s'), bool(sp.get('sustain')))


def opt(ev, d, *names, default=None):
    for n in names:
        if n in ev and ev[n] is not None:
            return ev[n]
    for n in names:
        if n in d:
            return d[n]
    return default


def stretch_cents(sp, midi):
    c = sp.get('stretch_poly')
    return float(np.polyval(c, midi)) if c else 0.0


LEAD_CAP = {'short': 0.05, 'sustain': 0.08}           # the most a note is moved earlier to speak on its time (s)


def lead_s(y, sustain):
    """how long a rendered note takes to speak: from its first sample to the first millisecond within 20 dB of its
    early peak (the attack a listener, and a sync detector, hears). Short notes look for that peak in their first
    200 ms, sustained ones in 400 ms; capped (LEAD_CAP), so a slow bloom is not dragged a beat early."""
    a = np.abs(D.as2d(y)).max(axis=1)
    w = SR // 1000
    n = min(len(a) // w, 400 if sustain else 200)
    if n < 2:
        return 0.0
    e = a[:n * w].reshape(n, w).max(axis=1)
    ip = int(np.argmax(e))
    j = int(np.argmax(e[:ip + 1] >= 0.1 * e[ip]))
    return min(j / 1000.0, LEAD_CAP['sustain' if sustain else 'short'])


def render_note(bank, ev, rng, tune_cents=0.0):
    """one event -> (stereo audio, start time s, send, dry). A sampled note starts early by the time its recording
    takes to speak (lead_s), so its attack lands on `t`; `lead`: false keeps the raw start, and so does an `attack`
    fade of 0.1 s or more (a deliberate swell). tune_cents moves every pitched note (the cue's tuning correction)."""
    inst = ev['inst']
    sp = bank.spec(inst)
    d = sp.get('defaults', {})
    kind = sp['kind']
    t = float(ev['t']); dur = max(0.01, float(ev.get('dur', 1.0)))
    vel = float(min(1.0, max(0.0, ev.get('vel', 0.5))))
    gain = D.lin(float(ev.get('gain_db', 0.0))) * vel ** 1.5
    attack = float(opt(ev, d, 'attack', default=0.002))
    release = float(opt(ev, d, 'release', default=0.3))
    start = t
    if kind == 'sampled':
        pitched = sp.get('pitched', True)
        midi = float(ev.get('midi', 60)) if pitched else 60.0
        s = bank.sample(inst, midi, vel, rng, ev.get('rr'))
        if pitched:
            target = midi + stretch_cents(sp, midi) / 100.0 + float(ev.get('tune', 0.0)) + tune_cents / 100.0
        else:
            target = s.root + float(ev.get('tune', 0.0))
        if sp.get('sustain'):
            y = D.render_sample_note(s, target, dur, attack, release, rng)
        else:
            # a struck or short note rings as recorded until its note-off, then is damped over `release`
            y = D.render_sample_note(s, target, dur, attack, release, rng)
        if d.get('lp_vel') or ev.get('lp_vel'):
            y = D.onepole_lp(y, 1500.0 * 2 ** (4.0 * vel))
        if ev.get('lead', True) and attack < 0.1:
            start = t - lead_s(y, bool(sp.get('sustain')))
    elif kind == 'swell':
        takes = sp['takes']
        rise = float(ev.get('rise', 2.0))
        name = min(takes, key=lambda k: (takes[k]['peak_s'] < rise - 0.05, abs(takes[k]['peak_s'] - rise)))
        meta = takes[name]
        x = bank.audio(meta['file'])
        skip = max(0.0, meta['peak_s'] - rise)
        after = float(ev.get('after', 0.6))                     # how long it rings past its peak
        a = int(skip * SR); b = int((meta['peak_s'] + after) * SR)
        y = D.fades(x[a:b], min(0.15, rise * 0.3), min(after, 0.4))
        start = float(ev['peak_at']) - (meta['peak_s'] - skip)
        gain = D.lin(float(ev.get('gain_db', 0.0))) * (vel ** 1.5 if 'vel' in ev else 1.0)
    elif inst == 'sub_hit':
        y = D.sub_hit(float(ev.get('midi', 26)) + tune_cents / 100.0, max(0.4, dur), drop=float(ev.get('drop', 12.0)),
                      seed=int(rng.integers(1 << 30)))[:, None]
    elif inst == 'synth_bass':
        y = D.synth_bass(float(ev.get('midi', 38)) + tune_cents / 100.0, dur, vel, seed=int(rng.integers(1 << 30)),
                         bright=float(ev.get('bright', 1.0)))[:, None]
    elif inst == 'hybrid_hit':
        y = D.hybrid_hit(float(ev.get('midi', 38)) + tune_cents / 100.0, max(0.3, dur), seed=int(rng.integers(1 << 30)),
                         crack=float(ev.get('crack', 1.0)))[:, None]
    elif inst == 'kick':
        y = D.kick(float(ev.get('midi', 33)) + tune_cents / 100.0, max(0.15, dur), seed=int(rng.integers(1 << 30)),
                   click=float(ev.get('click', 1.0)))[:, None]
    elif inst == 'hat':
        y = D.hat(max(0.02, dur), seed=int(rng.integers(1 << 30)), tone=float(ev.get('tone', 1.0)))[:, None]
    elif inst == 'riser':
        y = D.riser(dur, float(ev.get('midi', 62)) + tune_cents / 100.0, seed=int(rng.integers(1 << 30)),
                    noise=float(ev.get('noise', 0.6)), tone=float(ev.get('tone', 0.5)))
    elif inst == 'sub':
        y = D.sub_drone(float(ev.get('midi', 26)) + tune_cents / 100.0, dur + release, seed=int(rng.integers(1 << 30)))[:, None]
        y = D.fades(y, attack, release)
    else:
        raise SystemExit('score_render: do not know how to play %s' % inst)
    lp = opt(ev, d, 'lp_hz'); hp = opt(ev, d, 'hp_hz')
    if lp:
        y = D.lowpass(y, float(lp), 2)
    if hp:
        y = D.highpass(y, float(hp), 2)
    y = D.place(y * gain, float(ev.get('pan', 0.0)), float(opt(ev, d, 'width', default=1.0)))
    return y, start, float(opt(ev, d, 'reverb_send', 'send', default=0.3)), float(opt(ev, d, 'dry', default=1.0))


def curve(points, n):
    pts = sorted((float(t), float(v)) for t, v in points)
    tt = np.arange(n) / SR
    dbs = np.interp(tt, [p[0] for p in pts], [p[1] for p in pts])
    g = np.power(10.0, dbs / 20.0).astype(np.float32)
    g[dbs <= -119.0] = 0.0
    return g


def reverb_for(inst, cfg):
    if inst in set(cfg.get('dry_insts', [])):
        return None
    for pat, name in cfg.get('per_inst', {}).items():
        if fnmatch.fnmatch(inst, pat):
            return name
    return cfg.get('default', 'hall')


def add(buf, y, start):
    o = int(round(start * SR))
    a = max(0, -o)
    o = max(0, o)
    k = min(len(y) - a, len(buf) - o)
    if k > 0:
        buf[o:o + k] += y[a:a + k]


def render(E, bank, stems_wanted=False, quiet=False):
    t_start = time.time()
    pre = float(E.get('preroll_s', 0.0))                 # room before t = 0 for notes that start early (the loop)
    tc = float(E.get('tune_cents', 0.0))
    N = int(round((float(E['length_s']) + pre) * SR))
    seed = int(E.get('seed', 12))
    cfg = E.get('reverb', {}) or {}
    autos = {}
    for au in E.get('automation', []):
        autos.setdefault(au['inst'], []).extend([[a + pre, b] for a, b in au['points']])
    items = {}
    for i, ev in enumerate(E.get('events', []) + E.get('beds', [])):
        items.setdefault(ev.get('bus', ev['inst']), []).append((i, ev))
    master = np.zeros((N, 2), dtype=np.float32)
    stems = {}
    report = []
    irs = {}
    for group in sorted(items):
        dry = np.zeros((N, 2), dtype=np.float32)
        send = np.zeros((N, 2), dtype=np.float32)
        any_send = False
        for i, ev in items[group]:
            rng = np.random.default_rng([seed, i])
            y, start, s, dr = render_note(bank, ev, rng, tc)
            start += pre
            if dr:
                add(dry, y * dr, start)
            if s:
                add(send, y * s, start)
                any_send = True
        irn = reverb_for(group, cfg)
        stem = dry
        if irn and any_send:
            if irn not in irs:
                irs[irn] = D.reverb_ir(irn)
            stem = dry + D.convolve(send, irs[irn])[:N]
        del send
        if group in autos:
            stem *= curve(autos[group], N)[:, None]
        master += stem
        if stems_wanted:
            stems[group] = stem
        report.append((group, len(items[group]), irn or 'dry', D.db(np.max(np.abs(stem)) + 1e-12),
                       D.db(D.rms(stem) + 1e-12)))
    if 'ALL' in autos:
        g = curve(autos['ALL'], N)[:, None]
        master *= g
        for k in stems:
            stems[k] *= g
    tp = D.true_peak(master)
    trim = 1.0
    if tp > 1.0:
        trim = D.lin(-1.0) / tp
        master *= trim
        for k in stems:
            stems[k] *= trim
    if not quiet:
        print('%-12s %5s %-6s %8s %8s' % ('instrument', 'notes', 'room', 'peak dB', 'rms dB'))
        for r in report:
            print('%-12s %5d %-6s %8.1f %8.1f' % (r[0], r[1], r[2], r[3] + D.db(trim), r[4] + D.db(trim)))
        print('mix: %.2f s, true peak %.2f dBTP (%s), rms %.1f dBFS; %.0f s to render' % (
            N / SR, D.db(tp * trim), 'turned down %.2f dB' % -D.db(trim) if trim < 1 else 'not touched',
            D.db(D.rms(master)), time.time() - t_start))
    return master, stems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('events')
    ap.add_argument('out')
    ap.add_argument('--stems')
    ap.add_argument('--bank', default=DEFAULT_BANK)
    a = ap.parse_args()
    E = json.load(open(a.events))
    master, stems = render(E, Bank(a.bank), bool(a.stems))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sf.write(a.out, master, SR, subtype='FLOAT')
    if a.stems:
        os.makedirs(a.stems, exist_ok=True)
        for k, st in stems.items():
            sf.write(os.path.join(a.stems, k + '.wav'), st, SR, subtype='FLOAT')
    print('wrote', a.out)


if __name__ == '__main__':
    main()
