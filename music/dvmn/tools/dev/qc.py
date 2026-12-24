import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfilt, stft
x,sr=sf.read(sys.argv[1]); m=x.mean(1) if x.ndim>1 else x
# 1) grain: spectral flatness 4-10 kHz in frames with content
f,t,Z=stft(m,sr,nperseg=4096,noverlap=2048); P=np.abs(Z)**2
b=(f>=4000)&(f<=10000); band=P[b]+1e-20
fl=np.exp(np.mean(np.log(band),0))/np.mean(band,0)
loud=10*np.log10(P.sum(0)+1e-20); sel=loud>loud.max()-30
print(f'flatness 4-10k median {np.median(fl[sel]):.3f}')
# 2) clicks: >7 kHz high-passed signal, sample jumps vs local rms
h=sosfilt(butter(4,7000,'highpass',fs=sr,output='sos'),m)
w=int(0.02*sr); r=np.sqrt(np.convolve(h**2,np.ones(w)/w,'same'))+1e-7
z=np.abs(h)/r
idx=np.where(z>9)[0]
ev=[]; last=-1e9
for i in idx:
    if i-last>sr*0.05: ev.append(i)
    last=i
print(f'click candidates (|hp|>9x local rms): {len(ev)}', ' '.join(f'{i/sr:.2f}' for i in ev[:20]))
# 3) tail
print(f'last 1 s level {20*np.log10(np.sqrt(np.mean(m[-sr:]**2))+1e-12):.1f} dBFS')
