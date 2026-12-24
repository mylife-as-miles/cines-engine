import sys,math,numpy as np; sys.path.insert(0,'$WORK/ext')
from look import fwd
from PIL import Image
L=np.array([.2126,.7152,.0722]); R='/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/house_exterior/'
xs=np.concatenate([[0],np.geomspace(1e-4,30,500)]); C=fwd(np.stack([xs]*3,-1)); C=np.maximum.accumulate(C,0)
def lin(p): return np.stack([np.interp(p[...,i],C[:,i]+np.arange(len(xs))*1e-6,xs) for i in range(3)],-1)
def back(v): return np.stack([np.interp(v[...,i],xs,C[:,i]) for i in range(3)],-1)
LC=np.array((1,.79,.52)); dome=np.array((.022,.070,.124))*math.pi*.45; M0=1.30*np.array((.9,.95,1.)); M1=2.30*np.array((.65,.81,1.))
def spot(P,lp,p,n,aim,cone,blend):
    v=np.array(lp,float)-np.array(p,float); d=np.linalg.norm(v); v/=d; ax=np.array(aim,float); ax/=np.linalg.norm(ax)
    cs=-v@ax; ch=math.cos(math.radians(cone/2)); s=min(1,max(0,(cs-ch)/((1-ch)*blend))); return P/(4*math.pi)/d**2*max(0,v@np.array(n,float))*s*s*(3-2*s)
B=(21,2.72,7.1); A=(-36,-2.92,7.4); aimB=(-21,13-2.72,1.4-7.1)
def st(l): return "mean %.0f p90 %.0f p99 %.0f"%(l.mean(),np.percentile(l,90),np.percentile(l,99))
c=np.asarray(Image.open(R+'c1_wide_amber0_graded.png').convert('RGB')).astype(float); H=lin(c); print('c1 plate',st(c@L),'round trip',st(back(H)@L))
for hw in (8600,12000,16000,20000):
    v=H.copy(); yy,xx=np.mgrid[0:540,0:960]
    # house block: gable x195-282, front x282-474 (y 330-395)
    for x in range(192,476,4):
        if x<282: p,n,c0=(-6,12+8*(282-x)/88,1.6),(-1,0,0),.761
        else: p,n,c0=(-6+12*(x-282)/192,12,1.6),(0,-1,0),.571
        g=spot(hw,B,p,n,aimB,58,1.0)+spot(16000,B,p,n,(0,0,-1),158,.45)+spot(30000,A,p,n,(0,0,-1),170,.3)
        k=(M1*c0+g*LC+dome)/(M0*c0+dome); v[326:396,x:x+4]*=k
    out=back(v); l=out@L; print('house lamp %d W: whole frame %s | house %s'%(hw,st(l),st(l[326:396,192:476])),' gold on front at x=0: %.2f, at x=5: %.2f'%tuple(spot(hw,B,(q,12,1.6),(0,-1,0),aimB,58,1.0) for q in (0,5)))
    Image.fromarray(np.clip(out,0,255).astype(np.uint8)).crop((150,290,760,420)).resize((1220,260)).save('est_%d.png'%hw)
