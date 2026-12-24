import numpy as np, sys
from PIL import Image
def srgb2lab(rgb):
    c=np.asarray(rgb,float)/255
    c=np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
    M=np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]])
    xyz=c@M.T
    xyz=xyz/np.array([0.95047,1.0,1.08883])
    f=np.where(xyz>0.008856,np.cbrt(xyz),7.787*xyz+16/116)
    L=116*f[...,1]-16; a=500*(f[...,0]-f[...,1]); b=200*(f[...,1]-f[...,2])
    return np.stack([L,a,b],-1)
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(float)
def region(img,x0,x1,y0,y1): return img[y0:y1,x0:x1].reshape(-1,3)
def report(name,img,box):
    r=region(img,*box); med=np.median(r,0)
    lab=srgb2lab(med); labs=srgb2lab(r); 
    lm=np.median(labs,0)
    print(name, 'medRGB',med, 'Lab(med)',lab.round(1),'hue',round(np.degrees(np.arctan2(lab[2],lab[1])),1),'C',round(np.hypot(lab[1],lab[2]),1),
          '| median Lab',lm.round(1),'hue',round(np.degrees(np.arctan2(lm[2],lm[1])),1),'C',round(np.hypot(lm[1],lm[2]),1))
    return lab
