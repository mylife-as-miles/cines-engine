import sys
from PIL import Image
import numpy as np
for p in sys.argv[1:]:
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    l=a@[0.2126,0.7152,0.0722]
    hsvs=(a.max(2)-a.min(2))
    print(p.split('/')[-2]+'/'+p.split('/')[-1], f"mean {l.mean():.0f} p90 {np.percentile(l,90):.0f} p99 {np.percentile(l,99):.0f} chroma(max-min) mean {hsvs.mean():.0f} p90 {np.percentile(hsvs,90):.0f}")
