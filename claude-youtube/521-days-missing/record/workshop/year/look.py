# look.py SHOT PIECE i,i,i,i : four frames of a finished piece, half size
import cv2,sys,numpy as np,glob
s,p,ii=sys.argv[1:4]; c=cv2.VideoCapture(glob.glob(f'/home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3/.parts/{s}/*/{p}.mp4')[0]); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f)
im=[cv2.resize(F[int(i)],(960,540),interpolation=cv2.INTER_AREA) for i in ii.split(',')]; cv2.imwrite('$WORK/year/piece.png',np.vstack([np.hstack(im[i:i+2]) for i in range(0,len(im),2)])); print(F[0].shape,len(F))
