import cv2,numpy as np,sys
S="$WORK/title/sheet/"
O="/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/girl_room/"
P={"color_goodnight":[[(1200,815),(1222,778),(1275,795),(1210,842)],[(925,815),(1010,838),(1215,822),(1205,862),(1080,862),(965,836)],[(890,740),(925,765),(955,812),(930,815),(895,775)]],
   "color_doorway_night":[[(1395,715),(1452,683),(1500,707),(1425,728)],[(1245,690),(1300,712),(1420,716),(1420,735),(1330,730),(1255,712)],[(1232,640),(1262,680),(1250,705),(1230,660)]]}
prev=[]
for n,polys in P.items():
    a=cv2.imread(S+n+".png",cv2.IMREAD_UNCHANGED).astype(np.float32); top=65535. if a.max()>255 else 255.; a/=top; rgb=a[...,:3]
    hi=rgb.max(-1); sat=(hi-rgb.min(-1))/np.maximum(hi,1e-4)
    m=np.zeros(hi.shape,np.float32)
    for p in polys: cv2.fillPoly(m,[np.array(p,np.int32)],1.)
    # only the pale cloth: light and hardly coloured
    k=np.clip((hi-.20)/.12,0,1)*np.clip((.45-sat)/.12,0,1)
    m=cv2.GaussianBlur(m*k,(0,0),1.6)[...,None]
    tint=np.array([.62,.50,.46],np.float32)   # B,G,R: the quilt's own blue, one stop down
    out=a.copy(); out[...,:3]=rgb*(1-m)+rgb*tint*m
    cv2.imwrite(O+n+".png",np.round(out*top).astype(np.uint16 if top>255 else np.uint8))
    y0,y1,x0,x1=(640,900,860,1320) if "good" in n else (580,780,1180,1560)
    prev.append(np.hstack([cv2.resize(v[y0:y1,x0:x1,:3],(920,520)) for v in (a,out)]))
cv2.imwrite(S+"look.png",np.round(np.vstack(prev)*255).astype(np.uint8))
