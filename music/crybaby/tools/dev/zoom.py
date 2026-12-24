import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfilt
y,sr=sf.read('/home/user/cines-engine/music/crybaby/out/crybaby.wav'); m=y.mean(1)
h=sosfilt(butter(4,8000,'high',fs=sr,output='sos'),m)
sys.path.insert(0,'/home/user/cines-engine/music/crybaby/tools')
for t in [180.35,226.6,157.15,200.35,170.35,70.35]:
    a=int((t-0.05)*sr); b=int((t+0.1)*sr); i=a+np.argmax(np.abs(h[a:b])); tp=i/sr
    loc=np.sqrt(np.mean(h[i-4800:i+4800]**2))
    print(f'{t}: HF peak at {tp:.4f}s  {20*np.log10(abs(h[i])+1e-12):.1f} dB, local rms {20*np.log10(loc):.1f} dB; full-band level {20*np.log10(np.sqrt(np.mean(m[i-4800:i+4800]**2))):.1f} dB')
