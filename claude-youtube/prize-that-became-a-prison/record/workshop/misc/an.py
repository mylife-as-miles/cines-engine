import sys, json
from PIL import Image, ImageDraw
import numpy as np
F='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/'
r=np.asarray(Image.open(F+'raw/evidence_table/page.png').convert('RGB')).astype(float)
g=np.asarray(Image.open(F+'graded/evidence_table/page.jpg').convert('RGB')).astype(float)
c=json.load(open(F+'raw/evidence_table/page.corners.json'))['pages'][0]['corners']
TL,TR,BR,BL=[np.array(c[k]) for k in ('top_left','top_right','bottom_right','bottom_left')]
def poly_mask(pts, shape):
    im=Image.new('L',(shape[1],shape[0]),0); ImageDraw.Draw(im).polygon([tuple(p) for p in pts],fill=1); return np.asarray(im).astype(bool)
m=poly_mask([TL,TR,BR,BL], r.shape[:2])
L=lambda a: a@[0.2126,0.7152,0.0722]
for nm,a in (('raw',r),('graded',g)):
    y=L(a)[m]; print(nm,'paper luma pct 1,5,50,95,99,max',np.percentile(y,[1,5,50,95,99]).round(1),y.max().round(1))
    print(nm,'paper mean rgb',a[m].mean(0).round(1))
# bilinear map from sheet uv (u 0..1 left->right, v 0..1 head->foot) to pixels
def P(u,v):
    top=TL+(TR-TL)*u; bot=BL+(BR-BL)*u; return top+(bot-top)*v
def samp(a,u,v,rad=3):
    x,y=P(u,v); x,y=int(round(x)),int(round(y)); return a[y-rad:y+rad+1,x-rad:x+rad+1].reshape(-1,3).mean(0)
np.set_printoptions(suppress=True)
print('grid of graded luma (rows v=0.02..0.98, cols u=0.02..0.98)')
us=[0.01,0.03,0.05,0.1,0.25,0.5,0.75,0.9,0.95,0.97,0.99]
for v in [0.01,0.03,0.05,0.1,0.25,0.5,0.75,0.9,0.95,0.97,0.99]:
    print(v, [round(L(samp(g,u,v,2)),0) for u in us], ' raw', [round(L(samp(r,u,v,2)),0) for u in us])
