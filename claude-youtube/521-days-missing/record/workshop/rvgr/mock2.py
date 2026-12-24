import sys, os, re, ast, subprocess, numpy as np
SP=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SP)
import dev
from PIL import Image
src=open("/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/girl_room_v2.py").read()
P={n:eval("dict("+re.search(r'view\("%s", (.*?)\)\n    (?:view|veneer)'%n,src,re.S).group(1)+")") for n in ("dusk","dawn")}
W,H=760,330
def n2(u,v,seed,det,r=.55):
    g=np.random.default_rng(int(seed)).random((256,256)); o=0;a=1;t=0
    for k in range(int(np.ceil(det))+1):
        w=min(1,det-k+1) if k else 1
        x=u*2**k+90;y=v*2**k+90;i=np.floor(x).astype(int);j=np.floor(y).astype(int);f=x-i;h=y-j;f=f*f*(3-2*f);h=h*h*(3-2*h)
        q=lambda a_,b_:g[a_%256,b_%256]
        o=o+a*w*((q(i,j)*(1-f)+q(i+1,j)*f)*(1-h)+(q(i,j+1)*(1-f)+q(i+1,j+1)*f)*h);t+=a*w;a*=r
    return .5+(o/t-.5)*.8
mr=lambda v,a,b,c,d:c+(d-c)*np.clip((v-a)/(b-a),0,1)
mix=lambda t,a,b:np.asarray(a)*(1-np.asarray(t)[...,None])+np.asarray(b)*np.asarray(t)[...,None]
def view(z0,z1,sky,cloud,far,near,trees,mist,ground,shrubs):
    x=np.linspace(-10,13,W)[None,:].repeat(H,0); z=np.linspace(z1,z0,H)[:,None].repeat(W,1)
    F=lambda sx,sz,s,d=2.: n2(x*sx,z*sz,s,d)
    def layer(c,crest,soft,top,foot,depth):
        d=crest-z; return mix(mr(d,-soft,soft,0,1),c,mix(mr(d,0,depth,0,1),top,foot))
    bl=lambda a,b,t:tuple((1-t)*p+t*q for p,q in zip(a,b))
    c=mix(mr(z,2.6,4.6,0,1),sky[0],sky[1])
    for (a,b),k in zip(((4.2,6.6),(6.2,9.2),(8.8,14)),sky[2:]): c=mix(mr(z,a,b,0,1),c,k)
    cl=np.maximum(mr(F(.05,.62,5,4),.5,.68,0,.8),mr(F(.16,1.7,9,3),.54,.72,0,.45))*mr(z,3.4,5.6,.25,1)
    c=mix(cl,c,mix(mr(z,4,11,0,1),cloud,bl(cloud,sky[3],.6)))
    c=layer(c,2+3.2*F(.1,0,3,2.5),.1,far,bl(far,sky[0],.42),2.2)
    c=layer(c,1.85+1.8*F(.09,0,11),.12,near,bl(near,far,.4),1.6)
    c=layer(c,1.05+1.5*F(.22,0,21,1)+.75*F(1.1,0,31,1.5),.22,trees,bl(trees,mist,.2),1.2)
    c=layer(c,1.25+.35*F(.12,0,41,1),.35,mist,ground,2)
    return layer(c,-2.7+3*F(.17,0,51,1)+.8*F(.62,0,61,1),.5,shrubs,bl(shrubs,(0,0,0),.45),2.4)
out=[]
for n,a,b,g in (("dusk",-.4,10,1.5),("dusk",-.4,10,2.6),("dawn",-1.1,8.1,2.0),("dawn",-.4,10,3.0)):
    d=dev.view((dev.ll.blur(view(a,b,**P[n]).astype(np.float32),4)*g).astype(np.float32),-1.5)
    Image.fromarray((np.clip(d,0,1)*255).astype(np.uint8)).save(SP+"/m.png")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",SP+"/m.png","-vf",dev.GRADE.replace("vignette=angle=PI/5.6,",""),SP+"/mg.png"],check=True)
    out.append(np.asarray(Image.open(SP+"/mg.png").convert("RGB")))
Image.fromarray(np.concatenate([np.concatenate(out[:2],1),np.concatenate(out[2:],1)],0)).save(SP+"/mock2.png")
