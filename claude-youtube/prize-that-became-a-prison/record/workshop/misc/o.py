import numpy as np
from PIL import Image
from numpy.lib.stride_tricks import sliding_window_view as sw
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/'
def L(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a@[0.2126,0.7152,0.0722]
def localdev(a,y0,y1,x0,x1,k=15):
    h=k//2; sub=a[y0-h:y1+h,x0-h:x1+h]
    med=np.median(sw(sub,(k,k)),axis=(2,3))
    return a[y0:y1,x0:x1]-med
for nm,p in [('raw',R+'frames/raw/void_stage/bags.png'),('graded',R+'frames/graded/void_stage/bags.jpg'),('oldraw','bags_old.png'),('oldgraded','bags_old.jpg')]:
    a=L(p)
    d=localdev(a,545,595,300,1000)
    print(nm,'centre band: >5 below',(d<-5).sum(),' >8 below',(d<-8).sum(),' min %.1f'%d.min())
    d2=localdev(a,535,600,150,1150); lit=a[535:600,150:1150]>40
    print(nm,'whole lit front: >8',((d2<-8)&lit).sum(),' >5',((d2<-5)&lit).sum(), ' hp std %.2f'%d2[lit].std())
