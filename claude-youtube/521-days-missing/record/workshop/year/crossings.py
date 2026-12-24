# crossings.py SHOT [file]: in the last half second, does anything cross the letters? Each name is straightened out of every frame and compared with its own median picture.
import sys; sys.path.insert(0,'$WORK/year/work/gfx3')
import numpy as np, cv2, json, gl, shots_year as Y
R='/home/user/cines-engine/claude-youtube/521-days-missing/'; s=sys.argv[1]; path=sys.argv[2] if len(sys.argv)>2 else R+f'out/gfx3/{s}.mp4'
want={x["id"]:x["frames"] for x in json.load(open(R+'design/edit/EDL_v2.json'))["shots"]}[s]; c=cv2.VideoCapture(path); F=[]; n=0
while True:
    ok,f=c.read()
    if not ok: break
    n+=1; F.append(f); F=F[-12:]
h,w=F[0].shape[:2]; g=gl.GL(320,180); fn=Y.make(s,g,want/24); rec={}; D=fn.Y.draw
def draw(*a,**k): rec["still"]=k.get("still",()); rec["cam"]=a[1]; return D(*a,**k)
fn.Y.draw=draw; q0=[]
for i in range(n-12,n):
    fn(i/24,1); M=rec["cam"].mat(16/9); L=[(a,np.array(b)) for a,b in fn.Y.seen if a not in ('SEPTEMBER','OCTOBER','NOVEMBER')]
    for P in rec["still"]: P=np.asarray(P); v=np.c_[P,np.ones(4)]@M.T; L.append(("the last day's 1",v[:,:2]/v[:,3:]))
    q0.append(L)
S='$WORK/year/'; sheet=[]
for j,(word,_) in enumerate(q0[-1]):
    A=[]
    for f,L in zip(F,q0):
        q=L[j][1]; P=np.c_[(q[:,0]*.5+.5)*w,(1-(q[:,1]*.5+.5))*h].astype(np.float32); W_=int(np.hypot(*(P[2]-P[0]))); H_=max(40,int(np.hypot(*(P[1]-P[0]))))
        if A: H_,W_=A[0].shape[:2]
        A.append(cv2.warpPerspective(f,cv2.getPerspectiveTransform(P[[0,2,3,1]],np.array([[0,H_],[W_,H_],[W_,0],[0,0]],np.float32)),(W_,H_),flags=cv2.INTER_AREA))
    G=np.stack([cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),(0,0),1.5) for a in A]).astype(float); med=np.median(G,0); th,_=cv2.threshold(med.astype(np.uint8),0,255,cv2.THRESH_OTSU); let=cv2.erode((med>th).astype(np.uint8),np.ones((5,5),np.uint8)); size=let.sum(); worst=(0,0)
    for k,a in enumerate(G):
        m=((np.abs(a-med)>.35*(np.median(med[let>0])-np.median(med[med<=th])))&(let>0)).astype(np.uint8); q,l,st,_=cv2.connectedComponentsWithStats(m); b=max([st[i,4] for i in range(1,q)],default=0)
        if b>worst[0]: worst=(b,k)
    con=[(np.median(a[let>0])-np.median(a[med<=th])) for a in G]
    print(f"{s} {word}: largest thing over a letter in the last 12 frames: {worst[0]} px of {size} ({100*worst[0]/size:.2f} % of the letters), frame {n-12+worst[1]}; letters stand {min(con):.0f} to {max(con):.0f} levels above what is behind them")
    for x in (A[0],A[worst[1]],A[-1]): y=cv2.resize(x,(1200,max(60,int(x.shape[0]*1200/x.shape[1])))) if x.shape[1]>x.shape[0] else cv2.resize(x,(300,int(x.shape[0]*300/x.shape[1]))); y=cv2.copyMakeBorder(y,0,6,0,1200-y.shape[1],cv2.BORDER_CONSTANT); sheet.append(y)
cv2.imwrite(S+f'letters_{s}.png',np.vstack(sheet))
