"""The final pictures with the parts of the edit list: python parts2.py SHOT t,t,...   (reads overrides_v2.json; both pictures graded)  -> col/parts2.jpg"""
import sys,json,cv2,numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; S="$WORK/col/"
sys.path.insert(0,R+"tools"); a=sys.argv; sys.argv=["x"]; import assemble as A
e={s["id"]:s for s in json.load(open(R+"design/edit/EDL_v2.json"))["shots"]}[a[1]]; r=e["source"]["reveal"]; g=lambda p: R+p.replace(".png","_graded.png")
one,two=(cv2.resize(cv2.imread(g(p)).astype(np.float32),(960,540),interpolation=cv2.INTER_AREA) for p in (e["source"]["image"],r["image"]))
M=A.reveal_masks(r,540,960); print(json.dumps(r["parts"])); P=[(one+(two-one)*A.reveal_k(r,M,float(t))+.5).clip(0,255).astype(np.uint8) for t in a[2].split(",")]
while len(P)%2: P.append(np.zeros_like(P[0]))
cv2.imwrite(S+"parts2.jpg",np.vstack([np.hstack(P[i:i+2]) for i in range(0,len(P),2)]),[1,90])
