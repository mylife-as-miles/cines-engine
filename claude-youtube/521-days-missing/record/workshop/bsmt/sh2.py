from shade import *
import shade
cold=(.62,.78,1.)
def splat(lights,cam,crop,name,zoom=3,expo=-.75):
    E=sum(point(*l) for l in lights)+np.array([.010,.0125,.016])*1.2; rad=E*A*2**expo
    q=cam.p(P)*[960*zoom,540*zoom]; z=(P-cam.C)@cam.f; x0,y0,x1,y1=[int(v*zoom) for v in crop]; W,H=x1-x0,y1-y0; bi=np.einsum("ij,ij->i",N,cam.C-P)<0; keep=~bi|(T==1)
    im=np.tile(np.array([.030,.040,.052]),(W*H,1)); o=np.argsort(-z[keep]); X=q[keep][o]; R=rad[keep][o]; KK=[];RR=[];OO=[]
    for dx in range(3):
        for dy in range(3):
            i=X[:,0].astype(int)-x0+dx; j=X[:,1].astype(int)-y0+dy; g=(i>=0)&(j>=0)&(i<W)&(j<H); KK.append((j*W+i)[g]); RR.append(R[g]); OO.append(np.nonzero(g)[0])
    K=np.concatenate(KK);R=np.concatenate(RR);O=np.argsort(np.concatenate(OO),kind="stable"); im[K[O]]=R[O]
    v=np.clip(im.reshape(H,W,3),1e-6,None); lum=(v@[.21,.72,.07])[:,:,None]; v=v+np.clip(lum-.15,0,None)*.25
    Image.fromarray((np.clip(1.02*(v/(v+.16))**.82,0,1)*235).astype(np.uint8)).save(S+name)
glow=((-1.45,-2.0,1.96),210*3,cold); rim=((-2.3,-1.3,2.2),330,cold); left=((2.3,-1.3,2.1),110,cold); fill=((2.0,2.8,2.3),20,cold)
R_=-LEFT; scr=(c+n*.02,2.4,am); a1=(c+FR*.10+up*.08,2.4,am)
aR=lambda f,r,u,w:(c+FR*f+R_*r+up*u,w,am)
V=[[glow,rim,left,fill,scr,a1,aR(.10,.36,.12,3.0),aR(.16,-.22,.16,2.0)],[glow,rim,left,fill,scr,a1,aR(.02,.42,.20,4.0),aR(.05,-.40,.18,2.5)],[scr,a1,aR(.02,.42,.20,4.0),aR(.05,-.40,.18,2.5)]]
for i,L in enumerate(V): splat(L,call,(330,295,530,485),f"q{i}.png")
ims=[Image.open(S+f"q{i}.png") for i in range(3)]; w,h=ims[0].size; o=Image.new("RGB",(3*w+20,h)); [o.paste(m,(i*(w+10),0)) for i,m in enumerate(ims)]; o.save(S+"sh2.png")
