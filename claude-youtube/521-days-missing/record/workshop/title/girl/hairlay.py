"""hairlay.py <graded.png> <hair.png> <out.png> '<json of the hair entry>': what tools/touch.py's "hair" does, on a copy."""
import sys, json, cv2, numpy as np
im=cv2.imread(sys.argv[1]).astype(np.float32); a=cv2.imread(sys.argv[2],cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; o=json.loads(sys.argv[4])
if a.shape[:2]!=im.shape[:2]: a=cv2.resize(a,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_AREA)
if "soft" in o: a=cv2.GaussianBlur(a,(0,0),o["soft"])
m,tone,shine=a[...,2:3],a[...,1:2]/np.maximum(a[...,2:3],.02),a[...,:1]; lo,hi=np.percentile(tone[m>.9],[3,97]); s0,s1=o.get("streak",[.5,1.4])
lin=(im/255)**2.2; k=np.clip((tone-lo)/(hi-lo),0,1); rgb=lambda c:np.float32(c)[::-1]
lin=lin*(1-m+m*o.get("dark",1)*(s0+(s1-s0)*k)*rgb(o.get("tint",[1,1,1])))+shine*o.get("sheen",0)*rgb(o.get("light",[1,.8,.5]))
cv2.imwrite(sys.argv[3],(np.clip(lin,0,1)**(1/2.2)*255+.5).astype(np.uint8))
