import numpy as np, cv2, shutil, os, sys, subprocess, re
R="/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/gamer_room/"
src=R+"final_parent_call.png"; keep=R+"final_parent_call_uncleaned.png"
if not os.path.exists(keep): shutil.copy2(src,keep)
im=cv2.imread(keep,cv2.IMREAD_UNCHANGED); print(im.dtype,im.shape)
mx=65535. if im.dtype==np.uint16 else 255.
x0,x1,y0,y1=640,770,925,1080
A=im[y0:y1,x0:x1,:3].astype(np.float64)/mx           # BGR
B,G,Rr=A[...,0],A[...,1],A[...,2]
yy,xx=np.mgrid[y0:y1,x0:x1]
left=np.interp(yy,[925,1000,1080],[668,656,642])+6    # inside the cloth's left edge
cloth=(xx>left)&(xx<764)
w0=Rr-B                                               # amber excess
cold=cloth&(w0<-0.012)
print("cold px",cold.sum(),"median w cold",np.median(w0[cold]),"max w",w0[cloth].max())
pr=np.polyfit(B[cold],Rr[cold],1); pg=np.polyfit(B[cold],G[cold],1); print("fit",pr,pg)
w=np.clip(Rr-np.polyval(pr,B),0,None)*cloth
# smooth cold brightness carried in from the clean cloth round the patch (normalised blur, wide)
clean=(cloth&(cv2.dilate((w>0.035).astype(np.uint8),np.ones((5,5)))==0)).astype(np.float64)
def nb(v,m,s): return cv2.GaussianBlur(v*m,(0,0),s)/np.maximum(cv2.GaussianBlur(m,(0,0),s),1e-6)
low=nb(B,clean,16)
# how much blue the amber lifted, as a smooth curve of the excess
sel=cloth&(w>0.03); k=np.polyfit(w[sel],(B-low)[sel],2); f=lambda v:np.clip(np.polyval(k,v)-k[2],0,None); print("k",k)
B1=B-f(w)
cl=cloth.astype(float)
B1l=nb(B1,cl,5); tl=nb(low,cl,5)
m=np.clip(cv2.GaussianBlur((cv2.dilate((w>0.02).astype(np.uint8),np.ones((7,7)))).astype(float),(0,0),3.0),0,1)*cl
det=np.clip(B1/np.maximum(B1l,1e-4),0.8,1.2)
Bn=tl*det
new=np.stack([Bn,np.polyval(pg,Bn),np.polyval(pr,Bn)],-1)
out=A*(1-m[...,None])+new*m[...,None]
res=im.copy(); res[y0:y1,x0:x1,:3]=np.clip(out*mx+0.5,0,mx).astype(im.dtype)
cv2.imwrite(src,res)
sys.path.insert(0,"")
t=open("/home/user/cines-engine/claude-youtube/521-days-missing/scenes/shoot.py").read()
i=t.index("GRADE = ("); j=t.index(")\n",t.index("noise",i)); ns={}; exec(t[i:j+1],ns)
g=src.replace(".png","_graded.png"); subprocess.run(["ffmpeg","-loglevel","error","-y","-i",src,"-vf",ns["GRADE"],g],check=True)
a=cv2.imread(src)[820:1080,580:980]; b=cv2.imread(g)[820:1080,580:980]
cv2.imwrite("z.png",cv2.resize(np.vstack([a,b]),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
d=np.abs(res.astype(int)-im.astype(int)).max(-1); q=np.argwhere(d>0); print("changed box y,x",q.min(0),q.max(0))
