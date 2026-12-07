#!/usr/bin/env python3
"""TWELVE score renderer: a list of notes and beds -> a 48 kHz stereo WAV, from the recorded and made sounds in
audio/score/bank (built by tools/score_bank.py). Free, local.

Copied from ai-film/twelve/tools/score_render.py for POV: Your Entire Life Starts Next Monday. Two changes: the bank
is TWELVE's, read in place (ai-film/twelve/audio/score/bank, not copied), and --float writes a 32-bit float WAV at
the level it was played, without the -1 dBTP trim (tools/score_build.py adds the GM band to it and masters the sum).

    python tools/score_render.py <events.json> <out.wav> [--stems DIR] [--bank BANK.json] [--float]

events.json:
  {"sr": 48000, "length_s": 190.0, "seed": 12,
   "events": [{"t": 2.0, "dur": 6.0, "inst": "cello", "midi": 38, "vel": 0.35, "attack": 1.5, "release": 3.0,
               "gain_db": 0, "pan": -0.2, "reverb_send": 0.4}, ...],
   "beds":   [{"inst": "sub", "midi": 26, "t0": 0.0, "t1": 30.0, "gain_db": -18, "fade_in": 4.0, "fade_out": 3.0},
              {"inst": "child_ghost_partridge", "t0": 140, "t1": 150, "gain_db": -24, "fade_in": 2, "fade_out": 3,
               "reverse": false, "rate": 0.5}, ...],
   "automation": [{"inst": "ALL", "points": [[0, 0], [176.5, 0], [177.0, -120]]}],
   "reverb": {"default": "church", "dry_insts": ["music_box"]}}

Instruments: cello, contrabass, organ, piano, music_box, bowed_metal, sub, fluorescent_hum, winter_wind,
radio_band and the child_* textures (bank.json lists them, each with what it is).

Events (notes). Required: t, dur, inst, midi (not for beds played as events). Optional:
  vel 0..1 (default 0.5): level (amplitude vel^1.5) and, where the bank has layers, which recording (piano p/mf/f,
      cello soft/full bow); strings and organ also darken a little at low vel, as a lighter bow does
  attack, release (s): a raised-cosine fade in over `attack`; after `dur` the note is released: with release up to
      1.2 s a sustained instrument plays its own recorded release (the bow lifting), longer releases fade slowly;
      a piano's release is the damper (default 0.35 s)
  gain_db, pan (-1..1), width (0..1, stereo recordings), reverb_send (0..1+), dry (0..1), lp_hz, hp_hz
  a music_box note rings its natural 1 to 2.5 s whatever its dur
Beds. Required: inst, t0, t1. Optional: gain_db, fade_in, fade_out, midi (repitch a pitched bed / the sub's note /
  bowed_metal's note), rate (playback speed; 0.5 = half speed and an octave down, like tape), reverse, loop (repeat
  a texture that is not a loop already), offset_s (where in a loop to start; default seeded), pan, width,
  reverb_send, dry, lp_hz, hp_hz. A sampled instrument as a bed (organ, cello, ...) is one held note from t0 to t1.
Automation: per instrument (applied to that instrument's whole stem, its reverb included) or "ALL" (the master),
  points [t, dB] joined by straight lines in dB, held before the first and after the last point.
Reverb: one dark stone church ("church": about 5 s, low-passed; "church_far": 6 s, darker; "room": 0.8 s) on
  everything except dry_insts; optional "per_inst": {"radio_band": "room"} (names may use * wildcards).

Out: 24-bit 48 kHz stereo WAV; if its true peak would pass -1 dBTP the whole mix (and every stem) is turned down
to -1 dBTP, never up. --stems DIR writes one WAV per instrument (dry + its own reverb, automation and the same
final gain), which add up to the mix.
"""
import argparse, fnmatch, json, math, os, sys, time

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score_dsp as D                                                    # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_BANK = os.path.normpath(os.path.join(ROOT, '..', '..', 'ai-film', 'twelve', 'audio', 'score', 'bank', 'bank.json'))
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

    def sample(self, inst, midi, vel):
        sp = self.spec(inst)
        smp = sp['samples']
        keys = sorted(smp, key=lambda k: (abs(float(k) - midi), float(k)))
        meta = smp[keys[0]]
        if 'layers' in sp and 'layers' in meta:
            tag = next((t for t, thr in sp['layers'] if vel <= thr), sp['layers'][-1][0])
            meta = meta['layers'].get(tag, meta)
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


def render_note(bank, ev, rng):
    """one event -> (stereo audio, start time s, send, dry)"""
    inst = ev['inst']
    sp = bank.spec(inst)
    d = sp.get('defaults', {})
    kind = sp['kind']
    if kind == 'bed' or (kind == 'sampled' and 'midi' not in ev and sp.get('bed_file')):
        bed = dict(ev)
        bed['t0'] = ev['t']; bed['t1'] = ev['t'] + ev['dur'] + opt(ev, {}, 'release', 'fade_out', default=0)
        bed.setdefault('fade_in', opt(ev, {}, 'attack', default=None))
        bed.setdefault('fade_out', opt(ev, {}, 'release', default=None))
        return render_bed(bank, bed, rng)
    t = float(ev['t']); dur = max(0.01, float(ev['dur']))
    vel = float(min(1.0, max(0.0, ev.get('vel', 0.5))))
    gain = D.lin(float(ev.get('gain_db', 0.0))) * vel ** 1.5
    midi = float(ev['midi'])
    attack = float(opt(ev, d, 'attack', 'fade_in', default=0.005))
    release = float(opt(ev, d, 'release', 'fade_out', default=0.5))
    if kind == 'sampled':
        target = midi + stretch_cents(sp, midi) / 100.0
        s = bank.sample(inst, midi, vel)
        y = D.render_sample_note(s, target, dur, attack, release, rng)
        if d.get('sub_octave_db') is not None and midi - 12 >= 12:
            s2 = bank.sample(inst, midi - 12, vel)
            y2 = D.render_sample_note(s2, target - 12, dur, attack, release, rng)
            y2 = D.lowpass(y2, 450, 2) * D.lin(d['sub_octave_db'])
            n = max(len(y), len(y2))
            y = np.pad(y, ((0, n - len(y)), (0, 0))) + np.pad(y2, ((0, n - len(y2)), (0, 0)))
        if d.get('lp_vel'):
            y = D.onepole_lp(y, 1200.0 * 2 ** (4.5 * vel))
        start = t
    elif inst == 'music_box':
        y, pre = D.music_box_note(midi, vel, seed=int(rng.integers(1 << 30)))
        y = y[:, None]
        start = t - pre
    elif inst == 'sub':
        y = D.sub_drone(midi, dur + release, seed=int(rng.integers(1 << 30)))[:, None]
        y = D.fades(y, attack, release)
        start = t
    else:
        raise SystemExit('score_render: do not know how to play %s' % inst)
    lp = opt(ev, d, 'lp_hz'); hp = opt(ev, d, 'hp_hz')
    if lp:
        y = D.lowpass(y, float(lp), 2)
    if hp:
        y = D.highpass(y, float(hp), 2)
    y = D.place(y * gain, float(ev.get('pan', 0.0)), float(opt(ev, d, 'width', default=1.0)))
    return y, start, float(opt(ev, d, 'reverb_send', 'send', default=0.35)), float(opt(ev, d, 'dry', default=1.0))


def render_bed(bank, bed, rng):
    inst = bed['inst']
    sp = bank.spec(inst)
    d = sp.get('defaults', {})
    t0 = float(bed['t0']); t1 = float(bed['t1'])
    L = max(0.02, t1 - t0)
    n = int(round(L * SR))
    fin = float(opt(bed, d, 'fade_in', 'attack', default=0.5) or 0.0)
    fout = float(opt(bed, d, 'fade_out', 'release', default=0.5) or 0.0)
    gain = D.lin(float(bed.get('gain_db', 0.0))) * (float(bed['vel']) ** 1.5 if 'vel' in bed else 1.0)
    rate = float(bed.get('rate', 1.0) or 1.0)
    kind = sp['kind']
    if inst == 'sub':
        y = D.sub_drone(float(bed.get('midi', 26)), L, seed=int(rng.integers(1 << 30)))[:, None]
    elif kind == 'sampled' and ('midi' in bed or not sp.get('bed_file')):
        midi = float(bed.get('midi', float(sorted(sp['samples'], key=float)[len(sp['samples']) // 2])))
        vel = float(bed.get('vel', 0.5))
        s = bank.sample(inst, midi, vel)
        target = midi + 12 * math.log2(rate) + stretch_cents(sp, midi) / 100.0
        y = D.render_sample_note(s, target, L, 0.0, 0.0, rng, natural_release_max=-1)
        if d.get('sub_octave_db') is not None:
            s2 = bank.sample(inst, midi - 12, vel)
            y2 = D.render_sample_note(s2, target - 12, L, 0.0, 0.0, rng, natural_release_max=-1)
            y = y + D.lowpass(y2[:len(y)], 450, 2) * D.lin(d['sub_octave_db'])
        if d.get('lp_vel'):
            y = D.onepole_lp(y, 1200.0 * 2 ** (4.5 * vel))
    else:
        meta = sp if kind == 'bed' else {'file': sp['bed_file'], 'loop': False}
        x = bank.audio(meta['file'])
        if bed.get('reverse'):
            x = x[::-1].copy()
        ratio = rate
        root = meta.get('root_midi')
        if 'midi' in bed and root is not None:
            ratio *= 2 ** ((float(bed['midi']) - root) / 12.0)
        need = int(math.ceil(n * ratio)) + 64
        loop = bool(bed.get('loop', meta.get('loop', False)))
        if loop:
            off = bed.get('offset_s')
            off = int(float(off) * SR) if off is not None else int(rng.integers(0, max(1, len(x))))
            if not meta.get('loop', False):
                x = D.loopify(x, min(1.5, len(x) / SR / 4))
            src = D.tile(x, need, off)
        else:
            off = int(float(bed.get('offset_s', 0.0)) * SR)
            src = x[off:off + need]
            if len(src) < need:
                src = np.pad(src, ((0, need - len(src)), (0, 0)))
        y = D.varispeed(src, ratio)
    y = D.as2d(y)[:n]
    if len(y) < n:
        y = np.pad(y, ((0, n - len(y)), (0, 0)))
    y = D.fades(y, fin, fout)
    lp = opt(bed, d, 'lp_hz'); hp = opt(bed, d, 'hp_hz')
    if lp:
        y = D.lowpass(y, float(lp), 2)
    if hp:
        y = D.highpass(y, float(hp), 2)
    y = D.place(y * gain, float(bed.get('pan', 0.0)), float(opt(bed, d, 'width', default=1.0)))
    return y, t0, float(opt(bed, d, 'reverb_send', 'send', default=0.2)), float(opt(bed, d, 'dry', default=1.0))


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
    for pat in cfg.get('dry_insts', []):
        if fnmatch.fnmatch(inst, pat):
            return None
    return cfg.get('default', 'church')


def add(buf, y, start):
    o = int(round(start * SR))
    a = max(0, -o)
    o = max(0, o)
    k = min(len(y) - a, len(buf) - o)
    if k > 0:
        buf[o:o + k] += y[a:a + k]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('events')
    ap.add_argument('out')
    ap.add_argument('--stems')
    ap.add_argument('--bank', default=DEFAULT_BANK)
    ap.add_argument('--float', action='store_true')
    a = ap.parse_args()
    t_start = time.time()
    E = json.load(open(a.events))
    if int(E.get('sr', SR)) != SR:
        raise SystemExit('score_render: only 48000 Hz')
    bank = Bank(a.bank)
    N = int(round(float(E['length_s']) * SR))
    seed = int(E.get('seed', 12))
    cfg = E.get('reverb', {}) or {}
    autos = {}
    for au in E.get('automation', []):
        autos.setdefault(au['inst'], []).extend(au['points'])
    items = {}
    for i, ev in enumerate(E.get('events', [])):
        items.setdefault(ev['inst'], []).append(('event', i, ev))
    for i, bd in enumerate(E.get('beds', [])):
        items.setdefault(bd['inst'], []).append(('bed', i, bd))
    for inst in items:
        bank.spec(inst)
    master = np.zeros((N, 2), dtype=np.float32)
    stems = {}
    report = []
    for inst in sorted(items):
        dry = np.zeros((N, 2), dtype=np.float32)
        send = np.zeros((N, 2), dtype=np.float32)
        any_send = False
        for what, i, ev in items[inst]:
            rng = np.random.default_rng([seed, i, 1 if what == 'bed' else 0])
            y, start, s, dr = (render_note(bank, ev, rng) if what == 'event' else render_bed(bank, ev, rng))
            if dr:
                add(dry, y * dr, start)
            if s:
                add(send, y * s, start)
                any_send = True
        irn = reverb_for(inst, cfg)
        stem = dry
        if irn and any_send:
            wet = D.convolve(send, D.reverb_ir(irn))[:N]
            stem = dry + wet
        del send
        if inst in autos:
            stem *= curve(autos[inst], N)[:, None]
        master += stem
        if a.stems:
            stems[inst] = stem
        report.append((inst, len(items[inst]), irn or 'dry', D.db(np.max(np.abs(stem)) + 1e-12), D.db(D.rms(stem) + 1e-12)))
    if 'ALL' in autos:
        g = curve(autos['ALL'], N)[:, None]
        master *= g
        for k in stems:
            stems[k] *= g
    tp = D.true_peak(master)
    trim = 1.0
    if tp > D.lin(-1.0) and not a.float:
        trim = D.lin(-1.0) / tp
        master *= trim
        for k in stems:
            stems[k] *= trim
    k = min(N, int(0.01 * SR))
    if k:
        master[N - k:] *= D.rcos(k)[::-1][:, None]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sf.write(a.out, master, SR, subtype='FLOAT' if a.float else 'PCM_24')
    if a.stems:
        os.makedirs(a.stems, exist_ok=True)
        for kname, st in stems.items():
            if k:
                st[N - k:] *= D.rcos(k)[::-1][:, None]
            sf.write(os.path.join(a.stems, kname + '.wav'), st, SR, subtype='PCM_24')
    print('%-26s %5s %-10s %8s %8s' % ('instrument', 'items', 'reverb', 'peak dB', 'rms dB'))
    for r in report:
        print('%-26s %5d %-10s %8.1f %8.1f' % (r[0], r[1], r[2], r[3] + D.db(trim), r[4] + D.db(trim)))
    print('mix: %.1f s, true peak %.2f dBTP (%s), sample peak %.2f dBFS, rms %.1f dBFS; %.0f s to render; wrote %s%s' % (
        N / SR, D.db(tp * trim), 'turned down %.2f dB' % -D.db(trim) if trim < 1 else 'not touched',
        D.db(np.max(np.abs(master))), D.db(D.rms(master)), time.time() - t_start, a.out,
        (' and %d stems in %s' % (len(stems), a.stems)) if a.stems else ''))


if __name__ == '__main__':
    main()
