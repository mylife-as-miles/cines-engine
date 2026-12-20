import numpy as np, cv2
A=None
def load():
    global A
    if A is None: A=np.load('/dev/shm/mw/fix_hole/orig_2172_2225.npy', mmap_mode='r')
    return A
def fr(f): return np.ascontiguousarray(load()[f-2172])
def rim_mask(im):
    f=im.astype(np.float32)+1
    R,G,B=f[...,0],f[...,1],f[...,2]
    red=(R/G>2.0)&(R/B>2.0)&(R>60)
    ink=(f.mean(2)<35)&(R>B+8)
    return red|ink
def hole_interior(im, center=(950,560), axes=(330,200)):
    for ck in (7,11,15,21,31,41):
        m=_hole(im,ck,center,axes)
        if 3000<m.sum()<600000: return m
    return m
def _hole(im,ck,center,axes):
    rim=rim_mask(im).astype(np.uint8)
    rim=cv2.morphologyEx(rim,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(ck,ck)))
    rim=cv2.dilate(rim,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    free=(1-rim).astype(np.uint8)
    n,lab,st,cen=cv2.connectedComponentsWithStats(free,connectivity=4)
    # choose the component with most pixels inside the central ellipse
    yy,xx=np.mgrid[0:1080,0:1920]
    ell=(((xx-center[0])/float(axes[0]))**2+((yy-center[1])/float(axes[1]))**2)<1
    cnt=np.bincount(lab[ell],minlength=n); cnt[0]=0
    k=int(np.argmax(cnt))
    m=(lab==k).astype(np.uint8)
    cnts,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    out=np.zeros_like(m); cv2.drawContours(out,cnts,-1,1,-1)
    return out
def oil_mask(im):
    f=im.astype(np.float32)
    R,G,B=f[...,0],f[...,1],f[...,2]
    lum=f.mean(2)
    return ((B-R>0)&(B-G>12)&(lum<150))
DRAW=[2175,2176,2177,2178,2179,2181,2183,2185,2187,2189,2191,2193,2195]
def body_zone(shape=(1080,1920)):
    m=np.zeros(shape,np.uint8)
    cv2.ellipse(m,(962,610),(90,150),0,0,360,1,-1)
    return m
def labsplit(im):
    lab=cv2.cvtColor(im,cv2.COLOR_RGB2LAB).astype(np.float32)
    return lab[...,0]*100/255, lab[...,1]-128, lab[...,2]-128
def oil_lab(im):
    L,a,b=labsplit(cv2.GaussianBlur(im,(0,0),1.0))
    return (b<14)&(L<55)
ZONE_POLY=np.array([[935,490],[990,490],[1010,520],[1060,545],[1075,575],[1060,600],[1040,610],[1030,700],[1025,760],[900,760],[893,700],[885,610],[860,600],[850,575],[870,545],[915,520]],np.int32)
def zone():
    m=np.zeros((1080,1920),np.uint8); cv2.fillPoly(m,[ZONE_POLY],1); return m
def oil_local(im, r=25, dL=-8, db=-7):
    L,a,b=labsplit(cv2.GaussianBlur(im,(0,0),1.0))
    def mf(x):
        x8=np.clip(x*2+128,0,255).astype(np.uint8)
        s=cv2.resize(x8,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA)
        s=cv2.medianBlur(s,r)
        s=cv2.resize(s,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR)
        return (s.astype(np.float32)-128)/2
    Lm=mf(L-50); bm=mf(b)
    DL=L-50-Lm; Db=b-bm
    return (DL<dL)&(Db<db), DL, Db
def sky_dark(im, r=25):
    L,a,b=labsplit(cv2.GaussianBlur(im,(0,0),1.0))
    x8=np.clip(L*2.5,0,255).astype(np.uint8)
    s=cv2.resize(x8,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA)
    s=cv2.resize(cv2.medianBlur(s,r),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR).astype(np.float32)/2.5
    return ((L-s)<-12)&(b<16)&(s>55)
