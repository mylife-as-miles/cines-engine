import sys, numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); l=a@[.2126,.7152,.0722]
    m=(a[...,0]>1.35*a[...,2])&(a[...,0]>110)
    am=np.percentile(a[m],[50,90],axis=0).round() if m.sum()>200 else None
    print(p.split('/')[-1],a.shape[1::-1],'mean %.1f p90 %.0f p99 %.0f max %.0f'%(l.mean(),np.percentile(l,90),np.percentile(l,99),l.max()),'amber med/p90',None if am is None else am.tolist())
