"""Per-frame edge-crispness (median fine/coarse gradient ratio) for the whole master.
Writes /dev/shm/mw/look_c/smear_table.csv: frame, Rmed. Run once (about 5 min, one core)."""
import sys, time
import numpy as np, cv2
sys.path.insert(0, '/dev/shm/mw/lib')
sys.path.insert(0, '/dev/shm/mw/look_c')
import frames
from shade import crisp_maps
cv2.setNumThreads(1)
out = open('/dev/shm/mw/look_c/smear_table.tmp', 'w')
out.write('frame,Rmed\n')
t = time.time()
for s in range(0, frames.N_FRAMES, 24):
    n = min(24, frames.N_FRAMES - s)
    F = frames.read(s, n)
    for i in range(len(F)):
        g = cv2.cvtColor(F[i], cv2.COLOR_RGB2GRAY).astype(np.float32)
        _, _, R = crisp_maps(g)
        out.write(f'{s + i},{R:.4f}\n')
    out.flush()
    del F
out.close()
import os
os.replace('/dev/shm/mw/look_c/smear_table.tmp', '/dev/shm/mw/look_c/smear_table.csv')
print('done', time.time() - t)
