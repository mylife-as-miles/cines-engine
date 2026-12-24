exec(open('$WORK/c18/edges.py').read().split("print('raw max'")[0])
def samp(img,x,y):
    x=x-0.5;y=y-0.5
    x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=x-x0;fy=y-y0
    return (img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy)
cen=P.mean(0)
for i in range(4):
    a,b=P[i],P[(i+1)%4]
    d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]])
    if np.dot(cen-(a+b)/2,n)<0: n=-n
    out=[]
    for t in (0.1,0.5,0.9):
        ws=[]
        for tt in np.linspace(t-0.04,t+0.04,9):
            p=a+(b-a)*tt; s=np.arange(-12,12.01,0.05)
            pr=samp(L,p[0]+n[0]*s,p[1]+n[1]*s)
            lo,hi=np.median(pr[:60]),np.median(pr[-60:])
            f=(pr-lo)/(hi-lo)
            i10=np.argmax(f>0.1);i90=np.argmax(f>0.9);ws.append((s[i90]-s[i10]))
        out.append(np.median(ws))
    print(names[i],'->',names[(i+1)%4],'10-90 width px at t=.1/.5/.9:',np.round(out,2))
