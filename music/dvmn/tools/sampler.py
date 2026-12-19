#!/usr/bin/env python3
"""D.V.M.N.: play recorded orchestra samples (bank/, built by tools/bank.py, plus TWELVE's cello section and double
bass) note by note. Uses TWELVE's sample code (ai-film/twelve/tools/score_dsp.py): a sustained note keeps its own
attack, has its sustain lengthened from its own loop region with cross-fades, and ends in its own recorded release.

What this adds:
- where a note starts inside its recording, by articulation: the violin-section sustains swell in over 0.25-2 s,
  so a legato note starts 60 ms before the sound reaches its steady level, and a detached stroke 15 ms before;
  spiccato starts at its first -12 dB, so the stroke speaks at once;
- dynamic layers picked by velocity, keeping their recorded level difference, and round robins in turn;
- single-layer instruments darken as they get softer.
"""
import json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, os.path.join(REPO, 'ai-film', 'twelve', 'tools'))
import score_dsp as D                                                    # noqa: E402

SR = D.SR
BANK = os.path.join(ROOT, 'bank')
TWELVE = os.path.join(REPO, 'ai-film', 'twelve', 'audio', 'score', 'bank')


def twelve_entry(name, soft_db=-6.0):
    """TWELVE's cello / contrabass entries in this bank's form (its layers were each levelled on their own, so the
    soft bow is put back about 6 dB under the full one)"""
    spec = json.load(open(os.path.join(TWELVE, 'bank.json')))['instruments'][name]
    out = []
    for m, s in spec['samples'].items():
        lays = s.get('layers') or {'p': s}
        for i, (tag, l) in enumerate(sorted(lays.items(), key=lambda kv: kv[0] != 'p')):
            out.append({'file': os.path.join(TWELVE, l['file']), 'root': l['root_midi'] + l['tune_cents'] / 100,
                        'loop_s': l['loop_s'], 'release_at_s': l['release_at_s'], 'layer': i, 'rr': 0,
                        'gain_db': soft_db if (tag == 'p' and len(lays) > 1) else 0.0, 'nominal': int(m)})
    return {'kind': 'sustain', 'layers': max(o['layer'] for o in out) + 1, 'samples': out,
            'licence': spec['licence'], 'what': spec['what']}


class Inst:
    def __init__(self, name, spec):
        self.name, self.kind, self.n_layers = name, spec['kind'], spec['layers']
        self.samples = spec['samples']
        self.roots = sorted({s['nominal'] for s in self.samples})
        self._audio, self._speak, self._rr = {}, {}, {}

    def audio(self, s):
        f = s['file'] if os.path.isabs(s['file']) else os.path.join(BANK, s['file'])
        if f not in self._audio:
            self._audio[f] = D.read(f)
        return self._audio[f]

    def speak(self, s, x):
        """seconds into the recording where it reaches 4 dB under its steady level (sustains) or its first -12 dB
        (short and struck notes)"""
        key = id(x)
        if key not in self._speak:
            e = D.env_db(x, 0.005)
            if self.kind == 'sustain':
                a, b = (int(v / 0.005) for v in s['loop_s'])
                ref = np.median(e[a:max(a + 1, b)])
                i = int(np.argmax(e >= ref - 4.0))
            else:
                i = int(np.argmax(e >= e.max() - 12.0))
            self._speak[key] = i * 0.005
        return self._speak[key]

    def pick(self, midi, vel, alt=False):
        # nearest recorded note; on a tie, shift down (a sample played lower sounds more natural than higher);
        # alt: the second nearest, so a part doubling another in unison plays a different recording
        order = sorted(self.roots, key=lambda r: (abs(r - midi), r < midi))
        root = order[1] if alt and len(order) > 1 and abs(order[1] - midi) <= 5 else order[0]
        cands = [s for s in self.samples if s['nominal'] == root]
        # the layer follows the written dynamic, not the humanised velocity (the recorded dynamics of one note
        # can differ by 14 dB, so a velocity wobble must never flip a note between them): p 48, mf 80, f 96 and up
        vq = 16 * round(vel / 16)
        want = float(np.clip((vq - 48) / 48, 0, 1)) * (self.n_layers - 1)
        layer = min({s['layer'] for s in cands}, key=lambda L: abs(L - want))
        cands = sorted((s for s in cands if s['layer'] == layer), key=lambda s: s['rr'])
        k = (root, layer); i = self._rr.get(k, 0); self._rr[k] = i + 1
        return cands[i % len(cands)]

    def note(self, midi, dur, vel, mode='legato', release=None, rng=None, alt=False):
        """one note: `dur` s from its start, at fractional MIDI `midi`, velocity 1-127.
        mode: legato | detache | spic | hit"""
        s = self.pick(midi, vel, alt)
        x = self.audio(s)
        sp = self.speak(s, x)
        lead, fade = {'legato': (0.06, 0.015), 'detache': (0.015, 0.004), 'spic': (0.004, 0.002),
                      'hit': (0.0, 0.0)}[mode]
        off = max(0.0, sp - lead) if mode != 'hit' else 0.0
        o = int(off * SR)
        if self.kind == 'sustain':
            ls, le = s['loop_s']
            ls = max(ls, off + 0.05)
            smp = D.Sample(x[o:], s['root'], loop=(ls - off, max(ls - off + 0.3, le - off)),
                           release_at=max(0.1, s['release_at_s'] - off))
            y = D.render_sample_note(smp, midi, dur, attack=fade, release=0.35 if release is None else release,
                                     rng=rng)
        else:
            smp = D.Sample(x[o:], s['root'], sustain=False)
            y = D.render_sample_note(smp, midi, dur, attack=fade, release=0.15 if release is None else release,
                                     rng=rng)
        g = s['gain_db'] + 20.0 * np.log10(max(vel, 1) / 100.0) * (1.6 if self.n_layers == 1 else 1.0)
        y = y * D.lin(g)
        if self.n_layers == 1 and vel < 110:
            y = D.onepole_lp(y, 2500 + 17000 * (vel / 110) ** 2)
        return y


def load():
    spec = json.load(open(os.path.join(BANK, 'bank.json')))
    spec['cello'] = twelve_entry('cello')
    spec['contrabass'] = twelve_entry('contrabass')
    return {k: Inst(k, v) for k, v in spec.items()}


def mix_in(buf, y, t0, pan=0.0, width=1.0, gain_db=0.0):
    y = D.place(y, pan, width) * D.lin(gain_db)
    a = int(round(t0 * SR))
    if a < 0:
        y, a = y[-a:], 0
    b = min(len(buf), a + len(y))
    if b > a:
        buf[a:b] += y[:b - a]
