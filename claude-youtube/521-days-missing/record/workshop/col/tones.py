"""tones.py OUT.jpg COLS WIDTH table.json [ids]: every tone in the table on its shot's picture, before and after, with brightness numbers"""
import json, sys, os
import numpy as np, cv2
sys.path.insert(0, "tools"); import tone
out, cols, wid = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); T=json.load(open(sys.argv[4])); ids=sys.argv[5].split(",") if len(sys.argv)>5 else list(T)
e={s["id"]:s for s in json.load(open("design/edit/EDL_v2.json"))["shots"]}
tiles=[]
for i in ids:
    for one in (i.split("@")):
        break
    sid,_,at=i.partition("@"); s=e[sid]["source"]; tn=T.get(sid,{})
    if s["kind"]=="clip": img,clip=tone.picture(f"{s['clip']}@{float(at or 1.0)+s.get('in',0)}")
    else:
        p=s.get("image"); 
        if at=="r": p=s["reveal"]["image"]
        img,clip=tone.picture(p)
    a=img if clip else tone.graded(img); r=tone.apply(img,{k:v for k,v in tn.items() if k!="_"},u=0.5,t=99.0); b=r if clip else tone.graded(r)
    l=lambda x: (x@np.float32([.2126,.7152,.0722]))
    f=lambda x: f"{l(x).mean():.0f}/{np.percentile(l(x),90):.0f}/{np.percentile(l(x),99):.0f}"
    print(sid, "before", f(a), "after", f(b), flush=True)
    for q in ((b,) if os.environ.get('AFTER') else (a,b)):
        q=cv2.resize(q,(wid,wid*9//16),interpolation=cv2.INTER_AREA).copy(); cv2.putText(q,i[3:],(6,16),0,.5,(255,255,255),1,cv2.LINE_AA); tiles.append(q)
while len(tiles)%cols: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out,cv2.cvtColor(np.vstack([np.hstack(tiles[k:k+cols]) for k in range(0,len(tiles),cols)]),cv2.COLOR_RGB2BGR),[1,88])
