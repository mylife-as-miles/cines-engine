import numpy as np
from PIL import Image
def srgb2lab(rgb):
    c=rgb/255.0
    c=np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
    M=np.array([[0.4124564,0.3575761,0.1804375],[0.2126729,0.7151522,0.0721750],[0.0193339,0.1191920,0.9503041]])
    xyz=c@M.T
    xyz/=np.array([0.95047,1.0,1.08883])
    f=np.where(xyz>0.008856,np.cbrt(xyz),7.787*xyz+16/116)
    L=116*f[...,1]-16;a=500*(f[...,0]-f[...,1]);b=200*(f[...,1]-f[...,2])
    return np.stack([L,a,b],-1)
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(float)
