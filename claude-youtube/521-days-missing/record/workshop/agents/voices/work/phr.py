"""python phr.py FILE.wav [gap] -> phrases with exact start/end (5 ms), loudness of each, last 0.8 s against the line"""
import sys; sys.path.insert(0,sys.path[0])
from meas import *
import wave
def raw(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
def bounds(x,gap=.075,drop=24.,least=.12):
    """5 ms steps of 12 ms rms (100 Hz-7 kHz); speech = within `drop` of the 95th percentile; pauses of `gap` s or more divide"""
    y=sosfiltfilt(butter(2,[100,7000],'bp',fs=FS,output='sos'),x); h=240; c=np.concatenate([[0],np.cumsum(y*y)]); k=np.arange(0,len(y),h)
    a=np.clip(k+h//2-288,0,len(y)); b=np.clip(k+h//2+288,0,len(y)); L=10*np.log10((c[b]-c[a])/(b-a)+1e-14); m=L>np.percentile(L,95)-drop
    out=[]; i=0
    while i<len(m):
        if not m[i]: i+=1; continue
        j=i; q=0
        while j<len(m) and q*.005<gap: q=0 if m[j] else q+1; j+=1
        e=j-q
        if (e-i)*.005>=least: out.append((i*.005,min(e*.005,len(x)/FS)))
        i=j
    return out
if __name__=='__main__':
    p=sys.argv[1]; x=resample_poly(raw(p),2,1); s,_=speech(x); L,m=active(x); k=np.flatnonzero(m)[-80:]
    print(f'{p.split("/")[-1]}: line {s:.2f}, last 0.8 s {10*np.log10(np.mean(10**(L[k]/10)))-s:+.1f} dB')
    for a,b in bounds(x,float(sys.argv[2]) if len(sys.argv)>2 else .075): print(f'   {a:6.3f} - {b:6.3f}  ({b-a:.2f} s)  {speech(x[int(a*FS):int(b*FS)])[0]-s:+.1f} dB')
