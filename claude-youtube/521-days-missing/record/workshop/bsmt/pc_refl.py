"""Where the window lies in the black glass: rays off the display to the card, in numpy (no Blender)."""
import sys, types, math; sys.modules["bpy"]=types.ModuleType("bpy"); sys.path.insert(0,"$WORK/bsmt/new")
import numpy as np, basement_room_close as cl; from PIL import Image
W,H=640,360; Z=cl.DISPLAY_Z; r0=cl.HEAD
def rays():
    p=math.radians(cl.DOWN); ray=np.array([0,math.cos(p),-math.sin(p)]); loc,aim=cl.camera((0,0,Z)); loc=np.array([-loc[0],-loc[1],loc[2]]); aim=np.array([-aim[0],-aim[1],aim[2]]); f=aim-loc; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f)
    x,y=np.meshgrid((np.arange(W)+.5)/W-.5,.5-(np.arange(H)+.5)/H); d=f+r*(x*36/cl.LENS)[...,None]+u*(y*20.25/cl.LENS)[...,None]; return loc,d/np.linalg.norm(d,axis=-1,keepdims=True)
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
def pattern(x,y,at,turn,half,soft,gap,pane,base):
    c,s=math.cos(turn),math.sin(turn); X,Y=(x-at[0])*c+(y-at[1])*s,-(x-at[0])*s+(y-at[1])*c
    k=(1-ss(half[0],half[0]+soft,abs(X)))*(1-ss(half[1],half[1]+soft,abs(Y)))*ss(gap,gap+soft*.7,abs(X)); return k*pane+base*(.15+.85*ss(-.22,.26,x-.7*y))
def shot(name,scale,at,turn,half,pane=13.,base=1.3,soft=.016,gap=.004,dist=.90):
    eye,d=rays(); t=(Z-eye[2])/d[...,2]; P=eye+d*t[...,None]; R=d*(1,1,-1); a=math.radians(cl.DOWN); C=np.array([0,dist*math.cos(a),Z+dist*math.sin(a)]); n=np.array([0,-math.cos(a),-math.sin(a)]); ax,ay=np.array([-1.,0,0]),np.array([0,-math.sin(a),math.cos(a)])
    q=((C-P)@n)/(R@n); K=P+R*q[...,None]-C; x,y=K@ax/scale,K@ay/scale; cth=abs(d[...,2]); F=.04+.96*(1-cth)**5; L=pattern(x,y,at,turn,half,soft,gap,pane,base)*F*((abs(x)<.42)&(abs(y)<.42)&(q>0))
    h=math.radians(cl.HEAD); px=P[...,0]*math.cos(h)+P[...,1]*math.sin(h); py=-P[...,0]*math.sin(h)+P[...,1]*math.cos(h); ins=(abs(px)<cl.DISPLAY[0]/2)&(abs(py)<cl.DISPLAY[1]/2)
    im=np.where(ins[...,None],np.clip(L[...,None]*np.array([.52,.87,.95])*.66,0,1)**(1/2.2),.35); Image.fromarray((im*255).astype(np.uint8)).save(name); print(name,"in the glass: max %.2f mean %.2f  pane share %.2f"%(L[ins].max(),L[ins].mean(),(L[ins]>.5*L[ins].max()).mean()))
if __name__=="__main__":
    shot("r0.png",1.5,(.045,-.085),math.radians(-17),(.095,.105))
    shot("r1.png",1.0,(.050,-.060),math.radians(-20),(.050,.070))
    shot("r2.png",1.0,(.045,-.075),math.radians(-24),(.040,.060))
    from PIL import Image as I; o=I.new("RGB",(W*3,H)); [o.paste(I.open(f"r{i}.png"),(W*i,0)) for i in range(3)]; o.crop((0,60,W*3,H)).save("rr.png")
