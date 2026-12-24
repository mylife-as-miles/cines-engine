import sys
sys.path.insert(0, '/home/user/cines-engine/ai-film/mutant-world/audio')
import numpy as np
import build_mix as bm
from scipy import signal
SR = 48000
x = np.load(sys.argv[1]).astype(np.float64)[:int(4.0*SR)]
m = x.mean(1)
bands = {'full': (None, None), 'v80-400': (80, 400), 'f400-2500': (400, 2500), 'hi4k+': (4000, None)}
h = int(0.02 * SR)
res = {}
for k, (lo, hi) in bands.items():
    y = bm.bp(m, lo, hi, 4) if (lo or hi) else m
    n = len(y) // h
    res[k] = 20*np.log10(np.sqrt((y[:n*h].reshape(n, h)**2).mean(1)) + 1e-9)
# spectral flatness/harmonicity proxy: autocorrelation pitch strength in 70-250 Hz per 40 ms
def pitch(seg):
    seg = seg - seg.mean()
    if np.sqrt(np.mean(seg**2)) < 1e-4: return 0, 0
    ac = np.correlate(seg, seg, 'full')[len(seg)-1:]
    ac /= ac[0] + 1e-12
    lo, hi = int(SR/250), int(SR/70)
    k = np.argmax(ac[lo:hi]) + lo
    return ac[k], SR / k
lp = bm.bp(m, 60, 1000, 4)
print(' t     full  v80-400 f400-2500 hi4k+  voicing f0')
for i in range(len(res['full'])):
    t = i * 0.02
    s0 = int(t*SR); seg = lp[s0:s0+int(0.04*SR)]
    r, f0 = pitch(seg)
    print(f'{t:5.2f} ' + ' '.join(f'{res[k][i]:7.1f}' for k in bands) + f'   {r:5.2f} {f0:5.0f}')
