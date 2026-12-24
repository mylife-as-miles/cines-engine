import sys; W='$WORK/lines/'
sys.path.insert(0,W+'work/gfx3')
import numpy as np,math,time,shots_lines as L
C=L.Call(128/24); R=object.__new__(L.Rooms); R.C=C; R.pS=np.array([(q["w"]/2,q["w"]*9/32,q["k"],q["r"]["D"]) for q in C.g]); np.set_printoptions(precision=2,suppress=True)
print('k',[round(g['k'],3) for g in C.g],'asp',round(C.asp,3),'fov0',round(C.fov0,2))
for t in (0,.05,.1,.2,.3,.42,.6,.8,1.0,1.2,1.4,1.6,1.8,2.0,2.1,2.2,2.3,2.4,2.5,2.6,2.7,2.8,2.9,3.0,3.1,3.3,3.6,4.2,5.3):
    cam=C.view(t); ax=[C.axes(k,t) for k in range(3)]; S1,k1=L.thread(C.line1(t),260); S2,k2=L.thread(C.line2(t),420); h=C.light(t,S1[-1,3],S2[-1,3],k2); a=R._through(S1,1,ax[1],False); b=R._through(S1,0,ax[0],True); c=R._through(S2,0,ax[0],False); d=R._through(S2,2,ax[2],True); f=C.focus(t,cam); sw=[math.degrees(np.interp(t,C.sT,C.sA[i])) for i in range(3)]
    r=lambda q: '(%.2f %.2f @%.2f)'%q if q else '-'
    print('%.2f eye %s seen %s L1 %.1f L2 %.1f h1 %.2f h2 %.2f tip %.1f %.1f surge %.1f %.1f | L1: %s %s L2: %s %s | focus %.2f ap %.3f | swing %s'%(t,np.round(cam.eye,2),''.join('01'[int((cam.eye-q[0])@q[2]<-.03)] for q in ax),S1[-1,3],S2[-1,3],h[0],h[1],h[2],h[3],*h[4],r(a),r(b),r(c),r(d),f[0],f[1],' '.join('%.0f'%x for x in sw)))
t=time.process_time()
for i in range(50): L.thread(C.line1(1.),260); L.thread(C.line2(1.),420); [C.print_(k,1.) for k in range(3)]
print('python per moment %.1f ms'%((time.process_time()-t)*20))
