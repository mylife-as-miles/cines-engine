"""Render the review files for the BGS fight's sound effects, from what is installed in the game.

    <earshot venv>/bin/python tools/sfx/review_sfx.py [--game /home/user/project-TTK]

audio/sfx/review/reel.wav + reel.json
    every installed file of every sound in bank order, 0.7 s apart, at its in-game play gain through the sfx bus and
    the master chain (tools/sfx/webmix.py), so the reel's levels are the fight's levels.
audio/sfx/review/exchange.wav + exchange.json
    tools/sfx/exchange.mjs's scripted exchange (Academic Discipline, a blocked jab, the rival's guard-break, the
    Loose-Leaf Cyclone, the Tome of Oblivion), timed by the game's code with hit stop: every effect at its tick, take,
    pitch, start offset and length, through the mixer chain; the tome's two voice lines on the voice bus (0 dB), summed
    with the effects into the same glue and limiter, so the effects can be judged against the voice. No score.
Both are 48 kHz mono 16-bit (every effect is centred; the browser plays a mono buffer equally in both speakers).

--listen (run it under the audio lock, EARSHOT_THREADS=2) then hears both with earshot: describe, measure and the
annotated sheet (reel-sheet.png, exchange-sheet.png, the exchange's hits and cues marked), into review/listen.json.
"""
import argparse, json, os, subprocess, sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import design_sfx as ds  # noqa: E402
import stable_sfx as sa  # noqa: E402
import webmix as wm  # noqa: E402

SR = 48000
REVIEW = os.path.join(sa.ROOT, 'audio', 'sfx', 'review')
GAP = 0.7


def bank_of(rig):
    js = ("import(process.argv[1]).then(m=>console.log(JSON.stringify({bank:m.sfxBank,base:String(m.sfxBase)})))")
    out = subprocess.run(['node', '-e', js, os.path.join(rig, 'storm', 'sfx-bank.mjs')], check=True,
                         capture_output=True, text=True).stdout
    return json.loads(out)['bank']


def load(path, cache={}):
    if path not in cache:
        x, sr = sf.read(path, dtype='float64', always_2d=True)
        assert sr == SR, path
        cache[path] = x.mean(axis=1)
    return cache[path]


def play(x, rate=1.0, offset=0.0, duration=None):
    """an AudioBufferSourceNode: start(when, offset, duration) at playbackRate `rate` (linear interpolation)"""
    a = int(round(offset * SR))
    b = len(x) if duration is None else min(len(x), a + int(round(duration * SR)))
    x = x[a:b]
    if rate != 1.0 and len(x) > 1:
        t = np.arange(0, len(x) - 1, rate)
        x = np.interp(t, np.arange(len(x)), x)
    return x


def place(out, x, at):
    i = int(round(at * SR))
    m = min(len(x), len(out) - i)
    if m > 0:
        out[i:i + m] += x[:m]


def write(path, x):
    peak = float(np.abs(x).max())
    sf.write(path, np.clip(x, -1, 1).astype(np.float32), SR, subtype='PCM_16')
    return round(20 * np.log10(max(peak, 1e-12)), 2)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--game', default='/home/user/project-TTK')
    ap.add_argument('--listen', action='store_true', help='only hear the rendered files with earshot')
    a = ap.parse_args()
    if a.listen:
        return listen()
    rig = os.path.join(a.game, 'abuja-blockout', 'character-lab', 'arsenal-rig')
    sfx_dir = os.path.join(rig, 'sound', 'sfx')
    bank = bank_of(rig)
    os.makedirs(REVIEW, exist_ok=True)

    # The reel.
    rows, t = [], 0.5
    for sid, e in bank.items():
        for f in e['files']:
            x = load(os.path.join(sfx_dir, f))
            rows.append({'id': sid, 'file': f, 't': round(t, 3), 'length_s': round(len(x) / SR, 3), 'gain_db': e['gain'],
                         'level_db': e['level']})
            t += len(x) / SR + GAP
    bus = np.zeros(int((t + 0.5) * SR))
    for r in rows:
        place(bus, load(os.path.join(sfx_dir, r['file'])) * wm.lin(r['gain_db'] + wm.BUSES['sfx']), r['t'])
    reel = wm.master(bus)
    for r in rows:
        i, n = int(r['t'] * SR), int(r['length_s'] * SR)
        r['heard_m_max_lufs'] = round(ds.momentary_max(reel[i:i + n]), 2)
    peak = write(os.path.join(REVIEW, 'reel.wav'), reel)
    json.dump({'about': 'every installed sound file in bank order, at its in-game gain through the mixer chain '
                        '(tools/sfx/webmix.py); t = start in reel.wav (s); heard = momentary maximum as rendered',
               'gap_s': GAP, 'sample_peak_dbfs': peak, 'sounds': rows},
              open(os.path.join(REVIEW, 'reel.json'), 'w'), indent=1)
    print(f'reel.wav: {len(rows)} files, {len(reel) / SR:.1f} s, peak {peak} dBFS')

    # The exchange.
    ex = json.loads(subprocess.run(['node', os.path.join(HERE, 'exchange.mjs'), rig], check=True, capture_output=True,
                                   text=True).stdout)
    n = int((ex['length_s'] + 1.6) * SR)
    bus, voice = np.zeros(n), np.zeros(n)
    for e in ex['events']:
        if e['type'] == 'sfx':
            if not e.get('file'):
                continue
            x = play(load(os.path.join(sfx_dir, e['file'])), e['rate'], e['offset'], e.get('duration'))
            place(bus, x * wm.lin(e['gain'] + wm.BUSES['sfx']), e['t'])
        else:
            x = sa.decode(os.path.join(rig, 'scholar-voice', e['line'] + '.mp3')).mean(axis=1).astype(np.float64)
            e['length_s'] = round(len(x) / SR, 3)
            place(voice, x * wm.lin(wm.BUSES['voice']), e['t'])
    out = wm.master(bus + voice)          # the game: both buses into one glue and limiter
    mixed, voice = wm.master(bus), wm.master(voice)   # each alone through the chain, to measure them apart
    for e in ex['events']:
        if e['type'] == 'voice':
            i = int(e['t'] * SR)
            e['voice_alone_m_max_lufs'] = round(ds.momentary_max(voice[i:i + int(e['length_s'] * SR)]), 2)
            e['effects_under_it_m_max_lufs'] = round(ds.momentary_max(mixed[i:i + int(e['length_s'] * SR)]), 2)
    peak = write(os.path.join(REVIEW, 'exchange.wav'), out)
    ex.update({'about': 'tools/sfx/exchange.mjs events (t = seconds in exchange.wav, wall time with hit stop) rendered '
                        'through the mixer chain; voice lines on the voice bus (0 dB) into the same chain',
               'sample_peak_dbfs': peak, 'effects_m_max_lufs': round(ds.momentary_max(mixed), 2),
               'voice_m_max_lufs': round(ds.momentary_max(voice), 2)})
    json.dump(ex, open(os.path.join(REVIEW, 'exchange.json'), 'w'), indent=1)
    print(f"exchange.wav: {len(out) / SR:.1f} s, {sum(1 for e in ex['events'] if e['type'] == 'sfx')} effects, "
          f"peak {peak} dBFS; effects M max {ex['effects_m_max_lufs']}, voice M max {ex['voice_m_max_lufs']}")


def listen():
    from earshot import api
    keep = ('integrated_lufs', 'lufs_integrated', 'loudness_range_lu', 'lra', 'true_peak_dbtp', 'sample_peak_dbfs',
            'momentary_max_lufs', 'short_term_max_lufs', 'crest_db', 'onsets', 'onset_rate', 'spectral_centroid_hz')
    out = {}
    for name in ('reel', 'exchange'):
        wav = os.path.join(REVIEW, name + '.wav')
        meta = json.load(open(os.path.join(REVIEW, name + '.json')))
        cues = ([{'t': m['t'], 'kind': 'hit', 'id': m['label']} for m in meta['marks']] if name == 'exchange' else
                [{'t': r['t'], 'kind': 'sound', 'id': r['file']} for r in meta['sounds']])
        d = api.describe(wav)
        m = api.measure(wav)
        sh = api.sheet(wav, os.path.join(REVIEW, name + '-sheet.png'), cues={'events': cues})
        flat = {k: v for k, v in (m.items() if isinstance(m, dict) else []) if not isinstance(v, (list, dict))}
        out[name] = {'describe': {'summary': d.get('summary'),
                                  'audioset': [f"{x['label']} {float(x['p']):.2f}" for x in (d.get('audioset') or [])[:6]]},
                     'measure': flat, 'sheet': os.path.basename(sh.get('png', name + '-sheet.png')),
                     'sheet_summary': sh.get('summary')}
        print(name, json.dumps(out[name], indent=1, default=str)[:3000])
    json.dump(out, open(os.path.join(REVIEW, 'listen.json'), 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
