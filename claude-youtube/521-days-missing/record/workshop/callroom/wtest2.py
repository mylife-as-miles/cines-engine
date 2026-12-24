"""The word stage without a render. Built as shoot.py builds it; the light layers are a stand-in made by casting rays through
the stage's own geometry and camera; everything after them is the stage's own code, on the finished color_wide.png."""
import sys, os, subprocess, math, re, time
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; T="$WORK/callroom/"
W_DIR=os.environ.get("STAGE_DIR",T+"dev"); sys.path[:0]=[W_DIR,R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, numpy as np, setkit as sk
from mathutils import Vector
sk.reset(); os.environ.pop("LAYERS_DIR",None); os.makedirs(T+"fake",exist_ok=True)
import call_room_words as mod, call_room_layers as ly, call_room as room, call_room_set as st
GRADE=eval("("+re.search(r"^GRADE = \((.*?)\)\n",open(R+"scenes/shoot.py").read(),re.S|re.M).group(1)+")")
print("stage from",os.path.dirname(mod.__file__),"room from",os.path.dirname(room.__file__))
mod.build(cast=True); sc=bpy.context.scene; mod.PLAIN=R+"out/stages/call_room/color_wide.png"
for n in ("word","shade_on","shade_off"):
    o=mod.st.LIGHTS[n]; print(" ",n,o.lightgroup,o.data.energy,{k:[len(getattr(o.light_linking,k+"_collection").objects),{c.light_linking.link_state for c in getattr(o.light_linking,k+"_collection").collection_objects}] for k in("receiver","blocker")})
def cam(n):
    c=mod.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    k=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=c["focus"],fstop=c["fstop"]); k["stage_camera"]=n; return k
names=ly.groups(); print(" ",len(names),"light groups"); state={}
xs=np.linspace(0,1,2048)**3*8; CURVE=ly.view(np.repeat(xs[None,:,None],3,2).astype(np.float32).repeat(4,0),room.EXPOSURE)[0]
lamp=Vector(mod.LAMP_AT); aim=(Vector(mod.LAMP_AIM)-lamp).normalized(); real=ly.render_layers
def stand_in(render,*args,keep=None,**kw):
    r=sc.render; res=tuple(args[1]); seen={}
    def orig(path,*a,**k):
        r.resolution_x,r.resolution_y=a[1]; W,H=a[1]; f=lambda v,n:int(np.float32(v)*n)
        w,h=f(r.border_max_x,W)-f(r.border_min_x,W),f(r.border_max_y,H)-f(r.border_min_y,H); w2,h2=int(W*(np.float32(r.border_max_x)-np.float32(r.border_min_x))),int(H*(np.float32(r.border_max_y)-np.float32(r.border_min_y)))
        seen.update(wh=(w,h),by_size=(w2,h2),at=(f(r.border_min_x,W),H-f(r.border_max_y,H)),on=(r.use_border,r.use_crop_to_border)); mod.write(path,np.zeros((h,w,3)))
    x0,y0,x1,y1=box=mod.pixels(res); D=2 if res[0]>1000 else 1       # one ray for D x D pixels
    mod.cropped(orig,box,res)(T+"fake/plate.png",*args,**kw)
    assert (r.resolution_x,r.resolution_y)==seen["wh"]==seen["by_size"]==(x1-x0,y1-y0) and seen["at"]==(x0,y0) and seen["on"]==(True,True) and not r.use_border,seen
    r.resolution_x,r.resolution_y=res; dg=bpy.context.evaluated_depsgraph_get(); c=sc.camera; M=c.matrix_world; fr=c.data.view_frame(scene=sc); tr,br,bl,tl=fr; o=M.translation
    lit=sorted(x.name for p in mod.S["parts"].values() for x in p if not x.hide_render); state.setdefault(keep,(len(lit),lit[0] if lit else "")); h,w=y1-y0,x1-x0
    P=mod.plain_picture(res)[y0:y1,x0:x1]/255.; base=np.stack([np.interp(P[...,i],CURVE[:,i],xs) for i in range(3)],-1).astype(np.float32)
    L={n:np.zeros((h,w,3),np.float32) for n in names}; who=np.zeros((h,w),np.int8); t=time.time()
    for y in range(0,h,D):
        for x in range(0,w,D):
            d=M.to_3x3()@(tl+(tr-tl)*((x0+x+D/2)/res[0])+(bl-tl)*((y0+y+D/2)/res[1])); ok,p,n,_,ob,_=sc.ray_cast(dg,o,d)
            if not ok: continue
            k=ob.name; i=np.s_[y:y+D,x:x+D]; v=lamp-p; r2=v.length_squared; v.normalize(); e=max(n.dot(v),0)*max(-v.dot(aim),0)/r2
            if k in LET:
                who[i]=2; g=np.array(mod.CREAM)
                if e and not sc.ray_cast(dg,p+n*2e-3,v,distance=.25)[0]: L["word"][i]=g*np.array(mod.LAMP_COLOUR)*e*mod.LAMP_W/9.87*.785
                L["room"][i]=g*np.array((1,.82,.62))*AMB*(.55+.45*max(n.x,0))
            elif k=="wall_left":
                who[i]=1; hit,_,_,_,b,_=sc.ray_cast(dg,p+n*2e-3,v,distance=.5); L["shade_off"][i]=e; L["shade_on"][i]=0 if hit and b.name in LET else e; L["room"][i]=base[i]/ROOM
            else: who[i]=3; L["room"][i]=base[i]/ROOM
    WHO[keep]=who; print("  %-28s %dx%d rays in %.0f s: wall %d letters %d other %d px"%(keep,w,h,time.time()-t,(who==1).sum(),(who==2).sum(),(who==3).sum()),flush=True); return L
LET={o.name for p in mod.S["parts"].values() for o in p}; WHO={}; ROOM=float(np.max(room.MIX["wide"][0]["room"])); AMB=.0105
ly.render_layers=stand_in; keep={"wall_left","ceiling","ceiling_grid","wall_win_l","wall_win_low","wall_win_high"}|LET
for o in sc.objects:
    if o.type!="CAMERA" and o.name not in keep and o.get("call_room_cast")!="agent_b": o.hide_viewport=True     # the rays walk every visible object; the haze is one
for n,res in ((("wide_word1",(960,540)),) if "--quick" in sys.argv else (("wide_word1",(1920,1080)),("wide_word2",(1920,1080)),("wide_word1",(960,540)))):
    cam(n); p=T+f"fake/{'color' if res[0]==1920 else 'c4'}_{n}.png"; sk.render(p,24,res,exposure=mod.EXPOSURE,noise_threshold=.03)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",p,"-vf",GRADE,p.replace(".png","_graded.png")],check=True)
    md=mod.frame_metadata(n,sc,res); who=WHO[f"call_room_words_{n}"]; x0,y0,x1,y1=mod.pixels(res); m=mod.S["mask"][y0:y1,x0:x1]; ys,xs_=np.nonzero(who==2)
    print(n,res,"boxes",[(l["text"],l["box"]) for l in md["lines"]],"region",md["region"],"| letters by rays x %d..%d y %d..%d"%(xs_.min()+x0,xs_.max()+x0,ys.min()+y0,ys.max()+y0),"| other things inside the reach:",int((m&(who==3)).sum()),"px")
    from bpy_extras.object_utils import world_to_camera_view as wc
    hh=[]
    for o in mod.S["parts"][n]:
        b=[o.matrix_world@Vector(v) for v in o.bound_box]; X=max(v.x for v in b); fr=[v for v in b if abs(v.x-X)<1e-4]; ys2=sorted({round(v.y,4) for v in fr}); e=[[(1-wc(sc,sc.camera,v).y)*1080 for v in fr if abs(v.y-yv)<2e-4] for yv in ys2]; hh.append((o.name[len(n)+1:],[round(max(t)-min(t)) for t in e]))
    print("  heights at 1080 (left, right edge of each front face):",hh)
    G=mod.read(p.replace(".png","_graded.png"))[y0:y1,x0:x1]@np.array([.2126,.7152,.0722]); print("  letters graded luma",np.percentile(G[who==2],[5,50,95]).round())
print(state)
# is the room in the state that call_room's own hook gives its wide camera?
mine={o.name:o.hide_render for o in sc.objects if o.name not in LET}; ly.render_layers=lambda *a,**k:{n:np.zeros((54,96,3),np.float32) for n in names}
room.install_hook(); cam("wide_word1")["stage_camera"]="wide"; sk.render(T+"fake/x.png",24,(96,54),exposure=mod.EXPOSURE); print("objects shown differently from call_room's wide:",[o.name for o in sc.objects if o.name in mine and o.hide_render!=mine[o.name]])
