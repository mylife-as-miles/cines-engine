import numpy as np
from PIL import Image
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/graded/'
def L(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def st(img,x0,x1,y0,y1): w=img[y0:y1,x0:x1]; return f"med {np.median(w):.0f} p10 {np.percentile(w,10):.0f} p90 {np.percentile(w,90):.0f}"
e=L(R+'inspection_room/empty.jpg'); w=L(R+'inspection_room/wide.jpg'); t=L(R+'inspection_room/two_shot.jpg')
print('empty case pocket 620-700,280-380', st(e,620,700,280,380))
print('empty duffel 460-590,295-355', st(e,460,590,295,355))
print('wide case 595-675,300-395', st(w,595,675,300,395))
print('wide duffel 465-550,285-340', st(w,465,550,285,340))
print('two_shot case 505-625,380-620', st(t,505,625,380,620))
print('two_shot duffel 710-830,440-540', st(t,710,830,440,540))
m=L(R+'inspection_room/match.jpg'); v=L(R+'void_stage/bags.jpg')
print('bench/pool rows: y, match@300,595,1000 | void@same')
for y in range(486,560,6):
    print(y, [round(np.median(m[y:y+4,x-6:x+6])) for x in (300,595,1000)], [round(np.median(v[y:y+4,x-6:x+6])) for x in (300,595,1000)])
# bench lateral extent at y 500
row=m[500]; print('bench row500 >60 span', np.where(row>60)[0][[0,-1]])
for y in (500,520,540,560):
    rv=v[y]; idx=np.where(rv>60)[0]; print('void pool y',y,'span',idx[[0,-1]] if len(idx) else None)
# left edge monitor
print('left x0-75 y255-480', st(m,0,75,255,480), 'max', m[255:480,0:75].max())
print('rim col 60-80 y255-480', st(m,60,80,255,480), 'max', m[255:480,60:80].max())
print('wall next to monitor x 90-140 y 255-480', st(m,90,140,255,480))
print('bottom tray x680-965 y690-720', st(m,680,965,690,720),'max',m[690:720,680:965].max())
print('bottom-left conveyor x0-100 y560-720', st(m,0,100,560,720),'max',m[560:720,0:100].max())
print('case left side 425-465 y 300-460', st(m,425,465,300,460),' wall 360-412', st(m,360,412,300,460))
print('frame edges: bottom row max', m[715:720].max(), 'left cols max', m[:,0:5].max(), 'right cols max', m[:,1275:].max())
