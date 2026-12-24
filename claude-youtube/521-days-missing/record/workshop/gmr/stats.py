import sys, numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a=np.asarray(Image.open(p).convert("RGB")).astype(float)
    y=a@[.299,.587,.114]
    q=np.percentile(y,[1,10,50,90,99])
    warm=(a[...,0]-a[...,2])
    m=warm>25
    i=np.argsort(warm.ravel())[-max(50,int(warm.size*0.0005)):]
    print(p.split('/')[-2]+'/'+p.split('/')[-1], "mean %.1f p1 %.0f p10 %.0f med %.0f p90 %.0f p99 %.0f"%(y.mean(),*q), "warm%% %.2f"%(m.mean()*100), "top warm",a.reshape(-1,3)[i].mean(0).round())
