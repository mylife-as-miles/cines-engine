import sys,subprocess,numpy as np
SP="$WORK/rvgr"; sys.path.insert(0,SP)
import dev; from PIL import Image
C=dict(CORAL=(0.70,0.155,0.125),TEAL=(0.025,0.250,0.255),YELLOW=(0.80,0.520,0.095),WHITE=(0.80,0.755,0.66),BLUE=(0.120,0.265,0.560),ROSE=(0.66,0.270,0.310)); C={k:np.array(v) for k,v in C.items()}
box=.205; H,W=700,650
u=np.linspace(-1,1,W)[None].repeat(H,0); v=np.linspace(2.15,0,H)[:,None].repeat(W,1)
gu,gv=(u+10*box)/box,v/box; iu,iv=np.floor(gu),np.floor(gv); fu,fv=gu-iu,gv-iv
rng=np.random.default_rng(3).random((40,40,3)); r=rng[iu.astype(int)%40,iv.astype(int)%40]; ra,rb,rc=r[...,0],r[...,1],r[...,2]
pale=((iu+iv)%2)<.5
walk=np.mod((2*iu+3*iv)*.1234+.14*ra,1)
pick=lambda t,n:np.array([C[k] for k in n])[np.minimum((t*len(n)).astype(int),len(n)-1)]
strong=pick(walk,"CORAL TEAL YELLOW BLUE ROSE TEAL CORAL YELLOW".split()); ink=pick(np.mod(walk+.41,1),"CORAL BLUE TEAL ROSE YELLOW CORAL TEAL BLUE".split())
base=np.where(pale[...,None],C["WHITE"],strong); mark=np.where(pale[...,None],ink,C["WHITE"]*.96)
mr=lambda v,a,b,c,d:c+(d-c)*np.clip((v-a)/(b-a),0,1)
st=lambda c,p,s:mr(abs(np.mod(c/p,1)-.5),s/2-.03,s/2+.03,1,0)
su,sv=st(u,.0205,.38),st(v,.0205,.38); g=(st(u,.041,.5)+st(v,.041,.5))/2
pu=np.mod(u/.0293,1)-.5; pv=np.mod(v/.0293+.5*np.floor(u/.0293),1)-.5; dots=mr(np.hypot(pu,pv),.2,.26,1,0)
w=lambda lo,hi,m,a:((rb>lo)&(rb<hi))*m*a
p=np.maximum.reduce([w(.28,.46,su,.85),w(.46,.6,sv,.85),w(.6,.82,dots,.9),w(.82,1.01,g,.8)])[...,None]
col=base*(1-p)+mark*p
d=np.maximum(abs(fu-.5),abs(fv-.5)); s=mr(d,.484,.497,0,.55)[...,None]; col=col*(1-s)+col*np.array((.36,.33,.36))*s
for k,(t) in enumerate((1.6,)):
    im=dev.view((col*t).astype(np.float32),-1.5); Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(SP+"/q.png")
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",SP+"/q.png","-vf",dev.GRADE.replace("vignette=angle=PI/5.6,",""),SP+"/qg.png"],check=True)
