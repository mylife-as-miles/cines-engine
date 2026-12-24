import wave, numpy as np, sys
w=wave.open(sys.argv[1],'rb'); sr=w.getframerate()
a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
def f0s(t0,t1):
    x=a[int(t0*sr):int(t1*sr)]
    fl=int(0.04*sr); hop=int(0.01*sr); out=[]
    for i in range(0,len(x)-fl,hop):
        f=x[i:i+fl]; 
        if np.sqrt(np.mean(f**2))<0.02: continue
        f=f-f.mean(); ac=np.correlate(f,f,'full')[fl-1:]
        lo,hi=int(sr/300),int(sr/70)
        k=lo+np.argmax(ac[lo:hi])
        if ac[k]/ac[0]>0.5: out.append(sr/k)
    return np.array(out)
def cent(t0,t1):
    x=a[int(t0*sr):int(t1*sr)]
    S=np.abs(np.fft.rfft(x*np.hanning(len(x))))
    fr=np.fft.rfftfreq(len(x),1/sr)
    return (S*fr).sum()/S.sum()
segs=[l.split() for l in open(sys.argv[2]) if l.strip() and not l.startswith('#')]
for s in segs:
    t0,t1=float(s[0]),float(s[1]); lab=' '.join(s[2:])
    f=f0s(t0,t1)
    print(f"{lab:40s} {t0:6.1f}-{t1:6.1f} F0 med {np.median(f) if len(f) else 0:6.1f} n={len(f):4d} centroid {cent(t0,t1):6.0f}")
