import sys,cv2,numpy as np
for t in sys.argv[2].split(','):
    a=cv2.imread(f'out/gfx3/still_{sys.argv[1]}_{t}.png').astype(float); y=.0722*a[...,0]+.7152*a[...,1]+.2126*a[...,2]; m=a.max(2)
    print(t,'mean luma %.1f  mean rgb %.1f  p99 luma %.0f  p99 max %.0f  p5 %.1f  clipped %.2f%%'%(y.mean(),a.mean(),np.percentile(y,99),np.percentile(m,99),np.percentile(m,5),(a.min(2)>245).mean()*100))
