"""the chain shared by the cut_set*.py scripts"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meas import *
from scipy.signal import sosfilt
from pathlib import Path
R=str(Path(__file__).resolve().parents[3]/'audio/vo/scratch/v2')
W=os.path.dirname(os.path.abspath(__file__))
OUT=R
TARGET=-26.2                       # speech-only loudness of 12 narrator takes (mean -26.18, sd 0.40)
F=1/24

def bq(b0,b1,b2,a0,a1,a2): return np.array([[b0/a0,b1/a0,b2/a0,1,a1/a0,a2/a0]])
def peak(f,g,q):
    A=10**(g/40); w=2*np.pi*f/FS; al=np.sin(w)/(2*q); c=np.cos(w)
    return bq(1+al*A,-2*c,1-al*A,1+al/A,-2*c,1-al/A)
def shelf(f,g,s=.7):
    A=10**(g/40); w=2*np.pi*f/FS; c=np.cos(w); al=np.sin(w)/2*np.sqrt((A+1/A)*(1/s-1)+2); r=2*np.sqrt(A)*al
    return bq(A*((A+1)+(A-1)*c+r),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-r),(A+1)-(A-1)*c+r,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-r)
HP=butter(4,80,'hp',fs=FS,output='sos')
def tone(x,eq): return sosfilt(np.vstack([HP]+eq) if eq else HP,x)

def ramp(n): return .5-.5*np.cos(np.pi*(np.arange(n)+.5)/n)
def lay(dst,src,s0,s1,off,fi,fo):
    """source seconds s0..s1 laid at film time s-off, raised-cosine edges of fi / fo seconds (inside the piece)"""
    i0,i1=int(round(s0*FS)),int(round(s1*FS)); x=src[i0:i1].copy(); k=int(round((s0-off)*FS))
    n=int(fi*FS); x[:n]*=ramp(n); n=int(fo*FS); x[-n:]*=ramp(n)[::-1]
    if k<0: x=x[-k:]; k=0
    x=x[:len(dst)-k]; dst[k:k+len(x)]+=x

def rider(x,ratio=.6,win=.9,lim=3.0):
    """slow hand on the fader: evens the level of the speech around each moment (0.9 s) towards the passage's own mean"""
    L,m=active(x); e=10**(L/10)*m; w=np.hanning(int(win/.01)|1)
    num=np.convolve(e,w,'same'); den=np.convolve(m.astype(float),w,'same'); ok=den>w.sum()*.12
    mean=10*np.log10(e[m].mean()); g=np.clip(ratio*(mean-10*np.log10(np.maximum(num,1e-12)/np.maximum(den,1e-9))),-lim,lim)
    t=np.arange(len(L)); g=np.interp(t,t[ok],g[ok]); w=np.hanning(31); w/=w.sum(); g=np.convolve(np.pad(g,15,'edge'),w,'valid')
    G=np.interp(np.arange(len(x)),(t+.5)*480,g); return x*10**(G/20),G

def room(n,seed=521):
    """quiet room tone from clip a's own open background (34.12-34.78 and 35.15-35.58 s, no voice): short grains, equal power"""
    rs=np.random.default_rng(seed); y=sosfiltfilt(HP,a); pool=[y[int(p*FS):int(q*FS)] for p,q in ((34.12,34.78),(35.15,35.58))]
    pool=[p/np.sqrt(np.mean(p*p)) for p in pool]; g=int(.28*FS)//2*2; h=g//2; w=np.sqrt(.5-.5*np.cos(2*np.pi*(np.arange(g)+.5)/g))
    out=np.zeros(n+3*g); k=0
    while k<n+g:
        p=pool[0 if rs.random()<.6 else 1]; i=rs.integers(0,len(p)-g); q=p[i:i+g]
        if rs.random()<.5: q=q[::-1]
        out[k:k+g]+=q*w; k+=h
    return out[h:h+n]

def finish(name,x,frames,bed=None,fade_out=.012,target=TARGET,ratio=.6,lim=3.0):
    n=frames*2000                                                       # samples of one film frame at 48 kHz
    assert len(x)==n
    y,G=rider(x,ratio,.9,lim); y=y*10**((target-speech(y)[0])/20)
    if bed is not None: y=y+bed
    k=int(fade_out*FS); y[-k:]*=ramp(k)[::-1]
    p=f'{OUT}/{name}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','-','-af','aresample=24000:resampler=soxr:precision=28:osf=s16:dither_method=triangular',
                    '-map_metadata','-1','-fflags','+bitexact','-flags:a','+bitexact','-c:a','pcm_s16le',p],input=y.astype(np.float32).tobytes(),check=True)
    print(f'{name}: ride {G.min():+.1f}..{G.max():+.1f} dB')
