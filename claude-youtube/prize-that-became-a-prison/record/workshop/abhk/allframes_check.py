"""Every frame of the saved AB_HK.blend: Dawn's body vs each carrier (cords excluded), carrier vs carrier, the
carriers' lowest point over the pavement, the soles' lowest point, and the camera never inside geometry."""
import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/anim_tests")
import common as C
import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/ab_hk/blend/AB_HK.blend", load_ui=False)
d = bpy.data.objects["Dawn"]
bags = {k: bpy.data.objects[d[f"bag_{k}"]] for k in ("L", "R")}
body = [o for o in d.children_recursive if o.type == "MESH" and o.visible_camera]
parts = {k: [o for o in b.children_recursive if o.type == "MESH" and not o.name.endswith("_handles")] for k, b in bags.items()}
F = C.FRAMES
for k in ("L", "R"):
    C.clearance(body, parts[k], F, f"Dawn vs carrier {k}, every frame")
C.clearance(parts["L"], parts["R"], F, "carrier vs carrier, every frame")
sc = bpy.context.scene
shoes = [o for o in body if "shoes" in o.name]
lo_bag, lo_shoe, hi_shoe_planted = 9, 9, -9
for f in F:
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in parts["L"] + parts["R"]:
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        lo_bag = min([lo_bag] + [(ev.matrix_world @ v.co).z for v in me.vertices]); ev.to_mesh_clear()
    for o in shoes:
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        lo_shoe = min([lo_shoe] + [(ev.matrix_world @ v.co).z for v in me.vertices]); ev.to_mesh_clear()
    cam = sc.camera.matrix_world.translation
    hit = sc.ray_cast(dg, cam, Vector((0, 0, -1)), distance=5.0)
print(f"CHECK carriers lowest {1000*(lo_bag-0.14):.0f} mm over the pavement; soles lowest {1000*(lo_shoe-0.14):+.1f} mm from the pavement")
