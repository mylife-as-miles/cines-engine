import numpy as np, math
from PIL import Image, ImageDraw
def mk(C,A,lens,sw=36,W=2560,H=1440):
    C=np.array(C,float); A=np.array(A,float)
    f=C-A; f/=np.linalg.norm(f); up=np.array([0,0,1.0]); r=np.cross(up,f); r/=np.linalg.norm(r); u=np.cross(f,r)
    def proj(p):
        d=np.array(p)-C; x,y,z=d@r,d@u,d@f; s=lens/sw*W
        return np.array([W/2 + s*x/(-z), H/2 - s*y/(-z)])
    return proj
def sheet(turn, xs=(-0.105,0.105), ys=(-0.1485,0.1485), cx=0, cy=0):
    t=math.radians(turn); R=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]])
    pts=[(xs[0],ys[1]),(xs[1],ys[1]),(xs[1],ys[0]),(xs[0],ys[0])]  # TL TR BR BL
    return [np.append(R@np.array(p)+[cx,cy],0.0) for p in pts]
def report(name,proj,pts,W=2560,H=1440):
    px=[proj(p) for p in pts]
    print(name,[tuple(np.round(p)) for p in px])
    xs=[p[0] for p in px]; ys=[p[1] for p in px]
    print('  x %.0f..%.0f  y %.0f..%.0f  margins top %.1f%% bottom %.1f%% left %.1f%% right %.1f%%'%(min(xs),max(xs),min(ys),max(ys),100*min(ys)/H,100*(H-max(ys))/H,100*min(xs)/W,100*(W-max(xs))/W))
    im=Image.new('L',(W,H)); ImageDraw.Draw(im).polygon([tuple(p) for p in px],fill=1); a=np.asarray(im)
    print('  paper fill %.1f%%'%(100*a.mean()))
    # text angle of head edge
    d=px[1]-px[0]; d2=px[2]-px[3]; print('  head edge angle %.1f, foot edge angle %.1f'%(math.degrees(math.atan2(d[1],d[0])),math.degrees(math.atan2(d2[1],d2[0]))))
TOP=0
p=mk((0,-0.45,0.752),(0,-0.012,0),50); report('current page -40',p,sheet(-40))
p=mk((0,-0.52,0.86),(0,-0.012,0),50); report('proposed page -18',p,sheet(-18))
pf=mk((-0.02,-0.33,0.47),(-0.023,-0.070,0),50); report('page_foot full sheet -18',pf,sheet(-18)); report('page_foot lower half',pf,sheet(-18,ys=(-0.1485,0)))
# crop analysis on current
p=mk((0,-0.45,0.752),(0,-0.012,0),50)
full=[p(q) for q in sheet(-40)]
im=Image.new('L',(2560,1440)); ImageDraw.Draw(im).polygon([tuple(q) for q in full],fill=1); a=np.asarray(im)
for (x0,y0,w,h) in ((263,474,1614,908),(253,474,1717,966),(546-283,474,1614,908)):
    cx0=int(round((546+1594)/2-w/2)); sub=a[y0:y0+h,cx0:cx0+w]
    print('crop',cx0,y0,w,h,'paper %.1f%% wood %.1f%%'%(100*sub.mean(),100-100*sub.mean()))
