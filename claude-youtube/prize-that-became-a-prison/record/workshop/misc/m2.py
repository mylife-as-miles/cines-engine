import numpy as np
from PIL import Image
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/'
def L(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
m=L(R+'graded/inspection_room/match.jpg'); v=L(R+'graded/void_stage/bags.jpg')
print('wall column profile right of duffel x 980-1250 and left x 100-400')
for y in range(330,420,4): print(y, round(np.median(m[y,980:1250])), round(np.median(m[y,100:400])), end=' | ')
print()
# duffel top edge: per column find first row from 330 down where lum drops strongly / contrast
for x in [620,660,700,740,780,820,860,900,940]:
    col=m[340:420,x]; print(x, [round(c) for c in col[::4]])
