"""Where the letters stand in a word picture: python wordbox.py plain.png word.png [out.jpg]  -> rows and words as 0..1 boxes"""
import sys,cv2,numpy as np
a,b=(cv2.imread(f).astype(np.float32) for f in sys.argv[1:3])
if a.shape!=b.shape: a=cv2.resize(a,(b.shape[1],b.shape[0]))
h,w=b.shape[:2]; d=cv2.GaussianBlur(np.abs(b-a).max(2),(0,0),1.5); t=max(24,np.percentile(d,99.5)*.35); m=(d>t).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); n,l,s,_=cv2.connectedComponentsWithStats(m)
R=[(s[i,1],s[i,1]+s[i,3],s[i,0],s[i,0]+s[i,2],s[i,4]) for i in range(1,n) if s[i,4]>w*h*2e-5]
R.sort(key=lambda r:(r[0]+r[1])/2); rows=[]
for r in R:
    c=(r[0]+r[1])/2
    for q in rows:
        if q[0]-0.15*(q[1]-q[0])<c<q[1]+0.15*(q[1]-q[0]): q[0]=min(q[0],r[0]);q[1]=max(q[1],r[1]);q[2].append(r); break
    else: rows.append([r[0],r[1],[r]])
v=b.copy().astype(np.uint8)
for y0,y1,L in rows:
    L.sort(key=lambda r:r[2]); H=y1-y0; W=[[L[0][2],L[0][3]]]
    for r in L[1:]:
        if r[2]-W[-1][1]>.42*H: W.append([r[2],r[3]])
        else: W[-1][1]=max(W[-1][1],r[3])
    if len(L)<2 and H<h*.03: continue
    print(f"row y {y0/h:.3f}-{y1/h:.3f}  words:",[[round(p[0]/w,3),round(y0/h,3),round(p[1]/w,3),round(y1/h,3)] for p in W])
    for p in W: cv2.rectangle(v,(p[0]-3,y0-3),(p[1]+3,y1+3),(0,255,255),2)
if len(sys.argv)>3: cv2.imwrite(sys.argv[3],cv2.resize(v,(960,540)))
