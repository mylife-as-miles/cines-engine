import sys; sys.path.insert(0,"$WORK/bsmt")
from wire import *
WX0,WX1,WY,ZT=-2.9,3.0,-2.1,2.34; YB=6.4
WIN=(-1.95,-1.15,1.80,2.16)
def room():
    s=[]
    for r in ([(WX0,WY,0),(WX1,WY,0),(WX1,YB,0),(WX0,YB,0)],[(WX0,WY,ZT),(WX1,WY,ZT),(WX1,YB,ZT),(WX0,YB,ZT)]): s+=[(a,b,(110,110,120)) for a,b in rect(r)]
    s+=[((x,WY,0),(x,WY,ZT),(110,110,120)) for x in(WX0,WX1)]
    for x in range(-3,4): s.append(((x,WY,0),(x,YB,0),(45,48,55)))
    for y in range(-2,7): s.append(((WX0,y,0),(WX1,y,0),(45,48,55)))
    x0,x1,z0,z1=WIN; s+=[(a,b,(150,200,255)) for a,b in rect([(x0,WY,z0),(x1,WY,z0),(x1,WY,z1),(x0,WY,z1)])]
    s.append((((x0+x1)/2,WY,z0),((x0+x1)/2,WY,z1),(150,200,255)))
    return s
def patch(az,el):
    a=math.radians(az); d=np.array([math.sin(a)*math.cos(el*math.pi/180),math.cos(a)*math.cos(el*math.pi/180),-math.sin(el*math.pi/180)])
    x0,x1,z0,z1=WIN; P=[]
    for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1)):
        O=np.array([x,WY-.1,z]); t=[O[2]/-d[2]]
        if d[0]<0: t.append((WX0-O[0])/d[0])
        P.append(tuple(O+d*min(t)))
    return [(a,b,(120,160,220)) for a,b in rect(P)],P
def cam_from(yaw,turn,D,h):  # yaw from her front, sheet convention
    a=math.radians(yaw+turn); return (math.sin(a)*D,-math.cos(a)*D,h)
crate=(0.20,0.64,-1.22,-0.90,0,0.25)
def scene(cam,turn,az,el,name):
    s=room(); ps,P=patch(az,el); s+=ps+boxsegs(*crate,(190,140,90))+boxsegs(-3.28,-2.55,-1.55,-.55,0,.04,(140,140,150))
    b=draw(cam,s,((0,0,0),turn),name); print(name,"teen box",[round(float(v),3) for v in b],"h",round(float(b[3]-b[1]),3),"patch",[tuple(round(float(v),2) for v in p) for p in P])
BL=(-2.86,-2.16,-1.55,-.55,0,.035)
def scene(cam,turn,az,el,name,teen=True):
    s=room(); ps,P=patch(az,el); s+=ps+(boxsegs(*crate,(190,140,90)) if teen else [])+boxsegs(*BL,(140,140,150))
    b=draw(cam,s,((0,0,0),turn) if teen else None,name); print(name,"teen box",b and [round(float(v),3) for v in b],"h",b and round(float(b[3]-b[1]),3),"patch",[tuple(round(float(v),2) for v in p) for p in P])
def sheet(names):
    ims=[Image.open(f'{S}{n}') for n in names]; w=Image.new('RGB',(960*2+10,550*((len(ims)+1)//2)))
    for k,i in enumerate(ims): w.paste(i,(970*(k%2),550*(k//2)))
    w.save(S+'sheet.png')
