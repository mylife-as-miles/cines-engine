import sys, numpy as np, soundfile as sf
from scipy import signal
for f in sys.argv[1:]:
    x, sr = sf.read(f, always_2d=True); x = x.mean(1)
    a = int(min(2.0, len(x)/sr*0.3) * sr); seg = x[a:a + int(min(4.0, len(x)/sr - a/sr - 0.2) * sr)]
    w = np.hanning(len(seg)); S = np.abs(np.fft.rfft(seg * w)); fr = np.fft.rfftfreq(len(seg), 1/sr)
    S_db = 20*np.log10(S/S.max() + 1e-12)
    pk, _ = signal.find_peaks(S_db, height=-45, distance=int(8 / (fr[1]-fr[0])))
    pk = pk[np.argsort(-S_db[pk])][:14]
    print(f.split('/')[-1], ' '.join('%.1fHz:%.0f' % (fr[p], S_db[p]) for p in sorted(pk)))
