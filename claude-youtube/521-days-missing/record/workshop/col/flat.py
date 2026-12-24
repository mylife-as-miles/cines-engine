import sys, json, numpy as np, cv2
sys.path.insert(0,"tools"); import dolly
z,meta=dolly.load("out/stages/girl_room","console_dawn"); rgb=cv2.imread("out/stages/girl_room/color_console_dawn.png")
q=np.float64([[330,30],[1780,30],[1700,400],[360,262]])           # four places on the dark TV face
d=dolly.Dolly(rgb,z,meta,{"arc":3.5,"dolly":6,"hold":[.45,.68]}); far=dolly.flat(z,q); print("distances",far.round(3))
k=np.zeros((1080,1920,1),np.float32); cv2.fillConvexPoly(k,np.int32(q),1.0)
for u in (0,.5,1):
    m=d.map(u,k)[:,:,0]>.5; p=d.points(u,q,far); n=np.zeros((1080,1920),np.uint8); cv2.fillConvexPoly(n,np.int32(np.round(p*16)),1,shift=4); n=n>0
    dt=cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5)[n&~m]; dt2=cv2.distanceTransform((~n).astype(np.uint8),cv2.DIST_L2,5)[m&~n]
    print(u,"IoU",round((m&n).sum()/(m|n).sum(),4),"largest gap px",dt.max() if dt.size else 0,dt2.max() if dt2.size else 0,p.round(1).tolist())
