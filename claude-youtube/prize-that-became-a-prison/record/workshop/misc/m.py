from PIL import Image, ImageDraw; import numpy as np, json
c=json.load(open('raw/tim_desk/monitor.corners.json'))['corners']
poly=[tuple(c[k]) for k in ('top_left','top_right','bottom_right','bottom_left')]
def mask(poly,shrink=0):
    m=Image.new('L',(1280,720),0); ImageDraw.Draw(m).polygon(poly,fill=1); return np.asarray(m).astype(bool)
P=mask(poly)
# eroded

class ndimage:
    @staticmethod
    def binary_erosion(m,iterations=1):
        for _ in range(iterations):
            n=m.copy(); n[1:]&=m[:-1]; n[:-1]&=m[1:]; n[:,1:]&=m[:,:-1]; n[:,:-1]&=m[:,1:]; m=n
        return m
    @staticmethod
    def binary_dilation(m,iterations=1):
        for _ in range(iterations):
            n=m.copy(); n[1:]|=m[:-1]; n[:-1]|=m[1:]; n[:,1:]|=m[:,:-1]; n[:,:-1]|=m[:,1:]; m=n
        return m
Pin=ndimage.binary_erosion(P,iterations=4)
for nm,path in (('raw','raw/tim_desk/monitor.png'),('graded','graded/tim_desk/monitor.jpg')):
    a=np.asarray(Image.open(path).convert('RGB')).astype(float)
    L709=0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
    L601=0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
    for Ln,L in (('709',L709),('601',L601)):
        print(nm,Ln,'panel mean',L[Pin].mean().round(1),'std',L[Pin].std().round(2),'min',L[Pin].min(),'max',L[Pin].max(), 'R-B',(a[...,0]-a[...,2])[Pin].mean().round(1))
        tot=L.sum(); print('  panel share of light',round(L[P].sum()/tot*100,1))
        out=~ndimage.binary_dilation(P,iterations=3)
        for thr in (40,60):
            lit=(L>thr)&out
            warm=((a[...,0]-a[...,2])>10)&lit
            print('  outside panel thr',thr,'lit px',lit.sum(),'warm %',round(warm.sum()/max(lit.sum(),1)*100,1))
    # bottom 10%
    b=L709[648:]
    print(' bottom 10% mean',b.mean().round(1), 'cols 430-1010 mean',L709[648:,430:1010].mean().round(1))
    # vignette panel centre vs TL
    cx,cy=590,330
    print(' panel centre', L709[cy-10:cy+10,cx-10:cx+10].mean().round(1),' TL area',L709[80:100,235:255].mean().round(1))
