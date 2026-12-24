"""The printed land, from above and as string_low sees it (paint only). argv: nx tag"""
import sys,time,math; sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages'); sys.dont_write_bytecode=True
import numpy as np, map_table_print as mp
from PIL import Image, ImageDraw
nx=int(sys.argv[1]); tag=sys.argv[2]; T='$WORK/tables/'
pins={"utah":((.62-.5)*1.2,(.5-.62)*.8),"oregon":((.18-.5)*1.2,(.5-.30)*.8)}
t=time.time(); A,B=mp.fields(1.2,.8,pins,nx=nx); print('fields %.0f s'%(time.time()-t))
el,hs,rv,lk=[A[...,i] for i in range(4)]; R=mp.RAMP
c=np.stack([np.interp(el,[p for p,_ in R],[q[k] for _,q in R]) for k in range(3)],-1)
wd=np.kron(B[...,2],np.ones((2,2)))[:el.shape[0],:el.shape[1]]; tr=np.clip((wd-.5)/.16,0,1)*np.interp(el,[.42,.62],[1,.15])*.42
c=c*(1-tr[...,None])+np.array([.05,.17,.07])*tr[...,None]
c=c*np.interp(hs,[0,.5,1],[.30,1,1.5])[...,None]
bd=np.kron(B[...,0],np.ones((2,2)))[:el.shape[0],:el.shape[1]]; k=np.interp(bd,[.5,1.7],[.42,0])[...,None]; c=c*(1-k)+c*np.array([1.1,.42,.72])*k
riv=np.clip(1-rv/.10,0,1)[...,None]*.96; c=c*(1-riv)+np.array([.022,.175,.56])*riv
lw=np.clip(-lk/.08+.4,0,1)[...,None]; d=np.clip(-lk,0,9)/9
lc=np.stack([np.interp(d,[0,.18,.55,1],v) for v in ((.15,.075,.03,.018),(.48,.34,.20,.12),(.78,.74,.62,.48))],-1); c=c*(1-lw)+lc*lw
def srgb(c): return (np.clip(np.where(c<=.0031308,12.92*c,1.055*np.clip(c,1e-6,None)**(1/2.4)-.055),0,1)*255).astype('uint8')
top=Image.fromarray(srgb(c)[::-1]); top=top.resize((1200,800),Image.LANCZOS); dr=ImageDraw.Draw(top)
P=[]
for n,(x,y) in pins.items(): px,py=(x/1.2+.5)*1200,(.5-y/.8)*800; P.append((px,py)); dr.ellipse((px-4,py-4,px+4,py+4),outline=(255,255,255),width=2)
dr.line(P,fill=(220,40,40),width=1); top.save(T+f'mv_{tag}_top.png')
# string_low
TOP=float(sys.argv[3]); PT=TOP+.010+.00004+.00012; loc=np.array((.2672,-.35469,.82516)); aim=np.array((-.42457,.36206,.73717)); lens=60.
f=aim-loc; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); W,H=960,540
i,j=np.meshgrid(np.arange(W)+.5,np.arange(H)+.5); s=36/lens; D=f+((i/W-.5)*s)[...,None]*r+((.5-j/H)*s*9/16)[...,None]*u
tt=(PT-loc[2])/np.where(D[...,2]<-1e-6,D[...,2],np.nan); X=loc[0]+tt*D[...,0]+.05; Y=loc[1]+tt*D[...,1]; a=math.radians(-3.5); lx=math.cos(a)*X+math.sin(a)*Y; ly=-math.sin(a)*X+math.cos(a)*Y
ok=(np.abs(lx)<.6)&(np.abs(ly)<.4); ny=el.shape[0]; ix=np.clip(((np.nan_to_num(lx)/1.2+.5)*nx).astype(int),0,nx-1); iy=np.clip(((np.nan_to_num(ly)/.8+.5)*ny).astype(int),0,ny-1)
v=np.where(ok[...,None],c[iy,ix],np.array((.02,.03,.06))); im=Image.fromarray(srgb(v)); dr=ImageDraw.Draw(im)
def proj(lx,ly,z):
    c_,s_=math.cos(a),math.sin(a); p=np.array((-.05+c_*lx-s_*ly,s_*lx+c_*ly,PT+z))-loc; zc=p@f; return (W/2+p@r/zc*W/s, H/2-p@u/zc*W/s)
for n,(x,y) in pins.items():
    q,hq=proj(x,y,0),proj(x,y,.0155); dr.line((q,hq),fill=(250,210,90),width=2); rr=9 if n=='oregon' else 22; dr.ellipse((hq[0]-rr,hq[1]-rr,hq[0]+rr,hq[1]+rr),outline=(250,210,90),width=2)
dr.line((proj(*pins['utah'],.006),proj(*pins['oregon'],.006)),fill=(230,60,60),width=2); im.save(T+f'mv_{tag}_low.png')
px=((pins['utah'][0]/1.2+.5)*nx,(pins['utah'][1]/.8+.5)*ny); print('lake distance at the pin (mm, negative = water): %.1f; river %.1f'%(lk[int(px[1]),int(px[0])],rv[int(px[1]),int(px[0])])); y0,x0=int(px[1]),int(px[0]); mm=1200/nx
for rad in (5,10,20,30,40):
    k=int(rad/mm); w=lk[y0-k:y0+k,x0-k:x0+k]<0; print(' water within +-%d mm: %.1f %%'%(rad,100*w.mean()))
