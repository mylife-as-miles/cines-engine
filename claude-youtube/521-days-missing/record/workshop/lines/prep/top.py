import sys; W='$WORK/lines/'
sys.path.insert(0,W+'work/gfx3')
import numpy as np,cv2,math,shots_lines as L
C=L.Call(128/24); sc=52; w,h=420,560; F=[]
def P(p): return int(w/2+p[0]*sc*.95),int(h-60-(p[1]+2.6)*sc*.86)
for t in (2.1,2.3,2.4,2.45,2.5,2.55,2.6,2.65,2.7,2.75,2.8,2.86,2.94,3.1):
    im=np.full((h,w,3),20,np.uint8); cam=C.view(t)
    for i in range(3):
        c,X,N=C.axes(i,t); a=C.g[i]['w']/2; cv2.line(im,P(c-X*a),P(c+X*a),((60,160,255),(180,200,90),(255,120,60))[i],3,cv2.LINE_AA)
    for f,n in ((C.line1,160),(C.line2,240)):
        s,kk=L.thread(f(t),n); hd=C.light(t,s[-1,3],s[-1,3],kk)[0 if n==160 else 1] if len(kk)>10 else 99; [cv2.line(im,P(s[k]),P(s[k+1]),(0,90,255),1,cv2.LINE_AA) for k in range(n-1) if s[k,3]<hd]
    for i in range(3):
        c,hw,A,b,he,on,bn,pg=C.print_(i,t); cv2.line(im,P(c-A[:,0]*hw),P(c+A[:,0]*hw),(255,255,255),2,cv2.LINE_AA)
    e=P(cam.eye); hf=math.atan(math.tan(math.radians(float(C.fv(t))/2))*16/9); y0=math.atan2(cam.f[0],cam.f[1])
    for s in (-1,1): cv2.line(im,e,P(cam.eye+6*np.array([math.sin(y0+s*hf),math.cos(y0+s*hf),0])),(110,110,110),1,cv2.LINE_AA)
    cv2.circle(im,e,4,(0,255,255),-1); cv2.putText(im,'%.2f  cam z %.2f'%(t,cam.eye[2]),(8,18),0,.5,(255,255,255),1); F.append(im)
cv2.imwrite(W+'top.png',np.vstack([np.hstack(F[:7]),np.hstack(F[7:])]))
# closest the prints get to the glass and to the lens
m={k:[9,0] for k in ('door0','door1','third','lens')}
for t in np.arange(.6,5.3,1/96):
    cam=C.view(t)
    for i in range(3):
        c,hw,A,b,he,on,bn,pg=C.print_(i,t)
        if not on: continue
        for sx in (-1,1):
            for sy in (-1,1):
                q=c+A[:,0]*hw*sx+A[:,1]*hw*C.asp*sy; d=np.linalg.norm(q-cam.eye)
                if (q-cam.eye)@cam.f>0 and d<m['lens'][0]: m['lens']=[d,t]
                for j,k in ((0,'door0'),(1,'door1'),(2,'third')):
                    cc,X,N=C.axes(j,t); v=q-cc
                    if abs(v@X)<C.g[j]['w']/2+.04 and abs(v[2])<C.g[j]['w']*9/32+.04 and t>L.Call.LAND[i]:
                        if abs(v@N)<m[k][0]: m[k]=[abs(v@N),t]
print({k:(round(float(a),2),round(float(b),2)) for k,(a,b) in m.items()})
# how fast things move on screen (heights of the frame a second)
for t in np.arange(0,5.3,.2):
    o=[]
    for f in (lambda t:C.print_(0,max(t,1.1))[0],lambda t:C.print_(2,max(t,1.9))[0],lambda t:C.pane(2,t)[0]):
        a=C.view(t).ndc(f(t),16/9)[0]; b=C.view(t+1/24).ndc(f(t+1/24),16/9)[0]; o.append(float(np.hypot((b[0]-a[0])*16/9,b[1]-a[1])*12))
    print('%.1f print1 %.2f print3 %.2f third %.2f'%(t,*o),end=' | ')
