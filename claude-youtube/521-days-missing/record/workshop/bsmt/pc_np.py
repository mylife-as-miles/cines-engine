import sys, types, time, resource, math; sys.modules["bpy"]=types.ModuleType("bpy"); S="$WORK/bsmt/"; sys.path.insert(0,S+"new")
import numpy as np, basement_room_close as cl
t=time.time(); g=cl.grid(); P=g["P"]; print("grid %.1f s, %d points, %d quads, GB %.2f"%(time.time()-t,len(P),len(g["F"]),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6))
print("z %.4f..%.4f"%(P[:,2].min(),P[:,2].max()),"nan",np.isnan(P).any(),"normals up under the phone",g["N"][cl.phone_distance(P[:,0],P[:,1])<0].mean(0).round(3))
for k in ("cloth","yarn","place"): print(k,g[k].min(0).round(3),g[k].max(0).round(3))
loc,aim=cl.camera((0,0,cl.DISPLAY_Z)); loc,aim=np.array(loc),np.array(aim); f=(aim-loc)/np.linalg.norm(aim-loc); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f)
def pj(W): q=np.asarray(W)-loc; z=q@f; return .5+q@r/z*cl.LENS/36,.5-q@u/z*cl.LENS/20.25,z
h=math.radians(cl.HEAD); w,l=cl.DISPLAY[0]/2,cl.DISPLAY[1]/2; D=np.array([(x*math.cos(h)-y*math.sin(h),x*math.sin(h)+y*math.cos(h),cl.DISPLAY_Z) for x,y in ((-w,l),(w,l),(w,-l),(-w,-l),(0,0))]); W=cl._world(D,(0,0)); x,y,z=pj(W); print("display x",x.round(3),"y",y.round(3),"depth",z.round(3)); print("width %.3f middle %.3f %.3f"%(np.ptp(x[:4]),(x[:4].max()+x[:4].min())/2,(y[:4].max()+y[:4].min())/2), "eye height %.3f m"%loc[2])
X,Y,Z=pj(cl._world(P,(0,0))); far=P[:,1]>.12
print("fold's line down the frame:",[round(float(Y[far&(np.abs(X-c)<.01)].min()),3) for c in (.02,.25,.5,.75,.98)]); print("covers x %.2f..%.2f, y to %.2f; at the bottom corners %.2f %.2f"%(X.min(),X.max(),Y.max(),X[(np.abs(Y-.98)<.02)].min(),X[(np.abs(Y-.98)<.02)].max()),"at the fold %.2f..%.2f"%(X[Y<.12].min(),X[Y<.12].max()))
e=P[g["F"]]; s=np.linalg.norm(e[:,0]-e[:,1],axis=1); print("longest quad side %.2f mm"%(s.max()*1000)); red=g["cloth"][:,2]>.9; print("red thin line passes the phone's end by %.1f mm"%(1000*cl.phone_distance(P[red,0],P[red,1]).min()))
