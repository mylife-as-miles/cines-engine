# the cut from v2-07-10: where things lie in its last frame and in my first ones, and where the rim of the glass is
import sys,json; sys.path.insert(0,'$WORK/lines/prep'); sys.path.append('tools')
import numpy as np, dolly; from ev import L,scr
mv=json.load(open('design/edit/moves.json'))['v2-07-10']; z,meta=dolly.load('out/stages/basement_room','call'); s=object.__new__(dolly.Dolly); W=s.place(z,meta,mv); zoom=s.cover(W); C=L.Call(128/24); f=35/36*1920; ss=L.ss
Pn=dict(her_head=(.413,.62),her_shoe=(.535,.80),window=(.555,.225),wall_left=(.1,.4),crate=(.63,.75),right_wall=(.93,.35),floor=(.4,.97),ceiling=(.5,.03))
print('%-12s'%'','  '.join(['07-10 -2','07-10 -1']+[f'mine {i}' for i in range(5)]))
for n,(x,y) in Pn.items():
    d=1/W[int(y*2159),int(x*3839)]; P=np.array([(x-.5)*1920/f,(y-.5)*1080/f,1.])*d; o=[]
    for u in (67/68,1.): R,T,l=s.pose(u); Q=R@(P-T); o.append((960+Q[0]/Q[2]*f*l*zoom,540+Q[1]/Q[2]*f*l*zoom))
    for i in range(5): a=scr(C.view(i/24),C.world(1,(P[0],-P[1],P[2]),i/24)); cam=C.view(i/24); q=C.world(1,(P[0],-P[1],P[2]),i/24)-cam.eye; zz=q@cam.f; o.append((960+q@cam.r/zz*cam.lens*540,540-q@cam.u/zz*cam.lens*540))
    print('%-12s'%n,'  '.join('%.1f,%.1f'%q for q in o))
for i in range(5):
    t=i/24; cam=C.view(t); c,X,N=C.axes(1,t); e=1+.03*(1-ss(.02,.14,t)); q=[scr(cam,c+X*a*1.6*e+np.array([0,0,b*.9*e]))[:2] for a,b in ((-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0))]; print('frame',i,'edge of the glass (0..1 = in the picture):',q)
