import numpy as np, librosa, sys, soundfile as sf
def stats(fn):
    y,sr=librosa.load(fn,sr=22050,mono=True)
    H,P=librosa.effects.hpss(y,margin=2.0)
    e=lambda x:10*np.log10(np.mean(x**2)+1e-12)
    Cq=np.abs(librosa.cqt(y,sr=sr,fmin=librosa.note_to_hz('A0'),n_bins=84,bins_per_octave=12))
    oc=[10*np.log10(np.mean(Cq[i:i+12]**2)+1e-12) for i in range(0,84,12)]
    segs=[]
    for a,b in [(0,6.7),(6.7,13.3),(13.3,20),(20,26.7),(26.7,30)]:
        s=y[int(a*sr):int(b*sr)]; segs.append(e(s))
    return e(P)-e(H), [round(v-max(oc),1) for v in oc], [round(v-segs[0],1) for v in segs]
for f in ['preview.wav','mine.wav']:
    ph,oc,sg=stats(f); print(f'{f:12s} perc-harm {ph:5.1f}  octaves(A0..) {oc}  section rms vs first {sg}')
for fn in ['preview.wav','mine.wav']:
    y2,_=sf.read(fn); M_=(y2[:,0]+y2[:,1])/2; S_=(y2[:,0]-y2[:,1])/2
    print(fn,'side/mid %.1f dB'%(10*np.log10(np.mean(S_**2)/np.mean(M_**2))))
