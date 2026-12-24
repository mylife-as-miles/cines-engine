import sys, os
STAGES = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, os.path.dirname(STAGES)); sys.path.insert(0, STAGES)
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
sk.reset()
import leather_market as lm
lm.build(cast=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
c = lm.CAMERAS["purchase"]
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"])
bpy.context.view_layer.update()
lm.apply_camera("purchase")
H = lm._STATE["holders"]
P = {n: bpy.data.objects[n].matrix_world.translation for n in ("counter_tape", "counter_carriers", "counter_tag2", "counter_body")}
for n in ("Organiser", "Stallholder"):
    e = lm.eye_centre(H[n]); P[n + "_eye"] = e; P[n + "_chin"] = e - Vector((0, 0, 0.13))
P["bag_front_bottom"] = Vector((lm.BX, 4.74, 0.95)); P["counter_near_edge"] = Vector((1.6, 4.13, 0.905))
for k, p in P.items():
    v = world_to_camera_view(sc, cam, p)
    print("CHECK2", k, f"({v.x * 1280:.0f},{(1 - v.y) * 720:.0f})")
