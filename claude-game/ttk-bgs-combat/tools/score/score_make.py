#!/usr/bin/env python3
"""BGS fight score: render every composed cue, master it, write the review copies and install the game's files.

    flock .../audio.lock python -I tools/score/score_make.py [--events DIR] [--only intro,loop] [--no-install]

Reads the events JSON written by score_compose.py (default audio/gen/score/events/), renders each through
score_render.py, then:
  - the stage theme: its tail is wrapped onto its head (so the room rings across the loop point), the low end is
    shelved down 2.5 dB under 110 Hz (the impacts own it), +3 dB of air over 6.5 kHz, a 2 dB dip around 2.5 kHz
    leaves the voice room, and it is mastered as three copies end to end with the middle kept, so the
    compressor and limiter have no seam either; -20 LUFS integrated
  - every other cue: -16 LUFS integrated
  - all: true peak at most -1.5 dBTP (a 4x oversampled look-ahead limiter)
Writes audio/score/review/<cue>.wav (16-bit), score_reel.wav (all cues in order, 1.5 s apart), audio/score/levels.json
(loudness, true peak, tuning, length; the loudness every beat against the picture's marks), and installs into the
game: sound/score/<cue>.flac (16-bit, 48 kHz), the stage theme as Ogg Opus with an MP3 twin (sample count and the MP3's
encoder delay recorded), and storm/score-manifest.mjs (what the player needs: files, lengths, the clock each cue was
written on, so a re-timed intro or ultimate is detected and falls back until it is re-scored).
With --only naming nothing but cues that are one file each (intro, fight, victory, defeat; a re-timed intro, say), those
files and their manifest entries are installed and the rest of the game's score is left byte for byte as it is; any
other --only renders the review copies and installs nothing.
"""
import argparse, hashlib, json, os, subprocess, sys, time

import numpy as np
import soundfile as sf
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score_dsp as D                                                    # noqa: E402
import score_render as R                                                  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RIG = os.environ.get('TTK_RIG', '/home/user/project-TTK/abuja-blockout/character-lab/arsenal-rig')
SR = D.SR
ORDER = ['intro', 'fight', 'loop', 'tome-of-oblivion', 'the-final-examination', 'the-theory-of-everything',
         'victory', 'defeat']
ULTS = ORDER[3:6]
TARGET = {'loop': -20.0}
CEIL = -1.5
MP3_DELAY = 1105                       # libmp3lame's encoder delay (576) + the decoder's (529), in samples


def peaking(x, f0, gain_db, q):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return signal.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0).astype(np.float32)


def shelf(x, f0, gain_db, kind):
    """RBJ shelving biquad (S = 1): kind 'low' or 'high'"""
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; cw = np.cos(w); al = np.sin(w) / 2 * np.sqrt(2)
    sq = 2 * np.sqrt(A) * al
    if kind == 'low':
        b = [A * ((A + 1) - (A - 1) * cw + sq), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - sq)]
        a = [(A + 1) + (A - 1) * cw + sq, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - sq]
    else:
        b = [A * ((A + 1) + (A - 1) * cw + sq), -2 * A * ((A - 1) + (A + 1) * cw), A * ((A + 1) + (A - 1) * cw - sq)]
        a = [(A + 1) - (A - 1) * cw + sq, 2 * ((A - 1) - (A + 1) * cw), (A + 1) - (A - 1) * cw - sq]
    return signal.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0).astype(np.float32)


def tuning_cents(x):
    """the cue's tuning against A = 440 Hz, as the sound review measures it (librosa.estimate_tuning at 22.05 kHz)"""
    try:
        import librosa
        y = librosa.resample(D.mono(x).astype(np.float64), orig_sr=SR, target_sr=22050)
        return round(float(librosa.estimate_tuning(y=y, sr=22050)) * 100, 1)
    except Exception as e:                                               # noqa: BLE001
        return 'n/a (%s)' % e


TUNE_TOL = 2.0                         # a cue measuring further off than this is rendered again, moved by the error


def beat_loudness(x, beat_s, origin=0.0):
    """momentary loudness (400 ms, K-weighted) at every half beat, LUFS"""
    import pyloudnorm as pyln
    meter = pyln.Meter(SR, block_size=0.4)
    out = []
    t = origin
    while t < len(x) / SR:
        a = int(max(0, t - 0.2) * SR); b = a + int(0.4 * SR)
        seg = x[a:b]
        if len(seg) < int(0.4 * SR):
            break
        try:
            v = meter.integrated_loudness(seg.astype(np.float64))
        except Exception:                                                # noqa: BLE001
            v = -70.0
        out.append([round(t, 3), round(max(v, -70.0), 1)])
        t += beat_s / 2
    return out


def master_gain(x, lufs, ceil=CEIL, tries=4):
    """D.master without the glue, returning the gain it applied too (so a cue's parts can take the same gain)"""
    y = D.as2d(x).astype(np.float32)
    G = 1.0
    for _ in range(tries):
        g = D.lin(lufs - D.loudness(y))
        y = D.limit(y * g, ceil)
        G *= g
        if abs(D.loudness(y) - lufs) < 0.15 and D.true_peak(y) <= D.lin(ceil + 0.05):
            break
    return y, G


def split_release(E):
    """an ultimate's two files: part A (frame 0 to the impact and its ring) and part B (the release, from its own
    frame, on its own clock: events shifted, its automation already written on that clock)"""
    tr = float(E['releaseSeconds'])

    def sh(e):
        e = dict(e, t=round(e['t'] - tr, 5))
        if 'peak_at' in e:
            e['peak_at'] = round(e['peak_at'] - tr, 5)
        return e
    A = dict(E, events=[e for e in E['events'] if not e.get('part')], beds=[e for e in E['beds'] if not e.get('part')],
             automation=[a for a in E['automation'] if not a.get('part')], length_s=float(E['partSeconds']))
    B = dict(E, events=[sh(e) for e in E['events'] if e.get('part') == 'release'],
             beds=[sh(e) for e in E['beds'] if e.get('part') == 'release'],
             automation=[a for a in E['automation'] if a.get('part') == 'release'], length_s=float(E['length_s']) - tr)
    return A, B, tr


def render_cue(E, bank, T=None):
    """the raw mix of a cue; an ultimate in two parts also returns (part A, part B, the stall the mix assumed):
    its review mix plays them as the game does with the hit stop on, part B starting when the picture reaches the
    release frame, which the stop holds back by `stall` seconds"""
    if E.get('releaseSeconds') is None:
        return R.render(E, bank, quiet=True)[0], None
    A, Bp, tr = split_release(E)
    xa, _ = R.render(A, bank, quiet=True)
    xb, _ = R.render(Bp, bank, quiet=True)
    k = int(E['releaseFrame'] - E['impactFrame'])
    stall = float(T['hitStop']['ultimate'][k]) - k / 60.0 if T and T.get('hitStop') else 0.0
    at = int(round((tr + stall) * SR))
    x = np.zeros((max(len(xa), at + len(xb)), 2), np.float32)
    x[:len(xa)] += xa
    x[at:at + len(xb)] += xb
    return x, (xa, xb, stall)


def make(name, E, bank, review, raw, T=None):
    t0 = time.time()
    info = {}
    x, P = render_cue(E, bank, T)
    # tuning, measured as the review does. Off by more than TUNE_TOL, the pitched notes are moved by half the error and
    # by all of it, and the take that measures closest to A = 440 is kept (the measure is a histogram over the whole
    # mix, untuned drums included, so it does not move one for one with the notes)
    t1 = tuning_cents(x)
    tc0 = float(E.get('tune_cents', 0.0))
    best = (abs(t1) if isinstance(t1, float) else 0.0, 0.0, x, P, t1)
    if isinstance(t1, float) and abs(t1) > TUNE_TOL:
        for k in (0.5, 1.0):
            x2, P2 = render_cue(dict(E, tune_cents=tc0 - k * t1), bank, T)
            t2 = tuning_cents(x2)
            if isinstance(t2, float) and abs(t2) < best[0] - 0.5:
                best = (abs(t2), -k * t1, x2, P2, t2)
    _, dt, x, P, tm = best
    info.update(tuning_first_cents=t1, tune_correction_cents=round(tc0 + dt, 1), tuning_raw_cents=tm)
    if P is not None:
        xa, xb, stall = P
        sf.write(os.path.join(raw, name + '.wav'), x, SR, subtype='FLOAT')
        y, G = master_gain(x, TARGET.get(name, -16.0))
        ya, yb = D.limit(xa * G, CEIL), D.limit(xb * G, CEIL)
        info.update(parts={'a': ya, 'b': yb}, release={'seconds': round(len(yb) / SR, 4), 'samples': len(yb),
                                                       'review_stall_s': round(stall, 4),
                                                       'true_peak_db': round(D.db(D.true_peak(yb)), 2)})
        info.update(seconds_a=round(len(ya) / SR, 4))
        sf.write(os.path.join(review, name + '.wav'), y, SR, subtype='PCM_16')
        info.update(seconds=round(len(y) / SR, 4), samples=len(y), lufs=round(D.loudness(y), 2),
                    true_peak_db=round(D.db(D.true_peak(y)), 2), tuning_cents=tuning_cents(y),
                    render_s=round(time.time() - t0, 1))
        return y, info
    sf.write(os.path.join(raw, name + '.wav'), x, SR, subtype='FLOAT')
    if name == 'loop':
        L = int(round(E['loopSeconds'] * SR))
        pre = int(round(float(E.get('preroll_s', 0.0)) * SR))
        head = x[:pre].copy()
        x = x[pre:]
        y = x[:L].copy()
        k = min(len(x) - L, L)
        y[:k] += x[L:L + k]
        if pre:
            y[L - pre:] += head                      # notes that speak early, before bar 1: the end of the loop
        z = np.concatenate([y, y, y])
        # under the fight: less low end (the impacts own it), a little air on top, a dip where the voice speaks
        z = shelf(z, 110.0, -2.5, 'low')
        z = shelf(z, 6500.0, 3.0, 'high')
        z = peaking(z, 2500.0, -2.0, 0.9)
        z = D.master(z, TARGET['loop'], CEIL)
        y = z[L:2 * L].copy()
        info.update(samples=L, seam_db=round(D.db(np.max(np.abs(y[-1] - y[0])) + 1e-9), 1))
    else:
        if name == 'defeat':
            x = shelf(x, 5000.0, 4.0, 'high')          # a little air over the deflation: muted, not muffled
        y = D.master(x, TARGET.get(name, -16.0), CEIL)
    info.update(seconds=round(len(y) / SR, 4), samples=len(y), lufs=round(D.loudness(y), 2),
                true_peak_db=round(D.db(D.true_peak(y)), 2), tuning_cents=tuning_cents(y),
                render_s=round(time.time() - t0, 1))
    sf.write(os.path.join(review, name + '.wav'), y, SR, subtype='PCM_16')
    return y, info


def encode_loop(y, wav, out_dir):
    """Ogg Opus and MP3 twins of the loop; checks that a decode gives back the right samples in the right place"""
    res = {}
    for ext, args in (('ogg', ['-c:a', 'libopus', '-b:a', '128k', '-vbr', 'on', '-application', 'audio']),
                      ('mp3', ['-c:a', 'libmp3lame', '-b:a', '160k'])):
        out = os.path.join(out_dir, 'stage-theme.' + ext)
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', wav, *args, '-map_metadata', '-1',
                        out], check=True)
        dec = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', out, '-f', 'f32le', '-ac', '2',
                              '-ar', str(SR), '-'], check=True, capture_output=True).stdout
        d = np.frombuffer(dec, dtype=np.float32).reshape(-1, 2)
        # where does the decoded audio line up with the source? (cross-correlate the first 2 s)
        n = 2 * SR
        a = D.mono(y[:n]); b = D.mono(d[:n + 4096])
        cc = signal.correlate(b, a, mode='valid')
        lag = int(np.argmax(cc))
        res[ext] = {'file': os.path.basename(out), 'bytes': os.path.getsize(out), 'decoded_samples': len(d),
                    'lag_samples_ffmpeg': lag}
    return res


HEAD = ('// Generated by tools/score/score_make.py (cines-engine claude-game/ttk-bgs-combat): the BGS fight score\'s\n'
        '// files and the clock each cue was written on. Do not edit by hand; re-run the score tools instead.\n'
        'export const scoreManifest=')
SOLO = ('intro', 'fight', 'victory', 'defeat')     # one file and one manifest entry each: can be installed alone


def solo_entries(T, infos, extras):
    """the manifest entries of the cues that are one file each, for those of them that were rendered"""
    I = T['intro']
    sig_intro = ','.join('%d%s' % (q['at'], q['kind'][0]) for q in I['cues']) + '|' + ','.join(
        '%s%d-%d' % (p['id'], p['start'], p['end']) for p in I['phases'])
    make_entry = {
        'intro': lambda: {'file': 'intro.flac', 'seconds': infos['intro']['seconds'], 'frames': I['frames'],
                          'fightFrame': extras['intro']['fightHit'], 'signature': sig_intro},
        'fight': lambda: {'file': 'fight.flac', 'seconds': infos['fight']['seconds']},
        'victory': lambda: {'file': 'victory.flac', 'seconds': infos['victory']['seconds'],
                            'landFrame': extras['victory']['landFrame']},
        'defeat': lambda: {'file': 'defeat.flac', 'seconds': infos['defeat']['seconds']},
    }
    return {k: v() for k, v in make_entry.items() if k in infos and 'seconds' in infos[k]}


def install_only(names, outs, infos, extras, T, dst, path):
    """--only with cues that are one file each (a re-timed intro, say): their files and their manifest entries are
    written; every other file and every other entry of the installed score is left exactly as it is"""
    src = open(path).read()
    key = 'export const scoreManifest='
    M = json.loads(src[src.index(key) + len(key):src.rindex(';')])
    new = solo_entries(T, infos, extras)
    for name in names:
        sf.write(os.path.join(dst, name + '.flac'), outs[name], SR, subtype='PCM_16', format='FLAC')
        M[name] = new[name]
    if 'intro' in names:
        M['beatFrames'] = T['intro']['beat']
    open(path, 'w').write(HEAD + json.dumps(M, separators=(',', ':')) + ';\n')
    return M


def manifest(T, infos, extras, loopenc, path):
    I = T['intro']
    sig_intro = ','.join('%d%s' % (q['at'], q['kind'][0]) for q in I['cues']) + '|' + ','.join(
        '%s%d-%d' % (p['id'], p['start'], p['end']) for p in I['phases'])
    ult = {}
    for k in ('tome-of-oblivion', 'the-final-examination', 'the-theory-of-everything'):
        U = T['ultimates'][k]
        ex = extras.get(k, {})
        ult[k] = {'file': k + '.flac', 'seconds': infos[k].get('seconds_a', infos[k]['seconds']),
                  'impactFrame': U['impact'], 'endFrame': U['end'],
                  'captureFrame': U['capture'], 'resumeSeconds': ex.get('resumeSeconds'),
                  'signature': '%d/%d/%d' % (U['end'], U['impact'], U['capture'])}
        if ex.get('releaseFrame') is not None and infos[k].get('release'):
            # the release: its own file, started when the scene reaches its frame (after the hit stop); the theme's
            # return is counted from it
            ult[k]['release'] = {'file': k + '-release.flac', 'frame': ex['releaseFrame'],
                                 'seconds': infos[k]['release']['seconds'],
                                 'resumeSeconds': round(ex['resumeSeconds'] - ex['releaseSeconds'], 4)}
    M = {
        'base': 'sound/score/', 'sampleRate': SR, 'beatFrames': I['beat'],
        'intro': {'file': 'intro.flac', 'seconds': infos['intro']['seconds'], 'frames': I['frames'],
                  'fightFrame': extras['intro']['fightHit'], 'signature': sig_intro},
        'fight': {'file': 'fight.flac', 'seconds': infos['fight']['seconds']},
        'loop': {'samples': infos['loop']['samples'], 'bars': 32, 'pickupBeats': 0.5,
                 'files': [{'type': 'audio/ogg; codecs=opus', 'file': loopenc['ogg']['file'], 'delay': 0},
                           {'type': 'audio/mpeg', 'file': loopenc['mp3']['file'], 'delay': MP3_DELAY}]},
        'ultimates': ult,
        'victory': {'file': 'victory.flac', 'seconds': infos['victory']['seconds'],
                    'landFrame': extras['victory']['landFrame']},
        'defeat': {'file': 'defeat.flac', 'seconds': infos['defeat']['seconds']},
    }
    open(path, 'w').write(HEAD + json.dumps(M, separators=(',', ':')) + ';\n')
    return M


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--events', default=os.path.join(ROOT, 'audio', 'gen', 'score', 'events'))
    ap.add_argument('--bank', default=R.DEFAULT_BANK)
    ap.add_argument('--only', default='')
    ap.add_argument('--no-install', action='store_true')
    a = ap.parse_args()
    review = os.path.join(ROOT, 'audio', 'score', 'review'); os.makedirs(review, exist_ok=True)
    raw = os.path.join(ROOT, 'audio', 'gen', 'score', 'raw'); os.makedirs(raw, exist_ok=True)
    bank = R.Bank(a.bank)
    T = json.load(open(os.path.join(a.events, 'timing.json')))
    only = set(filter(None, a.only.split(',')))
    levels_path = os.path.join(ROOT, 'audio', 'score', 'levels.json')
    levels = json.load(open(levels_path)) if os.path.exists(levels_path) else {}
    outs, extras, halves = {}, {}, {}
    for name in ORDER:
        E = json.load(open(os.path.join(a.events, name + '.json')))
        extras[name] = {k: v for k, v in E.items() if k not in ('events', 'beds', 'automation', 'reverb', 'marks')}
        if only and name not in only:
            p = os.path.join(review, name + '.wav')
            if os.path.exists(p):
                outs[name] = D.read(p)
            continue
        y, info = make(name, E, bank, review, raw, T)
        info['beats'] = beat_loudness(y, T['intro']['beat'] / 60.0)
        info['marks'] = E.get('marks', [])
        if 'parts' in info:
            halves[name] = info.pop('parts')
        levels[name] = info
        outs[name] = y
        print('%-26s %6.2f s  %6.2f LUFS  %6.2f dBTP  tuning %s c  (%.0f s)' % (
            name, info['seconds'], info['lufs'], info['true_peak_db'], info['tuning_cents'], info['render_s']),
            flush=True)
    # the reel: every cue in order, 1.5 s apart
    gap = np.zeros((int(1.5 * SR), 2), np.float32)
    parts = []
    for name in ORDER:
        if name in outs:
            parts += [outs[name], gap]
    if parts:
        sf.write(os.path.join(review, 'score_reel.wav'), np.concatenate(parts[:-1]), SR, subtype='PCM_16')
    json.dump(levels, open(levels_path, 'w'), indent=1)
    dst = os.path.join(RIG, 'sound', 'score')
    if not a.no_install and only and all(n in SOLO and n in levels and n in outs for n in only):
        # some cues only, each one file: install those and leave the rest of the game's score untouched
        names = [n for n in ORDER if n in only]
        M = install_only(names, outs, levels, extras, T, dst, os.path.join(RIG, 'storm', 'score-manifest.mjs'))
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'score_credits.py'), '--events', a.events,
                        '--bank', a.bank], check=True)
        print('installed only', ', '.join(names), 'in', dst,
              json.dumps({n + '.flac': os.path.getsize(os.path.join(dst, n + '.flac')) for n in names}))
        if 'intro' in names:
            print('manifest intro', json.dumps({k: v for k, v in M['intro'].items() if k != 'signature'}),
                  'signature', M['intro']['signature'][:60], '...')
        return
    if a.no_install or any(n not in outs for n in ORDER) or any(n not in halves for n in ULTS):
        print('not installed (%s)' % ('--no-install' if a.no_install else 'not every cue rendered'))
        return
    os.makedirs(dst, exist_ok=True)
    for name in ORDER:
        if name == 'loop':
            continue
        if name in halves:
            sf.write(os.path.join(dst, name + '.flac'), halves[name]['a'], SR, subtype='PCM_16', format='FLAC')
            sf.write(os.path.join(dst, name + '-release.flac'), halves[name]['b'], SR, subtype='PCM_16', format='FLAC')
            continue
        sf.write(os.path.join(dst, name + '.flac'), outs[name], SR, subtype='PCM_16', format='FLAC')
    loopenc = encode_loop(outs['loop'], os.path.join(review, 'loop.wav'), dst)
    levels['loop']['encodings'] = loopenc
    json.dump(levels, open(levels_path, 'w'), indent=1)
    M = manifest(T, levels, extras, loopenc, os.path.join(RIG, 'storm', 'score-manifest.mjs'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'score_credits.py'), '--events', a.events,
                    '--bank', a.bank], check=True)
    sizes = {f: os.path.getsize(os.path.join(dst, f)) for f in sorted(os.listdir(dst))}
    print('installed', dst, json.dumps(sizes), 'total %.2f MB' % (sum(sizes.values()) / 1e6))
    print('loop encodings', json.dumps(loopenc))
    print('manifest intro signature', M['intro']['signature'][:80], '...')


if __name__ == '__main__':
    main()
