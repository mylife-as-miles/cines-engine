import sys; sys.path.insert(0,sys.path[0])
from meas import *
import json,wave
D='audio/vo/scratch/v2'; OUT=sys.argv[1]
T=json.load(open('audio/vo/timing_v2.json')); ids=[e['id'] for e in T]
def raw(p):
    w=wave.open(p); assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(24000,1,2),p; return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768
def phrases(x):
    """speech loudness of every phrase: split where speech stops for 0.18 s or more, long ones again at about 2 s"""
    L,m=active(x); i=0; out=[]
    while i<len(m):
        if not m[i]: i+=1; continue
        j=i; q=0
        while j<len(m) and q<18: q=0 if m[j] else q+1; j+=1
        j-=q; n=max(1,int(round((j-i)/200)))
        for k in range(n):
            a,b=i+(j-i)*k//n,i+(j-i)*(k+1)//n; mm=m[a:b]
            if mm.sum()>12: out.append((a/100,b/100,10*np.log10(np.mean(10**(L[a:b][mm]/10)))))
        i=j+1
    return out
def ends(x,head,sec=1.5):
    L,m=active(x); k=np.flatnonzero(m); k=k[:int(sec*100)] if head else k[-int(sec*100):]; return 10*np.log10(np.mean(10**(L[k]/10)))
HOLD=json.load(open('design/edit/cut_v2.json')).get('holds',{})
buf=[np.zeros(12000)]; t=.5; st=[]
for a,b in (('02.07','02.08'),('06.04','06.05t'),('08.01','08.05')):        # three unbroken stretches, pauses and holds as in the film
    prev=None; print(f'\n== {a} to {b}  (starts in around.wav at {t:.2f} s)')
    for e in T[ids.index(a):ids.index(b)+1]:
        x=raw(f"{D}/{e['id'].replace('.','_')}.wav"); assert abs(len(x)/24000-e['dur'])<=.0011,(e['id'],len(x)/24000,e['dur'])
        y=resample_poly(x,2,1); s,_=speech(y); st.append((e['id'],s,bool(e.get('real'))))
        print(f"  {t:7.2f}  {e['id']:7s} {len(x)/24000:8.4f}s speech {s:6.2f}  LUFS-I {lufs_i(y):6.2f}  TP {tp(y):6.2f} | phrases "+' '.join(f'{p[2]:.1f}' for p in phrases(y))+(f'   | step into it {ends(y,True)-prev:+.1f} dB' if prev is not None else ''))
        prev=ends(y,False); g=e['pause_after']+HOLD.get(e['id'],0); g=1. if e['id']==b else g; buf+=[x,np.zeros(int(round(g*24000)))]; t+=len(x)/24000+g
z=np.concatenate(buf); w=wave.open(OUT,'wb'); w.setparams((1,2,24000,0,'NONE','')); w.writeframes(np.round(z*32768).clip(-32768,32767).astype(np.int16).tobytes()); w.close()
n=np.mean([s for _,s,r in st if not r]); v=np.mean([s for _,s,r in st if r]); y=resample_poly(z,2,1)
print(f'\naround.wav {len(z)/24000:.2f} s, LUFS-I {lufs_i(y):.2f}, TP {tp(y):.2f}; narrator lines here mean {n:.2f}, real voices mean {v:.2f}')
# reference: how much the narrator's own phrases and phrase ends move
P=[];E=[]
for e in T:
    if not e.get('real'):
        y=resample_poly(raw(f"{D}/{e['id'].replace('.','_')}.wav"),2,1); s=speech(y)[0]; P+=[p[2]-s for p in phrases(y)]; E.append(ends(y,False,.8)-s)
print(f'narrator in general: phrases vary sd {np.std(P):.2f} dB around the line; the last 0.8 s of a line sits {np.mean(E):+.1f} dB (from {min(E):+.1f} to {max(E):+.1f})')
for r in ('02_07r','06_04r','06_05r','08_01r','08_02r','08_04r'):
    y=resample_poly(raw(f'{D}/{r}.wav'),2,1); print(f'{r}: last 0.8 s {ends(y,False,.8)-speech(y)[0]:+.1f} dB')
