import bpy, sys
sys.path.insert(0,"/home/user/cines-engine/claude-youtube/521-days-missing/scenes"); sys.path.insert(0,"/home/user/cines-engine/claude-youtube/noir-kit")
import numpy as np, cast_link
for pose in ("sit_floor","stand"):
    bpy.ops.wm.read_factory_settings(use_empty=True); who=cast_link.place("teen",pose)
    for o in who.objects:
        if o.type=="CURVES":
            d=o.data; n=len(d.curves); m=len(d.points); r=np.empty(m,np.float32)
            a=d.attributes.get("radius")
            if a: a.data.foreach_get("value",r)
            P=np.empty(m*3,np.float32); d.attributes["position"].data.foreach_get("vector",P); P=P.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]
            print(pose,o.name,"curves",n,"points",m,"radius mm min %.4f mean %.4f max %.4f"%(r.min()*1e3,r.mean()*1e3,r.max()*1e3),[x.name for x in d.attributes],[x.type for x in o.modifiers],[x.name for x in d.materials],"world scale",[round(v,3) for v in o.matrix_world.to_scale()])
            k=m//n; q=P.reshape(n,k,3) if m%n==0 else None
            if q is not None:
                L=np.linalg.norm(np.diff(q,axis=1),axis=2).sum(1); print("  strand length m: mean %.3f p90 %.3f"%(L.mean(),np.percentile(L,90)),"tip z: p5 %.3f p50 %.3f"%(np.percentile(q[:,-1,2],5),np.percentile(q[:,-1,2],50)))
                for z0 in np.arange(0.3,0.75,0.05) if pose=="sit_floor" else np.arange(1.25,1.7,0.05):
                    s=(P[:,2]>z0)&(P[:,2]<z0+0.05); print("   z %.2f points %6d  x %.2f..%.2f y %.2f..%.2f"%(z0,s.sum(),*(np.percentile(P[s,0],[2,98]) if s.any() else (0,0)),*(np.percentile(P[s,1],[2,98]) if s.any() else (0,0))))
    print([ (o.name,o.type,[m.type for m in o.modifiers]) for o in who.objects])
