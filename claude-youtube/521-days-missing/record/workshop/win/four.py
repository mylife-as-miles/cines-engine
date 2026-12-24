import cv2, sys, numpy as np
S='$WORK'; shot, ts = sys.argv[1], sys.argv[2].split(',')
a=[cv2.imread(f'out/gfx3/still_{shot}_{t}.png') for t in ts]
for t,i in zip(ts,a): g=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY); print(t, 'mean', g.mean().round(1), 'p50/90/99', np.percentile(g,[50,90,99]))
h=[cv2.resize(i,(800,450),interpolation=cv2.INTER_AREA) for i in a]
while len(h)%2: h.append(h[0]*0)
cv2.imwrite(S+'/win/s.png',np.vstack([np.hstack(h[i:i+2]) for i in range(0,len(h),2)]))
