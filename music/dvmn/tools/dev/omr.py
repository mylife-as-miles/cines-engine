"""omr.py PAGE  -> staves, barlines, noteheads (x, staff step) per staff and bar"""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
U='/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/'
def load(p):
    return np.asarray(Image.open(U+p+'-image.png').convert('L')).astype(float)
def staves(im):
    """5-line staves, found where lines run clear: just left of the system's closing barline"""
    dark=im<215; H,W=dark.shape
    colsum=(im<150).mean(0); xr=[x for x in range(W-1,int(W*0.6),-1) if colsum[x]>0.25]
    xe=int(xr[0]) if xr else W-80
    rf=dark[:, xe-16:xe-3].mean(1)
    ys=[y for y in range(H) if rf[y]>0.8]
    g=[]
    for y in ys:
        if g and y-g[-1][-1]<=1: g[-1].append(y)
        else: g.append([y])
    c=[float(np.mean(a)) for a in g]
    out=[];i=0
    while i<len(c)-4:
        d=np.diff(c[i:i+5])
        if d.max()-d.min()<1.5 and 4<d.mean()<7: out.append(c[i:i+5]); i+=5
        else: i+=1
    single=[y for y in c if all(abs(y-v)>8 for st in out for v in st)]
    staves.single=single
    return out

def barlines(im, st):
    """x of vertical lines crossing a staff fully (top to bottom line)"""
    dark=im<150
    top,bot=int(round(st[0])),int(round(st[4]))
    col=dark[top:bot+1].mean(0)
    xs=np.where(col>0.97)[0]
    g=[]
    for x in xs:
        if g and x-g[-1][-1]<=1: g[-1].append(x)
        else: g.append([x])
    return [float(np.mean(a)) for a in g]
def heads(im, st, x0, x1, lo=None, hi=None):
    """noteheads (filled or hollow) between x0 and x1 on staff st; lo/hi clip the search to this staff's own band"""
    sp=float(np.mean(np.diff(st)))
    top=int(max(st[0]-4.5*sp, lo if lo is not None else -1e9)); bot=int(min(st[4]+4.5*sp, hi if hi is not None else 1e9))
    sub=im[top:bot, int(x0):int(x1)]
    b=sub<160
    k=int(sp*1.6)                      # staff and ledger lines (longer than a head is wide)
    hl=ndi.binary_opening(b, structure=np.ones((1,k)))
    b2=b & ~hl
    b2=ndi.binary_closing(b2, structure=np.ones((3,1)))
    b2=ndi.binary_fill_holes(b2)
    o=ndi.binary_opening(b2, structure=np.ones((max(3,int(sp*0.7)),max(3,int(sp*0.9)))))
    lab,n=ndi.label(o); res=[]
    for sl in ndi.find_objects(lab):
        h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
        if not (0.6*sp<=h<=4.2*sp and 0.8*sp<=w<=2.8*sp):
            continue
        cx=(sl[1].start+sl[1].stop-1)/2+x0
        hollow = sub[sl[0].start:sl[0].stop, sl[1].start:sl[1].stop].mean() > 120
        nh=max(1,int(round(h/(sp*0.95))))
        for j in range(nh):
            yy=sl[0].start+top+(j+0.5)*h/nh
            res.append((round(cx,1), round((st[4]-yy)/(sp/2),1), ('o' if hollow else '')+('c' if nh>1 else '')))
    return sorted(res)

if __name__=='__main__':
    p=sys.argv[1]; im=load(p); S=staves(im)
    for i,st in enumerate(S):
        bl=barlines(im,st)
        print(i, 'top %.1f sp %.2f'%(st[0],np.mean(np.diff(st))), 'bars at', [round(x) for x in bl])
    print('single lines:', [round(y) for y in staves.single])
