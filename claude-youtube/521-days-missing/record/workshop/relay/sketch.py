import numpy as np, math, sys
from PIL import Image, ImageDraw
exec(open('proj.py').read().split("for spec in")[0])
def box(c, size, turn):
    cx,cy,cz=c; sx,sy,sz=size; t=math.radians(turn)
    R=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]])
    pts=[]
    for dx in (-sx/2,sx/2):
        for dy in (-sy/2,sy/2):
            for z in (cz,cz+sz):
                p=R@np.array([dx,dy]); pts.append((cx+p[0],cy+p[1],z))
    return pts
PT=-30
def draw(loc,aim,lens,out,W=1280,H=720):
    P=cam_proj(loc,aim,lens,W,H)
    im=Image.new("RGB",(W,H),(8,9,11)); d=ImageDraw.Draw(im)
    for i,x in enumerate([0,1.2,2.4,3.6][::-1]):
        poly=[P((x+0.5*math.cos(a),0.5*math.sin(a),0))[:2] for a in np.linspace(0,2*math.pi,64)]
        d.polygon(poly,fill=(70,72,76) if i!=3 else (80,82,86),outline=(110,110,115))
    # haze columns faint
    d.line([P((0.105,0,0.003))[:2],P((1.2-0.05,0,0.003))[:2]],fill=(230,120,20),width=3)
    d.line([P((1.25,0,0.003))[:2],P((2.4-0.12,0,0.003))[:2]],fill=(230,120,20),width=3)
    d.line([P((2.53,0,0.003))[:2],P((3.6-0.2,0,0.003))[:2]],fill=(230,120,20),width=3)
    objs=[(box((3.63,0,0.0),(0.25,0.33,0.025),185),(40,40,44)),(box((3.72,0,0.0),(0.03,0.31,0.23),185),(30,30,34)),
          (box((2.45,0.19,0),(0.104,0.114,0.058),25),(40,40,44)),(box((2.36,-0.035,0),(0.05,0.155,0.03),-50),(45,45,48)),
          (box((1.2,0,0),(0.21,0.1,0.235),82),(35,35,38)),(box((0,0,0),(0.074,0.152,0.008),PT),(200,90,10))]
    for pts,col in objs:
        q=[P(p)[:2] for p in pts]
        xs=[a for a,b in q]; ys=[b for a,b in q]
        d.rectangle([min(xs),min(ys),max(xs),max(ys)],fill=col,outline=(140,140,140))
    for gx in (W/3,2*W/3): d.line([(gx,0),(gx,H)],fill=(40,60,40))
    for gy in (H/3,2*H/3): d.line([(0,gy),(W,gy)],fill=(40,60,40))
    im.save(out)
for k,spec in enumerate(sys.argv[1:]):
    v=[float(s) for s in spec.split(",")]
    draw(v[0:3],v[3:6],v[6],f"sk_{k}.png")
