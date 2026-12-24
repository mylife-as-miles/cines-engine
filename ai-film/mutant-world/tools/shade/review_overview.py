import cv2, numpy as np, sys
T=[int(x) for x in open('/dev/shm/mw/test/LIST.txt').read().split()]
src = sys.argv[1] if len(sys.argv)>1 else '/dev/shm/mw/test/f_{:04d}.png'
out = sys.argv[2] if len(sys.argv)>2 else '/dev/shm/mw/review/before_all.jpg'
tiles=[]
for i in T:
    im=cv2.imread(src.format(i)); im=cv2.resize(im,(384,216),interpolation=cv2.INTER_AREA)
    cv2.putText(im,str(i),(6,22),cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,255),2); tiles.append(im)
while len(tiles)%6: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out,np.vstack([np.hstack(tiles[r:r+6]) for r in range(0,len(tiles),6)]),[cv2.IMWRITE_JPEG_QUALITY,85])
