import numpy as np, librosa, soundfile as sf
for fn in ['preview.wav','mine.wav','sep/htdemucs_ft/preview/other.wav' ]:
    try: y,sr=sf.read(fn)
    except Exception as e:
        import glob; print(glob.glob('sep/*/*/*')[:5]); continue
    y=y.mean(1) if y.ndim>1 else y
    S=np.abs(librosa.stft(y,n_fft=4096,hop_length=1024))**2; f=librosa.fft_frequencies(sr=sr,n_fft=4096)
    tot=10*np.log10(S.sum(0)+1e-12)
    q=np.argsort(tot); lo=q[:len(q)//10]; md=q[len(q)//2-len(q)//20:len(q)//2+len(q)//20]
    edges=[500,1000,2000,4000,6000,8000,11000,14000,18000]
    def prof(ix): return [10*np.log10(S[(f>=a)&(f<b)][:,ix].mean()+1e-15) for a,b in zip(edges[:-1],edges[1:])]
    pl,pm=prof(lo),prof(md)
    print(fn, 'quiet-10% frames rel 500-1k:', ' '.join(f'{v-pl[0]:+.0f}' for v in pl))
    print(' '*len(fn), 'median frames  rel 500-1k:', ' '.join(f'{v-pm[0]:+.0f}' for v in pm))
