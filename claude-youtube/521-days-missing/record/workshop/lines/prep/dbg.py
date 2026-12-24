import sys,builtins; W='$WORK/lines/'
sys.path.insert(0,W+'work/gfx3')
import numpy as np,cv2,shots_lines as L
from gl import GL
g=GL(960,540); R=L.Rooms(g,128/24); C=R.C
for t,sub in ((37/24,9),(75/24,9)):
    for i in range(sub):
        L.range=lambda *a,i=i,sub=sub: [i] if a==(sub,) else builtins.range(*a)
        R.frame(t,sub); a=np.frombuffer(R.scT.read(),np.float16).reshape(540,960,4)[::-1,:,:3].astype(np.float32); x=a.sum(-1)/3; k=np.ones((3,3),np.uint8); k[1,1]=0; m=cv2.dilate(x,k); d=x-m; ys,xs=np.nonzero(d>.35); 
        tt=t+((i+.5)/sub-.5)*.5/24
        for u,v in list(zip(xs,ys))[:40]:
            # which print lies under this pixel
            jit=((L.halton(i+1,2)-.5)*2/960,(L.halton(i+1,3)-.5)*2/540); cam=C.view(tt); q=np.array([(u+.5)/960*2-1+jit[0],1-(v+.5)/540*2+jit[1]]); D=cam.f*cam.lens+cam.r*q[0]*960/540+cam.u*q[1]; D/=np.linalg.norm(D); on=[]
            for j in range(3):
                c,hw,A,b,he,o,bn,pg=C.print_(j,tt); lo=(cam.eye-c)@A; ld=D@A; tq=-lo[2]/ld[2]; p=lo[:2]+ld[:2]*tq
                if o and abs(p[0])<hw+b and abs(p[1])<hw*C.asp+b: on.append((j,round(float(p[0]/hw),2),round(float(p[1]/hw/C.asp),2),round(float(tq),2)))
            if on: print('t %.3f moment %d px'%(t,i),(int(u),int(v)),a[v,u].round(2).tolist(),'neighbour',a[v,u-1].round(2).tolist(),'prints',on)
