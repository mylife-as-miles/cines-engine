import sys
import numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("L")).astype(float)
    print(f"{p.split('/')[-1]:28s} mean {a.mean():5.1f} p1 {np.percentile(a,1):4.0f} p50 {np.percentile(a,50):4.0f} p99 {np.percentile(a,99):4.0f} clip {(a>=250).mean()*100:.2f}%")
