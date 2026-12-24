"""motion.py out.jpg start:n [start:n ...]  — shade sequences in order with one Shader,
report per-frame drawing id, cache hit, time, and max |diff| between consecutive outputs."""
import os, sys, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
sys.path.insert(0, '/dev/shm/mw/lib'); sys.path.insert(0, '/dev/shm/mw/look_c')
import numpy as np, cv2
cv2.setNumThreads(1)
import frames
from shade import Shader

out_name = sys.argv[1]
seqs = [tuple(map(int, a.split(':'))) for a in sys.argv[2:]]
TW, TH = 320, 180
rows = []
for s0, n in seqs:
    sh = Shader()
    src = frames.read(s0, n)
    prev = None; prev_did = None; tiles = []
    for k in range(n):
        idx = s0 + k
        did = frames.drawing_id(idx)
        t = time.process_time()
        o = sh(idx, src[k])
        dt = time.process_time() - t
        dprev = int(np.abs(o.astype(np.int16) - prev).max()) if prev is not None else -1
        din = int(np.abs(src[k].astype(np.int16) - src[k - 1]).max()) if k else -1
        held = (did == prev_did)
        print(f'{idx} did={did} held={int(held)} t={dt:.2f}s maxdiff_out={dprev} maxdiff_in={din}', flush=True)
        tb = cv2.resize(src[k], (TW, TH), interpolation=cv2.INTER_AREA)
        ta = cv2.resize(o, (TW, TH), interpolation=cv2.INTER_AREA)
        tile = np.vstack([tb, ta])
        lab = f'{idx} d{did}' + (' H' if held else '') + (f' {dprev}' if dprev >= 0 else '')
        cv2.putText(tile, lab, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(tile, lab, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        tiles.append(tile)
        prev = o.astype(np.int16); prev_did = did
    del src
    per = 6
    for i in range(0, len(tiles), per):
        r = tiles[i:i + per]
        while len(r) < per: r.append(np.zeros_like(tiles[0]))
        rows.append(np.hstack([np.pad(x, ((2, 2), (2, 2), (0, 0))) for x in r]))
sheet = np.vstack(rows)
cv2.imwrite(out_name, cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
print('wrote', out_name, sheet.shape)
