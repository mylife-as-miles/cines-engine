# long-term 1/3-octave spectrum of the preview against mine (same bars), smoothed -> a MATCH curve to add to render.py's
import sys, os, numpy as np, soundfile as sf
FAC=float(os.environ.get("FAC","1.0"))
from scipy.signal import welch
def ltas(fn):
    y,sr=sf.read(fn); y=y.mean(1)
    f,P=welch(y,sr,nperseg=8192); return f,P
f,Pr=welch(sf.read('preview.wav')[0].mean(1),44100,nperseg=8192)
_,Pm=welch(sf.read('mine.wav')[0].mean(1),44100,nperseg=8192)
cent=[31.5,40,50,63,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,16000]
d=[]
for c in cent:
    m=(f>=c/2**(1/6))&(f<c*2**(1/6))
    d.append(10*np.log10(Pr[m].mean()/Pm[m].mean()))
d=np.array(d); d-= np.average(d[(np.array(cent)>=200)&(np.array(cent)<=2000)])   # loudness-neutral around the body
sm=np.convolve(np.pad(d,1,mode='edge'),[0.25,0.5,0.25],'valid')
old=eval(sys.argv[1]) if len(sys.argv)>1 else []
oldf=dict(old)
out=[]
for c,v in zip(cent,sm):
    v=float(np.clip(FAC*v+oldf.get(c,0.0),-12,22))
    out.append((c,round(v,1)))
print('diff now :',' '.join(f'{c:g}:{v:+.1f}' for c,v in zip(cent,d)))
print('MATCH =',out)
