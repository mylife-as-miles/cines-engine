# grid.py SHOT t,t,... DST COLS : stills side by side with their times and mean / 99 % brightness
import sys,cv2,numpy as np
k,T,dst,co=sys.argv[1],sys.argv[2].split(','),sys.argv[3],int(sys.argv[4]); F=[]
for t in T:
    a=cv2.imread(f'out/gfx3/still_{k}_{t}.png'); y=a@np.array([.0722,.7152,.2126]); print(t,'mean %.1f p99 %.0f p5 %.1f'%(y.mean(),np.percentile(y,99),np.percentile(y,5)),end=' | '); b=a.copy(); cv2.putText(b,t,(6,18),0,.5,(255,255,255),1,cv2.LINE_AA); F.append(b)
print()
while len(F)%co: F.append(F[0]*0)
cv2.imwrite(dst,np.vstack([np.hstack(F[i:i+co]) for i in range(0,len(F),co)]))
