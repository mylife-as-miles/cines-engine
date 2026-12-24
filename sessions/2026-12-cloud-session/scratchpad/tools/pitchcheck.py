import sys, os, glob, re, numpy as np, soundfile as sf, librosa
NAMES = {'C':0,'Cs':1,'D':2,'Ds':3,'E':4,'F':5,'Fs':6,'G':7,'Gs':8,'A':9,'As':10,'B':11}
def midi_of(name):
    m = re.match(r'([A-G]s?)(-?\d)', name)
    return 12 * (int(m.group(2)) + 1) + NAMES[m.group(1)]
d = sys.argv[1]
for f in sorted(glob.glob(d + '/*.wav'), key=lambda p: midi_of(os.path.basename(p))):
    x, sr = sf.read(f)
    if x.ndim > 1: x = x.mean(1)
    n = os.path.basename(f)[:-4]; m = midi_of(n)
    seg = x[int(0.3*sr):int(min(len(x)/sr, 2.5)*sr)]
    f0, vf, vp = librosa.pyin(seg, fmin=librosa.midi_to_hz(m-6), fmax=librosa.midi_to_hz(m+6), sr=sr, frame_length=4096)
    f0 = f0[~np.isnan(f0)]
    cents = 100*(librosa.hz_to_midi(np.median(f0)) - m) if len(f0) else float('nan')
    vib = np.std(100*librosa.hz_to_midi(f0)) if len(f0) else float('nan')
    env = librosa.feature.rms(y=x, frame_length=2048, hop_length=512)[0]
    pk = env.argmax()*512/sr
    floor = 20*np.log10(np.percentile(np.abs(x[-int(0.2*sr):]),95)+1e-9)
    print('%-8s midi %3d  dev %+6.1f c  vib-sd %5.1f c  peak-at %.2fs  dur %.1f  tail95 %.0f dB' % (n, m, cents, vib, pk, len(x)/sr, floor))
