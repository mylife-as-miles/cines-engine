import sys,zlib,struct,numpy as np
sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast/hair')
import design as D
def png(path,a):
    a=np.clip(a,0,255).astype(np.uint8);h,w,_=a.shape
    raw=b''.join(b'\0'+a[i].tobytes() for i in range(h))
    c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+c(b'IDAT',zlib.compress(raw,6))+c(b'IEND',b''))
def view(P,yaw,S=420,scale=1.05,cy=-60,el=0):
    a=np.radians(yaw);R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]])
    e=np.radians(el);R=np.array([[1,0,0],[0,np.cos(e),-np.sin(e)],[0,np.sin(e),np.cos(e)]])@R
    img=np.full((S,S,3),235.);z=np.full((S,S),-1e9)
    # skull
    g=D.unit(np.random.default_rng(0).normal(size=(160000,3)));g=D.on_scalp(g)
    M=8
    seg=P[:,:-1,None]+(P[:,1:,None]-P[:,:-1,None])*np.linspace(0,1,M)[None,None,:,None]
    T=D.unit(P[:,1:]-P[:,:-1]);T=np.repeat(T[:,:,None],M,2)
    c=np.random.default_rng(1).uniform(.6,1.25,len(P))[:,None,None]*np.ones(seg.shape[:3])
    pts=np.concatenate([g,seg.reshape(-1,3)])@R.T
    tt=np.concatenate([np.zeros((len(g),3)),T.reshape(-1,3)])@R.T
    L=D.unit(np.array([.3,.7,.8]))
    dl=tt@L;sp=np.sqrt(np.maximum(0,1-dl**2))
    sh=np.concatenate([np.full(len(g),190.),(35+130*sp[len(g):]**6)*c.ravel()])
    col=np.stack([sh,sh*.9,sh*.82],1)
    x=(pts[:,0]*scale+S/2).astype(int);y=(S/2-(pts[:,1]-cy)*scale).astype(int)
    ok=(x>=0)&(x<S)&(y>=0)&(y<S);o=np.argsort(pts[ok,2])
    img[y[ok][o],x[ok][o]]=col[ok][o]
    return img
if __name__=='__main__':
    cid,out=sys.argv[-2:]
    s=D.spec(cid);rng=np.random.default_rng(3)
    f=D.scatter(s,9000,rng);P=D.paths(s,f,rng)
    long=s['family']!='short'
    k=dict(scale=.85 if long else 1.7,cy=-90 if long else 10)
    if cid=='teen': rows=[np.concatenate([view(P,y,**k) for y in(155,180,205)],1),np.concatenate([view(P,180,el=e,**k) for e in(20,40,60)],1)]   # from behind only
    else: rows=[np.concatenate([view(P,y,**k) for y in(0,45,90)],1),np.concatenate([view(P,135,**k),view(P,180,**k),view(P,-90,**k)],1),np.concatenate([view(P,180,el=55,**k),view(P,0,el=50,**k),view(P,-45,**k)],1)]
    png(out,np.concatenate(rows,0))
