"""Evaluate the stage's own procedural pigments on a grid with geometry nodes (no render): albedo maps as PNG."""
import sys; D="$WORK/bsmt/"
sys.path.insert(0,D+"new")
import bpy, numpy as np, subprocess
import basement_room_mats as mt
bpy.ops.wm.read_factory_settings(use_empty=True)
class Sink:
    def __init__(s,k): s.k=k; s.default_value=None; s.is_sink=True
class Fake:
    def __init__(s): s.inputs=Keys()
class Keys(dict):
    def __missing__(s,k): s[k]=Sink(k); return s[k]
cur={}
def new(name):
    nt=bpy.data.node_groups.new(name,"GeometryNodeTree"); cur["nt"]=nt; cur["b"]=Fake(); cur["links"]={}
    return None,nt,cur["b"]
on=mt._n
def n(nt,kind,**kw):
    if kind=="ShaderNodeNewGeometry":
        g=nt.nodes.new("GeometryNodeInputPosition"); return g
    if kind=="ShaderNodeMapping":
        a=nt.nodes.new("ShaderNodeVectorMath"); a.operation="MULTIPLY_ADD"
        class M: pass
        m=M(); m.inputs={"Vector":a.inputs[0],"Scale":a.inputs[1],"Location":a.inputs[2]}; m.outputs={"Vector":a.outputs[0]}; return m
    if kind=="ShaderNodeUVMap":
        g=nt.nodes.new("GeometryNodeInputPosition")
        class M: pass
        m=M(); m.outputs={"UV":g.outputs[0]}; return m
    if kind=="ShaderNodeBump": raise RuntimeError
    return on(nt,kind,**kw)
def link(nt,a,b):
    if isinstance(b,Sink): cur["links"][b.k]=a
    else: nt.links.new(a,b)
mt._new,mt._n,mt._link=new,n,link
mt._bump=lambda *a,**k:None
mt._spec=lambda *a:None
def ev(fn,P):
    fn(); nt=cur["nt"]
    nt.interface.new_socket(name="Geometry",in_out="INPUT",socket_type="NodeSocketGeometry"); nt.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    i,o=nt.nodes.new("NodeGroupInput"),nt.nodes.new("NodeGroupOutput"); s=nt.nodes.new("GeometryNodeStoreNamedAttribute"); s.data_type="FLOAT_COLOR"; s.domain="POINT"; s.inputs["Name"].default_value="c"
    nt.links.new(i.outputs[0],s.inputs["Geometry"]); nt.links.new(cur["links"]["Base Color"],s.inputs["Value"]); nt.links.new(s.outputs[0],o.inputs[0])
    me=bpy.data.meshes.new("g"); me.vertices.add(len(P)); me.vertices.foreach_set("co",P.astype(np.float32).ravel()); ob=bpy.data.objects.new("g",me); bpy.context.scene.collection.objects.link(ob)
    md=ob.modifiers.new("n","NODES"); md.node_group=nt
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    c=np.empty(len(P)*4,np.float32); e.attributes["c"].data.foreach_get("color",c); bpy.data.objects.remove(ob)
    return c.reshape(-1,4)[:,:3]
def grid(a0,a1,b0,b1,w,f):
    h=int(w*(b1-b0)/(a1-a0)); A,B=np.meshgrid(np.linspace(a0,a1,w),np.linspace(b1,b0,h)); return h,w,f(A.ravel(),B.ravel())
def png(name,c,h,w,light=(1,1,1)):
    c=np.clip(c*np.array(light),0,1); c=np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055); d=(c.reshape(h,w,3)*255).astype(np.uint8)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-i","-",D+name],input=d.tobytes(),check=True)
if __name__=="__main__":
    z=lambda a:np.zeros_like(a)
    h,w,P=grid(-1.6,2.6,0,2.34,1050,lambda a,b:np.stack([z(a)-2.9,-a+.5,b],1)); c=ev(lambda:mt.wall_concrete("m",paint=True),P); print("mint mean",c.mean(0)); png("pg_mint.png",c,h,w)
    h,w,P=grid(-2.9,3.0,0,2.34,1300,lambda a,b:np.stack([-a,z(a)-2.1,b],1)); c=ev(lambda:mt.wall_concrete("w"),P); print("wall mean",c.mean(0)); png("pg_wall.png",c,h,w)
    h,w,P=grid(-2.9,3.0,-2.1,3.0,1000,lambda a,b:np.stack([a,b,z(a)],1)); c=ev(mt.floor_concrete,P); print("floor mean",c.mean(0)); png("pg_floor.png",c,h,w)
    h,w,P=grid(0,1.4,1.5,2.0,1400,lambda a,b:np.stack([a,b,z(a)],1)); c=ev(mt.wool,P); print("wool mean",c.mean(0)); png("pg_wool.png",c,h,w)
