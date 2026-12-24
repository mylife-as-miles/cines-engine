import numpy as np, soundfile as sf, sys
for f in sys.argv[1:]:
    a,sr=sf.read(f); n=480; out=[]
    t0=float(f.split('@')[1]) if '@' in f else 0
    for i in range(int(1.0*sr),int(2.2*sr),480):
        x=a[i:i+n]*np.hanning(n); X=np.abs(np.fft.rfft(x))**2; fq=np.fft.rfftfreq(n,1/sr); tot=X.sum()+1e-12
        out.append(f"{i/sr:.2f}:{10*np.log10(tot):.0f}/{100*X[(fq>2500)&(fq<8000)].sum()/tot:.0f}")
    print(f.split('/')[-1],' '.join(out))
