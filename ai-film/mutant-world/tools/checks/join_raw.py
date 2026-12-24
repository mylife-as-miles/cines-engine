import sys
sys.path.insert(0, '/home/user/cines-engine/ai-film/mutant-world/audio')
import numpy as np
import build_mix as bm
SR = 48000
U='/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/'
xb = bm.decode(U+'03d11457-413271.mp4')
print('B decoded', len(xb), len(xb)/SR, 'B video', 1081/24, 'need', round(1081/24*SR))
nz = np.flatnonzero(np.abs(xb).max(1) > 0)
print('B last nonzero sample', nz[-1], 'of', len(xb))
for k in (1, 2, 5, 10, 20, 50):
    print(f'B last {k} samples peak', np.abs(xb[-k:]).max(), 'dB', bm.db(np.abs(xb[-k:]).max()))
print('B tail 20 ms RMS dB', bm.db(np.sqrt(np.mean(xb[-960:]**2))), 'last 3', xb[-3:].tolist())
x2 = np.load(sys.argv[1])
print('A2 head 20 ms RMS dB', bm.db(np.sqrt(np.mean(x2[:960].astype(float)**2))), 'first 3', x2[:3].tolist())
