import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt
y,sr=sf.read('/home/user/cines-engine/music/crybaby/out/crybaby.wav')
m=y.mean(1)
# clicks: 2nd difference of the >8k band against its 50 ms local rms
h=sosfilt(butter(4,8000,'high',fs=sr,output='sos'),m)
k=int(0.05*sr); n=len(h)//k
blk=h[:n*k].reshape(n,k); rms=np.sqrt((blk**2).mean(1))+1e-9; pk=np.abs(blk).max(1)
cr=pk/rms; loud=rms>1e-4
idx=np.argsort(cr*loud)[::-1][:8]
print('HF crest (peak/rms) top blocks:',' '.join(f'{i*k/sr:.2f}s:{cr[i]:.1f}' for i in idx), '| median', np.median(cr[loud]).round(1))
d2=np.abs(np.diff(m,2)); env=np.convolve(np.abs(m),np.ones(480)/480,'same')+1e-4
r=d2/env[1:-1]; top=np.argsort(r)[::-1][:5]
print('2nd-diff/env top:',' '.join(f'{i/sr:.3f}s:{r[i]:.2f}' for i in top), '| p99.99', np.percentile(r,99.99).round(2))
# loudness per 8-bar block (approx: bars of 3.33 s from 0.6 s)
mt=pyln.Meter(sr)
spb=60/72; T0=0.6
for b0 in range(1,71,4):
    a=int((T0+(b0-1)*4*spb)*sr); b=int((T0+(b0+3)*4*spb)*sr)
    seg=y[a:min(b,len(y))]
    if len(seg)<sr: continue
    l=mt.integrated_loudness(seg) if len(seg)>0.5*sr else float('nan')
    print(f'bars {b0:2d}-{b0+3:2d}: {l:6.1f} LUFS  peak {20*np.log10(np.abs(seg).max()):5.1f}')
print('tail last 1s peak', 20*np.log10(np.abs(y[-sr:]).max()+1e-12).round(1), 'first 0.5s peak', 20*np.log10(np.abs(y[:sr//2]).max()+1e-12).round(1))
