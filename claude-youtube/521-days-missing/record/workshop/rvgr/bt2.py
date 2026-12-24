# girl_room build only: materials, dress, layers and coverage of the pictures (no render). Run under flock.
import sys, types
R="/home/user/cines-engine/claude-youtube/521-days-missing"
for p in (R+"/../noir-kit",R+"/scenes",R+"/scenes/stages"): sys.path.insert(0,p)
import bpy
import setkit as sk
sk.reset()
import girl_room as g
from mathutils import Vector
g.build()
sc=bpy.context.scene
bad=[n for n in ("wall","comforter","pillow_coral","leaf_round","leaf_trail","fairy_bulb") if n not in g.st.M]
print("BT missing",bad)
dg=bpy.context.evaluated_depsgraph_get()
for n in ("trail_leaves","coins_leaves","sill_leaves","trail_pot","coins_pot","sill_pot","fairy_wire","plant_pot","comforter"):
    ob=bpy.data.objects.get(n)
    if ob is None: print("BT none",n); continue
    bb=[ob.matrix_world@Vector(c) for c in ob.bound_box]
    print("BT",n,[tuple(round(f(v[i] for v in bb),3) for f in (min,max)) for i in range(3)])
print("BT uv",[u.name for u in bpy.data.objects["comforter"].data.uv_layers])
for n in g.CAMERAS:
    c=g.CAMERAS[n]; ob=sk.camera(c["loc"],c["aim"],lens=c["lens"]); ob["stage_camera"]=n; sc.camera=ob
    g.apply_camera(n)
for m in bpy.data.materials:
    if m.use_nodes:
        for l in m.node_tree.links:
            if not l.is_valid: print("BT bad link",m.name,l.from_node.name,l.to_node.name)
print("BT OK")
import traceback
try:
    sk.reset()
    import relay_void as rv
    rv.build()
    for n in ("phones_00","phone_one_on","line_1111"):
        c=rv.CAMERAS[n]; ob=sk.camera(c["loc"],c["aim"],lens=c["lens"]); ob["stage_camera"]=n; sc=bpy.context.scene; sc.camera=ob
        sc.render.resolution_x,sc.render.resolution_y=1920,1080
        rv.apply_camera(n); print("RV",n,rv.ll.groups(), sorted(rv.mix(n)[0]))
        print("RV meta", {k:v for k,v in (rv.frame_metadata(n,sc,(1920,1080)) or {}).items() if k in ("phone_box_px","clear_px")})
    for nm in ("first_case","phone_case","alone_case"):
        ob=bpy.data.objects[nm]; bb=[ob.matrix_world@Vector(c) for c in ob.bound_box]
        print("RV",nm,[tuple(round(f(v[i] for v in bb),4) for f in (min,max)) for i in range(3)])
    print("RV air",rv.air(rv.MIX["chain"]["air"],540).shape)
    for m in bpy.data.materials:
        if m.use_nodes:
            for l in m.node_tree.links:
                if not l.is_valid: print("RV bad link",m.name)
    print("RV OK")
except Exception:
    traceback.print_exc(); print("RV FAILED")
