# times and screen places of what a viewer sees, out of the shots' own code (no picture is drawn)
import sys; from unittest.mock import MagicMock
W='$WORK/lines/work/gfx3'; sys.path.insert(0,W)
import numpy as np, shots_lines as L
g=MagicMock(); g.w,g.h=1920,1080; got={}
L.Reach.draw=lambda s,fbo,cam,t,j,sub,f,a: got.__setitem__('cam',cam); L.Ring.frame=lambda s,view,state,t,sub: got.update(view=view,state=state,R=s)
g.frame=lambda draw,t,sub: draw(None,t,(0,0))
def scr(cam,p): d=np.asarray(p,float)-cam.eye; z=d@cam.f; return round(float(.5+.5*(d@cam.r)/z*cam.lens*9/16),3), round(float(.5-.5*(d@cam.u)/z*cam.lens),3), round(float(z),2)
if __name__=='__main__':
    # 05-05
    R={}; init=L.Reach.__init__
    def keep(s,*a): init(s,*a); R['h']=s.H
    L.Reach.__init__=keep; shot=L.make('v2-05-05',g,4.5); h=R['h']; print('05-05 bundles cut at',np.round(np.sort(h.td),3).tolist())
    k=0; o=np.argsort(h.td,kind='stable')
    for t,n in L.CUTS:
        i=o[k:k+n]; k+=n; t0=h.td[i].min(); shot(t0,1); c,Ro=h.pose(t0); x=[scr(got['cam'],c+np.r_[h.rp[j],0]@Ro.T)[:2] for j in i]; m=np.isin(h.b[:-1],i); print('  word',t,'bundles',n,'first strand %.3f last strand %.3f'%(h.tds[:-1][m].min(),h.tds[:-1][m].max()),'roots at',x,'mean x %.2f'%np.mean([q[0] for q in x]))
    T=np.arange(3.3,4.5,1/480); z=np.array([h.pose(t)[0][2] for t in T]); v=np.gradient(z,T); a=np.gradient(v,T); lo=T[1:-1][(z[1:-1]<z[:-2])&(z[1:-1]<z[2:])]; print('  phone height',[(round(float(t),2),round(float(np.interp(t,T,z)),3)) for t in np.arange(3.3,4.5,.05)]); print('  turning points (lowest)',np.round(lo,3).tolist(),'fastest down %.3f'%T[v.argmin()],'hardest catch %.3f'%T[a.argmax()]); 
    for t in (3.49,3.6,3.7,3.8,3.9): shot(t,1); print('   phone x,y at',t,scr(got['cam'],h.pose(t)[0]))
    # 05-13
    shot=L.make('v2-05-13',g,4.125); shot(1.,1); B=got['state'](1.)['hook']; st=B.st; T=np.arange(.6,4.1,1/480); hd=np.array([st(t)['head'] for t in T]); W_=np.array([st(t)['W'] for t in T]); he=np.array([st(t)['heat'] for t in T]); ey=np.array([got['view'](t)[0].eye[1] for t in T])
    f=lambda c: float(T[np.argmax(c)]); P=lambda s: np.array([np.interp(s,B.L,B.P[:,j]) for j in range(3)])
    t=[('tear begins to glow',f(he>0),(.27,B.SY,1.55)),('tear opens',f(W_>0),(.27,B.SY,1.55)),('head leaves her',f(hd>B.s1-.02),P(B.s1)),('head goes through the tear',f(hd>=B.sY),P(B.sY)),('we go through',f(ey>B.SY-.03),P(B.sY)),('head arrives in the bubble',f(hd>=B.s2-1e-3),P(B.s2)),('the bubble answers',st(2.)['hit'],P(B.s2))]
    for n,q,p in t: print('05-13 %-28s %.3f'%(n,q),scr(got['view'](q)[0],p))
    (x,y,z,a),hs,bubs=B.panes[0]; 
    for u,w,hw,col,t0 in bubs:
        if t0: ax=np.array([np.cos(a),np.sin(a),0]); n=np.array([np.sin(a),-np.cos(a),0]); print('  bubble opens %.2f'%t0,'hers' if col[0]>.9 else 'the other\'s',scr(got['view'](t0+.08)[0],np.array([x,y,z+.035*np.sin(t0*.8+x*3)])+ax*u+n*.3+(0,0,w)))
    # 05-08 and 07-02
    for s,d in (('v2-05-08',4.2083),('v2-07-02',2.3333)):
        shot=L.make(s,g,d); shot(1.,1); R_=got['R']; ta=got['state'](1.)['talk']; print(s,'lights leave/land',[(round(a,3),i,j,round(a+f_,3),scr(got['view'](a)[0],R_.base[i]+(0,0,1.))[0],scr(got['view'](a+f_)[0],R_.base[j]+(0,0,1.))[0]) for a,i,j,f_,u in ta])
        T=np.arange(0,d,1/96); Y=np.array([np.broadcast_to(got['state'](t)['turn'],10) for t in T]); V=np.abs(np.gradient(Y,T,axis=0)); print('  turning fastest',[(j,round(float(T[V[:,j].argmax()]),2),round(float(np.degrees(V[:,j].max())))) for j in range(10) if V[:,j].max()>.5], 'x of 5 at 3.5' if s=='v2-05-08' else '', scr(got['view'](3.5 if s=='v2-05-08' else 1.)[0],R_.base[5]+(0,0,.7))[0])
    # 07-11
    C=L.Call(128/24); T=np.arange(0,5.3,1/480)
    ed=lambda t,i,sg: C.pane(i,t)[0]+sg*np.array([np.cos(C.pane(i,t)[1]),-np.sin(C.pane(i,t)[1]),0])*C.g[i]['w']/2
    L1=lambda t: C.line1(t)
    t_edge=next(t for t in T if t>0 and 0<scr(C.view(t),ed(t,1,-1))[0]); t_h=next(t for t in T if C.h1(t)>=1.); print('07-11 left edge of the glass comes into the picture %.3f'%t_edge,'edge of the second room %.3f'%next(t for t in T if t>0 and 0<scr(C.view(t),ed(t,0,1))[0]),'light reaches the mother %.3f'%t_h,'x',scr(C.view(t_h),C.line1(t_h)[-1]))
    for i in range(3): print('  flash %.2f'%C.FL[i],'glass centre x',scr(C.view(C.FL[i]),C.print_(i,C.FL[i])[0])[0],'print lands %.2f'%C.LAND[i],'x',scr(C.view(C.LAND[i]),C.print_(i,C.LAND[i])[0])[0])
    o=[C.pane(1,t)[1] for t in T]; print('  doors begin',round(float(T[np.argmax(np.array(o)>o[0]+np.radians(.5))]),3),'swing fastest %.3f'%T[np.gradient(o,T).argmax()],'prints go',C.GO,'end of the line arrives %.3f'%C.TA,'x',scr(C.view(C.TA),C.line2(C.TA)[4+5]),'light at the telephone %.3f'%(C.TA+.20),'x',scr(C.view(C.TA+.20),C.line2(C.TA+.20)[-1]))
