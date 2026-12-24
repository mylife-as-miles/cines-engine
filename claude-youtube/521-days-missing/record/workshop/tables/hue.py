import sys, numpy as np, colorsys
from PIL import Image
def hsv(p): 
    return colorsys.rgb_to_hsv(*(np.asarray(p)/255.))
P=sys.argv[1]; im=np.asarray(Image.open(P).convert('RGB')).astype(float)
for a in sys.argv[2:]:
    n,x0,y0,x1,y1=a.split(','); b=im[int(y0):int(y1),int(x0):int(x1)].reshape(-1,3)
    # the most saturated half
    ch=b.max(1)-b.min(1); k=b[ch>=np.percentile(ch,60)]
    l=k@[.2126,.7152,.0722]
    for nm,sel in (('all',k),('bright',k[l>=np.percentile(l,80)]),('dark',k[l<=np.percentile(l,20)])):
        m=sel.mean(0); h,s,v=hsv(m); print(f'{n:9s}{nm:7s} rgb {m.round().astype(int)} hue {h*360:5.1f} sat {s:.2f} luma {(m@[.2126,.7152,.0722]):.0f}')
