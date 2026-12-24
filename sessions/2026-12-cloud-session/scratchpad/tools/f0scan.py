import sys, glob, os, numpy as np, soundfile as sf, librosa
for f in sorted(glob.glob(sys.argv[1])):
    x, sr = sf.read(f, always_2d=True); x = x.mean(1)
    i = sf.info(f)
    a = int(0.25 * sr); seg = x[a:a + int(2.0 * sr)]
    f0, vf, vp = librosa.pyin(seg, fmin=25, fmax=2000, sr=sr, frame_length=8192, resolution=0.02)
    f0 = f0[~np.isnan(f0)]
    m = librosa.hz_to_midi(np.median(f0)) if len(f0) else float('nan')
    env = np.abs(x); pk = np.argmax(env) / sr
    print('%-40s sr %d ch %d %s dur %5.1f  midi %6.2f (%s)  peak %.2fs' % (os.path.basename(f), i.samplerate, i.channels, i.subtype, i.duration, m, librosa.midi_to_note(round(m)) if m == m else '-', pk))
