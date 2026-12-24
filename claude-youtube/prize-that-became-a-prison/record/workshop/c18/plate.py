import json,numpy as np
from PIL import Image
exec(open('%s/edges.py'%__import__('os').environ['S']).read().split("print('raw max'")[0])
G=np.asarray(Image.open('frames/graded/evidence_table/page.jpg').convert('RGB')).astype(float)
LG=0.2126*G[...,0]+0.7152*G[...,1]+0.0722*G[...,2]
def samp(img,x,y):
    x=np.atleast_1d(x)-0.5;y=np.atleast_1d(y)-0.5
    x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=x-x0;fy=y-y0
    if img.ndim==3: fx=fx[:,None];fy=fy[:,None]
    return (img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy)
from PIL import ImageFilter
from PIL import ImageDraw
dst=np.array([[0,0],[210,0],[210,297],[0,297]],np.float32)

def homog(src,dst2):
    A=[]
    for (x,y),(u,v) in zip(src,dst2):
        A.append([x,y,1,0,0,0,-u*x,-u*y,-u]);A.append([0,0,0,x,y,1,-v*x,-v*y,-v])
    _,_,vt=np.linalg.svd(np.array(A));return vt[-1].reshape(3,3)/vt[-1][-1]
H=homog(dst,P)  # mm -> px
def mm2px(u,v):
    p=H@np.array([u,v,1.0]); return p[:2]/p[2]
# edge profiles
edges={'head':lambda t,d:(t,d),'right':lambda t,d:(210-d,t),'foot':lambda t,d:(t,297-d),'left':lambda t,d:(d,t)}
spans={'head':210,'right':297,'foot':210,'left':297}
for img,name in ():
  print('==',name)
  for e,f in edges.items():
    rows=[]
    for t in np.linspace(15,spans[e]-15,9):
        v={}
        for d in (0.5,1,2,3,5,10,20):
            x,y=mm2px(*f(t,d)); v[d]=samp(img,x,y)[0]
        out=[]
        for d in (1,2,3,5):
            x,y=mm2px(*f(t,-d)); out.append(samp(img,x,y)[0])
        rows.append([v[0.5],v[1],v[2],v[3],v[5],v[10],v[20],v[3]/v[20],np.mean(out)])
    r=np.array(rows)
    print(e,'3mm/20mm ratio min %.3f max %.3f mean %.3f'%(r[:,7].min(),r[:,7].max(),r[:,7].mean()),
          ' 0.5mm/20mm min %.3f'%(r[:,0]/r[:,6]).min(), ' 1mm/20 min %.3f'%(r[:,1]/r[:,6]).min(),' wood 1-5mm outside mean %.1f'%r[:,8].mean(), ' paper20 range %.0f-%.0f'%(r[:,6].min(),r[:,6].max()))
# graded centre
cx,cy=mm2px(105,148.5)
print('centre px',cx,cy,'graded',G[int(cy)-5:int(cy)+5,int(cx)-5:int(cx)+5].reshape(-1,3).mean(0),'raw',im[int(cy)-5:int(cy)+5,int(cx)-5:int(cx)+5].reshape(-1,3).mean(0))
# paper map
mi=Image.new('L',(L.shape[1],L.shape[0]),0);ImageDraw.Draw(mi).polygon([tuple(p) for p in P],fill=1);mask=np.asarray(mi)
inner=np.asarray(Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.MinFilter(25)))>0
pg=G[inner]; pr=im[inner]
print('paper graded mean',pg.mean(0),'R-B mean %.1f'%(pg[:,0]-pg[:,2]).mean(),'G-B %.1f'%(pg[:,1]-pg[:,2]).mean(),'luma p1/p50/p99',np.percentile(LG[inner],[1,50,99]))
print('paper raw luma p1/p50/p99',np.percentile(L[inner],[1,50,99]),'raw max',im[inner].max())
# grid of graded luma across sheet
for v in (20,75,150,225,277):
    print('v=%3d'%v,' '.join('%5.1f'%samp(LG,*mm2px(u,v))[0] for u in (20,60,105,150,190)))
for v in (20,150,277):
    print('RGB v=%3d'%v,' | '.join('%d,%d,%d'%tuple(np.round(samp(G,*mm2px(u,v))[0])) for u in (20,105,190)))
def gb(a,sg=8):
    k=np.exp(-0.5*(np.arange(-3*sg,3*sg+1)/sg)**2);k/=k.sum()
    a=np.apply_along_axis(lambda r:np.convolve(r,k,'same'),1,a);return np.apply_along_axis(lambda r:np.convolve(r,k,'same'),0,a)
# texture: highpass std in paper
blur=gb(L)
hp=(L-blur)[inner]; print('raw paper highpass std %.2f'%hp.std(), 'p99.9 abs %.2f'%np.percentile(abs(hp),99.9))
blurg=gb(LG); print('graded paper hp std %.2f'%(LG-blurg)[inner].std())
# whole frame
print('graded below 8 all ch %.2f%%'%(100*(G.max(2)<8).mean()),'luma<8 %.2f%%'%(100*(LG<8).mean()))
for nm,(y,x) in {'TL':(30,30),'TR':(30,2530),'BL':(1410,30),'BR':(1410,2530)}.items():
    print(nm,G[y-20:y+20,x-20:x+20].reshape(-1,3).mean(0).round(1))
wood=(mask==0)
print('wood graded luma p50 %.1f p99 %.1f'%tuple(np.percentile(LG[wood],[50,99])),'raw p99',np.percentile(L[wood],99.5))

# outside profile (wood) near edge in raw: contact shadow / dark rim?
for e,f in edges.items():
    rows=[]
    for t in np.linspace(15,spans[e]-15,9):
        rows.append([samp(L,*mm2px(*f(t,d)))[0] for d in (-0.3,-0.6,-1,-2,-4,-8)])
    print('outside',e,np.round(np.mean(rows,0),1))
