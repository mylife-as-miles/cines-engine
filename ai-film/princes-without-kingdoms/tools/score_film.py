#!/usr/bin/env python3
"""A stand-in score for the whole film, made in code (no music service could be paid): 2:00, 96 BPM, in D on D, A, E.
Fades in; the felt-piano call D4 A4 E4 every bar with beat four left empty; strings rise for the apparent reply (01:20-01:40)
and fall away; from 01:45 only the pad, and nothing on the last bars so his hum is alone. Uses the stand-in's instruments."""
import numpy as np, wave, sys, importlib.util
SR=48000; DUR=120.0; N=int(SR*DUR); t=np.arange(N)/SR; rng=np.random.default_rng(8)
def hz(m): return 440.0*2**((m-69)/12)
def env(a,b,fi,fo):
    e=np.zeros(N); i0,i1=int(a*SR),min(N,int(b*SR)); n=i1-i0; x=np.ones(n); f=int(fi*SR); g=int(fo*SR)
    x[:f]*=np.sin(np.linspace(0,np.pi/2,f))**2; x[-g:]*=np.cos(np.linspace(0,np.pi/2,g))**2; e[i0:i1]=x; return e
def pad(m,amp,a,b,fi,fo,det=0.12):
    f=hz(m); s=np.zeros(N)
    for k,d in enumerate((-det,0,det)):
        ff=f*2**(d/12)
        for h,ha in ((1,1.0),(2,0.35),(3,0.12),(4,0.05)): s+=ha*np.sin(2*np.pi*ff*h*t+k*1.3+h)
    return amp*s/3*(1+0.06*np.sin(2*np.pi*0.11*t+m))*env(a,b,fi,fo)
def piano(m,at,amp,dec=3.2):
    f=hz(m); i0=int(at*SR); n=min(N-i0,int(8*SR)); tt=np.arange(n)/SR; s=np.zeros(n)
    for h,ha,hd in ((1,1.0,1.0),(2,0.42,1.6),(3,0.16,2.4),(4,0.07,3.4),(5,0.03,4.5)):
        s+=ha*np.sin(2*np.pi*f*h*np.sqrt(1+0.0004*h*h)*tt+rng.uniform(0,6.28))*np.exp(-tt*hd/dec)
    o=np.zeros(N); o[i0:i0+n]=amp*(s*np.minimum(1,tt/0.012)+0.25*np.exp(-tt/0.03)*np.sin(2*np.pi*110*tt)); return o
def strings(m,amp,a,b):
    f=hz(m); s=np.zeros(N)
    for d in (-0.09,-0.03,0.04,0.1):
        ph=2*np.pi*np.cumsum(f*2**(d/12)*(1+0.004*np.sin(2*np.pi*5.1*t+d*40)))/SR
        for h in range(1,9): s+=np.sin(h*ph+h*d*9)/h**1.25
    return amp*s/4*env(a,b,(b-a)*0.45,(b-a)*0.45)
beat=60/96; bar=4*beat
x=pad(38,0.45,0,116,12,8)+pad(50,0.20,6,116,12,8)+pad(57,0.10,20,104,12,10)
# the call: D4 A4 E4 on beats 1-3 of every second bar from 00:05 to 01:40, beat four empty; softer in the wait
for k in range(48):
    t0=k*bar
    if t0<5 or t0>=100: continue
    if k%2: continue
    a=0.20 if 30<=t0<65 else 0.26
    for j,m in enumerate((62,69,64)): x+=piano(m,t0+j*beat,a)
x+=strings(57,0.10,62,102)+strings(62,0.09,66,102)+strings(66,0.06,80,100)+strings(69,0.07,76,101)
def rev(s,mix=0.30):
    out=np.zeros_like(s)
    for d,g in ((0.0297,0.72),(0.0371,0.70),(0.0411,0.68),(0.0437,0.66),(0.0533,0.64),(0.0617,0.62)):
        n=int(d*SR*31); y=s.copy()
        for i in range(n,len(y),n): y[i:i+n]+=g*y[i-n:i][:len(y[i:i+n])]
        out+=y
    return (1-mix)*s+mix*out/6
x=rev(x); X=np.fft.rfft(x); f=np.fft.rfftfreq(N,1/SR); X*=1/np.sqrt(1+(f/3800.0)**4); x=np.fft.irfft(X,N)
x*=env(0,DUR,0.05,4.0); x*=10**(-3/20)/np.max(np.abs(x))
st=np.stack([x,np.roll(x,int(0.011*SR))*0.96],1)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes()); w.close(); print('wrote',sys.argv[1])
