import cv2,glob,os,numpy as np
rows=[]
for f in sorted(glob.glob('key/*.jpg')):
    im=cv2.imread(f); s=cv2.resize(im,(960,540),interpolation=cv2.INTER_AREA)
    y=0.114*s[...,0]+0.587*s[...,1]+0.299*s[...,2]
    rows.append((os.path.basename(f)[:5],y.mean(),np.percentile(y,99),np.percentile(y,99.9)))
for i in range(0,len(rows),3): print('   '.join('%s mean %5.1f p99 %5.0f p99.9 %5.0f'%r for r in rows[i:i+3]))
p=np.array([r[2] for r in rows]); q=np.array([r[3] for r in rows]); m=np.array([r[1] for r in rows])
print('frames',len(rows),'p99<128:',(p<128).sum(),'p99.9<200:',(q<200).sum(),'mean<35:',(m<35).sum(),'median mean',np.median(m))
a=cv2.imread('key/02257.jpg'); print('sun RGB',a[295:335,1195:1235].reshape(-1,3).mean(0)[::-1].round())
a=cv2.imread('last/3253/006.jpg'); print('page white RGB',a[270:300,900:1300].reshape(-1,3).mean(0)[::-1].round())
a=cv2.imread('last/1753/006.jpg'); print('02-13 window frame RGB',a[180:195,1500:1700].reshape(-1,3).mean(0)[::-1].round())
a=cv2.imread('last/2138/015.jpg'); print('03-08 blue shadow RGB',a[900:980,1200:1230].reshape(-1,3).mean(0)[::-1].round())
