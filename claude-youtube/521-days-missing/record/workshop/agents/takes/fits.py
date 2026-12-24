"""fits.py STAGE CAM PIC OUT.jpg : the depth file's outlines (orange) drawn over the picture, to see whether both show the same set"""
import sys, cv2, numpy as np
from pathlib import Path
sys.path.insert(0, "tools"); import dolly
st, cam, pic, out = sys.argv[1:5]; im = cv2.imread(pic); h, w = im.shape[:2]
z = dolly.depth(Path(f"out/stages/{st}"), cam); print("depth", z.shape, "picture", (h, w), "range", round(float(np.nanpercentile(z, 1)), 2), round(float(np.nanpercentile(z, 99)), 2))
i = 1 / np.maximum(z.astype(np.float32), .05); g = np.maximum(np.abs(np.diff(i, axis=0, prepend=i[:1])), np.abs(np.diff(i, axis=1, prepend=i[:, :1]))) / i
e = cv2.resize(np.uint8(g > .06) * 255, (w, h), interpolation=cv2.INTER_AREA) > 40
o = np.uint8(np.clip(im * 1.25, 0, 255)); o[e] = (0, 110, 255); cv2.imwrite(out, cv2.resize(o, (1400, round(1400 * h / w)), interpolation=cv2.INTER_AREA), [1, 90])
