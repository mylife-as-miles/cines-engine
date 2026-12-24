import sys
sys.path.insert(0, '/home/user/cines-engine/ai-film/mutant-world/audio')
import numpy as np
import build_mix as bm
SR = 48000
x2 = np.load(sys.argv[1]).astype(np.float64)
seg = np.concatenate([np.zeros((SR // 2, 2)), x2[:SR // 2]])     # 0.5 s of nothing (the takes' layer before the join) then A2
j = SR // 2
def env(s):
    hp = bm.bp(bm.mono(s), 3000, None, 4)
    return [bm.db(np.sqrt(np.mean(hp[j + k*48:j + (k+1)*48]**2))) for k in range(-4, 24)]
raw = env(seg)
f = seg.copy(); n = int(0.003 * SR); f[j:j+n] *= bm.rcos(n)[:, None]
fd = env(f)
print('takes layer only, HP>3k RMS per 1 ms from -4 ms (join at 0):')
print('raw   ', ' '.join(f'{v:6.1f}' for v in raw))
print('3ms in', ' '.join(f'{v:6.1f}' for v in fd))
# A2's own HF level later in its first 0.5 s
hp = bm.bp(bm.mono(x2[:SR//2]), 3000, None, 4)
e = [bm.db(np.sqrt(np.mean(hp[k*48:(k+1)*48]**2))) for k in range(5, 500)]
print('A2 HP>3k 1 ms RMS from 5 ms to 0.5 s: median', round(float(np.median(e)), 1), 'max', round(max(e), 1))
