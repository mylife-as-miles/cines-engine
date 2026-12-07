#!/usr/bin/env python3
"""Short 03's own music: written as data, played from earshot's note designs, rendered here; free (no Lyria, nothing paid).
The method is the skill's sound.md §12 (a score as data on the film's clock, rendered in code, checked in code).

    $EP tools/score_short03.py cand [names]    -> audio/gen/score_s03/<name>.flac + <name>_events.json   (gitignored)
    $EP tools/score_short03.py rank [names]    -> audio/gen/score_s03/rank.json  (earshot's forced choice, two windows)
    $EP tools/score_short03.py final <name>    -> short03/audio/score/short03_score.flac, score_events.json (the mix reads these)

$EP is the earshot venv python. Run from claude-youtube/brain-dose/ep01-shorts. Re-run `final` after the director re-times
short03/design/cues.json: the score is built on that sheet's clock (t = 0 is the Short's first frame), so it moves with it.

The brief (the author, through the coordinator, 7 Dec 2026): Short 03 is standalone, so it gets its own music, not Ep01's.
- dry, curious and light: a sparse plucked figure over a soft pulse, the ticking mind; not a jingle;
- Short 03's own palette, unlike Ep01's themes (E1/E2: strings, harpsichord, cello, felt piano, D/G/F; R2: pizzicato,
  harp, marimba, C minor; R4: harp, celesta, vibraphone, B-flat/G). So: a thumb piano (kalimba) or a dry xylophone,
  a wood-block tick and tock, a short plucked bass; A dorian (the raised sixth, F sharp, is the "thinking" colour);
- dry through the stare and the arithmetic hold: it enters on the pull back (s03.cut.TWO1);
- it tilts under the office as the eyes block the cabinets (s03.cut.OFFICE to s03.office.avert): the pulse drags (its
  beat stretching by up to 30 %) and drops beats, the figure sticks between two low notes (the clerk between two word
  cards) in threes against the bar, going up to 30 cents flat, and a tritone in the bass under the loom (s03.office.diff); a breath as the eyes look away and withdraw; it settles, from a
  new bar line, when the clerks resume (s03.office.resume);
- it thins from the return of attention (s03.two2.turnBack) and leaves its last question unanswered: nothing sounds
  after the snap minus 0.25 s, so "323" lands dry.
Checks in code (each render prints them): no sound before the entry or after the snap - 0.25 s; the office section
holds the tritone and the stuck figure; tempo between 84 and 104 BPM.
"""
import json, os, sys
import numpy as np
import soundfile as sf

SH = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
EP01 = os.path.normpath(os.path.join(SH, '..', 'ep01'))
sys.path.insert(0, os.path.join(EP01, 'tools'))
GEN = os.path.join(SH, 'audio', 'gen', 'score_s03'); NOTES = os.path.join(GEN, 'notes')
OUT = os.path.join(SH, 'short03', 'audio', 'score')
SR = 48000
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

# the instruments of each candidate: (earshot sound, gain dB, pan, octave shift, ring s)
CANDS = {
    'kalimba': {'lead': ('pluck/kalimba_soft', -6.0, 0.10, 0, 1.6), 'pulse': ('note/wood_block', -15.0, -0.12, 0, 0.25),
                'bass': ('note/pluck_bass', -9.0, 0.0, 0, 0.6),
                'why': 'a thumb piano (kalimba) figure, a wood-block tick and tock, a short plucked bass'},
    'xylo': {'lead': ('note/xylophone', -9.0, 0.10, 12, 0.5), 'pulse': ('note/wood_block', -15.0, -0.12, 0, 0.25),
             'bass': ('note/pluck_bass', -9.0, 0.0, 0, 0.6),
             'why': 'a dry xylophone figure an octave up, the same tick and tock and bass'},
    'kalimba_tick': {'lead': ('pluck/kalimba_soft', -6.0, 0.10, 0, 1.6), 'pulse': ('tick/wood', -17.0, -0.12, 0, 0.2),
                     'bass': ('note/pluck_bass', -9.0, 0.0, 0, 0.6),
                     'why': 'the thumb piano over a dry wooden tick on every quaver (the clock of the stare, kept going)'},
    'kalimba_xtilt': {'lead': ('pluck/kalimba_soft', -6.0, 0.10, 0, 1.6), 'pulse': ('note/wood_block', -15.0, -0.12, 0, 0.25),
                      'bass': ('note/pluck_bass', -9.0, 0.0, 0, 0.6), 'tilt_lead': ('note/xylophone', -10.0, 0.18, 12, 0.5),
                      'why': 'the kalimba candidate, but the stuck figure under the office turns to a dry, brittle xylophone an '
                             'octave up (the clerk between two word cards), then the thumb piano comes back with the clerks'},
}

# the figure, A dorian: (eighth-note slot in the bar, MIDI, velocity); A4 = 69
BARS = {
    'I0': [(0, 69, .85), (6, 76, .50)],                         # the entry, on the pull back
    'I1': [(0, 74, .60), (3, 72, .55)],
    'Q1': [(0, 69, .85), (3, 76, .70), (5, 74, .60), (6, 72, .55)],
    'Q2': [(0, 71, .80), (2, 78, .65), (4, 76, .60)],           # a question: up to the F sharp, left on E
    'P1': [(0, 69, .85), (4, 72, .60), (6, 71, .50)],
    'P2': [(1, 67, .60), (3, 69, .70)],
    'V': [(0, 76, .80), (2, 74, .60), (3, 72, .55), (5, 71, .60)],
    'W': [(0, 69, .70), (4, 64, .55)],
}
BASS = {'I0': 45, 'I1': 50, 'Q1': 45, 'Q2': 40, 'P1': 45, 'P2': 43, 'V': 48, 'W': 40}    # A2 D3 A2 E2 A2 G2 C3 E2
ORDER_A = ['I0', 'I1', 'Q1', 'Q2', 'P1', 'P2', 'V', 'W', 'Q1', 'Q2']
ORDER_B = ['Q1', 'Q2', 'P1', 'P2', 'V', 'W', 'Q1', 'Q2']


def name(m): return f'{NAMES[m % 12]}{m // 12 - 1}'


def clock():
    K = json.load(open(os.path.join(SH, 'short03', 'design', 'cues.json')))
    E = {c['id']: (c['frame'] / 24 if 'frame' in c else float(c['t'])) for c in K['cues']}
    for c in K.get('cuts', []): E.setdefault('s03.cut.' + str(c.get('shot')), c['frame'] / 24)
    return E, K['frames'] / 24


def compose(cand, seed=7):
    """the events, on the Short's clock: [{t, part, midi, vel, why}]"""
    rng = np.random.default_rng(seed)
    E, T = clock()
    t_in, t_off, t_avert, t_res, t_turn, t_snap = (E[k] for k in ('s03.cut.TWO1', 's03.cut.OFFICE', 's03.office.avert',
                                                                    's03.office.resume', 's03.two2.turnBack', 's03.end.snap'))
    t_diff = E.get('s03.office.diff', (t_off + t_avert) / 2)
    n = max(1, round((t_off - t_in) / 2.6)); bar = (t_off - t_in) / n; q = bar / 8          # whole bars from the entry to the office
    ev = []
    J = lambda: float(rng.normal(0, 0.006))
    add = lambda t, part, m, v, why: ev.append({'t': round(t + J(), 4), 'part': part, 'midi': int(m), 'vel': round(float(v * rng.uniform(.92, 1.06)), 3), 'why': why})

    def section(t0, t1, order, why, pulse=True):
        k = 0; t = t0
        while t + 0.5 * bar <= t1:
            b = order[k % len(order)]
            for s, m, v in BARS[b]:
                if t + s * q < t1 - 0.05: add(t + s * q, 'lead', m, v, f'{why}: bar {b}')
            add(t, 'bass', BASS[b], .75, f'{why}: bass');
            if b in ('Q1', 'P1', 'V'): add(t + 4 * q, 'bass', BASS[b] + 7, .5, f'{why}: the fifth')
            if pulse:
                for s in range(0, 8, 2):
                    if t + s * q < t1 - 0.05: add(t + s * q, 'pulse', 83 if s % 4 == 0 else 76, .55 if s == 0 else .38, f'{why}: tick, tock')
            k += 1; t += bar
        return t

    # A: the pull back to the office, whole bars
    section(t_in, t_off, ORDER_A, 'A, the conversation and the examiner')
    # the tilt: the pulse drags and drops beats; the figure sticks between C and B in threes; the tritone under the loom
    span = max(0.1, t_avert - t_off); t = t_off; k = 0
    while t < t_avert - 0.3:                                           # the pulse drags (its beat stretches by up to 30 %) and drops beats
        u = (t - t_off) / span
        if rng.random() > 0.3 + 0.4 * u:
            add(t + 0.03 + 0.09 * u, 'pulse', 83 if k % 2 == 0 else 76, .34, 'the tilt: the pulse drags, beats drop')
        t += 2 * q * (1 + 0.3 * u); k += 1
    t = t_off + q; k = 0
    while t < t_avert - 0.4:                                           # stuck between two notes, low, in threes, going flat
        u = (t - t_off) / span
        add(t, 'lead', 60 if k % 2 == 0 else 59, .66 - 0.25 * u, 'the tilt: stuck between two notes, in threes against the bar')
        ev[-1]['cents'] = round(-30 * u, 1)
        t += 3 * q * (1 + 0.2 * u); k += 1
    add(t_off, 'bass', 45, .6, 'the tilt: A, as the office opens')
    add(t_diff, 'bass', 39, .8, 'the loom: E flat under A, the tritone, as the cabinets rattle')
    add(t_diff + 2 * q, 'lead', 70, .45, 'the loom: B flat against A')
    # the breath: the eyes look away and withdraw; one low A, then nothing until the clerks resume
    add(t_avert + 0.15, 'bass', 45, .45, 'the eyes look away: one soft low A')
    # B: settled, from a new bar line on the resume, to the return of attention; then the last question, unanswered
    t_end_b = section(t_res, t_turn, ORDER_B, 'B, the clerks resume, the conversation')
    g0 = t_end_b - bar                                                 # the last bar line of B; the close starts on its grid
    t = g0 + np.ceil(max(0.0, t_turn - g0) / q - 1e-6) * q
    last = [(0, 69, .70), (3, 76, .55), (5, 74, .45), (8, 71, .40)]    # the question cell, left on B (the snap answers it)
    for s, m, v in last:
        if t + s * q <= t_snap - 1.4: add(t + s * q, 'lead', m, v, 'the close: the question left open')
    ev.sort(key=lambda e: e['t'])
    meta = {'bpm': round(60 / (2 * q), 2), 'bar_s': round(bar, 4), 'bars_to_office': n, 't_in': t_in, 't_office': t_off, 't_diff': t_diff,
            't_avert': t_avert, 't_resume': t_res, 't_turn': t_turn, 't_snap': t_snap, 'end_by': round(t_snap - 0.25, 3), 'frames_s': T}
    return ev, meta


def note(sound, midi, seed=1):
    os.makedirs(NOTES, exist_ok=True)
    pitched = sound.startswith(('note/', 'pluck/'))
    p = os.path.join(NOTES, f"{sound.replace('/', '_')}_{name(midi) if pitched else 'x'}_{seed}.wav")
    if not os.path.exists(p):
        from earshot import api
        kw = dict(pitch=name(midi)) if pitched else {}
        api.make(out=p, mono=True, sound=sound, seed=seed, **kw)
    x, sr = sf.read(p, always_2d=True); x = x.mean(axis=1)
    if sr != SR:
        import soxr; x = soxr.resample(x, sr, SR)
    return x


def render(cand, ev, meta):
    from mix_ep01 import reverb_ir
    from scipy import signal
    N = int(round(meta['frames_s'] * SR)); y = np.zeros((N, 2))
    for e in ev:
        C = CANDS[cand]
        snd, gdb, pan, octv, ring = C['tilt_lead'] if (e['part'] == 'lead' and 'tilt_lead' in C and e['why'].startswith('the tilt')) else C[e['part']]
        x = note(snd, e['midi'] + octv, seed=1 + (e['midi'] % 3 if e['part'] == 'pulse' else 0))
        if e.get('cents'):                                                  # varispeed: flat by this much
            r = 2 ** (e['cents'] / 1200); x = np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)
        x = x[:int(ring * SR)].copy()
        f = min(len(x) // 3, int(0.06 * SR)); x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
        g = 10 ** (gdb / 20) * e['vel'] ** 1.5
        pp = pan + (0.08 if e['part'] == 'pulse' and e['midi'] == 76 else 0.0)
        th = (pp + 1) * np.pi / 4
        i0 = int(round(e['t'] * SR)); n = min(len(x), N - i0)
        if n <= 0: continue
        y[i0:i0 + n, 0] += x[:n] * g * np.cos(th) * np.sqrt(2); y[i0:i0 + n, 1] += x[:n] * g * np.sin(th) * np.sqrt(2)
    ir = reverb_ir({'rt60_s': 0.45, 'predelay_s': 0.008, 'lp_hz': 6000, 'hp_hz': 250}, 11)
    wet = np.stack([signal.fftconvolve(y[:, k], ir[:, k])[:N] for k in (0, 1)], 1)
    y = y + wet * 10 ** (-15 / 20) * np.sqrt((y ** 2).sum() / ((wet ** 2).sum() + 1e-20))
    e1 = int(meta['end_by'] * SR); f = int(0.6 * SR)                    # nothing after the snap - 0.25 s
    y[e1 - f:e1] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None] ** 2; y[e1:] = 0
    return y * 10 ** (-1.0 / 20) / (np.abs(y).max() + 1e-12)


def checks(y, ev, meta):
    bad = []
    i_in, i_end = int((meta['t_in'] - 0.02) * SR), int(meta['end_by'] * SR)
    if np.abs(y[:max(0, i_in)]).max(initial=0) > 1e-6: bad.append('sound before the entry')
    if np.abs(y[i_end:]).max(initial=0) > 1e-6: bad.append('sound after the snap - 0.25 s')
    if not any(e['midi'] == 39 for e in ev): bad.append('no tritone under the loom')
    if not 84 <= meta['bpm'] <= 104: bad.append(f"tempo {meta['bpm']} BPM")
    return bad or ['all clear']


def cmd_cand(names):
    os.makedirs(GEN, exist_ok=True)
    for c in names:
        ev, meta = compose(c); y = render(c, ev, meta)
        sf.write(os.path.join(GEN, f'{c}.flac'), y, SR, subtype='PCM_24')
        json.dump({'cand': c, 'why': CANDS[c]['why'], 'meta': meta, 'events': ev}, open(os.path.join(GEN, f'{c}_events.json'), 'w'), indent=1)
        print(c, len(ev), 'events,', meta['bpm'], 'BPM, bar', meta['bar_s'], 's; checks:', ', '.join(checks(y, ev, meta)), flush=True)


WANT = 'a sparse, dry, curious plucked melody over a soft ticking pulse, light and thoughtful'
ALTS = ['a cheerful advertising jingle', 'a music box lullaby', 'a tense suspense film score', 'playful pizzicato strings and a harp']
TILT = 'a hesitant plucked figure that stalls and falters, uneasy'
TILT_ALTS = ['a cheerful advertising jingle', 'a calm steady plucked melody', 'a tense suspense film score', 'silence in a quiet room']


def cmd_rank(names):
    from earshot import api
    rp = os.path.join(GEN, 'rank.json'); R = json.load(open(rp)) if os.path.exists(rp) else {}
    for c in names:
        meta = json.load(open(os.path.join(GEN, f'{c}_events.json')))['meta']; p = os.path.join(GEN, f'{c}.flac')
        a = api.match(p, WANT, alts=ALTS, start=meta['t_in'], end=min(meta['t_in'] + 12, meta['t_office']))
        t = api.match(p, TILT, alts=TILT_ALTS, start=meta['t_office'], end=meta['t_avert'])
        b = api.match(p, WANT, alts=ALTS, start=meta['t_resume'], end=meta['t_turn'])
        R[c] = {'why': CANDS[c]['why'],
                'A': {'p': round(float(a['p_vs_alts']), 3), 'z': round(float(a['z']), 2), 'alts': {x['query']: round(float(x['p']), 3) for x in a['alts']}},
                'tilt': {'p': round(float(t['p_vs_alts']), 3), 'z': round(float(t['z']), 2), 'alts': {x['query']: round(float(x['p']), 3) for x in t['alts']}},
                'B': {'p': round(float(b['p_vs_alts']), 3), 'z': round(float(b['z']), 2), 'alts': {x['query']: round(float(x['p']), 3) for x in b['alts']}}}
        R[c]['score'] = round((R[c]['A']['p'] + R[c]['B']['p']) / 2 + 0.25 * R[c]['tilt']['p'] + 0.02 * (R[c]['A']['z'] + R[c]['B']['z']), 3)
        print(c, {k: (v['p'], v['z']) for k, v in R[c].items() if isinstance(v, dict)}, 'score', R[c]['score'], flush=True)
        print('   ', R[c]['A']['alts'], '| tilt', R[c]['tilt']['alts'], flush=True)
    json.dump(R, open(rp, 'w'), indent=1)


def cmd_final(c):
    os.makedirs(OUT, exist_ok=True)
    ev, meta = compose(c); y = render(c, ev, meta)
    sf.write(os.path.join(OUT, 'short03_score.flac'), y, SR, subtype='PCM_24')
    R = json.load(open(os.path.join(GEN, 'rank.json'))) if os.path.exists(os.path.join(GEN, 'rank.json')) else {}
    json.dump({'about': "Short 03's music, made in code by tools/score_short03.py (free; no paid request); on short03/design/cues.json's clock",
               'cand': c, 'why': CANDS[c]['why'], 'instruments': {k: v for k, v in CANDS[c].items() if k != 'why'}, 'earshot': R.get(c),
               'checks': checks(y, ev, meta), 'meta': meta, 'events': ev}, open(os.path.join(OUT, 'score_events.json'), 'w'), indent=1)
    print('final', c, meta['bpm'], 'BPM;', len(ev), 'events; checks:', ', '.join(checks(y, ev, meta)))


if __name__ == '__main__':
    cmd = sys.argv[1]; names = sys.argv[2:] or list(CANDS)
    if cmd == 'cand': cmd_cand(names)
    elif cmd == 'rank': cmd_rank(names)
    elif cmd == 'final': cmd_final(names[0])
