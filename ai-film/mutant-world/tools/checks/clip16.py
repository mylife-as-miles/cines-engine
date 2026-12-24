import sys, numpy as np, soundfile as sf, soxr
# usage: clip16.py SRC(.npy 48k stereo | .wav) T0 T1 OUT.npy
src, t0, t1, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
if src.endswith('.npy'):
    x = np.load(src).astype(np.float64)
else:
    x, sr = sf.read(src, dtype='float64', always_2d=True, start=int(t0*48000), stop=int(t1*48000)); t0, t1 = 0, None
seg = x[int(t0*48000): (int(t1*48000) if t1 else None)].mean(1)
y = soxr.resample(seg, 48000, 16000, quality='VHQ').astype(np.float32)
np.save(out, y); print(out, len(y)/16000)
