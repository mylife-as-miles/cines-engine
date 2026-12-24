import sys, json
sys.path.insert(0, '/home/user/cines-engine/ai-film/mutant-world/audio')
import numpy as np, soundfile as sf
import build_mix as bm
U='/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/'
A, B = U+'05154c77-412578.mp4', U+'03d11457-413271.mp4'
out, st = bm.build_original_wind(A, B)
print(st)
d, sr = sf.read(sys.argv[1], dtype='float64', always_2d=True)
print(len(out), len(d))
diff = np.abs(out - d)
print('max abs diff float vs delivered', diff.max(), 'in 24-bit LSB', diff.max() * 2**23)
# re-quantise through soundfile
import io
buf = io.BytesIO(); sf.write(buf, out, 48000, subtype='PCM_24', format='WAV'); buf.seek(0)
q, _ = sf.read(buf, dtype='float64', always_2d=True)
print('requantised identical:', np.array_equal(q, d), np.abs(q - d).max())
