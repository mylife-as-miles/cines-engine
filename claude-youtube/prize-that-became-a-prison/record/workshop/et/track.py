import json, numpy as np
from PIL import Image
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/'
d=json.load(open(R+'raw/evidence_table/seam.seam.json'))
g=np.asarray(Image.open(R+'graded/evidence_table/seam.jpg').convert('RGB')).astype(float)
L=g.mean(2)
pts=np.array(d['seam']); occ=np.array(d['occluded'])
# For each track sample, peak luma within +-4 px vertically, and background median in +-12..20 px
rows=[]
for (x,y),o in zip(pts,occ):
    xi=int(round(x)); yi=int(round(y))
    if xi>=2560: xi=2559
    col=L[max(0,yi-4):yi+5, xi]
    bg=np.concatenate([L[yi-20:yi-12, xi], L[yi+12:yi+20, xi]])
    rows.append((x,y,o,col.max(),np.median(bg)))
rows=np.array(rows,dtype=float)
# windows of 15 px
for x0 in range(0,2560,40):
    m=(rows[:,0]>=x0)&(rows[:,0]<x0+40)
    if m.sum()==0: continue
    r=rows[m]
    print(f"x {x0:4d}-{x0+40:4d} y~{r[:,1].mean():6.1f} occ {int(r[:,2].sum())}/{m.sum()} peakmax {r[:,3].max():5.1f} peakmed {np.median(r[:,3]):5.1f} bg {np.median(r[:,4]):5.1f}")
