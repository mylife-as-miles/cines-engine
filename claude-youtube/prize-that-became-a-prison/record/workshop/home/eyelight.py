import sys, os, random
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit")); sys.path.insert(0, S); sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector, Matrix
import setkit as sk
sk.reset()
import home
home.build(cast=True)
cam = Vector(home.CAMERAS["kitchen"]["loc"])
scr = bpy.data.objects["lap_screen"]
sw, sh = home.st.LAP_W - 0.028, home.st.LID_H - 0.034
random.seed(1)
lpts = [scr.matrix_world @ Vector(((random.random() - 0.5) * sw, (random.random() - 0.5) * sh, 0.0)) for _ in range(24)]
rig = bpy.data.objects["Dawn_rig"]
pb = rig.pose.bones["DEF-spine.006"]
hc = rig.matrix_world @ ((pb.head + pb.tail) / 2)
def measure(tag):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for n in ("Dawn_body_eye0", "Dawn_body_eye1"):
        o = bpy.data.objects[n]
        mw = o.matrix_world
        c = sum((mw @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
        seen, lit = 0, 0.0
        for v in o.data.vertices:
            p = mw @ v.co
            nrm = (p - c).normalized()
            if nrm.dot((cam - p).normalized()) < 0.2:
                continue
            hit, loc, *_r, ob, _m = bpy.context.scene.ray_cast(dg, cam, (p - cam).normalized())
            if not hit or ob.name != n or (loc - p).length > 0.004:
                continue
            seen += 1
            q = p + nrm * 0.0005
            ok = 0
            for L in lpts:
                if nrm.dot((L - q).normalized()) <= 0:
                    continue
                h2, l2, *_x = bpy.context.scene.ray_cast(dg, q, (L - q).normalized(), distance=(L - q).length - 0.01)
                ok += 0 if h2 else 1
            lit += ok / len(lpts)
        print(f"EYELIGHT {tag} {n}: camera-visible points {seen}, mean fraction of the screen they see {lit / max(seen, 1):.2f}", flush=True)
measure("as built")
for n in ("Dawn_body_eye0", "Dawn_body_eye1"):
    o = bpy.data.objects[n]
    mw = o.matrix_world.copy()
    c = sum((mw @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    off = (c - hc).normalized() * 0.003
    o.matrix_world = Matrix.Translation(off) @ mw
measure("eyes 3 mm forward")
