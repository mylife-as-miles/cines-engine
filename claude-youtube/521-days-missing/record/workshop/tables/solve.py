import numpy as np, json
C=json.load(open('/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/evidence_table/final_page.corners.json'))
K=['top_left','top_right','bottom_right','bottom_left']; px=np.array([C['corners'][k] for k in K]); dz=np.array([C['depth_m'][k] for k in K])
w,h=.105,.1485
def proj(p):
    ax,ay,dist,el,yaw,turn,zc=p
    aim=np.array([ax,ay,0.]); e,y=np.radians(el),np.radians(yaw)
    loc=aim+dist*np.array([np.sin(y)*np.cos(e),-np.cos(y)*np.cos(e),np.sin(e)])
    f=(aim-loc)/np.linalg.norm(aim-loc); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f)
    t=np.radians(turn); R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
    L=np.array([[-w,h],[w,h],[w,-h],[-w,-h]])@R.T+np.array([.03,-.27]); P=np.c_[L,np.full(4,zc)]-loc
    z=P@f; k=50/36*1280
    return np.c_[640+k*(P@r)/z,360-k*(P@u)/z],z
def res(p): q,z=proj(p); return np.r_[(q-px).ravel(),(z-dz)*1000]
p=np.array([.06,-.28,.94,72.,1.5,-1.,.0005])
for it in range(200):
    r=res(p); J=np.array([(res(p+np.eye(7)[i]*1e-6)-r)/1e-6 for i in range(7)]).T
    d=np.linalg.lstsq(J.T@J+1e-9*np.diag(np.diag(J.T@J)),-J.T@r,rcond=None)[0]; p=p+d
    if np.abs(d).max()<1e-11: break
print(it,p.round(5)); print(res(p).round(3))
print('--- fixed turn -4')
for zc in (0.0002,0.001,0.0):
    def r2(q): return res(np.array([q[0],q[1],q[2],q[3],q[4],-4.0,zc]))
    q=np.array([.06,-.28,.94,72.,4.])
    for it in range(100):
        r=r2(q); J=np.array([(r2(q+np.eye(5)[i]*1e-6)-r)/1e-6 for i in range(5)]).T
        d=np.linalg.lstsq(J,-r,rcond=None)[0]; q=q+d
        if np.abs(d).max()<1e-10: break
    print(zc,q.round(5),r2(q).round(3))
