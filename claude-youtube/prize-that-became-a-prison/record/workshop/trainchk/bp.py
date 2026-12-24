import numpy as np
SY=1.3+1.05*4
def basis(loc,aim):
    loc=np.array(loc,float); f=np.array(aim,float)-loc; f/=np.linalg.norm(f)
    r=np.cross(f,[0,0,1.0]); r/=np.linalg.norm(r); u=np.cross(r,f); return loc,f,r,u
def proj(p,loc,aim,lens):
    loc,f,r,u=basis(loc,aim); d=np.array(p)-loc; z=d@f; fp=1280*lens/36
    return 640+fp*(d@r)/z, 360-fp*(d@u)/z
def back(px,py,xplane,loc,aim,lens):
    loc,f,r,u=basis(loc,aim); fp=1280*lens/36
    ray=f+r*(px-640)/fp-u*(py-360)/fp
    t=(xplane-loc[0])/ray[0]; return loc+ray*t
cur=((0.35,SY-1.40,1.98),(-1.20,SY+1.40,1.605),40)
new=((0.20,SY-1.05,1.92),(-1.05,SY+0.75,1.88),55)
# measured in graded rack.jpg: handle top, pocket-face corners, outer near-end corner, Dawn's crown and eye line
img={'handle top':(240,42),'face near top':(205,62),'face far top':(385,85),'face near bottom':(210,300),'face far bottom':(392,285)}
for xp in (-1.06,-1.11,-1.16):
    print('pocket plane x',xp)
    for k,(X,Y) in img.items():
        w=back(X,Y,xp,*cur); nx,ny=proj(w,*new)
        print('   %-17s world (%.2f, SY%+.2f, %.2f) -> proposed x %5.0f y %5.0f'%(k,w[0],w[1]-SY,w[2],nx,ny))
# outer (wall-side) near corner seen at x 68, y 55: back-project onto plane x = -1.36
w=back(68,55,-1.36,*cur); print('outer near top corner world',np.round(w-[0,SY,0],2),'-> proposed',np.round(proj(w,*new)))
# Dawn: crown at (265,618), eye line at (250,712) in current frame; her head sits at x about -1.19
for k,(X,Y) in {'crown':(265,618),'eye line':(250,712)}.items():
    w=back(X,Y,-1.19,*cur); print('Dawn',k,'world',np.round(w-[0,SY,0],2),'-> proposed',np.round(proj(w,*new)))
