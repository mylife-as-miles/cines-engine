"""where each finished take lies in its source, read straight from the mp4 (container time), by cross-correlation of 0.8 s pieces"""
import sys; sys.path.insert(0,sys.path[0])
from meas import *
import os
W=os.path.dirname(os.path.abspath(__file__)); Q='/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/scratch/v2'
X={'d':load(f'{W}/d.wav'),'e':load(f'{W}/e.wav')}
for n,f,s0,ts in (('06_04r','e',74.06,(.1,1.5,2.4,4.2)),('08_01r','e',170.16,(.1,1.4,2.8,4.4)),('08_02r','d',103.06,(.1,1.8,4.9,6.9)),('08_04r','d',117.95,(.1,1.9,3.6,5.2,6.4))):
    y=load(f'{Q}/{n}.wav'); r=[]
    for t in ts:
        p=y[int(t*FS):int((t+.8)*FS)]; m=int(.3*FS); a=int((s0+t)*FS)-m; q=X[f][a:a+len(p)+2*m]; N=len(p)+len(q)
        c=np.fft.irfft(np.fft.rfft(q,N)*np.conj(np.fft.rfft(p,N)),N)[:2*m]; e=np.concatenate([[0],np.cumsum(q*q)]); nr=np.sqrt((e[len(p):len(p)+2*m]-e[:2*m])*(p*p).sum()); k=(c/nr).argmax(); r.append(f'{t:.1f}s {1000*(k-m)/FS:+.1f} ms ({(c/nr)[k]:.2f})')
    print(n,'against start',s0,':',' | '.join(r))
