import numpy as np
from PIL import Image
D='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/'
def L(a): return a[...,0]*0.2126+a[...,1]*0.7152+a[...,2]*0.0722
def load(p): return np.asarray(Image.open(D+p).convert('RGB')).astype(float)
for n in ('pair','overhead','push','laptop','purses','passport','screen','page'):
    g=load('graded/evidence_table/%s.jpg'%n)
    print(n,'graded all-ch<8 %.3f luma<8 %.3f'%((g<8).all(-1).mean(),(L(g)<8).mean()))
o=load('raw/evidence_table/overhead.png'); Lo=L(o)
top=Lo[0:144]  # top fifth
cm=top.mean(0)
print('overhead raw top-band col means x 360..440:',[round(cm[x],1) for x in range(360,441,10)])
print('x 760..840:',[round(cm[x],1) for x in range(760,841,10)])
# block-level
print('overhead raw top band mean by 40px columns:',[round(cm[x:x+40].mean(),1) for x in range(0,1280,40)])
s=load('graded/evidence_table/screen.jpg'); Ls=L(s)
print('screen keys region graded luma p50/p90/p99',np.percentile(Ls[580:690,260:1120],[50,90,99]).round(0))
print('left bezel inner band x310-332 y60-480 luma p10/50/90/max',np.percentile(Ls[60:480,310:332],[10,50,90,100]).round(0),' median bezel x295-310',np.median(Ls[60:480,295:310]).round(0))
print('right bezel inner band x968-985',np.percentile(Ls[60:480,968:985],[10,50,90,100]).round(0))
