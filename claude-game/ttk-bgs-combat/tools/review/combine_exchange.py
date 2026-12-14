"""Review proxy: Foley's scripted exchange with the score under it, as the game would play it.

    <earshot venv>/bin/python tools/review/combine_exchange.py

Reads audio/sfx/review/exchange.wav + exchange.json (effects and voice, already through the mixer chain) and the
score renders in audio/score/review/. The stage theme plays from 0 on the music bus (-9 dB); when the Tome of Oblivion
starts (its first event), the theme fades over 0.15 s and the Tome cue starts on the ultimate's frame 0; music ducks
9 dB under each voice line (60 ms attack, 550 ms release), as storm/mixer.mjs does. A proxy: the effects were mastered
on their own, so the shared glue/limiter is approximated by a sum with a peak check. Writes
audio/review/full_exchange.wav (48 kHz stereo) and full_exchange.json.
"""
import json, os
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SR = 48000
db = lambda x: 10 ** (x / 20)

def stereo(x):
    return np.stack([x, x], 1) if x.ndim == 1 else x

ex, sr = sf.read(os.path.join(ROOT, 'audio/sfx/review/exchange.wav'), dtype='float32'); assert sr == SR
meta = json.load(open(os.path.join(ROOT, 'audio/sfx/review/exchange.json')))
loop, sr2 = sf.read(os.path.join(ROOT, 'audio/score/review/loop.wav'), dtype='float32'); assert sr2 == SR
tome, sr3 = sf.read(os.path.join(ROOT, 'audio/score/review/tome-of-oblivion.wav'), dtype='float32'); assert sr3 == SR
ex, loop, tome = stereo(ex), stereo(loop), stereo(tome)

events = meta['events']
start_tick = next(s['start'] for s in meta['script']['player'] if s['id'] == 'tome-of-oblivion')
t_tome = min(e['t'] for e in events if e['tick'] >= start_tick)
voice = [(e['t'], e['t'] + e.get('length_s', 1.6)) for e in events if e.get('type') == 'voice']

n = len(ex) + int(4 * SR)
music = np.zeros((n, 2), np.float32)
k = int(t_tome * SR)
music[:k] = np.resize(loop, (k, 2))[:k]
fade = int(.15 * SR)
tail = np.resize(loop, (k + fade, 2))[k:k + fade] * np.linspace(1, 0, fade)[:, None]
music[k:k + fade] += tail
m = min(len(tome), n - k); music[k:k + m] += tome[:m]
music *= db(-9)

# Duck under the voice: target -9 dB while a line plays, smoothed with one-pole attack/release at 1 ms control rate.
target = np.zeros(n)
for a, b in voice:
    target[int(a * SR):int(b * SR)] = 1
ctrl = target[::48]; g = np.zeros_like(ctrl); s = 0.0
for i, v in enumerate(ctrl):
    tau = .06 if v > s else .55
    s += (v - s) * (1 - np.exp(-0.001 / (tau / 3)))
    g[i] = s
gain = db(-9 * np.repeat(g, 48)[:n])
music *= gain[:, None]

out = music.copy(); out[:len(ex)] += ex
peak = float(np.abs(out).max())
if peak > db(-1.5):
    out *= db(-1.5) / peak
os.makedirs(os.path.join(ROOT, 'audio/review'), exist_ok=True)
sf.write(os.path.join(ROOT, 'audio/review/full_exchange.wav'), out, SR, subtype='PCM_16')
json.dump({'t_tome': t_tome, 'voice': voice, 'music_bus_db': -9, 'duck_db': -9, 'peak_dbfs_before_trim': 20 * np.log10(peak),
           'note': 'proxy: effects pre-mastered; stage theme then the Tome cue; ducked under voice'},
          open(os.path.join(ROOT, 'audio/review/full_exchange.json'), 'w'), indent=1)
print('tome at', round(t_tome, 3), 's; voice', voice, '; peak', round(20 * np.log10(peak), 2), 'dBFS')
