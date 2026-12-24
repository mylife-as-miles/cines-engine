# cutcheck.py A B : how far things lie apart in two pictures, place by place, px of 1920
import sys,cv2,numpy as np
S='$WORK/lines/'; L=lambda p: cv2.VideoCapture(p).read()[1] if p.endswith('.mp4') else cv2.imread(p); a,b=L(sys.argv[1]),L(sys.argv[2]); g=lambda x:cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.2); A,B=g(a),g(b)
def cross(p,h,rev=False):
    for k in (range(len(p)-1,0,-1) if rev else range(len(p)-1)):
        i,j=(k,k-1) if rev else (k,k+1)
        if p[i]>h>=p[j]: return i+(j-i)*(p[i]-h)/(p[i]-p[j])
o=[]
for X in (A,B): p=X[660:690,700:880].mean(0); o.append((700+cross(p,(p[:20].mean()+p[80:100].mean())/2),700+cross(p,(p[-20:].mean()+p[80:100].mean())/2,True)))
w=np.outer(np.hanning(160),np.hanning(160)).astype(np.float32); r=[]
for n,(x,y) in dict(shoulder=(800,760),shoe=(1016,880),window=(1050,250),crate=(1200,810),ceiling=(1000,110),wall_right=(1650,500),shadow=(700,900)).items(): q=np.s_[y-80:y+80,x-80:x+80]; (dx,dy),c=cv2.phaseCorrelate(A[q],B[q],w); r.append('%s %.2f,%.2f'%(n,dx,dy))
print('head: left edge %+.1f right edge %+.1f  |  '%(o[1][0]-o[0][0],o[1][1]-o[0][1])+'  '.join(r)+'  |  means %.1f %.1f, mean difference %.2f'%(a.mean(),b.mean(),np.abs(A-B).mean()))
