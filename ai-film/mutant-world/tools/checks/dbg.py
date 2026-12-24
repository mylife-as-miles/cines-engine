import sys, json
sys.path.insert(0, '/home/user/cines-engine/ai-film/mutant-world/audio')
import numpy as np, soundfile as sf
import build_mix as bm
SR = 48000
U='/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/'
A, B, A2 = U+'05154c77-412578.mp4', U+'03d11457-413271.mp4', U+'dcc3df06-413734.mp4'
out, st, wind = bm.build_original_wind_film(A, B, A2)
d, _ = sf.read(sys.argv[1], dtype='float64', always_2d=True)
n1 = len(d); i0 = 89 * SR
df = out[i0:n1] - d[i0:n1]
k = np.argmax(np.abs(df).max(1))
print('max at', (i0 + k) / SR, df[k], 'out', out[i0+k], 'd', d[i0+k], 'wind', wind[i0+k])
w = np.abs(wind[i0:n1]).max(1); kk = np.argmax(w); print('wind peak in xfade', w.max(), 'at', (i0+kk)/SR)
print('wind peak whole A2', np.abs(wind[n1:]).max(), 'part1 wind peak', np.abs(wind[:i0]).max())
