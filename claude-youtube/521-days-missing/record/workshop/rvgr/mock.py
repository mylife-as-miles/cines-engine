"""numpy stand-in for girl_room_v2.view: the pane as wide_dusk sees it"""
import sys, os, subprocess, numpy as np
SP=os.path.dirname(os.path.abspath(__file__)); sys.argv=[sys.argv[0]]+sys.argv[1:]; sys.path.insert(0,SP)
import dev
from PIL import Image
W,H=780,360
x=np.linspace(-10,12,W)[None,:].repeat(H,0); z=np.linspace(6.6,-1.6,H)[:,None].repeat(W,1)
def noise(u,seed,oct=2):
    r=np.random.default_rng(int(seed*10)); o=0;a=1;t=0
    for k in range(oct):
        g=r.random(400); v=u*2**k+100; i=np.floor(v).astype(int); f=v-i; f=f*f*(3-2*f); o=o+a*(g[i%400]*(1-f)+g[(i+1)%400]*f); t+=a; a*=.5
    return .5+(o/t-.5)*.75
mr=lambda v,a,b,c,d: c+(d-c)*np.clip((v-a)/(b-a),0,1)
mix=lambda t,a,b: np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]
def view(low,mid,high,far,near,trees,mist,ground):
    A=lambda s,seed,d=2: noise(x*s,seed,d)
    def layer(col,crest,soft,top,foot,depth):
        d=crest-z; return col*(1-mr(d,-soft,soft,0,1)[...,None])+mix(mr(d,0,depth,0,1),top,foot)*mr(d,-soft,soft,0,1)[...,None]
    c=mix(mr(z,2.9,6,0,1),low,mid); c=c*(1-mr(z,5,12,0,1)[...,None])+np.array(high)*mr(z,5,12,0,1)[...,None]
    air=.55*np.array(far)+.45*np.array(low); c=layer(c,2.45+2.4*A(.055,3),.10,far,air,2.2)
    air=.65*np.array(near)+.35*np.array(far); c=layer(c,1.85+1.8*A(.09,11),.12,near,air,1.6)
    c=layer(c,1.05+1.5*A(.22,21,1)+.75*A(1.1,31),.16,trees,.85*np.array(trees)+.15*np.array(mist),1.2)
    return layer(c,1.25+.35*A(.12,41,1),.35,mist,ground,2.6)
P=dict(dusk=dict(low=(0.40,0.49,0.62),mid=(0.19,0.28,0.44),high=(0.055,0.095,0.20),far=(0.115,0.16,0.245),near=(0.062,0.088,0.135),trees=(0.020,0.028,0.040),mist=(0.075,0.098,0.135),ground=(0.026,0.034,0.044)),
 dawn=dict(low=(0.90,0.95,1.00),mid=(0.58,0.69,0.84),high=(0.26,0.38,0.57),far=(0.40,0.49,0.61),near=(0.23,0.29,0.37),trees=(0.075,0.095,0.115),mist=(0.42,0.48,0.55),ground=(0.11,0.135,0.15)))
out=[]
for n,g in (("dusk",1.0),("dusk",1.6),("dawn",1.4)):
    d=dev.view((view(**P[n])*g).astype(np.float32),-1.5); f=f"{SP}/m.png"; Image.fromarray((np.clip(d,0,1)*255).astype(np.uint8)).save(f)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",f,"-vf",dev.GRADE.replace("vignette=angle=PI/4.4,",""),f"{SP}/mg.png"],check=True); out.append(np.asarray(Image.open(f"{SP}/mg.png").convert("RGB")))
Image.fromarray(np.concatenate(out,0)).save("/tmp/claude-0/z.png")
