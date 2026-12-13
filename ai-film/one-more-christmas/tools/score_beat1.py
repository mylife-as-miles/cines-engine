"""Score for One More Christmas, beat 1 "Wanted" (45.1 s): celesta theme, pizzicato chase, string pad.
Built in numpy, seeded, deterministic. Usage: python3 score_beat1.py out.wav"""
import sys, wave, numpy as np
SR=48000; DUR=45.106; N=int(SR*DUR)+1
rng=np.random.default_rng(7)
L=np.zeros(N); R=np.zeros(N)
def hz(n):  # midi to hz
    return 440*2**((n-69)/12)
NT={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def m(s):  # 'F5', 'Bb4'
    p=NT[s[0]]; i=1
    if s[1]=='b': p-=1; i=2
    elif s[1]=='#': p+=1; i=2
    return 12*(int(s[i:])+1)+p
def add(t0,sig,gain=1.0,pan=0.0):
    a=int(t0*SR); b=min(N,a+len(sig))
    if a>=N: return
    s=sig[:b-a]*gain
    L[a:b]+=s*np.cos((pan+1)*np.pi/4); R[a:b]+=s*np.sin((pan+1)*np.pi/4)
def celesta(note,dur=1.6):
    t=np.arange(int(SR*dur))/SR; f=hz(m(note))
    s=np.sin(2*np.pi*f*t)*np.exp(-t*2.2)+0.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*4)+0.12*np.sin(2*np.pi*4.02*f*t)*np.exp(-t*7)
    s*=np.minimum(1,t/0.003); s[-200:]*=np.linspace(1,0,200); return s
def pizz(note,dur=0.35):
    t=np.arange(int(SR*dur))/SR; f=hz(m(note))
    s=sum((1/k)*np.sin(2*np.pi*k*f*t)*np.exp(-t*(9+5*k)) for k in range(1,6))
    s*=np.minimum(1,t/0.002); s[-100:]*=np.linspace(1,0,100); return s
def pad(notes,dur,att=0.8,rel=1.2):
    t=np.arange(int(SR*dur))/SR; s=np.zeros(len(t))
    for n in notes:
        f=hz(m(n))
        for det in (-0.12,0,0.12):
            ff=f*2**(det/12); ph=rng.uniform(0,6.28)
            s+=sum((0.6/k)*np.sin(2*np.pi*k*ff*t+ph*k)*(0.75**k) for k in range(1,6))
    s*=(0.5+0.5*np.sin(2*np.pi*5.1*t)*0.04+0.5)  # slight shimmer
    env=np.minimum(1,t/att)*np.minimum(1,(dur-t)/rel); return s*env/len(notes)/3
def bass(note,dur):
    t=np.arange(int(SR*dur))/SR; f=hz(m(note))
    return (np.sin(2*np.pi*f*t)+0.2*np.sin(4*np.pi*f*t))*np.minimum(1,t/0.05)*np.minimum(1,(dur-t)/0.4)

# A 0.0–9.7 the chase: D minor pizzicato ostinato, 132 bpm eighths, swelling as the officers pass
e=60/132/2; pat=['D3','A3','F3','A3','D3','A3','E3','A3']
t=0.25; i=0
while t<7.6:
    g=0.35+0.45*min(1,t/5.5); add(t,pizz(pat[i%8]),g,-0.3)
    if i%4==0: add(t,pizz({0:'D2',1:'D2',2:'Bb1',3:'A1'}[(i//8)%4],0.5),0.5,0)
    if i%8==6: add(t,celesta('A5',0.6),0.18,0.4)
    t+=e; i+=1
for k,n in enumerate(['A3','F3','D3']):  # he catches his breath: three slowing notes
    add(7.75+k*0.6,pizz(n,0.5),0.35,-0.2)
add(0.0,pad(['D3','A3'],9.6,att=1.5,rel=1.5),0.35)
# B 9.7–17.8 the warm light and the bakery: the gingerbread theme on celesta, F major
th=['F5','A5','C6','Bb5','A5','G5','A5','F5']; q=0.74
for k,n in enumerate(th): add(9.95+k*q,celesta(n,1.8),0.42,0.25)
add(9.7,pad(['F3','A3','C4'],3.4),0.5); add(13.0,pad(['Bb2','F3','D4'],3.0),0.5); add(15.9,pad(['C3','G3','E4'],1.0,att=0.3,rel=0.5),0.42)  # recut: the platter insert now starts at 16.83
add(9.7,bass('F2',3.4),0.25); add(13.0,bass('Bb1',3.0),0.25)
# C 16.83–24.06 the truth (recut: the platter insert 16.83–19.33, held 1 s): the platter, then his face. Thin, cold, a low pulse that quickens into the bolt
add(16.85,pad(['D3','F3','A3','E4'],7.15,att=1.0,rel=0.6),0.42)
add(17.2,celesta('E6',2.4),0.22,0.3); add(20.0,celesta('F6',2.4),0.16,0.3)
for k,tt in enumerate([21.2,21.9,22.5,23.0,23.4,23.7,23.95]):
    add(tt,pizz('D2',0.45),0.55,0); add(tt,bass('D2',0.3),0.3)
# D 24.06–30.0 the flight: ostinato back, faster, stops dead when the gift falls
e=60/150/2; t=24.1; i=0
while t<29.9:
    add(t,pizz(pat[i%8]),0.7,-0.3)
    if i%2==0: add(t,pizz(['D2','D2','Bb1','C2'][(i//8)%4],0.4),0.55)
    t+=e; i+=1
add(24.06,pad(['D3','A3','D4'],5.9,att=0.3,rel=0.2),0.45)
# 30.0–33.5 the choice: one held high string note, nothing else
add(30.1,pad(['A5'],3.6,att=0.6,rel=1.0),0.5)
# E 33.5–38.9 he gives it back: the theme again, warm, with the pad
q=0.64
for k,n in enumerate(th): add(33.55+k*q,celesta(n,1.8),0.48,0.2)
for t0,ch,b in [(33.5,['F3','A3','C4'],'F2'),(34.8,['E3','G3','C4'],'C2'),(36.1,['D3','F3','A3'],'D2'),(37.4,['Bb2','D3','F3'],'Bb1')]:
    add(t0,pad(ch,1.9,att=0.4,rel=0.7),0.55); add(t0,bass(b,1.6),0.28)
# F 38.9–45.1 he does not run: Bb to F, open and unresolved, the theme's first notes, fading
add(38.9,pad(['Bb2','F3','D4','C5'],3.4,att=0.5,rel=1.0),0.5); add(38.9,bass('Bb1',3.2),0.25)
add(41.9,pad(['F2','C3','G3','A4'],3.2,att=0.8,rel=2.4),0.5); add(41.9,bass('F1',3.1),0.25)
for tt,n in [(39.4,'F5'),(40.3,'A5'),(41.4,'C6'),(43.0,'F6')]: add(tt,celesta(n,2.0),0.38,0.25)
# room: short synthetic hall reverb
ir_t=np.arange(int(SR*2.2))/SR
for ch in (0,1):
    ir=rng.standard_normal(len(ir_t))*np.exp(-ir_t*3.0); ir[0]=0
    x=L if ch==0 else R; n=1<<int(np.ceil(np.log2(len(x)+len(ir))))
    wet=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n)[:len(x)]
    wet/=np.max(np.abs(wet))+1e-9; wet*=np.max(np.abs(x))*0.35
    if ch==0: L=x+wet
    else: R=x+wet
fade=np.ones(N); fl=int(SR*2.0); fade[-fl:]=np.linspace(1,0,fl)**1.5
out=np.stack([L*fade,R*fade],1); out/=np.max(np.abs(out)); out*=0.7
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
