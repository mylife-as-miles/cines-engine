import wave, numpy as np, sys
w=wave.open(sys.argv[1],'rb'); sr=w.getframerate()
x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32).reshape(-1,2).mean(1)/32768
N=16384; win=np.hanning(N)
out=[]
for t in range(0,int(len(x)/sr)-10,20):
    seg=x[t*sr:(t+10)*sr]
    specs=[np.abs(np.fft.rfft(seg[i:i+N]*win)) for i in range(0,len(seg)-N,N//2)]
    S=np.median(np.array(specs),axis=0)  # median suppresses speech
    f=np.fft.rfftfreq(N,1/sr)
    band=(f>60)&(f<1200)
    sb=S[band]; fb=f[band]
    idx=np.argsort(sb)[-3:][::-1]
    out.append(f"{t//60}:{t%60:02d} "+",".join(f"{fb[i]:.0f}" for i in idx))
for i in range(0,len(out),6): print(" | ".join(out[i:i+6]))
