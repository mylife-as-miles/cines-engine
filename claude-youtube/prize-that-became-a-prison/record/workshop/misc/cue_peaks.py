import sys, json, numpy as np
sys.path.insert(0, 'audio/tools')
import mix as M
sheet = json.load(open('audio/cues.json')); rep = json.load(open('out/audio/mix_v2.json'))
G = rep['master_gain_db']
seen = {}
for c in sheet['cues']:
    if c.get('mute'): continue
    key = (c['sound'], c.get('rate', 1.0), c.get('lp_hz'), c.get('hp_hz'), c['level_re_voice_db'] + c.get('gain_db', 0))
    if key in seen: continue
    x = M.stereo(M.load(c['sound'])); x = M.rate_change(x, float(c.get('rate', 1.0))); x = M.filt(x, lp=c.get('lp_hz'), hp=c.get('hp_hz'))
    L = M.loudest(x); g = M.db(M.VOICE_REF + key[4] - L + G)
    pk = 20 * np.log10(np.abs(x).max() * g); tp = M.true_peak(x * g)
    seen[key] = 1
    print(f"{c['id']:30s} {c['sound'].split('/')[-1]:34s} L150 {L:6.1f}  level {key[4]:6.1f}  peak {pk:6.1f} dBFS  TP {tp:6.1f}")
