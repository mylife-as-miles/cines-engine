#!/usr/bin/env python3
"""A stand-in score made in code for the 33 s test take (Lyria could not be reached: the Gemini key's prepaid credits are spent).
96 BPM, in D: a low D pad fading in, a felt-piano-like D4 A4 E4 every two beats, a soft string swell 16-22 s, out on D and A.
Deterministic: no random numbers except a seeded one for the piano's small detune."""
import numpy as np, wave, sys
SR=48000; DUR=33.04; N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(8)
def hz(m): return 440.0*2**((m-69)/12)
def env(a,b,fi,fo):  # window from a to b seconds with fades
    e=np.zeros(N); i0,i1=int(a*SR),min(N,int(b*SR)); n=i1-i0
    x=np.ones(n); f=int(fi*SR); g=int(fo*SR)
    x[:f]*=np.sin(np.linspace(0,np.pi/2,f))**2; x[-g:]*=np.cos(np.linspace(0,np.pi/2,g))**2
    e[i0:i1]=x; return e
def pad(m,amp,a,b,fi,fo,det=0.12):
    f=hz(m); s=np.zeros(N)
    for k,d in enumerate((-det,0,det)):
        ff=f*2**(d/12)
        for h,ha in ((1,1.0),(2,0.35),(3,0.12),(4,0.05)):
            s+=ha*np.sin(2*np.pi*ff*h*t+k*1.3+h)
    lfo=1+0.06*np.sin(2*np.pi*0.11*t+m)
    return amp*s/3*lfo*env(a,b,fi,fo)
def piano(m,at,amp,dec=3.2):
    f=hz(m); i0=int(at*SR); n=N-i0
    if n<=0: return np.zeros(N)
    tt=np.arange(n)/SR; s=np.zeros(n)
    for h,ha,hd in ((1,1.0,1.0),(2,0.42,1.6),(3,0.16,2.4),(4,0.07,3.4),(5,0.03,4.5)):
        inh=h*np.sqrt(1+0.0004*h*h)
        s+=ha*np.sin(2*np.pi*f*inh*tt+rng.uniform(0,6.28))*np.exp(-tt*hd/dec)
    att=np.minimum(1,tt/0.012)  # felt: a soft attack
    thump=0.25*np.exp(-tt/0.03)*np.sin(2*np.pi*110*tt)
    o=np.zeros(N); o[i0:]=amp*(s*att+thump); return o
def strings(m,amp,a,b):
    f=hz(m); s=np.zeros(N)
    for d in (-0.09,-0.03,0.04,0.1):
        ff=f*2**(d/12); vib=1+0.004*np.sin(2*np.pi*5.1*t+d*40)
        ph=2*np.pi*np.cumsum(ff*vib)/SR
        for h in range(1,9): s+=np.sin(h*ph+h*d*9)/h**1.25
    return amp*s/4*env(a,b,(b-a)*0.55,(b-a)*0.45)
beat=60/96
x=np.zeros(N)
x+=pad(38,0.50,0.0,33.0,5.0,6.0)+pad(50,0.22,2.0,33.0,5.0,7.0)+pad(57,0.10,4.0,33.0,6.0,8.0)   # D2, D3, A3
notes=[62,69,64]  # D4 A4 E4
at=5.0; k=0
while at<15.5:
    x+=piano(notes[k%3],at,0.30); at+=2*beat; k+=1
x+=strings(57,0.12,15.5,23.0)+strings(62,0.11,16.0,23.0)+strings(66,0.07,17.0,22.0)+strings(69,0.08,16.5,22.5)  # A3 D4 F#4 A4: the third arrives once
for j,(m,a) in enumerate(((62,23.5),(69,25.4),(64,27.4))): x+=piano(m,a,0.26,dec=4.0)
x+=piano(50,29.4,0.20,dec=5.0)+piano(57,29.45,0.16,dec=5.0)
# a plain room: one feedback-delay reverb
def rev(s,mix=0.32):
    out=np.zeros_like(s)
    for d,g in ((0.0297,0.72),(0.0371,0.70),(0.0411,0.68),(0.0437,0.66),(0.0533,0.64),(0.0617,0.62)):
        n=int(d*SR*31); y=s.copy()
        for i in range(n,len(y),n): y[i:i+n]+=g*y[i-n:i][:len(y[i:i+n])]
        out+=y
    return (1-mix)*s+mix*out/6
x=rev(x)
# gentle low-pass (felt, warm) and tail fade
X=np.fft.rfft(x); f=np.fft.rfftfreq(N,1/SR); X*=1/np.sqrt(1+(f/3800.0)**4); x=np.fft.irfft(X,N)
x*=env(0,DUR,0.05,3.0)
x*=10**(-3/20)/np.max(np.abs(x))   # scale the whole stem to -3 dBFS peak; nothing is clipped
st=np.stack([x,np.roll(x,int(0.011*SR))*0.96],1)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
b=(st*(2**23-1)).astype('<i4').tobytes(); b=b''.join(b[i:i+3] for i in range(0,len(b),4)); w.writeframes(b); w.close()
print('wrote',sys.argv[1],round(float(np.max(np.abs(st))),3))
