import cv2, numpy as np
L=[int(x) for x in open('/dev/shm/mw/test/LIST.txt').read().split()]
tiles=[]
for f in L:
    im=cv2.imread(f'/dev/shm/mw/test/f_{f:04d}.png'); im=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA)
    cv2.putText(im,str(f),(8,26),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),4); cv2.putText(im,str(f),(8,26),cv2.FONT_HERSHEY_SIMPLEX,0.8,(255,255,255),2)
    tiles.append(im)
while len(tiles)%4: tiles.append(np.zeros_like(tiles[0]))
rows=[np.hstack(tiles[i:i+4]) for i in range(0,len(tiles),4)]
cv2.imwrite('/dev/shm/mw/look_c/before_all.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85])
