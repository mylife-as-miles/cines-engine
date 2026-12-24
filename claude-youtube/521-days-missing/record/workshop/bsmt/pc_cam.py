import numpy as np, math
DW,DL,BW,BL=.0690,.1490,.0750,.1550
def cam(f,D,pitch,head,cy=.62,cx=.5):
    """display space: x across, y up the display, z out. returns eye, fwd, rt, up with the display centre at (cx,cy) of the frame"""
    h,p=math.radians(head),math.radians(pitch)
    d=np.array([math.sin(h)*math.cos(p),math.cos(h)*math.cos(p),-math.sin(p)]); eye=-d*D     # ray to the centre
    rt=np.array([math.cos(h),-math.sin(h),0.]); u=np.cross(rt,d)
    a=math.atan((cy-.5)*20.25/f); fw=d*math.cos(a)+u*math.sin(a); up=np.cross(rt,fw)          # tilt up: the centre goes down
    b=math.atan((cx-.5)*36/f); fw2=fw*math.cos(b)-rt*math.sin(b); rt2=np.cross(fw2,up)
    return eye,fw2,rt2/np.linalg.norm(rt2),up
def proj(P,c,f):
    e,fw,rt,up=c; q=np.asarray(P,float)-e; z=q@fw
    return np.stack([.5+q@rt/z*f/36,.5-q@up/z*f/20.25],-1),z
def rect(w,l,z=0): return np.array([(-w/2,l/2,z),(w/2,l/2,z),(w/2,-l/2,z),(-w/2,-l/2,z)])
def solve(f,pitch,head,W,cy=.62):
    lo,hi=.2,1.5
    for _ in range(50):
        m=(lo+hi)/2; q,_z=proj(rect(DW,DL),cam(f,m,pitch,head,cy),f); w=np.ptp(q[:,0])
        if w>W: lo=m
        else: hi=m
    return m
if __name__=="__main__":
    for f in (50,60,75):
        for pitch in (36,39,42):
            for head in (20,24,28):
                for W in (.39,.42):
                    D=solve(f,pitch,head,W); c=cam(f,D,pitch,head); q,_=proj(rect(DW,DL),c,f); b,_=proj(rect(BW,BL,-.009),c,f)
                    e,fw,rt,up=c; t=fw*f/20.25*2+up; top=e[2]/-t[2] if t[2]<0 else 9; g=e+t*top; bt=fw*f/20.25*2-up; g2=e+bt*(e[2]/-bt[2])
                    hd=math.radians(head); fh=np.array([math.sin(hd),math.cos(hd),0])
                    print(f"f{f} pitch{pitch} head{head} W{W:.2f} D={D:.3f} screen y {q[:,1].min():.3f}-{q[:,1].max():.3f} x {q[:,0].min():.3f}-{q[:,0].max():.3f} body bottom {b[:,1].max():.3f} | wool seen {g2@fh:+.3f}..{g@fh:+.3f}")
