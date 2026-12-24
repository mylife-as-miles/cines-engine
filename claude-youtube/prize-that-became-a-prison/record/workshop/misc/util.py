import numpy as np, json
from PIL import Image
def lum(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def blur(a,s):
    r=int(3*s)+1; x=np.arange(-r,r+1); k=np.exp(-x*x/(2*s*s)); k/=k.sum()
    p=np.pad(a,((r,r),(r,r)),mode='edge')
    t=np.apply_along_axis(lambda v: np.convolve(v,k,'valid'),1,p)
    return np.apply_along_axis(lambda v: np.convolve(v,k,'valid'),0,t)
