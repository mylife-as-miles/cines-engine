from lay3 import *
opts=[
 ('A',polar(1.10,276,0.33),polar(0.25,100,0.17),28),
 ('B',polar(1.06,262,0.31),polar(0.30,60,0.18),27),
 ('C',polar(1.05,305,0.34),polar(0.30,160,0.16),27),
 ('D',polar(1.12,308,0.36),polar(0.28,175,0.15),28),
 ('E',polar(1.02,235,0.33),polar(0.30,20,0.17),27),
 ('F',polar(1.10,340,0.33),polar(0.30,195,0.17),28),
]
ims=[]
for n,l,a,f in opts:
    o=draw(f'r_{n}.png',l,a,f,ring()); print(n,{k:(float(v[0]),v[1]) for k,v in sorted(o.items())})
    ims.append(Image.open(f'r_{n}.png'))
W,Hh=640,360
S=Image.new('RGB',(W*2,Hh*3))
for i,im in enumerate(ims): S.paste(im.resize((W,Hh)),((i%2)*W,(i//2)*Hh))
S.save('r_sheet.png')
