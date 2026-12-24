"""Where a word picture differs from its plain one: python diffmap.py plain.png word.png out.jpg  (rows and columns of the change, 0..1)"""
import sys,cv2,numpy as np
a,b=[cv2.resize(cv2.imread(p),(1280,720),interpolation=cv2.INTER_AREA).astype(np.float32) for p in sys.argv[1:3]]
d=cv2.GaussianBlur(np.abs(a-b).max(2),(0,0),1.5); v=np.clip(d*6,0,255).astype(np.uint8)
m=cv2.applyColorMap(v,cv2.COLORMAP_INFERNO)
for i in range(1,10): cv2.line(m,(128*i,0),(128*i,719),(90,90,90),1); cv2.line(m,(0,72*i),(1279,72*i),(90,90,90),1)
cv2.imwrite(sys.argv[3],np.vstack([b.astype(np.uint8),m]),[1,88])
