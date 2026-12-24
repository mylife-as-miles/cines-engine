import sys, json, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
sk.reset()
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
P = {
 "win_TL": (1.62, 3.6, 2.18), "win_BR": (2.88, 3.6, 1.02), "win_BL": (1.62, 3.6, 1.02), "win_TR": (2.88, 3.6, 2.18),
 "lamp_head": (0.6, 3.3, 1.16), "lamp_base": (0.36, 3.43, 0.77),
 "plug": (0.98, 3.2, 0.77), "phone": (1.06, 3.2, 0.77),
 "pack_top": (1.2, 2.53, 0.47), "pack_base": (1.2, 2.53, 0.01),
 "chair_rail": (0.77, 2.37, 0.9), "chair_foot": (0.93, 2.47, 0.0),
 "bedfoot_L": (1.52, 1.55, 0.45), "bedfoot_R": (2.98, 1.55, 0.45), "pillow": (2.25, 3.35, 0.78),
 "stand": (3.26, 3.36, 0.56), "ceil_back": (1.75, 3.6, 2.44), "desk_L": (0.12, 3.03, 0.76),
 "door_hinge_top": (3.2, 0.0, 2.03), "jamb_L": (2.38, -0.07, 1.0), "floor_in": (2.7, 0.5, 0.0),
}
cams = json.loads(sys.argv[sys.argv.index("--") + 1])
for name, c in cams.items():
    cam = sk.camera(c["loc"], c["aim"], lens=c["lens"])
    sc.camera = cam
    bpy.context.view_layer.update()
    out = []
    for k, p in P.items():
        v = world_to_camera_view(sc, cam, Vector(p))
        if v.z <= 0: continue
        tag = "" if (0 <= v.x <= 1 and 0 <= v.y <= 1) else " OUT"
        out.append(f"{k} {v.x:.2f},{v.y:.2f}{tag}")
    print(name, "|", "; ".join(out))
