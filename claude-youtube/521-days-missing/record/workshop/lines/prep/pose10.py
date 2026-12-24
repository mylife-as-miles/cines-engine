# where the camera of v2-07-10 stands on its last frame, out of tools/dolly.py itself
import sys,json,math; sys.path.insert(0,'tools'); import numpy as np, dolly
mv=json.load(open('design/edit/moves.json'))['v2-07-10']; z,meta=dolly.load('out/stages/basement_room','call'); print(mv,z.shape,meta['lens_mm'],meta['sensor_mm'])
s=object.__new__(dolly.Dolly); W=s.place(z,meta,mv); zoom=s.cover(W); 
for u in (1-1/68,1.): R,T,l=s.pose(u); print('u %.4f'%u,'camera (right, up, forward) m',np.round([T[0],-T[1],T[2]],4).tolist(),'looks along',np.round([R[2,0],-R[2,1],R[2,2]],5).tolist(),'lens',l,'base zoom %.5f'%zoom,'held point',np.round(s.pivot,3).tolist(),'depth %.3f'%s.zp)
# how far things shift in the frame against the plain picture at zoom 1.0341
R,T,l=s.pose(1.); f=35/36*1920
for n,(x,y) in dict(her_head=(.413,.62),her_shoe=(.535,.80),window=(.555,.225),back_wall_left=(.1,.4),crate=(.63,.75),right_wall=(.93,.35),floor_front=(.4,.97),ceiling=(.5,.03)).items():
    yy,xx=int(y*2159),int(x*3839); d=1/W[yy,xx]; P=np.array([(x-.5)*1920/f,(y-.5)*1080/f,1.])*d; Q=R@(P-T); a=np.array([Q[0]/Q[2],Q[1]/Q[2]])*f*l*zoom; b=np.array([(x-.5)*1920,(y-.5)*1080])*1.03412; print('  %-16s %.2f m deep, moves by (%.1f, %.1f) px'%(n,d,*(a-b)))
