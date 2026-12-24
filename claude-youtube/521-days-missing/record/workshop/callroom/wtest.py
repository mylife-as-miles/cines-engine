"""The word stage without a render: build it as shoot.py does, look at the links and the boxes, then run its render hook
with a stand-in for the light layers, and compare plain and word pictures."""
import sys, os, subprocess
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; T="$WORK/callroom/"
sys.path[:0]=[T+"dev",R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, numpy as np, setkit as sk
sk.reset(); os.environ["LAYERS_DIR"]=T+"fake"; os.makedirs(T+"fake",exist_ok=True)
import call_room_words as mod
import call_room_layers as ly, call_room as room
print("modules from", os.path.dirname(mod.__file__), "|", os.path.dirname(room.__file__))
mod.build(cast=True); sc=bpy.context.scene
for n in ("word","shade_on","shade_off"):
    o=mod.st.LIGHTS[n]; print(n,o.lightgroup,round(o.data.energy),{k:(getattr(o.light_linking,k+"_collection").name,len(getattr(o.light_linking,k+"_collection").objects)) for k in("receiver","blocker")})
def cam(n):
    c=mod.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    k=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=c["focus"],fstop=c["fstop"]); k["stage_camera"]=n; return k
RES=(960,540); rng=np.random.default_rng(0)
def fake(n,box):
    x0,y0,x1,y1=box; yy,xx=np.mgrid[y0:y1,x0:x1]; base=.01*(1+.3*np.sin(xx/90.))*(1+.2*np.cos(yy/70.)); return np.repeat(base[...,None],3,2).astype(np.float32)*{"room":.05,"hall":.05,"window":.3,"down":.2}.get(n,.01)
groups=ly.groups(); print(len(groups),"groups:",*groups)
plain={n:fake(n,(0,0,*RES)).astype(np.float16) for n in groups if n not in("word","shade_on","shade_off")}; np.savez(T+"fake/call_room_wide.npz",**plain)
def stand_in(render,*args,keep=None,**kw):
    r=sc.render; seen={}
    def orig(path,*a,**k):
        r.resolution_x,r.resolution_y=a[1]; W,H=a[1]; seen.update(border=r.use_border,crop=r.use_crop_to_border)
        f=lambda v,n:int(np.float32(v)*n); w=f(r.border_max_x,W)-f(r.border_min_x,W); h=f(r.border_max_y,H)-f(r.border_min_y,H)
        w2=int(W*(np.float32(r.border_max_x)-np.float32(r.border_min_x))); h2=int(H*(np.float32(r.border_max_y)-np.float32(r.border_min_y)))
        print("  crop by corners",(f(r.border_min_x,W),H-f(r.border_max_y,H),w,h),"by size",(w2,h2),"visible letters",sum(not o.hide_render for p in mod.S["parts"].values() for o in p)); seen["wh"]=(w,h)
        subprocess.run(["ffmpeg","-loglevel","error","-y","-f","lavfi","-i",f"color=black:s={w}x{h}","-frames:v","1",path],check=True)
    run=render.__closure__ and [c.cell_contents for c in render.__closure__ if callable(c.cell_contents)]
    real=run[0]; fn=mod.cropped(orig,mod.pixels(tuple(args[1])),tuple(args[1])); fn(T+"fake/plate.png",*args,**kw)
    print("  after the crop: resolution",(r.resolution_x,r.resolution_y),"expected",seen["wh"],"border",r.use_border,"crop",r.use_crop_to_border,"during",seen["border"],seen["crop"],"png",mod.struct.unpack(">II",open(T+"fake/plate.png","rb").read(24)[16:24]))
    box=mod.pixels(tuple(args[1])); L={n:fake(n,box) for n in groups}; yy,xx=np.mgrid[box[1]:box[3],box[0]:box[2]]; let=((xx//30)%2==0)&(yy>60)&(yy<180)&(xx>40)&(xx<360)
    L["word"]=np.where(let[...,None],.8,0).astype(np.float32); L["shade_off"]=np.where(let[...,None],0,.05).astype(np.float32); L["shade_on"]=L["shade_off"]*np.where(((xx+8)//30%2==0)&(yy>66)&(yy<186)&(xx>32)&(xx<352),.0,1)[...,None]
    for n in ("room","hall"): L[n]=np.where(let[...,None],L[n]*5,L[n]*.98).astype(np.float32)
    return L
ly.render_layers=stand_in
for n in mod.CAMERAS:
    cam(n); p=T+f"fake/color_{n}.png"
    ly.develop({k:v for k,v in plain.items()},room.MIX["wide"][0],mod.EXPOSURE,T+"fake/color_wide.png",signal=room.MIX["wide"][1])
    sk.render(p,24,RES,exposure=mod.EXPOSURE,noise_threshold=.03)
    md=mod.frame_metadata(n,sc,(1920,1080)) if False else None
    print("boxes at 1920x1080:",[ (l["text"],l["box"]) for l in mod.frame_metadata(n,sc,RES)["lines"]])
    x=mod._read(T+"fake/color_wide.png"); y=mod._read(p); d=np.abs(x-y).max(2); ys,xs=np.nonzero(d); print("changed px inside",(d>0).sum(),"span x",xs.min(),xs.max(),"y",ys.min(),ys.max(),"region",mod.pixels(RES))
