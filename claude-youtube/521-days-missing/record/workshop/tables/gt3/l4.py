from lay3 import *
def cam(r,az,yaw,z,pitch,lens):
    """yaw: degrees to the left of the line to the centre; pitch down positive"""
    l=polar(r,az,z); d=math.radians(az+180+(-yaw if False else 0)); a=math.radians(az+180-0+yaw); 
    p=math.radians(pitch); v=np.array([math.cos(a)*math.cos(p),math.sin(a)*math.cos(p),-math.sin(p)]); return l,l+v,lens
opts=[('A',)+cam(0.72,306,30,0.34,7,22),('B',)+cam(0.80,306,28,0.33,6,24),('C',)+cam(0.86,310,26,0.34,7,24),
      ('D',)+cam(0.72,306,-30,0.34,7,22),('E',)+cam(0.92,300,30,0.33,6,26),('F',)+cam(0.80,312,34,0.30,4,24)]
ims=[]
for n,l,a,f in opts:
    o=draw(f'r_{n}.png',l,a,f,ring()); print(n,{k:(float(v[0]),v[1]) for k,v in sorted(o.items())})
    ims.append(Image.open(f'r_{n}.png'))
W,Hh=640,360
S=Image.new('RGB',(W*2,Hh*3))
for i,im in enumerate(ims): S.paste(im.resize((W,Hh)),((i%2)*W,(i//2)*Hh))
S.save('r_sheet.png')
