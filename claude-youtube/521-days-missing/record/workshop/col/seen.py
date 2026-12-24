import sys,json,numpy as np,cv2
sys.path.insert(0,"tools"); import dolly as D; from match_back import match
stage,cam,x0,y0,x1,y1,out=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]),sys.argv[7]
mv=json.load(open("design/edit/moves.json"))[f"{stage}/{cam}"]; d=f"out/stages/{stage}"; z,meta=D.load(d,cam)
rgb=cv2.cvtColor(cv2.imread(f"{d}/color_{cam}.png"),cv2.COLOR_BGR2RGB); b=D.back(D.__dict__.get('Path',__import__('pathlib').Path)(d),cam,z,mv)
D.Dolly.KEEP=True; b=match(rgb,z,b); s=D.Dolly(rgb,z,meta,mv,back=b); q=np.s_[y0*2:y1*2,x0*2:x1*2]; e=s.seen
tile=[]; g=lambda a:np.clip(a[q]*1.6,0,255).astype(np.uint8)[...,::-1]; t1=lambda a,k=1.:cv2.merge([np.clip(a[q].astype(np.float32)*k,0,255).astype(np.uint8)]*3)
big=cv2.resize(rgb,(rgb.shape[1]*2,rgb.shape[0]*2),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
W=e["W"]; w=W[q]; lo,hi=np.percentile(w,[1,99])
tile+= [g(big),g(e["base"]),t1(e["alpha"],255),t1((W-lo)/(hi-lo),255)]
for l in e["layers"]: tile.append(g(np.where((l[2]>0)[...,None],l[1],np.float32([90,0,90]))))
tile.append(g(e["Ff"])); tile.append(t1(e["fo"],255))
n=4; h,k=tile[0].shape[:2]; tile+= [np.zeros_like(tile[0])]*(-len(tile)%n); im=np.vstack([np.hstack(tile[i:i+n]) for i in range(0,len(tile),n)]); cv2.imwrite(out,im); print(im.shape,s.info,len(e["layers"]))
for u in (0.,1.):
    f=s.frame(u); cv2.imwrite(f"{out[:-4]}_u{int(u)}.png",f[...,::-1])
