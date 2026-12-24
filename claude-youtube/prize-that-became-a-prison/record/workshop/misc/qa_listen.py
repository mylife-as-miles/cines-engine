"""earshot QA of out/audio/mix_v2.wav: measure, listen to chosen windows, and scan the effects stem for speech."""
import json, os, sys, time
import numpy as np, soundfile as sf
from earshot import api

P = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison'
D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, 'qa_listen.json')
MIX = f'{P}/out/audio/mix_v2.wav'
FX = f'{P}/out/audio/mix_v2_stems/effects.wav'
SPEECHY = ('Speech', 'Male speech, man speaking', 'Female speech, woman speaking', 'Conversation', 'Narration, monologue',
           'Babbling', 'Chatter', 'Crowd', 'Hubbub, speech noise, speech babble', 'Singing', 'Choir', 'Whispering', 'Speech synthesizer')
res = {}


def labels(d):
    for key in ('audioset', 'labels', 'audioset_labels', 'tags_audioset'):
        v = d.get(key)
        if v:
            return [((it.get('label') or it.get('name')), float(it.get('p') or it.get('prob') or it.get('score') or 0)) if isinstance(it, dict)
                    else (it[0], float(it[1])) for it in v]
    return []


def tags(d):
    return [f"{t['term']} (z {t['z']:+.1f})" for t in (d.get('top_tags') or [])[:4]]


t0 = time.time()
m = api.measure(MIX, light=True) if 'measure' not in res else res['measure']
res['measure'] = {k: m.get(k) for k in m if not isinstance(m.get(k), (list, dict))}
print('measure:', {k: res['measure'].get(k) for k in ('lufs_integrated', 'lufs', 'true_peak_dbtp', 'peak_dbfs', 'lra_lu', 'clipped_samples', 'clipping', 'noise_floor_dbfs', 'duration')}, flush=True)

WINDOWS = {'busiest_gestures_280_310': (280.0, 310.0), 'busiest_events_142_172': (142.5, 172.5),
           'quietest_65_95': (65.0, 95.0), 'total_silence_600_630': (600.0, 630.0)}
x, sr = sf.read(MIX, dtype='float32')
fxs, _ = sf.read(FX, dtype='float32')
for name, (a, b) in WINDOWS.items():
    seg = os.path.join(D, f'win_{name}.wav')
    sf.write(seg, x[int(a * sr):int(b * sr)], sr, subtype='PCM_24')
    segfx = os.path.join(D, f'winfx_{name}.wav')
    sf.write(segfx, fxs[int(a * sr):int(b * sr)], sr, subtype='PCM_24')
    tl = api.timeline(segfx, detail='high')
    ev = []
    for e in (tl.get('events') or [])[:80]:
        ev.append({'t': round(float(e['t']) + a, 2), 'kind': e.get('kind'), 'label': e.get('label'), 'peak_dbfs': e.get('peak_dbfs'),
                   'over_bed_db': e.get('prominence_db'), 'ast': e.get('ast')})
    tlm = api.timeline(seg, detail='normal')
    dm, df = api.describe(seg), api.describe(segfx)
    res[name] = {'window_s': [a, b], 'describe_mix': {'tags': tags(dm), 'audioset': [f'{l} {p:.2f}' for l, p in labels(dm)[:6]]},
                 'describe_effects_stem': {'tags': tags(df), 'audioset': [f'{l} {p:.2f}' for l, p in labels(df)[:6]]},
                 'effects_stem_events': ev, 'effects_stem_summary': tl.get('summary'), 'mix_summary': tlm.get('summary'),
                 'mix_describe_summary': dm.get('summary'), 'effects_describe_summary': df.get('summary')}
    print(f"\n== {name} {a}-{b} s", flush=True)
    print(' MIX:', dm.get('summary'), flush=True)
    print(' MIX timeline:', tlm.get('summary'), flush=True)
    print(' EFFECTS STEM:', df.get('summary'), flush=True)
    print(' EFFECTS STEM timeline:', tl.get('summary'), flush=True)
    for e in ev[:50]:
        print('  ', e, flush=True)
    json.dump(res, open(OUT, 'w'), indent=1, default=str)

# speech scan of the effects stem (beds + effects + air, no voice): 10 s windows, 5 s apart
scan = []
N = len(fxs) / sr
for s in np.arange(0, N - 1, 5.0):
    e = min(N, s + 10)
    d = api.describe(FX, start=float(s), end=float(e))
    labs = labels(d)
    sp = max([p for l, p in labs if l in SPEECHY] or [0.0])
    top = [f'{l} {p:.2f}' for l, p in labs[:3]]
    scan.append({'t': [round(float(s), 1), round(float(e), 1)], 'speech_p': round(sp, 2), 'top': top})
    if sp >= 0.15:
        print(f'SPEECH? {s:.0f}-{e:.0f} s: {sp:.2f} {top}', flush=True)
res['speech_scan_effects_stem'] = {'windows': len(scan), 'max_speech_p': max(w['speech_p'] for w in scan),
                                   'flagged_0.15': [w for w in scan if w['speech_p'] >= 0.15], 'all': scan}
print('speech scan: max', res['speech_scan_effects_stem']['max_speech_p'], 'over', len(scan), 'windows;',
      len(res['speech_scan_effects_stem']['flagged_0.15']), 'at 0.15 or more', flush=True)
json.dump(res, open(OUT, 'w'), indent=1, default=str)
print(f'{time.time() - t0:.0f} s')
