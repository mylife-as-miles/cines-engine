import sys; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
k=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
GAP_POLY=np.array([[100,0],[400,0],[470,180],[450,240],[360,250],[100,60]],np.int32)
def poly():
    m=np.zeros((1080,1920),np.uint8); cv2.fillPoly(m,[GAP_POLY],1); return m>0
def gap_mask(im):
    L,a,b=labsplit(cv2.GaussianBlur(im,(0,0),0.8))
    G=(b<15)&poly()
    G=cv2.morphologyEx(G.astype(np.uint8),cv2.MORPH_OPEN,k(1))
    n,lab,st,_=cv2.connectedComponentsWithStats(G,connectivity=8)
    if n>1:
        i=1+int(np.argmax(st[1:,4])); G=(lab==i).astype(np.uint8)
    cnts,_=cv2.findContours(G,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    out=np.zeros_like(G); cv2.drawContours(out,cnts,-1,1,-1)
    return out>0
def nconv(img,w,s):
    w=w.astype(np.float32)
    if img.ndim==3:
        n=cv2.GaussianBlur(img.astype(np.float32)*w[...,None],(0,0),s); d=cv2.GaussianBlur(w,(0,0),s)
        return n/np.maximum(d,1e-6)[...,None], d
    n=cv2.GaussianBlur(img.astype(np.float32)*w,(0,0),s); d=cv2.GaussianBlur(w,(0,0),s)
    return n/np.maximum(d,1e-6), d
if __name__=='__main__':
    rows=[]
    for f in range(2175,2185):
        im=fr(f); G=gap_mask(im)
        v=im.copy(); v[G]=(v[G]*0.5+np.array([0,255,0])*0.5).astype(np.uint8)
        rows.append(cv2.resize(v[0:260,80:500],None,fx=0.6,fy=0.6)[:,:,::-1])
        print(f,G.sum())
    cv2.imwrite('dev/v.jpg',np.vstack([np.hstack(rows[i:i+5]) for i in (0,5)]),[cv2.IMWRITE_JPEG_QUALITY,85])
