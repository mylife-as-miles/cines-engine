import sys, numpy as np
from PIL import Image
def L(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float64)/255
    lin = np.where(a<=0.04045, a/12.92, ((a+0.055)/1.055)**2.4)
    Y = lin@np.array([0.2126,0.7152,0.0722])
    f = np.where(Y>216/24389, np.cbrt(Y), (24389/27*Y+16)/116)
    return 116*f-16, a
def box(Lm, x0,y0,x1,y1):
    r = Lm[y0:y1, x0:x1]
    return f"mean {r.mean():5.1f} p50 {np.median(r):5.1f} p95 {np.percentile(r,95):5.1f} max {r.max():5.1f}"
