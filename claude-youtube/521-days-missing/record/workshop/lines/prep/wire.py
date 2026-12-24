import sys,math,numpy as np,cv2
W='$WORK/lines'
sys.path.insert(0,W+'/work/gfx3')
import shots_lines as L
src=open(W+'/prep/call_part.py').read().split('class Call:')[0]; ns=L.__dict__; exec(src+open(W+'/prep/call_part2.py').read(),ns); Call,ROOMS=ns['Call'],ns['ROOMS']
K=Call(128/24); w,h=640,360; asp=w/h
PL=[cv2.resize(cv2.imread(str(ns['STAGES']/r['file'])),(480,270),interpolation=cv2.INTER_AREA) for r in ROOMS]
def draw(t):
    cam=K.view(t); M=cam.mat(asp); im=np.zeros((h,w,3),np.uint8)+18
    def pr(P):
        q=np.c_[np.atleast_2d(P),np.ones(len(np.atleast_2d(P)))]@M.T; z=q[:,3]; return np.c_[(q[:,0]/z*.5+.5)*w,(.5-q[:,1]/z*.5)*h],z
    def quad(C,X,U,a,b,tex=None,col=(200,200,200)):
        P=np.array([C-X*a+U*b,C+X*a+U*b,C+X*a-U*b,C-X*a-U*b]); p,z=pr(P)
        if z.min()<.05: return
        if tex is not None:
            H=cv2.getPerspectiveTransform(np.float32([[0,0],[tex.shape[1],0],[tex.shape[1],tex.shape[0]],[0,tex.shape[0]]]),np.float32(p)); o=cv2.warpPerspective(tex,H,(w,h)); m=cv2.warpPerspective(np.full(tex.shape[:2],255,np.uint8),H,(w,h)); im[m>127]=o[m>127]
        cv2.polylines(im,[np.int32(p)],True,col,1,cv2.LINE_AA)
    Z=np.array([0,0,1.]); order=[2,0,1]
    for i in order:
        c,X,N=K.axes(i,t); 
        if (cam.eye-c)@N>0: continue
        quad(c,X,Z,K.g[i]['w']/2,K.g[i]['w']*9/32,PL[i])
    def line(P,col,n=160):
        S=L.spline(P,n); p,z=pr(S)
        for a in range(n-1):
            if z[a]>.05 and z[a+1]>.05: cv2.line(im,tuple(np.int32(np.clip(p[a],-4000,4000))),tuple(np.int32(np.clip(p[a+1],-4000,4000))),col,1,cv2.LINE_AA)
    if t>.05: line(K.line1(t),(0,110,255))
    Q=[]
    for i in range(3):
        C,hw,A,b,he,on=K.print_(i,t)
        if on: Q.append((np.linalg.norm(C-cam.eye),C,hw,A,b))
    for _,C,hw,A,b in sorted(Q,key=lambda q:-q[0]):
        tx=PL[1][:, int(.16*480):int(.86*480)]; quad(C,A[:,0],A[:,1],hw+b,hw*K.asp+b,np.full((8,8,3),235,np.uint8),(255,255,255)); quad(C,A[:,0],A[:,1],hw,hw*K.asp,tx)
    if t>.6: line(K.line2(t),(0,150,255))
    # horizon and floor grid
    cv2.putText(im,'%.2f'%t,(6,16),0,.5,(255,255,255),1,cv2.LINE_AA); return im
if __name__=='__main__':
    T=[float(x) for x in sys.argv[1].split(',')]; c=int(sys.argv[3]) if len(sys.argv)>3 else 4; F=[draw(t) for t in T]
    while len(F)%c: F.append(F[0]*0)
    cv2.imwrite(sys.argv[2],np.vstack([np.hstack(F[i:i+c]) for i in range(0,len(F),c)]))
