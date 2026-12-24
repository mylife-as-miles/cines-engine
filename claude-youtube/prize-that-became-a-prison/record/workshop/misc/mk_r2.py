import json, os, numpy as np, soundfile as sf
from scipy import signal
KIT = '/home/user/wyzowl/sfx-kit'; SFX = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/audio/sfx'
O = 'r2'; SR = 48000
S = {s['id']: s for s in json.load(open(f'{KIT}/sounds.json'))['sounds']}
def kit(i):
    x, sr = sf.read(f"{KIT}/{S[i]['file']}", always_2d=True); assert sr == SR; return x.mean(1)
def lp(x, hz, order=4):
    sos = signal.butter(order, hz, 'low', fs=SR, output='sos'); return signal.sosfilt(sos, x)
def hp(x, hz, order=2):
    sos = signal.butter(order, hz, 'high', fs=SR, output='sos'); return signal.sosfilt(sos, x)
def room(x, rt=0.6, wet_db=-14, seed=1):
    n = int(rt * SR); r = np.random.default_rng(seed); ir = r.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n)
    ir = lp(ir, 3000); ir /= np.sqrt((ir ** 2).sum())
    y = np.r_[x, np.zeros(n)]; w = signal.fftconvolve(y, ir)[:len(y)]
    return y + w * 10 ** (wet_db / 20)
def norm(x, db=-6):
    return x / (np.abs(x).max() + 1e-12) * 10 ** (db / 20)
def put(name, x): sf.write(f'{O}/{name}.wav', norm(x), SR, subtype='PCM_24')
# mail: muted versions
for i in ['notification-attention-clear', 'tone-ding-low', 'notification-message-in-soft', 'tone-ding-mid']:
    put(f'mail_{i}_lp2500', room(lp(kit(i), 2500)))
put('mail_sfx_mail_chime_lp2500', room(lp(sf.read(f'{SFX}/sfx_mail_chime.flac', always_2d=True)[0].mean(1), 2500)))
# clock loops: 10 s
c = kit('time-clock'); one = c[:SR]                 # tick + tock pattern: 1 s cells
loop = np.concatenate([c[:3 * SR]] * 4)[:10 * SR]; put('clock_kit_loop10', room(loop, wet_db=-18))
pc, _ = sf.read(f'{SFX}/sfx_clock_tick.flac', always_2d=True); put('clock_plan_10', pc.mean(1)[:10 * SR])
# counter / calendar: a roll of 4 ticks at the counter's spacing
for i in ['data-tick', 'click-latch-soft', 'mechanical-switch-light', 'mechanical-ratchet-light', 'click-toggle-soft', 'impact-light-hard']:
    x = kit(i); y = np.zeros(int(3.2 * SR))
    for t in [0.2, 0.75, 1.345, 1.985, 2.67]:
        s = int(t * SR); y[s:s + len(x)] += x[:len(y) - s]
    put(f'roll_{i}', room(y, wet_db=-18))
    put(f'one_{i}', room(x, wet_db=-18))
# seam click candidates
for i in ['mechanical-latch-light', 'click-latch-medium', 'click-latch-firm', 'impact-light-firm', 'impact-light-soft', 'foley-wood-touch', 'click-clip-soft', 'mechanical-switch-heavy']:
    put(f'click_{i}', room(lp(kit(i), 4000), wet_db=-18))
put('click_sfx_seam_click', room(sf.read(f'{SFX}/sfx_seam_click.flac', always_2d=True)[0].mean(1), wet_db=-18))
# YES hits: low-passed
for i in ['impact-heavy-soft', 'impact-deep-soft', 'boom-hit-soft', 'impact-heavy-firm', 'impact-deep-firm']:
    put(f'yes_{i}_lp', lp(kit(i), 1200))
# marker
for i in ['writing-highlighter', 'writing-marker-draw', 'writing-marker-write', 'writing-pen-draw']:
    put(f'marker_{i}', room(kit(i), wet_db=-20))
# cell door: far door + lock / latch
d, _ = sf.read(f'{SFX}/sfx_door_far.flac', always_2d=True); d = d.mean(1)
pk = int(np.argmax(np.abs(d)))
for i in ['mechanical-lock-heavy', 'mechanical-latch-heavy', 'mechanical-lock-light']:
    l = room(lp(kit(i), 1400), rt=1.2, wet_db=-6)
    at = pk + int(0.35 * SR) - int(S[i]['sync']['at'] * SR)
    y = np.r_[d, np.zeros(SR)]; y[at:at + len(l)] += l[:len(y) - at] * 10 ** (-6 / 20) / (np.abs(l).max() + 1e-9) * np.abs(d).max()
    put(f'door_{i}', y)
put('door_alone', d)
print(sorted(os.listdir(O)))
