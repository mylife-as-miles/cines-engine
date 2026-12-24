from PIL import Image; import numpy as np, sys
def lab(a):
    a=a/255.0
    a=np.where(a<=0.04045,a/12.92,((a+0.055)/1.055)**2.4)
    M=np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]])
    xyz=a@M.T/np.array([0.95047,1.0,1.08883])
    f=np.where(xyz>0.008856,np.cbrt(xyz),7.787*xyz+16/116)
    return 116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])
for n in ['wide','stall','purchase']:
    im=np.asarray(Image.open(f'{n}.jpg').convert('RGB')).astype(float)
    L,A,B=lab(im)
    C=np.hypot(A,B); H=np.degrees(np.arctan2(B,A))%360
    print(n,'L mean %.1f p1 %.1f p50 %.1f p99 %.1f'%(L.mean(),*np.percentile(L,[1,50,99])),
      'frac<8 %.3f'%((im.max(2)<8).mean()),'clip>250 %.4f'%((im.min(2)>250).mean()),'C p99 %.1f'%np.percentile(C,99))
    m=(C>8)&(H>45)&(H<75)&(L>18)
    print('  cognac-hue px',m.sum())
    g={}
    ys,xs=np.nonzero(m)
    for y,x in zip(ys,xs): g[(y//40,x//40)]=g.get((y//40,x//40),0)+1
    for k,v in sorted(g.items(),key=lambda t:-t[1])[:14]:
        cy,cx=k; sl=(slice(cy*40,cy*40+40),slice(cx*40,cx*40+40)); mm=m[sl]
        print('   cell x%d y%d n%d h%.0f C%.1f L%.0f'%(cx*40,cy*40,v,np.median(H[sl][mm]),np.median(C[sl][mm]),np.median(L[sl][mm])))
