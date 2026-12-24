import sys; R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"; S="$WORK/bsmt/"
sys.path[:0]=[R+"/../../noir-kit",R]
import bpy, numpy as np, setkit as sk; sk.reset(); import cast_link
w=cast_link.place("teen","sit_floor"); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
F,N,T=[],[],[]; tag={"hair":1,"hoodie":2,"trousers":3,"shoes":4,"body":5,"phone":6}
for o in w.objects:
    if o.type not in("MESH","CURVES"): continue
    t=next((v for k,v in tag.items() if k in o.name.lower()),0); e=o.evaluated_get(dg); M=np.array(e.matrix_world)
    if o.type=="CURVES":
        P=np.empty(len(e.data.points)*3,np.float32); e.data.attributes["position"].data.foreach_get("vector",P); P=P.reshape(-1,3)@M[:3,:3].T+M[:3,3]; n=P-np.array([.165,-.15,.60]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
        F.append(P);N.append(n);T.append(np.full(len(P),1)); print(o.name,"hair",len(P),P.min(0),P.max(0)); continue
    m=e.to_mesh(); m.calc_loop_triangles(); V=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get("co",V); V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    I=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get("vertices",I); A=V[I.reshape(-1,3)]
    c=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); a=np.linalg.norm(c,axis=1)/2+1e-12; k=np.minimum(40,np.ceil(a/4e-6).astype(int)); j=np.repeat(np.arange(len(A)),k)
    r=np.random.rand(len(j),2); s=np.sqrt(r[:,:1]); P=A[j,0]*(1-s)+A[j,1]*s*(1-r[:,1:])+A[j,2]*s*r[:,1:]
    F.append(P);N.append((c/(2*a[:,None]))[j]);T.append(np.full(len(P),t)); print(o.name,t,len(P),V.min(0).round(3),V.max(0).round(3)); e.to_mesh_clear()
c,n,(a,b)=w.screen_world(); np.savez(S+"teen_pts2.npz",P=np.concatenate(F).astype(np.float32),N=np.concatenate(N).astype(np.float32),T=np.concatenate(T).astype(np.int8),c=np.array(c),n=np.array(n)); print("screen",c,n,a,b)
