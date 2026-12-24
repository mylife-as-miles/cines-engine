import numpy as np, math
from PIL import Image, ImageDraw
from wire import Cam, boxsegs, S, rotz
D=np.load(S+"teen_pts2.npz"); TP=rotz(D["P"],-46.)[::60]; B=np.load(S+"bl.npz")["P"][::400]
C=lambda az,d,h:(math.sin(math.radians(az))*d,-math.cos(math.radians(az))*d,h)
def pool(az,el,top,z=0.,x0=-1.95,x1=-1.15,z0=1.8,y=-2.15):
    a,e=math.radians(az),math.radians(el); o=[]
    for (x,h) in ((x0,z0),(x1,z0),(x1,top),(x0,top)): d=(h-z)/math.tan(e); o.append((x+d*math.sin(a),y+d*math.cos(a),z))
    return o
def draw(cam,name,teen,pl,col=None,crate=True):
    W,H=960,540; im=Image.new("RGB",(W,H),(18,20,24)); d=ImageDraw.Draw(im)
    def seg(a,b,c):
        L=np.linspace(0,1,30)[:,None]; q=cam.p(np.array(a)*(1-L)+np.array(b)*L)*[W,H]
        for i in range(29):
            if not np.isnan(q[i:i+2]).any(): d.line([tuple(q[i]),tuple(q[i+1])],fill=c)
    for s in boxsegs(-2.9,3,-2.1,6.4,0,2.34,(110,110,120)): seg(*s)
    for x in (-2.25,-.42,1.41): seg((x,-2.1,0),(x,-2.1,2.34),(60,80,60))
    for y in (-1.45,.38,2.21): seg((-2.9,y,0),(-2.9,y,2.34),(60,80,60))
    seg((-2.9,-2.1,1.22),(3,-2.1,1.22),(60,80,60)); seg((-2.9,-2.1,1.22),(-2.9,6,1.22),(60,80,60))
    w=[(-1.95,-2.1,1.8),(-1.15,-2.1,1.8),(-1.15,-2.1,2.16),(-1.95,-2.1,2.16)]
    for i in range(4): seg(w[i],w[(i+1)%4],(140,190,255)); seg(pl[i],pl[(i+1)%4],(140,190,255))
    if crate:
        cx,cy,sx,sy,sz,t=-0.93,-1.10,.44,.32,.25,math.radians(38)
        for a,b,c in boxsegs(-sx/2,sx/2,-sy/2,sy/2,0,sz,(230,170,90)):
            R=lambda p:(cx+p[0]*math.cos(t)-p[1]*math.sin(t),cy+p[0]*math.sin(t)+p[1]*math.cos(t),p[2]); seg(R(a),R(b),c)
    if col:
        for a,b,c in boxsegs(col[0]-.046,col[0]+.046,col[1]-.046,col[1]+.046,0,2.34,(200,90,200)): seg(a,b,c)
    for pts,c in (((B),(120,120,130)),)+(((TP),(200,200,210)),)*teen:
        q=cam.p(pts)*[W,H]
        for x,y in q:
            if 0<=x<W and 0<=y<H: im.putpixel((int(x),int(y)),c)
    for x in (.252,.748): d.line([(x*W,0),(x*W,H)],fill=(120,40,120))
    im.save(S+name)
if __name__=="__main__":
    col=(-0.05,3.35)
    draw(Cam(C(164,4.4,.95),(-0.42,-0.2,.93),35),"l1.png",1,pool(33,38,2.28),None)
    cw=Cam(C(165,5.5,.45),(-0.55,-.2,.80),27); draw(cw,"l2.png",1,pool(33,38,2.28),(-.35,3.3)); print("column px",cw.p([(-.35,3.3,1.)]), "in call",Cam(C(164,4.4,.95),(-0.42,-0.2,.93),35).p([(-.35,3.3,1.)]))
    draw(Cam((-.35,1.0,.85),(-2.55,-1.45,.86),26),"l3.png",0,pool(-32,57,2.5,.095),None,False)
    draw(Cam((-.05,1.05,.95),(-2.45,-1.45,.86),28),"l4.png",0,pool(-32,57,2.5,.095),None,False)
    o=Image.new("RGB",(1930,1090)); [o.paste(Image.open(S+f"l{i+1}.png"),((i%2)*970,(i//2)*550)) for i in range(4)]; o.save(S+"sheet3.png")
