import wave, numpy as np, sys
w=wave.open(sys.argv[1],'rb'); sr=w.getframerate()
t0,t1=float(sys.argv[2]),float(sys.argv[3])
w.setpos(int(t0*sr)); x=np.frombuffer(w.readframes(int((t1-t0)*sr)),dtype=np.int16).astype(np.float32).reshape(-1,2)/32768
hop=sr//20
for i in range(len(x)//hop):
    seg=x[i*hop:(i+1)*hop]
    L,R=seg[:,0],seg[:,1]; M=(L+R)/2; S=(L-R)/2
    f=lambda v:20*np.log10(np.sqrt(np.mean(v**2))+1e-9)
    print(f"{t0+i*0.05:7.2f} L{f(L):6.1f} R{f(R):6.1f} M{f(M):6.1f} S{f(S):6.1f}")
