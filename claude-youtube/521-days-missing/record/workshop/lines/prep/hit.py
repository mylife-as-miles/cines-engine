# do the prints pass through one another anywhere? for each pair: how far the farther one lies behind the nearer one, where they overlap for the lens
import sys; W='$WORK/lines/'
sys.path.insert(0,W+'work/gfx3')
import numpy as np,shots_lines as L
C=L.Call(128/24); g=np.stack(np.meshgrid(np.linspace(-1,1,13),np.linspace(-1,1,13)),-1).reshape(-1,2); bad=[]; sw=[]; worst={}
for f in range(15,128):
    t=f/24; cam=C.view(t); Q=[C.print_(i,t) for i in range(3)]; sw.append([np.degrees(np.interp(t,C.sT,C.sA[i])) for i in range(3)])
    for a,b in ((0,1),(1,2),(0,2)):
        if not (Q[a][5] and Q[b][5]): continue
        c,hw,A,bd,he,on,bn,pg=Q[a]; hh=hw*C.asp; x=g[:,0]*(hw+bd); y=g[:,1]*(hh+bd); z=bn*(x*x/hw-.33*hw)-.35*bn*y*y/hw; P=c+np.outer(x,A[:,0])+np.outer(y,A[:,1])+np.outer(z,A[:,2]); D=P-cam.eye; ta=np.linalg.norm(D,axis=1); D/=ta[:,None]
        c2,hw2,B,bd2,_,_,bn2,_=Q[b]; hh2=hw2*C.asp; m=cam.eye-c2; lo=m@B; ld=D@B; tt=-lo[2]/ld[:,2]; p=lo[None,:2]+ld[:,:2]*tt[:,None]
        for k in range(5): z=bn2*(p[:,0]**2/hw2-.33*hw2)-.35*bn2*p[:,1]**2/hw2; tt=(z-lo[2])/ld[:,2]; p=lo[None,:2]+ld[:,:2]*tt[:,None]
        ok=(abs(p[:,0])<hw2+bd2)&(abs(p[:,1])<hh2+bd2)
        if ok.sum()<3: continue
        d=(tt-ta)[ok]; k=(a,b); 
        if d.min()<0<d.max(): bad.append((round(t,2),k,round(float(d.min()),3),round(float(d.max()),3)))
        else: worst[k]=min(worst.get(k,(9,0)),(float(abs(d).min()),round(t,2)))
print('crossing:',bad); print('nearest without crossing:',worst); sw=np.array(sw); print('swing max',abs(sw).max(0).round(1),'after 3.4 s',abs(sw[82-15:]).max(0).round(1))
