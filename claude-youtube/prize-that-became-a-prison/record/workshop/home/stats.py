import sys
import numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    lum = a @ np.array([0.2126, 0.7152, 0.0722])
    h, w = lum.shape
    print(f"{p.split('/')[-1]:28s} mean {lum.mean():5.1f} p50 {np.percentile(lum,50):5.1f} p99 {np.percentile(lum,99):5.1f} max {lum.max():5.1f} "
          f"<=5: {(lum<=5).mean()*100:4.1f}%  <=12: {(lum<=12).mean()*100:4.1f}%  top40% mean {lum[:int(h*0.4)].mean():5.1f}")
