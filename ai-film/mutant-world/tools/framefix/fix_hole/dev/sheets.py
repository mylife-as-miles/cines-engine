import sys, json; sys.path.insert(0,'/dev/shm/mw/lib'); sys.path.insert(0,'/dev/shm/mw/fix_hole'); sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
import frames, fix_hole
from common import rim_mask
V=frames.read(2174,24,threads=2)  # 2174..2197
get=lambda f: V[f-2174]
OUT={f:fix_hole.apply(f,get(f)) for f in range(2174,2198)}
def lab(img,txt):
    bar=np.full((30,img.shape[1],3),32,np.uint8)
    cv2.putText(bar,txt,(6,21),cv2.FONT_HERSHEY_SIMPLEX,0.55,(255,255,255),1,cv2.LINE_AA)
    return np.vstack([bar,img])
# 1) every changed frame, full frame before|after at 640 px wide
fs=fix_hole.FRAMES
groups=[fs[0:8],fs[8:16],fs[16:]]
for gi,g in enumerate(groups):
    rows=[]
    for f in g:
        b=cv2.resize(get(f),(640,360),interpolation=cv2.INTER_AREA); a=cv2.resize(OUT[f],(640,360),interpolation=cv2.INTER_AREA)
        rows.append(np.hstack([lab(b,f'{f} before'),np.full((390,6,3),255,np.uint8),lab(a,f'{f} after')]))
        rows.append(np.full((6,1286,3),255,np.uint8))
    cv2.imwrite(f'sheet_full_{gi+1}.jpg',np.vstack(rows)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,90])
# 2) hole region at full size, before|after
idx=json.load(open('assets/index.json'))
def win(f):
    g=f if str(f) in idx else (2175 if f<2175 else 2196)
    e=idx[str(g)]; p=cv2.imread('assets/'+e['file'],cv2.IMREAD_UNCHANGED)
    h,w=p.shape[:2]; x0,y0=e['x'],e['y']
    if g<=2178: x0=max(x0,440)  # hole only (gap has its own sheet)
    return max(0,x0-30),max(0,y0-30),min(1920,e['x']+w+30),min(1080,y0+h+30)
for f in [2174,2175,2178,2181,2184,2187,2190,2193,2195,2196,2197]:
    x0,y0,x1,y1=win(f)
    b=get(f)[y0:y1,x0:x1]; a=OUT[f][y0:y1,x0:x1]
    s=np.hstack([lab(b,f'{f} before  1:1  x{x0}-{x1} y{y0}-{y1}'),np.full((y1-y0+30,8,3),255,np.uint8),lab(a,f'{f} after')])
    if f in (2195,2196):
        b2=cv2.resize(b,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); a2=cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
        s2=np.hstack([lab(b2,f'{f} before  2x'),np.full((b2.shape[0]+30,8,3),255,np.uint8),lab(a2,f'{f} after  2x')])
        W=max(s.shape[1],s2.shape[1]); pad=lambda z: np.hstack([z,np.full((z.shape[0],W-z.shape[1],3),255,np.uint8)])
        s=np.vstack([pad(s),np.full((8,W,3),255,np.uint8),pad(s2)])
    cv2.imwrite(f'hole_{f}.jpg',s[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,93])
# 3) finger gap at full size
rows=[]
for f in [2174,2175,2176,2177,2178,2179]:
    x0,y0,x1,y1=100,0,500,260
    b=get(f)[y0:y1,x0:x1]; a=OUT[f][y0:y1,x0:x1]
    rows.append(np.hstack([lab(b,f'{f} before  1:1  x100-500 y0-260'),np.full((290,8,3),255,np.uint8),lab(a,f'{f} after')])); rows.append(np.full((8,808,3),255,np.uint8))
cv2.imwrite('gap_2174_2179.jpg',np.vstack(rows)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,93])
# 4) change maps: where pixels changed, outlined on the original, plus rim pixels touched
rows=[]
for f in fs:
    d=np.abs(OUT[f].astype(int)-get(f).astype(int)).sum(2)>0
    rm=rim_mask(get(f))
    print(f,'changed',int(d.sum()),'of which rim-classified',int((d&rm).sum()))
