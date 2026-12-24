from lay3 import *
opts=[
 ('A',polar(0.80,270,0.33),polar(0.20,90,0.19),24),
 ('B',polar(0.86,262,0.33),polar(0.30,70,0.18),26),
 ('C',polar(0.88,276,0.33),polar(0.30,120,0.18),26),
 ('D',polar(0.84,311,0.34),polar(0.30,150,0.17),26),
 ('E',polar(0.90,318,0.34),polar(0.32,165,0.17),27),
 ('F',polar(0.92,205,0.33),polar(0.30,10,0.18),27),
]
ims=[]
for n,l,a,f in opts:
    o=draw(f'r_{n}.png',l,a,f,ring()); print(n,{k:(float(v[0]),v[1]) for k,v in sorted(o.items())})
    ims.append(Image.open(f'r_{n}.png'))
W,Hh=640,360
S=Image.new('RGB',(W*2,Hh*3))
for i,im in enumerate(ims): S.paste(im.resize((W,Hh)),((i%2)*W,(i//2)*Hh))
S.save('r_sheet.png')
