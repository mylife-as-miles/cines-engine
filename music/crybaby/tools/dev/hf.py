import numpy as np, librosa, soundfile as sf
for fn in ['preview.wav','mine.wav']:
    y,sr=sf.read(fn); y=y.mean(1) if y.ndim>1 else y
    S=np.abs(librosa.stft(y,n_fft=2048,hop_length=512))**2; f=librosa.fft_frequencies(sr=sr,n_fft=2048)
    def band(lo,hi): return 10*np.log10(S[(f>=lo)&(f<hi)].sum(0)+1e-12)
    hf=band(5000,12000); mid=band(300,2000)
    t=np.arange(len(hf))*512/sr
    # percentiles of HF envelope; correlation with mid envelope; flatness in HF
    sub=S[(f>=5000)&(f<12000)]
    flat=np.exp(np.mean(np.log(sub+1e-12),0))/(np.mean(sub,0)+1e-12)
    print(fn, 'HF env p10/p50/p90 %.1f %.1f %.1f'%tuple(np.percentile(hf,[10,50,90])), ' corr(HF,mid) %.2f'%np.corrcoef(hf,mid)[0,1],
          ' HF flatness median %.2f'%np.median(flat), ' HF-mid median %.1f dB'%np.median(hf-mid))
    # stereo: side/mid ratio overall and in HF
    y2,_=sf.read(fn)
    if y2.ndim>1:
        M=(y2[:,0]+y2[:,1])/2; Sd=(y2[:,0]-y2[:,1])/2
        print('   side/mid %.1f dB'%(10*np.log10(np.mean(Sd**2)/np.mean(M**2))), end='')
        from scipy.signal import butter,sosfilt
        sos=butter(4,5000,'high',fs=sr,output='sos'); Mh=sosfilt(sos,M); Sh=sosfilt(sos,Sd)
        print('   HF side/mid %.1f dB'%(10*np.log10(np.mean(Sh**2)/np.mean(Mh**2))))
    # long-term spectrum 2k-16k in 1/3 oct, relative to 1k
    edges=[1000,2000,3000,4000,5000,6300,8000,10000,12500,16000]
    L=[10*np.log10(S[(f>=a)&(f<b)].mean()+1e-12) for a,b in zip(edges[:-1],edges[1:])]
    print('   bands from 1k:',' '.join(f'{e}:{v-L[0]:+.0f}' for e,v in zip(edges,L)))
