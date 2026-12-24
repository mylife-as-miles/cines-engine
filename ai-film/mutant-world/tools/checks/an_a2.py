import sys
sys.path.insert(0, '/home/user/cines-engine/ai-film/mutant-world/audio')
import numpy as np, soundfile as sf
import build_mix as bm
SR = 48000
U='/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/'
A2 = U+'dcc3df06-413734.mp4'
x = bm.decode(A2)
print('decoded', len(x), len(x)/SR, 'need', round(1064/24*SR))
print('first samples', x[:3].tolist(), 'last', x[-3:].tolist())
print('A2 lufs', bm.lufs(x), 'tp', bm.true_peak_db(x))
m = bm.mono(x)
h = SR // 2
print('RMS per 0.5 s (dBFS), A2 time:')
row = []
for i in range(0, len(m) // h + 1):
    seg = m[i*h:(i+1)*h]
    if len(seg) == 0: break
    row.append(f'{i*0.5:5.1f}:{bm.db(np.sqrt(np.mean(seg**2))):6.1f}')
for k in range(0, len(row), 8): print('  '.join(row[k:k+8]))
# fine envelope around the flashes
for t0, t1 in ((13.2, 14.0), (37.9, 38.7), (41.5, 44.32)):
    print(f'-- 20 ms RMS {t0}-{t1}')
    hh = SR // 50
    out = []
    for t in np.arange(t0, t1, 0.02):
        seg = m[int(t*SR):int(t*SR)+hh]
        out.append(f'{t:6.2f}:{bm.db(np.sqrt(np.mean(seg**2))):6.1f}')
    for k in range(0, len(out), 10): print('  '.join(out[k:k+10]))
np.save(sys.argv[1], x.astype(np.float32))
