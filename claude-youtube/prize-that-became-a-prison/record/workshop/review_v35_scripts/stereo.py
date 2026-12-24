import wave, numpy as np, sys
w=wave.open(sys.argv[1],'rb'); sr=w.getframerate()
x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32).reshape(-1,2)/32768
M=(x[:,0]+x[:,1])/2; S=(x[:,0]-x[:,1])/2
hop=sr*10
for i in range(0,len(x)//hop):
    m=M[i*hop:(i+1)*hop]; s=S[i*hop:(i+1)*hop]
    r=lambda v:20*np.log10(np.sqrt(np.mean(v**2))+1e-12)
    print(f"{i*10//60}:{i*10%60:02d} M{r(m):6.1f} S{r(s):7.1f}", end=" | " if i%6!=5 else "\n")
print()
r=lambda v:20*np.log10(np.sqrt(np.mean(v**2))+1e-12)
print("overall M",r(M),"S",r(S))
