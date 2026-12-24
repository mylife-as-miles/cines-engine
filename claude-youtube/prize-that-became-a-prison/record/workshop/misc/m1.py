import numpy as np
from PIL import Image
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/'
def L(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2], a
for k in ['graded/inspection_room/match.jpg','graded/void_stage/bags.jpg','raw/inspection_room/match.png','raw/void_stage/bags.png']:
    l,a=L(R+k); print(k, l.shape)
m,ma=L(R+'graded/inspection_room/match.jpg'); v,va=L(R+'graded/void_stage/bags.jpg')
def st(img,x0,x1,y0,y1): w=img[y0:y1,x0:x1]; return f"med {np.median(w):.0f} p90 {np.percentile(w,90):.0f} p99 {np.percentile(w,99):.0f} max {w.max():.0f}"
print('case pocket 470-580,320-440: match', st(m,470,580,320,440),' void', st(v,470,580,320,440))
print('duffel body 650-900,420-500: match', st(m,650,900,420,500),' void', st(v,650,900,420,500))
print('duffel body 620-940,400-510: match', st(m,620,940,400,510),' void', st(v,620,940,400,510))
# brightest pixel
iy,ix=np.unravel_index(np.argmax(m),m.shape); print('match brightest', m.max(), (ix,iy))
print('value at (518,272)', m[272,518], ma[272,518])
# top 10 pixels
idx=np.argsort(m.ravel())[::-1][:15]; print([(i%1280,i//1280,round(m.ravel()[i])) for i in idx])
print('title box 420-860,30-200 match', st(m,420,860,30,200))
# high-pass
from PIL import ImageFilter
g=np.asarray(Image.open(R+'graded/inspection_room/match.jpg').convert('L').filter(ImageFilter.GaussianBlur(5))).astype(float)
gl=np.asarray(Image.open(R+'graded/inspection_room/match.jpg').convert('L')).astype(float)
hp=(gl-g)[30:200,420:860]; print('hp min/max',hp.min(),hp.max(),'p1/p99',np.percentile(hp,1),np.percentile(hp,99))
# vertical wall profile in middle columns 420-860 avoiding bags
for y in [0,5,10,30,60,100,150,200,240,270,300,330,350,360,370,380,390,400,420,440,470]:
    print(y, round(np.median(m[y,620:1100 if y>=370 else 860])), end='; ')
print()
for y in range(255,345,10): print(y, round(np.median(m[y:y+10,620:860])), end='; ')
print()
