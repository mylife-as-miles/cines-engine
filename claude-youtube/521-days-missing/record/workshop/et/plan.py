import numpy as np, math, sys, json
from PIL import Image, ImageDraw
TOP=0.76
def orbit(aim, dist, elev, yaw):
    e,y=math.radians(elev),math.radians(yaw)
    return tuple(a+dist*d for a,d in zip(aim,(math.sin(y)*math.cos(e),-math.cos(y)*math.cos(e),math.sin(e))))
def proj(cam, p):
    loc=np.array(cam['loc']); aim=np.array(cam['aim']); f=aim-loc; f/=np.linalg.norm(f)
    r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f)
    v=np.array(p)-loc; zc=v@f; k=cam['lens']/36
    return (0.5+(v@r)/zc*k, 0.5-(v@u)/zc*k*16/9)
def rect(c,w,h,turn,z=TOP):
    t=math.radians(turn); out=[]
    for sx,sy in ((-1,1),(1,1),(1,-1),(-1,-1)):
        out.append((c[0]+(sx*w/2)*math.cos(t)-(sy*h/2)*math.sin(t), c[1]+(sx*w/2)*math.sin(t)+(sy*h/2)*math.cos(t), z))
    return out
def circ(c,r,z=TOP,n=24):
    return [(c[0]+r*math.cos(2*math.pi*k/n), c[1]+r*math.sin(2*math.pi*k/n), z) for k in range(n)]
def seg(c,L,turn,z=TOP):
    t=math.radians(turn); return [(c[0]-L/2*math.cos(t),c[1]-L/2*math.sin(t),z),(c[0]+L/2*math.cos(t),c[1]+L/2*math.sin(t),z)]
def draw(cam, items, path):
    W,H=1280,720; im=Image.new('RGB',(W,H),(30,30,30)); d=ImageDraw.Draw(im)
    for name,pts,col in items:
        q=[proj(cam,p) for p in pts]; q=[(x*W,y*H) for x,y in q]
        if len(q)==2: d.line(q,fill=col,width=4)
        else: d.polygon(q,outline=col)
        cx=sum(x for x,_ in q)/len(q); cy=sum(y for _,y in q)/len(q); d.text((cx,cy),name,fill=col)
    for fx in (1/3,2/3): d.line([(fx*W,0),(fx*W,H)],fill=(70,70,70))
    for fy in (1/3,2/3): d.line([(0,fy*H),(W,fy*H)],fill=(70,70,70))
    im.save(path)
