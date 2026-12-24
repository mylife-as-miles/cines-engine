import cv2, numpy as np, sys
G="/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/graded/"
names=sys.argv[2:]; out=sys.argv[1]
ims=[cv2.resize(cv2.imread(G+n+".jpg"),(960,540)) for n in names]
rows=[np.hstack(ims[i:i+2]) if i+1<len(ims) else np.hstack([ims[i],np.zeros_like(ims[i])]) for i in range(0,len(ims),2)]
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85])
