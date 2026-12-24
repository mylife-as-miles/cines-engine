import sys; sys.path[:0]=["/home/user/cines-engine/claude-youtube/noir-kit","$WORK/ext"]
import setkit as sk
from proj import *
w=dict(loc=(3.6, 9.55, 0.2), aim=(2.95, 12.0, 0.2), lens=50, shift_y=0.143)
cam=setup(sk,w)
for n,p in dict(gl_bl=(2.6,12.1,.12),gl_br=(3.4,12.1,.12),gl_tl=(2.6,11.96,.48),gl_tr=(3.4,11.96,.48),sill=(2.56,11.92,.09),sillr=(3.44,11.92,.09),skirt=(3,11.93,.73),gnd=(3,11.9,0)).items(): print("window",n,P(cam,p))
w=dict(loc=(-20.5, -12.2, 1.1), aim=(1.9, 7.75, 1.1), lens=24, shift_y=0.12)
cam=setup(sk,w)
for n,p in dict(h_l=(-6,20,0),h_fl=(-6,12,0),h_r=(6,12,0),lamp=(21,5.4,0),f0=(-19,-10.6,1),f1=(-16,-10.6,1),f2=(-13,-10.6,1),f3=(-10,-10.6,1),f4=(-5,-10.6,1),roadnear=(-14,-4.9,0),roadfar=(-14,4.9,0)).items(): print("wide",n,P(cam,p))
w=dict(loc=(-5.3,496,1.5),aim=(-5.3+13.9,496+99,1.5),lens=40,shift_y=-.09)
cam=setup(sk,w)
for n,p in dict(pat_rl=(3.4,517.5,0),pat_rr=(5.4,517.5,0),suv=(4.1,532,0),edge=(-4.2,506,0),edge2=(-6.2,506,0),c=(0,506,0),r=(4.2,506,0)).items(): print("stop",n,P(cam,p))
