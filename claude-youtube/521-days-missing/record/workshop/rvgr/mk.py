import numpy as np, sys
SP=sys.argv[1]; D=sys.argv[2]
rows=[]; n=0
for l in open(D+"/luts/AgX_Base_sRGB.cube"):
    t=l.split()
    if not t or t[0].startswith("#"): continue
    if t[0]=="LUT_3D_SIZE": n=int(t[1]); continue
    try: rows.append([float(x) for x in t[:3]])
    except ValueError: continue
C=np.array(rows,np.float32)[-n**3:].reshape(n,n,n,3).transpose(2,1,0,3)   # r,g,b
def prim(p,w):
    P=np.array([[x/y,1,(1-x-y)/y] for x,y in p]).T; W=np.array([w[0]/w[1],1,(1-w[0]-w[1])/w[1]]); return P*np.linalg.solve(P,W)
w=(.3127,.3290)
M=np.linalg.solve(prim([(.8,.3177),(.18,.9),(.065,-.0805)],w),prim([(.64,.33),(.3,.6),(.15,.06)],w))
N=65; ax=2.0**np.linspace(-12,7,N); ax[0]=0
g=np.stack(np.meshgrid(ax,ax,ax,indexing="ij"),-1)
e=g@M.T
x=np.clip((np.log2(np.maximum(e,1e-9))+12.47393)/(12.5260688117+12.47393),0,1)*(n-1)
i=np.minimum(x.astype(int),n-2); f=x-i; o=0
for a in (0,1):
  for b in (0,1):
    for c in (0,1):
      wt=(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
      o=o+wt[...,None]*C[i[...,0]+a,i[...,1]+b,i[...,2]+c]
lin=np.clip(o,0,1)**2.4
s=np.where(lin<=.0031308,lin*12.92,1.055*lin**(1/2.4)-.055)
np.save(SP+"/rvgr/agx.npy",s.astype(np.float32)); print(n,C.shape,M)
