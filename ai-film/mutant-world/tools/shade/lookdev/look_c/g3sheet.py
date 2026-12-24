"""g3sheet.py out.jpg : before|after of the grade-3 sample frames in g3/ (480 px per image)."""
import os
os.environ['OMP_NUM_THREADS'] = '1'
import sys, glob, time, cv2, numpy as np
cv2.setNumThreads(1)
sys.path.insert(0, '/dev/shm/mw/look_c')
import shade
S = shade.Shader(hold_cache=False)
tiles = []
for p in sorted(glob.glob('/dev/shm/mw/look_c/g3/f_*.png')):
    f = int(os.path.basename(p)[2:6])
    rgb = cv2.imread(p)[..., ::-1].copy()
    t = time.process_time(); o = S(f, rgb); dt = time.process_time() - t
    print(f, round(dt, 2), S.last_info, flush=True)
    a = cv2.resize(rgb[..., ::-1], (480, 270), interpolation=cv2.INTER_AREA)
    b = cv2.resize(o[..., ::-1], (480, 270), interpolation=cv2.INTER_AREA)
    for im, lab in ((a, f'{f} before'), (b, f'{f} after')):
        cv2.putText(im, lab, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 3)
        cv2.putText(im, lab, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)
    tiles.append(np.hstack([a, np.zeros((270, 4, 3), np.uint8), b]))
cols = 2
rows = []
for i in range(0, len(tiles), cols):
    r = tiles[i:i + cols]
    while len(r) < cols:
        r.append(np.zeros_like(tiles[0]))
    rows.append(np.hstack([np.hstack([x, np.zeros((270, 12, 3), np.uint8)]) for x in r]))
cv2.imwrite('/dev/shm/mw/look_c/' + sys.argv[1], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82])
