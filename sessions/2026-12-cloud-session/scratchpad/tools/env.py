import sys, numpy as np, soundfile as sf
for f in sys.argv[1:]:
    x, sr = sf.read(f, always_2d=True); x = x.mean(1)
    hop = int(0.25 * sr)
    e = [20*np.log10(np.sqrt(np.mean(x[i:i+hop]**2))+1e-9) for i in range(0, len(x)-hop+1, hop)]
    mx = max(e)
    print('%-28s %s' % (f.split('/')[-1][:28], ' '.join('%3d' % round(v - mx) for v in e)))
