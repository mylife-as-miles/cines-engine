from PIL import Image, ImageDraw; import numpy as np, json
def load(n):
    g=np.asarray(Image.open(f'graded/home/{n}.jpg').convert('RGB')).astype(float)
    r=np.asarray(Image.open(f'raw/home/{n}.png').convert('RGB')).astype(float)
    c=json.load(open(f'raw/home/{n}.corners.json'))['corners']
    return g,r,c
def mask(c,shrink=0):
    pts=[tuple(c[k]) for k in ['top_left','top_right','bottom_right','bottom_left']]
    cx=sum(p[0] for p in pts)/4; cy=sum(p[1] for p in pts)/4
    pts=[(cx+(x-cx)*(1-shrink),cy+(y-cy)*(1-shrink)) for x,y in pts]
    im=Image.new('L',(1280,720),0); ImageDraw.Draw(im).polygon(pts,fill=1); return np.asarray(im).astype(bool)
for n in ['tv','kitchen_over']:
    g,r,c=load(n)
    m=mask(c,0.03); L=g.mean(2); Lr=r.mean(2)
    print(n,'panel graded mean/std/min/max',L[m].mean().round(1),L[m].std().round(1),L[m].min(),L[m].max(),' raw',Lr[m].mean().round(1),Lr[m].std().round(1))
    print('  panel RGB graded',g[m].mean(0).round(1),'raw',r[m].mean(0).round(1))
    # panel gradient: columns across
    ys,xs=np.nonzero(m)
    for q in np.linspace(xs.min(),xs.max(),6).astype(int):
        col=m[:,q]; print('   x',q,'col mean',L[col,q].mean().round(1))
    for q in np.linspace(ys.min(),ys.max(),5).astype(int):
        row=m[q,:]; print('   y',q,'row mean',L[q,row].mean().round(1))
