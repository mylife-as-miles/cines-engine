import numpy as np
SEAT_Y = 1.3 + 1.05*4
def cam_basis(loc, aim):
    loc=np.array(loc,float); aim=np.array(aim,float)
    f=aim-loc; f/=np.linalg.norm(f)
    r=np.cross(f,[0,0,1.0]); r/=np.linalg.norm(r)
    u=np.cross(r,f)
    return loc,f,r,u
def proj(p, loc, aim, lens, W=1280, H=720):
    loc,f,r,u=cam_basis(loc,aim)
    d=np.array(p,float)-loc
    z=d@f; x=d@r; y=d@u
    fp=W*lens/36.0
    return (W/2+fp*x/z, H/2-fp*y/z, z)
def P(name, pts, cam):
    for n,p in pts.items():
        X,Y,Z=proj(p,*cam)
        print(f'  {name:6s} {n:22s} x {X:7.1f} y {Y:7.1f} depth {Z:5.2f}')
eyes=(-1.192, SEAT_Y+0.126, 1.26)
pts={'dawn eyes':eyes,'dawn crown':(-1.20,SEAT_Y+0.16,1.38),'dawn brow':(-1.17,SEAT_Y+0.07,1.30),
     # case: centre about (-1.234, SEAT_Y+0.514, 2.02); pocket face toward +x at about -1.11; length along y 0.66, height 0.42
     'case top near (aisle)':(-1.11,SEAT_Y+0.514-0.33,2.23),'case top far (aisle)':(-1.11,SEAT_Y+0.514+0.33,2.23),
     'case bot near (aisle)':(-1.11,SEAT_Y+0.514-0.33,1.81),'case bot far (aisle)':(-1.11,SEAT_Y+0.514+0.33,1.81),
     'case top near wall':(-1.36,SEAT_Y+0.514-0.33,2.23)}
cur=((0.35,SEAT_Y-1.40,1.98),(-1.20,SEAT_Y+1.40,1.605),40)
new=((0.20,SEAT_Y-1.05,1.92),(-1.05,SEAT_Y+0.75,1.88),55)
print('current rack'); P('cur',pts,cur)
print('proposed rack'); P('new',pts,new)
# aisle VP
for lens,az in ((38,2.08),(42,1.92),(42,1.75)):
    X,Y,Z=proj((0.25,1e4,1.6),(0.25,-0.85+1.12,1.6),(0.0,17.3,az),lens)
    print('aisle VP lens',lens,'aim z',az,'-> y %.0f (%.0f%% from top)'%(Y,100*Y/720))
# seat reflection angles
import math
G=-1.53; ex,ey=-1.192,0.126
def angles(look, off):
    gx,gy=look[0]-ex,look[1]-ey; g=np.array([gx,gy])/math.hypot(gx,gy)
    cam=np.array([ex+off[0],ey+off[1]]); mir=np.array([2*G-ex,ey])
    rg=np.array([-g[0],g[1]])
    tc=(cam-mir)/np.linalg.norm(cam-mir); te=(cam-np.array([ex,ey]))/np.linalg.norm(cam-np.array([ex,ey]))
    into=math.degrees(math.atan2(-gx,-gy))
    return into, math.degrees(math.acos(rg@tc)), math.degrees(math.acos(g@te))
for nm,look,off in (('current LOOK',(G-0.06,-2.8),(0.68,-0.30)),('critique LOOK + offset',(G-1.6,-1.0),(0.70,-0.42)),
                    ('AISLE_LOOK + current offset',(G-1.2,-1.6),(0.68,-0.30)),('AISLE_LOOK + critique offset',(G-1.2,-1.6),(0.70,-0.42))):
    a,b,c=angles(look,off)
    print(f'{nm:30s} head into glass {a:5.1f} deg; reflection {b:5.1f} deg off lens; Dawn {c:5.1f} deg off lens (90=profile, >90 turned away)')
print('--- refit case: spans y from SEAT_Y+0.514-0.66 to SEAT_Y+0.514')
y0,y1=SEAT_Y+0.514-0.66,SEAT_Y+0.514
for xf in (-1.0,-1.05,-1.11):
  c={'top near':(xf,y0,2.20),'top far':(xf,y1,2.20),'bot near':(xf,y0,1.81),'bot far':(xf,y1,1.81),'top near wall':(-1.40,y0,2.20),'bot near wall':(-1.40,y0,1.81)}
  print('pocket face x',xf); P('cur',c,cur); P('new',c,new)
# aisle: case in aisle frame actual x 245-330, y 250-335
ac=((0.25,-0.85+1.12,1.6),(0.0,17.3,2.08),38)
c={'top near':(-1.05,y0,2.20),'top far':(-1.05,y1,2.20),'bot near':(-1.05,y0,1.81),'top near wall':(-1.40,y0,2.20),'dawn eyes':eyes,'dawn crown':(-1.20,SEAT_Y+0.16,1.38),'dawn chin':(-1.17,SEAT_Y+0.07,1.16)}
P('aisle',c,ac)
ac2=((0.25,-0.85+1.12,1.6),(0.0,17.3,1.92),42)
P('aisle2',c,ac2)
