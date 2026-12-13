"""Score for One More Christmas, beat 2 "A place at the table" (45 s), in the same voice as beat 1:
celesta theme, string pad, low strings. Timed to the planned cuts of K05; when the footage arrives,
change the times in T to the real ones and run again. Numpy only, seeded, deterministic.
Usage: python3 score_beat2.py out.wav"""
import sys, wave, numpy as np
# event times (s), from prompts/K05 (45 s, 7 cuts) - edit to the real picture
T=dict(door=3.5, platter=4.708, last_look=10.6, eyes_close=12.5, silence=15.0, scrape=17.083, child=17.083,
       hoof=22.08, step=27.0, sits=30.0, smile=31.08, smile_hit=34.1, window=36.955, snow=43.1, end=45.152)
# ^ moved to the author's CapCut clips (Beat 2 | Clip 1, 22.08 s; Clip 2, 23.07 s, starting at 22.08), 13 Dec about 07:45 UTC
SR=48000; DUR=T['end']; N=int(SR*DUR)+1
rng=np.random.default_rng(11)
L=np.zeros(N); R=np.zeros(N)
NT={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def m(s):
    p=NT[s[0]]; i=1
    if s[1]=='b': p-=1; i=2
    elif s[1]=='#': p+=1; i=2
    return 12*(int(s[i:])+1)+p
def hz(n): return 440*2**((n-69)/12)
def add(t0,sig,gain=1.0,pan=0.0):
    a=int(t0*SR); b=min(N,a+len(sig))
    if a>=N: return
    s=sig[:b-a]*gain
    L[a:b]+=s*np.cos((pan+1)*np.pi/4); R[a:b]+=s*np.sin((pan+1)*np.pi/4)
def celesta(note,dur=2.0):
    t=np.arange(int(SR*dur))/SR; f=hz(m(note))
    s=np.sin(2*np.pi*f*t)*np.exp(-t*2.0)+0.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*4)+0.12*np.sin(2*np.pi*4.02*f*t)*np.exp(-t*7)
    s*=np.minimum(1,t/0.003); s[-200:]*=np.linspace(1,0,200); return s
def pad(notes,dur,att=0.8,rel=1.2):
    t=np.arange(int(SR*dur))/SR; s=np.zeros(len(t))
    for n in notes:
        f=hz(m(n))
        for det in (-0.12,0,0.12):
            ff=f*2**(det/12); ph=rng.uniform(0,6.28)
            s+=sum((0.6/k)*np.sin(2*np.pi*k*ff*t+ph*k)*(0.75**k) for k in range(1,6))
    env=np.minimum(1,t/att)*np.minimum(1,np.maximum(0,dur-t)/rel); return s*env/len(notes)/3
def bass(note,dur):
    t=np.arange(int(SR*dur))/SR; f=hz(m(note))
    return (np.sin(2*np.pi*f*t)+0.2*np.sin(4*np.pi*f*t))*np.minimum(1,t/0.05)*np.minimum(1,np.maximum(0,dur-t)/0.4)
TH=['F5','A5','C6','Bb5','A5','G5','A5','F5']   # the gingerbread theme from beat 1

# A 0-5 into the hall: beat 1's open F chord carries on; it warms as he reaches the door
add(0.0,pad(['F3','C4','G4'],T['door']+0.6,att=1.5,rel=0.8),0.45)
add(0.6,celesta('A5'),0.3,0.25); add(2.2,celesta('C6'),0.28,0.25)
add(T['door']-0.5,pad(['F3','A3','C4','F4'],1.6,att=0.6,rel=0.8),0.4)
# B 5-10 the platter: the theme turned minor, slow and quiet
add(T['platter'],pad(['D3','F3','A3'],T['eyes_close']-T['platter']-1.5,att=1.0,rel=1.2),0.42)
add(T['platter'],bass('Bb1',2.5),0.22); add(T['platter']+2.5,bass('D2',3.0),0.22)
for k,n in enumerate(['D5','F5','A5','G5','F5']): add(T['platter']+0.6+k*0.85,celesta(n),0.3,0.2)
# C 10-16 eyes closed: one high thread for his last look, then nothing; the chair's scrape lands in silence
add(T['eyes_close']-3.0,pad(['A4','D5'],T['silence']-(T['eyes_close']-3.0),att=0.8,rel=2.5),0.32)
add(T['last_look'],celesta('E6',2.6),0.2,0.3)
# D 17-22 the child pulls out the chair: two notes, a question
add(T['child']+0.6,celesta('C6'),0.32,0.3); add(T['child']+1.4,celesta('A5'),0.28,0.3)
add(T['child']+1.5,pad(['C3','G3','D4'],T['hoof']-T['child']-1.0,att=1.2,rel=0.8),0.35)
# E 22-31 the chair: the theme, slow, building to the step; full F major when he sits
q=(T['sits']-0.45-(T['hoof']+0.6))/7
for k,n in enumerate(TH): add(T['hoof']+0.6+k*q,celesta(n),0.42,0.2)
seg=[(T['hoof'],['F3','A3','C4'],'F2'),(T['hoof']+2.3,['E3','A3','C4'],'A1'),(T['hoof']+4.6,['Bb2','F3','D4'],'Bb1'),(T['step'],['C3','G3','E4'],'C2')]
for i,(t0,ch,b) in enumerate(seg):
    t1=seg[i+1][0] if i+1<len(seg) else T['sits']
    add(t0,pad(ch,t1-t0+0.4,att=0.4,rel=0.5),0.5); add(t0,bass(b,t1-t0),0.25)
add(T['sits'],pad(['F2','C3','A3','F4','C5'],T['smile']-T['sits']+0.6,att=0.25,rel=0.7),0.62); add(T['sits'],bass('F1',T['smile']-T['sits']+0.3),0.3)
add(T['sits'],celesta('F6',2.5),0.38,0.25)
# F 31-37 a tiny smile: gentle turn of chords, three bright notes on the smile
for t0,t1,ch,b in [(T['smile']+0.3,T['smile']+2.3,['Bb2','D3','F3','A3'],'Bb1'),(T['smile']+2.3,T['smile']+4.0,['A2','C3','F3'],'A1'),
                   (T['smile']+4.0,T['smile']+5.2,['G2','Bb2','D3','F3'],'G1'),(T['smile']+5.2,T['window']+0.2,['C3','E3','G3','Bb3'],'C2')]:
    add(t0,pad(ch,t1-t0+0.3,att=0.4,rel=0.5),0.45); add(t0,bass(b,t1-t0),0.2)
for dt,n in [(-0.6,'C6'),(0.0,'D6'),(0.6,'C6'),(1.6,'A5')]: add(T['smile_hit']+dt,celesta(n),0.34,0.25)
# G 37-45 the window: the whole theme, doubled at the octave, home to F as the snow fills the frame
q=(T['snow']-0.6-(T['window']+0.3))/7
for k,n in enumerate(TH):
    add(T['window']+0.3+k*q,celesta(n),0.42,0.2); add(T['window']+0.3+k*q,celesta(n[:-1]+str(int(n[-1])+1),1.4),0.12,0.35)
seg=[(T['window'],['F3','A3','C4'],'F2'),(T['window']+1.7,['E3','G3','C4'],'C2'),(T['window']+3.4,['D3','F3','A3'],'D2'),(T['window']+4.7,['Bb2','D3','F3'],'Bb1')]
for i,(t0,ch,b) in enumerate(seg):
    t1=seg[i+1][0] if i+1<len(seg) else T['snow']
    add(t0,pad(ch,t1-t0+0.4,att=0.4,rel=0.5),0.5); add(t0,bass(b,t1-t0),0.25)
add(T['snow'],pad(['F2','C3','A3','F4','A4'],T['end']-T['snow'],att=0.3,rel=1.6),0.55); add(T['snow'],bass('F1',T['end']-T['snow']),0.28)
add(T['snow'],celesta('F6',2.0),0.36,0.25); add(T['snow']+0.5,celesta('C6',1.5),0.2,0.35)
# room
ir_t=np.arange(int(SR*2.4))/SR
for ch in (0,1):
    ir=rng.standard_normal(len(ir_t))*np.exp(-ir_t*2.8); ir[0]=0
    x=L if ch==0 else R; n=1<<int(np.ceil(np.log2(len(x)+len(ir))))
    wet=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n)[:len(x)]
    wet/=np.max(np.abs(wet))+1e-9; wet*=np.max(np.abs(x))*0.35
    if ch==0: L=x+wet
    else: R=x+wet
fade=np.ones(N); fl=int(SR*1.8); fade[-fl:]=np.linspace(1,0,fl)**1.5
fade[:int(SR*0.05)]=np.linspace(0,1,int(SR*0.05))
out=np.stack([L*fade,R*fade],1); out/=np.max(np.abs(out)); out*=0.7
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
