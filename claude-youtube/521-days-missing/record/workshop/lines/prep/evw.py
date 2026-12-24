import sys,json,os; sys.path.insert(0,'$WORK/lines/prep')
import numpy as np; from ev import L,g,got,scr
OUT='/home/user/cines-engine/claude-youtube/521-days-missing/gfx3/events'; os.makedirs(OUT,exist_ok=True); r=lambda v,n=2: round(float(v),n); X=lambda c,p: r(min(1,max(0,scr(c,p)[0])))
first=lambda T,f: float(next(t for t in T if f(t)))
def save(s,e):
    assert len(e)<=6 and all(0<=q[2]<=1 and 0<=q[3]<=1 for q in e) and [q[0] for q in e]==sorted(q[0] for q in e)
    open(f'{OUT}/{s}.json','w').write('[\n'+',\n'.join('  '+json.dumps(q) for q in e)+'\n]\n' if e else '[]\n'); print(s,open(f'{OUT}/{s}.json').read())
# 05-05: the cuts and the drop
R={}; init=L.Reach.__init__
def keep(s,*a): init(s,*a); R['h']=s.H
L.Reach.__init__=keep; shot=L.make('v2-05-05',g,4.5); h=R['h']; o=np.argsort(h.td,kind='stable'); C=[]; k=0
for t,n in L.CUTS: i=o[k:k+n]; k+=n; t0=h.td[i].min(); shot(t0,1); c,Ro=h.pose(t0); C.append((r(t0),r(h.td[i].max()),r(np.mean([scr(got['cam'],c+np.r_[h.rp[j],0]@Ro.T)[0] for j in i]))))
T=np.arange(3.3,4.5,1/480); z=np.array([h.pose(t)[0][2] for t in T]); a=np.gradient(np.gradient(z,T),T); tc=T[a.argmax()]; shot(tc,1); lo=T[z.argmin()]
save('v2-05-05',[[C[0][0],'two bundles of lines are cut at the phone',C[0][2],.35],[C[1][0],'two more bundles are cut',C[1][2],.4],[C[2][0],'three more bundles are cut',C[2][2],.5],[C[3][0],f'the big cut: seven bundles go one after the other, the last at {C[3][1]}',C[3][2],1.],
  [C[6][0],f'the last three bundles are cut, only her line is left (smaller cuts before it: four at {C[4][0]}, three at {C[5][0]})',C[6][2],.7],[r(tc),f'the phone drops into her line and the line takes its weight, lowest point at {r(lo)}',X(got['cam'],h.pose(tc)[0]),.9]])
save('v2-05-08',[])
# 05-13: the tear, the line, the touch-down
shot=L.make('v2-05-13',g,4.125); shot(1.,1); B=got['state'](1.)['hook']; V=got['view']; T=np.arange(.6,4.1,1/480); P=lambda s: np.array([np.interp(s,B.L,B.P[:,j]) for j in range(3)])
t1=first(T,lambda t: B.st(t)['W']>0); t2=first(T,lambda t: B.st(t)['head']>=B.sY); t3=first(T,lambda t: V(t)[0].eye[1]>B.SY-.03); t4=B.st(2.)['hit']; (x,y,zz,an),hs,bb=B.panes[0]
def bub(n): u,w,hw,col,t0=[b for b in bb if b[4]][n]; ax=np.array([np.cos(an),np.sin(an),0]); nn=np.array([np.sin(an),-np.cos(an),0]); return t0,X(V(t0+.08)[0],np.array([x,y,zz+.035*np.sin(t0*.8+x*3)])+ax*u+nn*.3+(0,0,w))
save('v2-05-13',[[r(t1),'a narrow tear opens in the dark behind her',X(V(t1)[0],(.27,B.SY,1.55)),.4],[r(t2),'her line goes through the tear',X(V(t2)[0],P(B.sY)),.5],[r(t3),'we go through behind her line, into the other app',.5,.5],[r(t4),'her line touches down on an empty bubble, the bubble lights up',X(V(t4)[0],P(B.s2)),.9],
  [bub(1)[0],'a bubble opens in answer, empty',bub(1)[1],.35],[bub(2)[0],f'her next bubble opens, empty (one more in answer at {bub(3)[0]}, at the lower edge of the picture)',bub(2)[1],.35]])
# 07-02: the ring of dark backs
shot=L.make('v2-07-02',g,56/24); shot(1.,1); V=got['view']; R_=got['R']; talk=[q for q in got['state'](1.)['talk'] if 1.17<q[0]<1.5]; hd=lambda t,i: scr(V(t)[0],R_.base[i]+(0,0,1.)); see=lambda q: 0<q[0]<1 and q[2]>0
turn=sorted((.62+.05*((i*3)%10)+.21,i) for i in range(10)); turn=[(t,i) for t,i in turn if see(hd(t,i))]; s0,s1=talk[0][0],talk[-1][0]; l0,l1=min(q[0]+q[3] for q in talk),max(q[0]+q[3] for q in talk)
save('v2-07-02',[[r(turn[0][0]),f'one after the other they turn their dark backs, the last at {r(turn[-1][0])}',r(hd(*turn[0])[0]),.25],[r(s0),f'sending: a light leaves every head, ten within {r(s1-s0)} s',r(np.mean([hd(s0,i)[0] for i in range(10) if see(hd(s0,i))])),.6],[r(l0),f'the ten lights land on other heads, the last at {r(l1)}',r(np.mean([hd(l0,q[2])[0] for q in talk if see(hd(l0,q[2]))])),.35]])
# 07-11: the two ends of the call, the pictures, the third room
C=L.Call(128/24); T=np.arange(0,5.3,1/480); ed=lambda t,i,sg: C.pane(i,t)[0]+sg*np.array([np.cos(C.pane(i,t)[1]),-np.sin(C.pane(i,t)[1]),0])*C.g[i]['w']/2
t0=first(T[1:],lambda t: scr(C.view(t),ed(t,0,1))[0]>0); t1=first(T,lambda t: C.h1(t)>=1); pr=lambda t,i: X(C.view(t),C.print_(i,t)[0]); F=C.FL; D=C.LAND; w=('first','second','third'); o=[C.pane(1,t)[1] for t in T]; tq=T[np.gradient(o,T).argmax()]; te=C.TA+.20
save('v2-07-11',[[r(t0),f'the picture comes away as a sheet of glass and splits: the other end of the call opens on the left; her line reaches the mother at {r(t1)} (x {X(C.view(t1),C.line1(t1)[-1])})',.12,.5]]+
  [[F[i],f'soft flash, the {w[i]} picture comes off the glass; it lands softly on the line at {D[i]} (x {pr(D[i],i)})',pr(F[i],i),(.6,.5,.65)[i]] for i in range(3)]+
  [[C.GO,f'the two rooms swing open like a double door and the pictures go through between them (fastest at {r(tq)})',.5,.8],[r(C.TA),f'the end of the line comes down in the third room; its light runs over the table to the telephone, there at {r(te)} (x {X(C.view(te),C.line2(te)[-1])})',X(C.view(C.TA),C.line2(C.TA)[9]),.5]])
