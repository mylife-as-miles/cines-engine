import sys,cv2,numpy as np,glob,json
sys.path.insert(0,"tools"); import tone
d=sorted(glob.glob("out/gfx3/.parts/v2-03-06/*/00??.mp4"))
T=[{"ev":-0.35,"out":-1.7,"pools":[{"xy":[0.5,0.5],"r":[0.30,0.42],"soft":1.3}],"sat":0.45,"keep":1.0,"tint":[0.95,1.0,0.92],"gamma":1.12},
   {"ev":-0.5,"out":-2.2,"pools":[{"xy":[0.5,0.55],"r":[0.24,0.36],"soft":1.3}],"sat":0.35,"keep":0.95,"tint":[0.95,1.02,0.95],"gamma":1.2}]
rows=[]
for f in d:
    img,_=tone.picture(f+"@0.2"); rows.append(np.hstack([cv2.resize(x,(640,360),interpolation=cv2.INTER_AREA) for x in [img]+[tone.apply(img,t,u=.5) for t in T]]))
cv2.imwrite(sys.argv[1],cv2.cvtColor(np.vstack(rows),cv2.COLOR_RGB2BGR),[1,88])
