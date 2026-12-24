import numpy as np, librosa
y,sr=librosa.load('preview.wav',sr=22050,mono=True)
H,P=librosa.effects.hpss(y,margin=2.0)
def e(x): return 10*np.log10(np.mean(x**2)+1e-12)
print('harm %.1f perc %.1f dB  perc-harm %.1f'%(e(H),e(P),e(P)-e(H)))
for a,b in [(0,6.7),(6.7,13.3),(13.3,20),(20,26.7),(26.7,30)]:
    seg=y[int(a*sr):int(b*sr)]
    on=librosa.onset.onset_detect(y=seg,sr=sr,units='time',delta=0.07)
    S=np.abs(librosa.stft(seg,n_fft=4096,hop_length=1024))
    f=librosa.fft_frequencies(sr=sr,n_fft=4096)
    cen=np.mean(librosa.feature.spectral_centroid(S=S,freq=f))
    # energy by register
    def band(lo,hi): return 10*np.log10(np.mean(S[(f>=lo)&(f<hi)]**2)+1e-12)
    print(f'{a:5.1f}-{b:4.1f}s onsets/s {len(on)/(b-a):4.1f} centroid {cen:5.0f}  <80 {band(20,80):5.1f} 80-250 {band(80,250):5.1f} 250-1k {band(250,1000):5.1f} 1-3k {band(1000,3000):5.1f} 3-8k {band(3000,8000):5.1f}  rms {e(seg):5.1f}')
# pitch content: which octaves carry energy (CQT)
Cq=np.abs(librosa.cqt(y,sr=sr,fmin=librosa.note_to_hz('A0'),n_bins=88,bins_per_octave=12))
oct_e=[10*np.log10(np.mean(Cq[i:i+12]**2)+1e-12) for i in range(0,84,12)]
print('octave energy from A0:',[round(v,1) for v in oct_e])
# top pitched notes over time (every 1.67 s)
for t in np.arange(0,30,1.67):
    fr=int(t*sr/512); col=Cq[:,fr:fr+3].mean(1)
    idx=np.argsort(col)[::-1][:5]
    print(f'{t:5.1f}', [librosa.midi_to_note(21+i) for i in sorted(idx)])
