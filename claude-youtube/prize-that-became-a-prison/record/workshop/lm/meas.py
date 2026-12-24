import numpy as np
from PIL import Image
G='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/graded/leather_market/'
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/raw/leather_market/'
def load(n,raw=False):
    im=Image.open((R+n+'.png') if raw else (G+n+'.jpg')).convert('RGB')
    return np.asarray(im).astype(np.float64)/255
def lin(c): return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def lab(rgb):
    l=lin(rgb)
    M=np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]])
    xyz=l@M.T
    wp=np.array([0.95047,1.0,1.08883]); t=xyz/wp
    f=np.where(t>216/24389,np.cbrt(t),(24389/27*t+16)/116)
    L=116*f[...,1]-16; a=500*(f[...,0]-f[...,1]); b=200*(f[...,1]-f[...,2])
    return np.stack([L,a,b],-1)
def luma(rgb): return 255*(0.2126*rgb[...,0]+0.7152*rgb[...,1]+0.0722*rgb[...,2])
