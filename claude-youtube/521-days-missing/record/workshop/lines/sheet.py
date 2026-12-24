import sys,cv2,numpy as np
shot,times,dst=sys.argv[1],sys.argv[2].split(","),sys.argv[3]; cols=int(sys.argv[4]) if len(sys.argv)>4 else 2
a=[cv2.imread(f"out/gfx3/still_{shot}_{t}.png") for t in times]
while len(a)%cols: a.append(np.zeros_like(a[0]))
cv2.imwrite(dst,np.vstack([np.hstack(a[i:i+cols]) for i in range(0,len(a),cols)]))
