"""void.py: a stand-in for relay_void's layers (no Blender): the approved plates turned back into light, with the new pigments, and the words' lights by hand.
   python3 void.py  -> v_<state>.png and graded, luma printed"""
import sys,math,subprocess,importlib,numpy as np
SP="$WORK"; R="/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0,SP+"/rvgr"); import dev
from inv import inv
from PIL import Image, ImageDraw, ImageChops, ImageFilter
import relay_void_mix as mx
RV=R+"/out/stages/relay_void/"; W,H=960,540; PH=dict(loc=(0,-1.23,.17),aim=(0,0,.19),lens=50); DUO=dict(loc=(0,-1.02,.135),aim=(0,0,.099),lens=50); LINE=dict(loc=(-1.365,-.663,.34),aim=(2.3,.35,-.1),lens=55)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); 
ALB=np.array((.044,.033,.155),np.float32)/.046         # the new floor over the old one's grey
def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def dist(cfg):
    """metres to the floor along each ray (inf above the horizon)"""
    loc=np.array(cfg["loc"]); aim=np.array(cfg["aim"]); f=cfg["lens"]/36*W; fw=(aim-loc)/np.linalg.norm(aim-loc); rt=np.cross(fw,(0,0,1)); rt/=np.linalg.norm(rt); up=np.cross(rt,fw)
    d=fw+(xx[...,None]+.5-W/2)/f*rt-(yy[...,None]+.5-H/2)/f*up; d/=np.linalg.norm(d,axis=-1,keepdims=True); t=np.where(d[...,2]<-1e-4,-loc[2]/np.minimum(d[...,2],-1e-4),1e3); return np.minimum(t,1e3).astype(np.float32)
def plain(name,cfg,ratio,parts,split=True,spec=.12):
    """ratio: old total gain; parts: boxes (x0,y0,x1,y1 in 1920 px, pigment, distance). Returns surface and haze layers"""
    L=inv(RV+name,(W,H))/ratio; lev=mx.horizon(cfg,(W,H)); t=dist(cfg); mist=np.clip(t/mx.MIST_M,0,1)[...,None]
    y0=int(lev*H)-6; row=np.minimum.accumulate(L[max(y0-30,0):y0].min(0)[None].repeat(H,0),0); haze=np.where(np.arange(H)[:,None]<y0,L,np.minimum(L,row)) if split else L*0
    haze=dev.ll.blur(haze.astype(np.float32),2.0) if split else haze; surf=np.maximum(L-haze,0)*(yy>y0-1) if split else L
    lay=(surf[...,None]*((1-spec)*ALB+spec)).astype(np.float32) if split else surf[...,None]*np.ones(3,np.float32); hz=np.repeat(haze[...,None],3,2).astype(np.float32); obj=np.zeros((H,W,1),np.float32)
    for x0,yo,x1,y1,pig,z in parts:
        b=smooth((xx-x0/2)/1+.5)*smooth((x1/2-xx)/1+.5)*smooth((yy-yo/2)/1+.5)*smooth((y1/2-yy)/1+.5); b=b[...,None]; lay=lay*(1-b); hz=hz*(1-b); mist=mist*(1-b)+b*z/mx.MIST_M; obj=obj+b*L[...,None]*np.array(pig,np.float32)
    return lay,hz,obj.astype(np.float32),mist,lev
def glow_layers(cfg,quad,z,normal,power=1.0):
    """display and spill: quad = the display's corners in the 1920 frame"""
    m=Image.new("L",(W*2,H*2),0); ImageDraw.Draw(m).polygon([(x,y) for x,y in quad],fill=255); m=np.asarray(m.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    return np.repeat(m[...,None]*.8,3,2)
# ---- the words
from unittest.mock import MagicMock
for _n in ('mathutils','house_exterior_sky'): sys.modules.setdefault(_n,MagicMock())
import house_exterior_word as word, words as _w
def P(p,cfg=PH):
    loc=np.array(cfg["loc"]); aim=np.array(cfg["aim"]); f=cfg["lens"]/36*W; fw=(aim-loc)/np.linalg.norm(aim-loc); rt=np.cross(fw,(0,0,1)); rt/=np.linalg.norm(rt); up=np.cross(rt,fw)
    d=np.asarray(p,float)-loc; z=d@fw; return (W/2+f*(d@rt)/z,H/2-f*(d@up)/z)
def patch(X,Z,x0,x1,D,n=(48,14)):
    """irradiance / (pi L) on an upright face at (X, Z) from a floor patch in front of it, x0..x1, reaching D metres out"""
    out=np.zeros_like(X); xs=np.linspace(x0,x1,n[0]*2+1)[1::2]; ys=np.linspace(.004,D,n[1]*2+1)[1::2]; dA=(x1-x0)/n[0]*(D-.004)/n[1]
    for a in xs:
        fx=1-((a-(x0+x1)/2)/((x1-x0)/2))**2
        for b in ys:
            r2=(X-a)**2+b*b+Z*Z+1e-5; out+=2*fx*b*np.maximum(Z,0.0008)/r2**2*dA/math.pi
    return out
def words(left,C,S=3):
    """layers of the letters: faces, sides, their mirror image; C = dict(size,y,gap,toe,depth)"""
    h=C["size"]; dep=C["depth"]*h; face=Image.new("1",(W*S,H*S),0); side=Image.new("1",(W*S,H*S),0); top=Image.new("1",(W*S,H*S),0)
    for text,sg in ((left,-1),("PM",1)):
        L,w=word.layout(text); w*=h; a=math.radians(C["toe"])*(-sg); ca,sa=math.cos(a),math.sin(a); cx=sg*(C["gap"]/2+w/2*ca); cy=C["y"]-math.sin(math.radians(C["toe"]))*w/2
        for c,x in L:
            def m(dy):
                r=None
                for cc in word.GLYPHS[c][1]:
                    pts=[]
                    for q in cc:
                        t=(x+q[0])*h-w/2; p=P((cx+ca*t-sa*dy,cy+sa*t+ca*dy,q[1]*h)); pts.append((p[0]*S,p[1]*S))
                    t=Image.new("1",(W*S,H*S),0); ImageDraw.Draw(t).polygon(pts,fill=1); r=t if r is None else ImageChops.logical_xor(r,t)
                return r
            for k in range(8,0,-1): side=ImageChops.logical_or(side,m((k/8-.5)*dep))
            face=ImageChops.logical_or(face,m(-dep/2))
    f=np.asarray(face.convert("L").resize((W,H),Image.LANCZOS)).astype(np.float32)/255; s=np.clip(np.asarray(side.convert("L").resize((W,H),Image.LANCZOS)).astype(np.float32)/255-f,0,1); f=np.clip(f,0,1)
    d=C["y"]-dep/2-PH["loc"][1]; fpx=PH["lens"]/36*W; X=(xx+.5-W/2)*d/fpx; hz=mx.horizon(PH,(W,H))*H; Z=np.maximum(PH["loc"][2]-(yy+.5-hz)*d/fpx,0); alb=.68
    fp=patch(X,Z,*C["pool"]); fg=patch(X,Z,*C["glow"])
    foot=hz+PH["loc"][2]*fpx/d
    lay={"w_pool":f*fp*C["Lp"]*alb+s*.25,"w_glow":f*fg*C["Lg"]*alb+s*np.exp(-(X/.10)**2)*.5,"w_face":f*1.0+s*.35,"w_rim":s*1.0+f*.06}
    def mirror(a):
        yy2=np.clip(2*foot-np.arange(H),0,H-1).astype(int); r=a[yy2]*(np.arange(H)[:,None]>foot); q=dev.ll.blur(r.astype(np.float32),4.0)
        for k in (9,17): q=.6*q+.4*np.roll(q,k,0)
        return q*.30
    out={n:np.repeat((a+mirror(a)*(1-f)*(1-s))[...,None],3,2).astype(np.float32) for n,a in lay.items()}
    ys,xs=np.nonzero((f+s)>.5); box=np.array((xs.min()/W,ys.min()/H,(xs.max()+1)/W,(ys.max()+1)/H),np.float32); return out,(f+s)[...,None],f,box
def run(L,frame,state,wd,lev,out):
    p=f"{SP}/rvgr/{out}.png"; mx.develop(L,frame,state,wd,p,-1.5,lev); gr=p.replace(".png","_graded.png"); subprocess.run(["ffmpeg","-loglevel","error","-y","-i",p,"-vf",dev.GRADE,gr],check=True)
    a=np.asarray(Image.open(gr).convert("RGB")).astype(float); l=a@[.2126,.7152,.0722]; print("   %s GRADED mean %.1f p90 %.0f p99 %.0f"%(out,l.mean(),np.percentile(l,90),np.percentile(l,99))); return a,l
C=dict(size=.0765,y=.20,gap=.120,toe=8.0,depth=.42,pool=(-.38,.28,.15),glow=(-.11,.11,.15),Lp=2.8,Lg=2.8)
def phone_one():
    lay,hz,obj,mist,lev=plain("final_phone_one_off.png",PH,1.6,[(908,618,932,964,(.74,.185,.165),1.2),(932,618,1010,964,(.10,.10,.16),1.2)])
    disp=glow_layers(PH,[(937,634),(1001,630),(1001,944),(937,952)],1.2,None)
    sp=np.exp(-(((xx-560)/110)**2))*np.exp(-(((yy-482)/16)**2))*.75+np.exp(-(((xx-520)/60)**2)-(((yy-400)/90)**2))*.03
    return dict(pool=lay,haze=hz,rim=obj*1.6,display=disp,spill=np.repeat(sp[...,None],3,2).astype(np.float32),mist=mist),lev
def phones():
    a,b=(494,400,690,796),(1228,400,1424,796); e=9; p=[]
    lay,hz,obj,mist,lev=plain("final_phones_00.png",DUO,1.15,[(*a,(.15,.15,.2),1.0),(*b,(.15,.15,.2),1.0)])
    L=inv(RV+"final_phones_00.png",(W,H)); rl,rr=[np.zeros((H,W,3),np.float32) for _ in "ab"]
    for q,o,pig in ((a,rl,(.74,.185,.165)),(b,rr,(.03,.105,.56))):
        bx=lambda k: smooth((xx-q[0]/2-k)+.5)*smooth((q[2]/2-k-xx)+.5)*smooth((yy-q[1]/2-k)+.5)*smooth((q[3]/2-k-yy)+.5)
        o+=((bx(0)-bx(3))[...,None]*np.array(pig,np.float32)*1.3).astype(np.float32)
    disp=glow_layers(DUO,[(1242,414),(1410,414),(1410,782),(1242,782)],1.0,None); sp=np.exp(-(((xx-663)/170)**2))*np.exp(-(np.maximum(yy-398,0)/45)**2)*(yy>396)*1.0
    return dict(column=lay,haze=hz,rim_l=rl,rim_r=rr,face=obj,display=disp,spill=np.repeat(sp[...,None],3,2).astype(np.float32),mist=mist),lev
if __name__=="__main__":
    which=sys.argv[1:] or ["on","off","onw","offw"]
    if "p0" in which or "p1" in which:
        L,lev=phones(); run(L,"phones","00",None,lev,"v_p0"); run(L,"phones","01",None,lev,"v_p1")
    L,lev=phone_one()
    if "on" in which: run(L,"phone_one","on",None,lev,"v_on")
    if "off" in which: run(L,"phone_one","off",None,lev,"v_off")
    for k,t in (("on","9:44"),("off","10:37")):
        if k+"w" in which:
            w,m,f,box=words(t,C); wl={n:a*(1-m)+m*np.array((.02,.02,.03),np.float32) if n=="pool" else a*(1-m*.85) if n=="haze" else a*(1-m) for n,a in L.items() if n!="mist"}; wl["mist"]=L["mist"]*(1-m)+m*1.4/mx.MIST_M; wl.update(w); wl["_letters"]=box; wl["_phone"]=np.array((908/1920,618/1080,1010/1920,964/1080),np.float32)
            a,l=run(mx.stand(L,wl),"phone_one",k,k,lev,"v_"+k+"w"); y0,y1=box[1]*H,box[3]*H; r=[l[(f>.97)&(yy>y0+(y1-y0)*q)&(yy<y0+(y1-y0)*(q+.34))].mean() for q in (0,.33,.66)]; c=[a[(f>.97)&(yy>y0+(y1-y0)*q)&(yy<y0+(y1-y0)*(q+.34))].mean(0).astype(int).tolist() for q in (0,.33,.66)]
            print("   letters box px",[round(float(v)*s) for v,s in zip(box,(1920,1080,1920,1080))],"width %.1f%%"%(100*(box[2]-box[0])),"faces top/mid/foot luma",[round(v) for v in r],c,"all",round(float(l[f>.97].mean())))
