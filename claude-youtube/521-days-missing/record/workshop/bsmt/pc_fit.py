import sys; sys.path.insert(0,"$WORK/bsmt")
from pc_cam import *
def outline(w,l,r,z,n=12):
    p=[]
    for cx,cy,a0 in ((w/2-r,l/2-r,0),(-w/2+r,l/2-r,90),(-w/2+r,-l/2+r,180),(w/2-r,-l/2+r,270)):
        for k in range(n+1): a=math.radians(a0+90*k/n); p.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
    return np.array(p)
for f,pitch,head,W,cy in ((60,37,26,.40,.60),(60,37,26,.41,.595),(60,36,27,.40,.60),(55,37,26,.40,.60),(65,37,26,.40,.60),(60,38,26,.39,.60)):
    D=solve(f,pitch,head,W,cy); c=cam(f,D,pitch,head,cy); q,_=proj(rect(DW,DL),c,f)
    b=np.vstack([proj(outline(BW,BL,.0095,z),c,f)[0] for z in (0,-.009)])
    e,fw,rt,up=c; t=fw*f/20.25*2+up; g=e+t*(e[2]/-t[2]); bt=fw*f/20.25*2-up; g2=e+bt*(e[2]/-bt[2]); hd=math.radians(head); fh=np.array([math.sin(hd),math.cos(hd),0])
    print(f"f{f} pitch{pitch} head{head} W{W} cy{cy} D={D:.4f} screen x {q[:,0].min():.3f}-{q[:,0].max():.3f} y {q[:,1].min():.3f}-{q[:,1].max():.3f} mid ({(q[:,0].min()+q[:,0].max())/2:.3f},{(q[:,1].min()+q[:,1].max())/2:.3f}) body y {b[:,1].min():.3f}-{b[:,1].max():.3f} axis pitch {math.degrees(math.asin(-fw[2])):.2f} wool {g2@fh:+.3f}..{g@fh:+.3f}")
