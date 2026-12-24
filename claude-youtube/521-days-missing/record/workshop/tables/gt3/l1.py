from lay3 import *
from PIL import Image
opts=[
 ('A',polar(1.42,278,0.33),polar(0.35,95,0.17),30),
 ('B',polar(1.38,268,0.30),polar(0.30,60,0.17),30),
 ('C',polar(1.30,300,0.36),polar(0.45,150,0.14),28),
 ('D',polar(1.55,300,0.42),polar(0.35,140,0.12),32),
 ('E',polar(1.28,232,0.32),polar(0.45,20,0.16),28),
 ('F',polar(1.36,306,0.30),polar(0.55,165,0.17),30),
]
ims=[]
for n,l,a,f in opts:
    o=draw(f'r_{n}.png',l,a,f,ring()); print(n,{k:(v[0],v[1]) for k,v in sorted(o.items())})
    ims.append(Image.open(f'r_{n}.png'))
W,Hh=640,360
S=Image.new('RGB',(W*2,Hh*3))
for i,im in enumerate(ims): S.paste(im.resize((W,Hh)),((i%2)*W,(i//2)*Hh))
S.save('r_sheet.png')
