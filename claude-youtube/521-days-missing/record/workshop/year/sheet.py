import sys,cv2,numpy as np
o=sys.argv[1]; c=int(sys.argv[2]); im=[cv2.imread(p) for p in sys.argv[3:]]
im=[cv2.resize(i,(960,540),interpolation=cv2.INTER_AREA) if i.shape[1]!=960 else i for i in im]
while len(im)%c: im.append(im[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(im[i:i+c]) for i in range(0,len(im),c)]))
