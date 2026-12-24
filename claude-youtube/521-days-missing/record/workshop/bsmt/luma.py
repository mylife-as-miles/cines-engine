import sys, numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a=np.asarray(Image.open(p).convert("RGB")).astype(float); L=a@[.299,.587,.114]
    print(p.split("/")[-1],"mean %.1f p50 %.0f p90 %.0f p99 %.0f max %.0f"%(L.mean(),*np.percentile(L,[50,90,99]),L.max()), "<12: %.0f%%"%(100*(L<12).mean()))
    g=L[:L.shape[0]//6*6,:L.shape[1]//8*8].reshape(6,L.shape[0]//6,8,L.shape[1]//8).mean((1,3)); print(g.round().astype(int))
