import json, numpy as np
from PIL import Image
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/'
def load(p): return np.asarray(Image.open(R+p).convert('RGB')).astype(np.float64)
def Y(a,k='709'):
    w=(0.2126,0.7152,0.0722) if k=='709' else (0.299,0.587,0.114)
    return a[...,0]*w[0]+a[...,1]*w[1]+a[...,2]*w[2]
def homog(src,dst):
    A=[]
    for (x,y),(u,v) in zip(src,dst):
        A.append([x,y,1,0,0,0,-u*x,-u*y,-u]); A.append([0,0,0,x,y,1,-v*x,-v*y,-v])
    _,_,Vt=np.linalg.svd(np.array(A,float)); return Vt[-1].reshape(3,3)/Vt[-1,-1]
def H_of(c):
    return homog([[0,0],[210,0],[210,297],[0,297]],[c['top_left'],c['top_right'],c['bottom_right'],c['bottom_left']])
def mm2px(H,x,y):
    p=H@np.array([x,y,1.0]); return p[:2]/p[2]
def bil(img,xs,ys):
    # xs,ys pixel-edge coords
    x=np.asarray(xs,float)-0.5; y=np.asarray(ys,float)-0.5
    x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=x-x0; fy=y-y0
    x0=np.clip(x0,0,img.shape[1]-2); y0=np.clip(y0,0,img.shape[0]-2)
    return (img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy)
def samp(img,p): return float(bil(img,[p[0]],[p[1]])[0])
