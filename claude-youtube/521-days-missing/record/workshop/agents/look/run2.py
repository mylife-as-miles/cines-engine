import sys, json; sys.path.insert(0, "$WORK/agents/look")
import pv, cv2, numpy as np
O = "$WORK/agents/look/t/"
def zoom(im, z, c):
    h, w = im.shape[:2]; cw, ch = w / z, h / z; x0 = min(max(c[0] * w - cw / 2, 0), w - cw); y0 = min(max(c[1] * h - ch / 2, 0), h - ch)
    return cv2.warpAffine(im, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def show(name, img, tone, z=1.0, c=(.5, .5), wd=800, fin=True):
    a = cv2.cvtColor(cv2.imread(img), cv2.COLOR_BGR2RGB); a = zoom(a, z, c); g, b = pv.film(a, tone, 0., fin); print(name, pv.num(b), flush=True); return pv.lab(b, wd, name)
