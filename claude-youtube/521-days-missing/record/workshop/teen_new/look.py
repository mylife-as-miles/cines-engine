"""quick look at a pose or a finished .blend, always fully dressed, from behind.  look.py <pose|file.blend> out.png yaw,yaw [height] [focus z] [width m]"""
import sys,os,math
sys.path.insert(0,"/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]
what,out,yaws=a[0],a[1],[float(v) for v in a[2].split(",")]; h=float(a[3]) if len(a)>3 else 1.2; fz=float(a[4]) if len(a)>4 else .75; wide=float(a[5]) if len(a)>5 else 1.35
import beyond_rig as br
if what.endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=what)
else:
    # she is never rendered without her clothes: the editor's own rigged garments stay on for every pose check
    import assemble,poses
    bpy.ops.wm.read_factory_settings(use_empty=True)
    holder,arm,meshes=br.load(os.path.join(assemble.OUT,"editor","teen-a.glb"),"teen")       # the export that wears hoodie, jeans and boots
    body=bpy.data.objects["teen_Fitted_body"]; body=bpy.data.objects["teen_Fitted_body"]
    poses.apply("teen",what,holder,arm,type("B",(),{"obj":body}),[]); bpy.context.view_layer.update(); br.ground(holder,[o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith("teen")])
def garments(*keys): return [o for o in bpy.data.objects if o.type=="MESH" and any(k in o.name.lower() for k in keys)]
print("MESHES",[o.name for o in bpy.data.objects if o.type=="MESH"])
TOP=garments("hoodie","sweat","top","shirt","jacket"); LEGS=garments("cargo","jean","trouser","pants")
if not TOP or not LEGS: sys.exit("REFUSED: she is not dressed; nothing rendered")
for o in TOP+LEGS: o.hide_render=False
if os.environ.get("LIGHT_TOP"):                                  # a pale top shows where hair and hood lie over each other
    for o in TOP:
        for s in o.material_slots:
            nt=s.material.node_tree
            for n in nt.nodes:
                if n.type=="BSDF_PRINCIPLED":
                    for l in list(n.inputs["Base Color"].links): nt.links.remove(l)
                    n.inputs["Base Color"].default_value=(.75,.76,.77,1)
sc=bpy.context.scene
for o in bpy.data.objects:
    if o.type=="MESH" and any(k in o.name.lower() for k in("eye","lash","brow","teeth")): o.hide_render=True
    if o.type in("LIGHT","CAMERA"): bpy.data.objects.remove(o,do_unlink=True)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.32,.34,.38,1); w.node_tree.nodes["Background"].inputs[1].default_value=.7
def sun(rot,e,c):
    l=bpy.data.lights.new("s","SUN"); l.energy=e; l.angle=.2; l.color=c; ob=bpy.data.objects.new("s",l); ob.rotation_euler=rot; sc.collection.objects.link(ob)
sun((math.radians(-50),0,math.radians(35)),2.6,(1,.9,.8)); sun((math.radians(-60),0,math.radians(-120)),1.2,(.7,.8,1))
cam=bpy.data.cameras.new("c"); cam.lens=50; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine="CYCLES"; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.render.resolution_x=620; sc.render.resolution_y=700; sc.view_settings.view_transform="AgX"
d=wide*50/36*700/620
for y in yaws:
    assert 95<y%360<265,"from behind only"
    r=math.radians(y); c=Vector((0,0.05,fz)); p=c+Vector((math.sin(r)*d,-math.cos(r)*d,0)); p.z=h
    co.location=p; co.rotation_euler=(c-p).to_track_quat("-Z","Y").to_euler()
    sc.render.filepath=out.replace(".png",f"_{int(y)}.png"); bpy.ops.render.render(write_still=True)
