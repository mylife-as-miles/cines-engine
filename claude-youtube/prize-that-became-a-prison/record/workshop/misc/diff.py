import numpy as np, json
from PIL import Image
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/raw/inspection_room/'
G='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/graded/inspection_room/'
a=np.asarray(Image.open(R+'handbags.png').convert('RGB')).astype(int)
b=np.asarray(Image.open(R+'handbags_touch.png').convert('RGB')).astype(int)
print(a.shape,b.shape)
d=np.abs(a-b).max(-1)
m=d>8
ys,xs=np.nonzero(m)
print('changed px',m.sum(),'x range',xs.min(),xs.max(),'y range',ys.min(),ys.max())
# per 160 block
B=160
blk=[]
for by in range(0,1440,B):
  row=''
  for bx in range(0,2560,B):
    c=m[by:by+B,bx:bx+B].mean()
    row+= '#' if c>0.05 else ('+' if c>0.001 else ('.' if c>0 else ' '))
  print(f'{by:4d} {row}')
# changes left of 1580
print('changes x<1580:', m[:, :1580].sum())
# bench right edge region
print('rows 960-1120 x2240-2560 changed frac', m[960:1120,2240:2560].mean())
ga=np.asarray(Image.open(G+'handbags.jpg').convert('RGB')).astype(int)
gb=np.asarray(Image.open(G+'handbags_touch.jpg').convert('RGB')).astype(int)
gd=np.abs(ga-gb).max(-1)>8
ys,xs=np.nonzero(gd); print('graded changed', gd.sum(), xs.min(), xs.max(), ys.min(), ys.max())
