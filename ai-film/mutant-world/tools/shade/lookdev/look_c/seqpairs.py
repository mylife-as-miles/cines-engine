"""seqpairs.py out.jpg f1 f2 ... : before|after pairs at 640 px each from the master, plus timing."""
import os, sys, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
sys.path[:0] = ['/dev/shm/mw/lib', '/dev/shm/mw/look_c']
import numpy as np, cv2
cv2.setNumThreads(1)
import frames
from shade import Shader
sh = Shader(hold_cache=False)
rows = []
for f in map(int, sys.argv[2:]):
    src = frames.read(f, 1)[0]
    t = time.process_time(); o = sh(f, src); dt = time.process_time() - t
    same = bool(np.array_equal(o, src))
    print(f, f'{dt:.2f}s', 'identical' if same else '', sh.last_info if not same else '')
    a = cv2.resize(src, (640, 360), interpolation=cv2.INTER_AREA)
    b = cv2.resize(o, (640, 360), interpolation=cv2.INTER_AREA)
    for im, tx in ((a, f'{f} before'), (b, f'{f} after')):
        cv2.putText(im, tx, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4)
        cv2.putText(im, tx, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    rows.append(np.hstack([a, b]))
cols = 2
while len(rows) % cols: rows.append(np.zeros_like(rows[0]))
sheet = np.vstack([np.hstack(rows[i:i + cols]) for i in range(0, len(rows), cols)])
cv2.imwrite(sys.argv[1], cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 86])
