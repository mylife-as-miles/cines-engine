import sys; sys.path.insert(0,sys.path[0])
from lib import *
from scipy.signal import lfilter, sosfiltfilt, butter, resample_poly
# BS.1770-4 K weighting at 48 kHz
_b1=[1.53512485958697,-2.69169618940638,1.19839281085285]; _a1=[1,-1.69065929318241,0.73248077421585]
_b2=[1.0,-2.0,1.0]; _a2=[1,-1.99004745483398,0.99007225036621]
def kw(x): return lfilter(_b2,_a2,lfilter(_b1,_a1,x))
def lufs_i(x,fs=FS):
    y=kw(x); n=int(.4*fs); h=int(.1*fs)
    if len(y)<n: y=np.pad(y,(0,n-len(y)))
    e=np.array([np.mean(y[k:k+n]**2) for k in range(0,len(y)-n+1,h)])
    L=-0.691+10*np.log10(e+1e-20); g=e[L>-70]
    if not len(g): return -99.
    r=-0.691+10*np.log10(g.mean())-10
    return -0.691+10*np.log10(e[(L>-70)&(L>r)].mean())
def active(x,fs=FS,win=.03,drop=22.):
    """mask of 10 ms steps where speech is on: K-weighted level of 30 ms within `drop` dB of the loud frames (95th percentile)"""
    y=kw(x); h=int(.01*fs); n=int(win*fs)
    c=np.concatenate([[0],np.cumsum(y*y)])
    k=np.arange(0,max(len(y)-h,1),h)
    a=np.clip(k+h//2-n//2,0,len(y)); b=np.clip(k+h//2+n//2,0,len(y))
    L=-0.691+10*np.log10((c[b]-c[a])/np.maximum(b-a,1)+1e-20)
    return L, L>(np.percentile(L,95)-drop)
def speech(x,fs=FS,drop=22.):
    L,m=active(x,fs,drop=drop)
    return 10*np.log10(np.mean(10**(L[m]/10))), m.mean()
def tp(x):
    return db(np.abs(resample_poly(x,4,1)).max())
B=[50,63,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000]
def bands(x,fs=FS,mask=True):
    """1/3-octave levels of the speech-active part, dB relative to its own broadband (100-8000) level"""
    n=4096; h=1024; w=np.hanning(n)
    k=np.arange(0,len(x)-n,h); P=[]
    lv=[rmsdb(x[i:i+n]) for i in k]; t=np.percentile(lv,95)-20
    for i,l in zip(k,lv):
        if (not mask) or l>t: P.append(np.abs(np.fft.rfft(x[i:i+n]*w))**2)
    P=np.mean(P,0)/(w*w).sum()/n*2; f=np.fft.rfftfreq(n,1/fs)
    out=np.array([10*np.log10(P[(f>=c/2**(1/6))&(f<c*2**(1/6))].sum()+1e-20) for c in B])
    ref=10*np.log10(P[(f>=100)&(f<8000)].sum())
    return out-ref, ref
