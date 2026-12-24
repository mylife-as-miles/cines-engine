import sys,glob,os
from PIL import Image
import numpy as np
for p in sys.argv[1:]:
    im=Image.open(p); im.draft('L',(480,270)); a=np.asarray(im.convert('L').resize((480,270)),float)
    c=a[54:216,96:384]
    print(os.path.basename(p)[:5],'mean %5.1f centre %5.1f p50 %4.0f p90 %4.0f p99 %4.0f  <24: %3.0f%%'%(a.mean(),c.mean(),np.percentile(a,50),np.percentile(a,90),np.percentile(a,99),100*(a<24).mean()))
