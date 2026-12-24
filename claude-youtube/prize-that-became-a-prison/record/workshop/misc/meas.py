from PIL import Image
import numpy as np, sys
def med(path, box):
    im=np.asarray(Image.open(path).convert('RGB')).astype(float)
    x0,y0,x1,y1=box
    p=im[y0:y1,x0:x1]
    L=0.299*p[...,0]+0.587*p[...,1]+0.114*p[...,2]
    return np.median(L), np.percentile(L,10), np.percentile(L,90), np.median(p.reshape(-1,3),axis=0)
boxes = {
 'dawn_close': {'case_front':(180,520,400,680),'case_front_wide':(150,480,520,715)},
 'wide_pre': {'case_front':(600,300,670,390),'duffel':(475,280,560,340)},
 'two_shot_pre': {'case_front':(505,400,600,600),'duffel':(700,440,830,550)},
 'enter': {'case':(705,240,790,420),'duffel':(430,390,620,600)},
 'match': {'case_front':(930,700,1160,1030),'duffel':(1250,880,1850,1110)},
 'empty_ch05': {'duffel':(450,280,610,350),'floor_case':(810,560,925,690),'tote':(565,310,650,365)},
}
for n,bs in boxes.items():
    for k,b in bs.items():
        g=med('graded/inspection_room/%s.jpg'%n,b); r=med('raw/inspection_room/%s.png'%n,b)
        print(f'{n:14s} {k:16s} graded med {g[0]:.0f} (p10 {g[1]:.0f} p90 {g[2]:.0f}) raw med {r[0]:.0f} (p10 {r[1]:.0f} p90 {r[2]:.0f}) rgb_raw {r[3]} rgb_g {g[3]}')
