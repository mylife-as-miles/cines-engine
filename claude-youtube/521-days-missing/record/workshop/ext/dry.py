import sys,time,types; t=time.time()
sys.dont_write_bytecode=True
ST="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"; sys.path[:0]=[ST+"/stages",ST,"/home/user/cines-engine/claude-youtube/noir-kit"]
import bpy, importlib
import setkit as sk
name=sys.argv[sys.argv.index("--")+1]
sk.reset() if hasattr(sk,"reset") else bpy.ops.wm.read_factory_settings(use_empty=True)
mod=importlib.import_module(name)
mod.build(cast=False)
print("built %.0fs"%(time.time()-t))
tot=0
for o in bpy.data.objects:
    if o.type=="MESH": tot+=len(o.data.vertices)
big=sorted(((len(o.data.vertices),o.name) for o in bpy.data.objects if o.type=="MESH"),reverse=True)[:14]
print("verts",tot,big)
calls=[]
if hasattr(mod.sk.render,"_orig"): mod.sk.render._orig=None
for n,c in mod.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    f=c.get("focus"); f=f if f and f in bpy.data.objects else None
    cam=sk.camera(c["loc"],c["aim"],lens=c.get("lens",35),focus=f,fstop=c.get("fstop",4)); cam["stage_camera"]=n
    mod.apply_camera(mod.which_camera())
    w=bpy.data.worlds.new("w"); bpy.context.scene.world=w
    if hasattr(mod,"_pre"): mod._pre(bpy.context.scene)
bad=[]
for m in list(bpy.data.materials)+list(bpy.data.worlds):
    nt=m.node_tree
    if not nt: continue
    for l in nt.links:
        if not l.is_valid: bad.append((m.name,l.from_node.name,l.to_node.name))
print("invalid links",bad[:10])
import resource; print("maxrss GB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
