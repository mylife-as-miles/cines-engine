"""Uniform review sheets for one look: python3 -I build.py LABEL /path/shade.py
Writes /dev/shm/mw/review/LABEL/: after_all.jpg, pairs_1.jpg, pairs_2.jpg, crops.jpg, and f_NNNN.jpg."""
import sys, os, time, importlib.util
import numpy as np, cv2
sys.path.insert(0, '/dev/shm/mw/lib')
import subs  # noqa: E402

label, path = sys.argv[1], sys.argv[2]
out = f'/dev/shm/mw/review/{label}'; os.makedirs(out, exist_ok=True)
sys.path.insert(0, os.path.dirname(path))
spec = importlib.util.spec_from_file_location('shade_' + label, path); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
sh = mod.Shader()
T = [int(x) for x in open('/dev/shm/mw/test/LIST.txt').read().split()]
before, after, times = {}, {}, []
for i in T:
    bgr = cv2.imread(f'/dev/shm/mw/test/f_{i:04d}.png'); rgb = bgr[..., ::-1].copy()
    t = time.time(); y = sh(i, rgb.copy()); times.append(time.time() - t)
    y = subs.protect2(i, rgb, y)
    before[i] = bgr; after[i] = np.ascontiguousarray(y[..., ::-1])
    cv2.imwrite(f'{out}/f_{i:04d}.jpg', after[i], [cv2.IMWRITE_JPEG_QUALITY, 93])

def lab(im, t, s=0.7):
    im = np.ascontiguousarray(im); cv2.putText(im, t, (8, int(28 * s / 0.7)), cv2.FONT_HERSHEY_SIMPLEX, s, (0, 255, 255), 2); return im

tiles = [lab(cv2.resize(after[i], (384, 216), interpolation=cv2.INTER_AREA), str(i)) for i in T]
while len(tiles) % 6: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(f'{out}/after_all.jpg', np.vstack([np.hstack(tiles[r:r + 6]) for r in range(0, len(tiles), 6)]), [cv2.IMWRITE_JPEG_QUALITY, 85])

PAIRS = [[240, 613, 1850, 2200], [2465, 2716, 2954, 3146]]
for k, grp in enumerate(PAIRS, 1):
    rows = [np.hstack([lab(cv2.resize(before[i], (960, 540), interpolation=cv2.INTER_AREA), f'{i} before'),
                       lab(cv2.resize(after[i], (960, 540), interpolation=cv2.INTER_AREA), f'{i} after')]) for i in grp]
    cv2.imwrite(f'{out}/pairs_{k}.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])

CROPS = [(1850, 480, 160), (613, 250, 0), (613, 960, 0), (500, 960, 0), (2318, 960, 540), (2716, 480, 270), (3200, 640, 400), (2200, 960, 0)]
rows = []
for i, x, y in CROPS:
    rows.append(np.hstack([lab(before[i][y:y + 540, x:x + 960].copy(), f'{i} before 1:1'), lab(after[i][y:y + 540, x:x + 960].copy(), f'{i} after 1:1')]))
cv2.imwrite(f'{out}/crops_1.jpg', np.vstack(rows[:4]), [cv2.IMWRITE_JPEG_QUALITY, 88])
cv2.imwrite(f'{out}/crops_2.jpg', np.vstack(rows[4:]), [cv2.IMWRITE_JPEG_QUALITY, 88])
print(label, 'mean s/frame %.2f max %.2f' % (np.mean(times), np.max(times)))
