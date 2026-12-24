"""Try the parts of a word picture on its previews: python parts.py STAGE CAM WORDCAM PREFIX 'json parts' t,t,... -> col/parts.jpg (first row: what the added picture changes)"""
import sys,json,cv2,numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; S="$WORK/col/"
sys.path.insert(0,R+"tools"); import assemble as A
st,cam,wc,pre,parts,ts=sys.argv[1:7]; d=R+f"out/stages/{st}/{pre}_"
one,two=(cv2.imread(d+c+"_graded.png").astype(np.float32) for c in (cam,wc)); one,two=(cv2.resize(x,(960,540),interpolation=cv2.INTER_AREA) for x in (one,two))
rv={"parts":[{"wipe":True,"dur":.7,**p} for p in json.loads(parts)]}; M=A.reveal_masks(rv,540,960)
P=[np.clip(np.abs(two-one)*4,0,255).astype(np.uint8)]
for p in rv["parts"]: x0,y0,x1,y1=p["box"]; cv2.rectangle(P[0],(int(x0*960),int(y0*540)),(int(x1*960),int(y1*540)),(0,255,255),2)
for t in map(float,ts.split(",")): P.append((one+(two-one)*A.reveal_k(rv,M,t)+.5).clip(0,255).astype(np.uint8))
while len(P)%2: P.append(np.zeros_like(P[0]))
cv2.imwrite(S+"parts.jpg",np.vstack([np.hstack(P[i:i+2]) for i in range(0,len(P),2)]),[1,90])
