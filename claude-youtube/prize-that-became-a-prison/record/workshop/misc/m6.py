import numpy as np, colorsys
from PIL import Image
D='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/'
raw=np.asarray(Image.open(D+'raw/evidence_table/page.png').convert('RGB')).astype(float)
gr=np.asarray(Image.open(D+'graded/evidence_table/page.jpg').convert('RGB')).astype(float)
def L(a): return a[...,0]*0.2126+a[...,1]*0.7152+a[...,2]*0.0722
def stats(nm,img,rawimg,thr):
    l=L(img); m=l>thr
    px=img[m]; hs=np.array([colorsys.rgb_to_hsv(*(p/255)) for p in px])
    pk=np.argmax(l[m])
    print(nm,'n',m.sum(),'mean',px.mean(0).round(0),'hue med %.0f'%(np.median(hs[:,0])*360),'sat p10/50/90',np.percentile(hs[:,1],[10,50,90]).round(2),'peak',px[pk],'raw mean',rawimg[m].mean(0).round(0))
# body along its axis: sample a polygon roughly: centre line from (1880,690) to (1790,905)? use a band mask
yy,xx=np.mgrid[0:1440,0:2560]
def band(p0,p1,half):
    p0=np.array(p0,float);p1=np.array(p1,float);d=p1-p0;Ln=np.linalg.norm(d);d/=Ln;n=np.array([-d[1],d[0]])
    rel=np.stack([xx-p0[0],yy-p0[1]],-1)
    a=rel@d; b=rel@n
    return (a>0)&(a<Ln)&(abs(b)<half)
# from crop: body top ~ (1840,655) to bottom (1770,915) in full coords? crop origin (1650,460)
body=band((1650+190,460+200),(1650+125,460+455),22)
cap=band((1650+235,460+65),(1650+195,460+185),22)
for nm,m in (('body',body),('cap',cap)):
    g=gr.copy(); 
    sel=gr[m]; r=raw[m]; l=L(sel)
    hs=np.array([colorsys.rgb_to_hsv(*(p/255)) for p in sel])
    print(nm,'n',m.sum(),'graded mean',sel.mean(0).round(0),'hue med %.0f'%(np.median(hs[:,0])*360),'sat p10/50/90',np.percentile(hs[:,1],[10,50,90]).round(2),'peak',sel[np.argmax(l)],'raw mean',r.mean(0).round(0), 'luma p50 %.0f'%np.median(l))
o=gr.copy(); o[body]=o[body]*0.5+np.array([255,0,0])*0.5; o[cap]=o[cap]*0.5+np.array([0,0,255])*0.5
Image.fromarray(o[460:1000,1650:2050].astype(np.uint8)).save('$WORK/mk_mask.png')
for nm,m in (('body',body),('cap',cap)):
    l=L(gr[m]); print(nm,'luma p5/p25/p50/p75/p95',np.percentile(l,[5,25,50,75,95]).round(0))
