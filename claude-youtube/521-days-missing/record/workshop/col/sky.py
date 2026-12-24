import sys,numpy as np,cv2
open("/proc/self/autogroup","w").write("-3")
sys.path.insert(0,"tools"); import dolly
from pathlib import Path
S="$WORK/col/"
z,meta=dolly.load(Path("out/stages/house_exterior"),"wide_amber0"); rgb=cv2.resize(cv2.imread("out/stages/house_exterior/c1_wide_amber0.png"),(1920,1080),interpolation=cv2.INTER_CUBIC)
dolly.Dolly.KEEP=True; D=dolly.Dolly(rgb,z,meta,{"arc":0.5,"dolly":2.5,"hold":[0.42,0.62],"near":12,"wires":4})
f=lambda i,x,y,w=420,h=140:cv2.resize(np.clip(i[y:y+h,x:x+w].astype(np.float32)*1.6,0,255).astype(np.uint8),(1260,420),interpolation=cv2.INTER_NEAREST)
rows=[f(D.frame(0.0),1330,680)]; al=dict(D.v)
for drop in ():
    D.v={k:v for k,v in al.items() if k not in drop}; rows.append(f(D.frame(0.0),1330,680)); print(drop)
b=cv2.resize(np.clip(D.seen["base"],0,255).astype(np.uint8),(1920,1080),interpolation=cv2.INTER_AREA); rows.append(f(b,1330,655))
cv2.imwrite(S+"crop.jpg",np.vstack(rows),[1,92])
W=D.seen["W"]; print("W hills", W[2*720,2*1520], W[2*700,2*1520], W[2*600,2*1520])
