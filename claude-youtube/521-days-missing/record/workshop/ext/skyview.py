"""Draw a sky without a render: evaluate house_exterior_sky.colour in geometry nodes over a camera's pixels."""
import sys, os, math, numpy as np, bpy
H=os.path.dirname(os.path.abspath(__file__)); ST="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path[:0]=[ST,H]
import house_exterior_sky as sky
def rays(loc,aim,lens,shift,W=480):
    Hh=W*9//16
    f=np.array(aim,float)-np.array(loc,float); f/=np.linalg.norm(f)
    r=np.cross(f,[0,0,1.0]); r/=np.linalg.norm(r); u=np.cross(r,f)
    x=((np.arange(W)+.5)/W-.5)*36; y=(.5-(np.arange(Hh)+.5)/Hh)*36*9/16+shift*36
    X,Y=np.meshgrid(x,y)
    D=f*lens+X[...,None]*r+Y[...,None]*u
    return D/np.linalg.norm(D,axis=-1,keepdims=True)
def draw(spec,D,star_r):
    sh=D.shape[:2]; P=D.reshape(-1,3).astype(np.float32)
    me=bpy.data.meshes.new("p"); me.vertices.add(len(P)); me.vertices.foreach_set("co",P.ravel()); me.update()
    ob=bpy.data.objects.new("p",me); bpy.context.scene.collection.objects.link(ob)
    ng=bpy.data.node_groups.new("g","GeometryNodeTree")
    ng.interface.new_socket(name="G",in_out="INPUT",socket_type="NodeSocketGeometry"); ng.interface.new_socket(name="G",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    gi,go=ng.nodes.new("NodeGroupInput"),ng.nodes.new("NodeGroupOutput")
    pos=ng.nodes.new("GeometryNodeInputPosition")
    c=sky.colour(ng,pos.outputs[0],spec,star_r)
    sa=ng.nodes.new("GeometryNodeStoreNamedAttribute"); sa.data_type="FLOAT_COLOR"; sa.domain="POINT"; sa.inputs["Name"].default_value="c"
    ng.links.new(gi.outputs[0],sa.inputs[0])
    ng.links.new(c,[i for i in sa.inputs if i.name=="Value" and i.enabled][0]); ng.links.new(sa.outputs[0],go.inputs[0])
    m=ob.modifiers.new("m","NODES"); m.node_group=ng
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); at=ev.data.attributes["c"]
    a=np.zeros(len(P)*4,np.float32); at.data.foreach_get("color",a); a=a.reshape(*sh,4)[...,:3].copy()
    bpy.data.objects.remove(ob); return a
