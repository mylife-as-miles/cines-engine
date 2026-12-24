import numpy as np
from PIL import Image
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/graded/'
a=np.asarray(Image.open(R+'inspection_room/match.jpg').convert('RGB')).astype(float)
l=0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def gblur(x,s):
    r=int(3*s); k=np.exp(-0.5*(np.arange(-r,r+1)/s)**2); k/=k.sum()
    p=np.pad(x,r,mode='reflect')
    y=np.apply_along_axis(lambda c: np.convolve(c,k,'valid'),0,p)
    return np.apply_along_axis(lambda c: np.convolve(c,k,'valid'),1,y)
def boxblur(x,r):
    k=np.ones(2*r+1)/(2*r+1); p=np.pad(x,r,mode='reflect')
    y=np.apply_along_axis(lambda c: np.convolve(c,k,'valid'),0,p)
    return np.apply_along_axis(lambda c: np.convolve(c,k,'valid'),1,y)
for nm,b in (('gauss s5',gblur(l,5)),('box r5',boxblur(l,5)),('box r2',boxblur(l,2))):
    hp=(l-b)[30:200,420:860]
    print(nm, 'min %.1f max %.1f p0.5 %.1f p99.5 %.1f p1 %.1f p99 %.1f'%(hp.min(),hp.max(),np.percentile(hp,0.5),np.percentile(hp,99.5),np.percentile(hp,1),np.percentile(hp,99)))
# where are the brightest pixels in left window and left columns
w=l[255:480,0:75]; iy,ix=np.unravel_index(np.argmax(w),w.shape); print('left window max at',(ix,iy+255),w.max())
c=l[:,0:5]; iy,ix=np.unravel_index(np.argmax(c),c.shape); print('left cols max at',(ix,iy),c.max())
b=l[715:720]; iy,ix=np.unravel_index(np.argmax(b),b.shape); print('bottom rows max at',(ix,iy+715),b.max())
print('bottom row values >30 x ranges:', np.where(l[717]>30)[0][:50], '...', np.where(l[717]>30)[0][-20:])
# title box: row profile median over 420-860
for y in (30,50,80,110,140,170,199): print(y, round(np.median(l[y:y+5,420:860]),1), end='; ')
print(); print('top edge rows 0-4 median over 420-860', round(np.median(l[0:5,420:860]),1), 'whole width', round(np.median(l[0:5]),1))
# YES composite: find case handle top in match: first row where column 455-515 has handle (>45 sharp)
for y in range(205,230): print(y, round(np.median(l[y,460:515])), end=' ')
print()
