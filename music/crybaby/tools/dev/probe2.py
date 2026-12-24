import numpy as np, librosa
y,sr=librosa.load('preview.wav',sr=22050,mono=True)
o,_=librosa.load('sep/htdemucs_ft/preview/other.wav',sr=22050,mono=True) if False else (None,None)
hop=256
Cq=np.abs(librosa.cqt(y,sr=sr,hop_length=hop,fmin=librosa.note_to_hz('A0'),n_bins=88*3,bins_per_octave=36))
def trace(m,t0,t1):
    b=(m-21)*3; fr=np.arange(int(t0*sr/hop),int(t1*sr/hop))
    v=20*np.log10(Cq[b-1:b+2,fr].max(0)+1e-9)
    return v
B=60/72
# preview starts at bar 41; melody: bar41 B4 from beat .5 (3.5 beats); bar42 C#5 from .5 (3 beats); bar43 D5 .5 (3); bar44 F#5 0 (3.5)
for name,m,bar,b0,nb in [('B4',71,0,.5,3.5),('C#5',73,1,.5,3),('D5',74,2,.5,3),('F#5',78,3,0,3.5),('F#6 b45',90,4,0,3.6),('F#5 b45',78,4,0,3.6),('C#5 b46',73,5,0,3.6)]:
    t0=(bar*4+b0)*B; t1=t0+nb*B
    v=trace(m,t0,t1); n=len(v)
    q=[v[int(n*k/6):int(n*(k+1)/6)].mean() for k in range(6)]
    print(f'{name:9s} {t0:5.2f}-{t1:5.2f}s  level by sixths:', ' '.join(f'{x-q[0]:+5.1f}' for x in q), f' (start {q[0]:.1f})')
# LH arpeggio note decay: bar 41 LH G2 at beat 0 (16th) -- look at bass B1 in bar 45 (block chord quarter, struck each beat)
for name,m,t0 in [('B1 b45 beat1',35,4*4*B),('B1 b45 beat2',35,(16+1)*B),('A1 b46',33,(20)*B)]:
    v=trace(m,t0,t0+B); n=len(v)
    print(name, ' '.join(f'{v[int(n*k/8)]-v.max():+5.1f}' for k in range(8)))
