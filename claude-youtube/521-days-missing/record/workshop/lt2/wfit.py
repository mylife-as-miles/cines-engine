"""where the words fall in the street frame (pixels at 1920x1080)"""
import sys, os
S = os.environ["S"]; R = S + "/dev/scenes/stages"; RT = os.environ["ROOT"]
sys.path[:0] = [R, RT + "/scenes", RT + "/scenes/stages", RT + "/../noir-kit"]
os.environ["TIME"] = "night"; sys.argv = ["x", "--", "lake_town", "street_night_word", "x"]
import bpy, numpy as np
from mathutils import Vector
import setkit as sk
sk.reset()
import lake_town as lt, lake_town_geo as g, lake_town_mats as mt
mt.materials("night") if False else None
import lake_town_words as lw
g.LIGHTS.clear(); lw.build()
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
c = lt.CAMERAS["street"]; co = sk.camera(c["loc"], c["aim"], c["lens"]); co.data.shift_y = c["shift_y"]; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
P = np.array(co.calc_matrix_camera(dg, x=1920, y=1080) @ co.matrix_world.inverted())
def px(V):
    q = np.c_[V, np.ones(len(V))] @ P.T; return np.stack([(q[:, 0] / q[:, 3] + 1) * 960, (1 - q[:, 1] / q[:, 3]) * 540, q[:, 3]], 1)
for nm, text, size, at in lw.ROWS:
    A = []
    for o in lw.PARTS:
        if o.name.startswith(f"word_{nm}_"):
            v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
            q = px(v); A.append((q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()))
    A = np.array(A); b = (A[:, 0].min(), A[:, 1].max(), A[:, 2].min(), A[:, 3].max())
    print(f"{text:14s} x {b[0]:.0f}..{b[1]:.0f} ({(b[1]-b[0])/19.2:.0f} % of the width)  y {b[2]:.0f}..{b[3]:.0f}; letters tall {np.round(A[:,3]-A[:,2]).astype(int).tolist()}")
li = bpy.data.objects["word_lamp"]; print("LAMP", tuple(li.location), [round(np.degrees(v)) for v in li.rotation_euler], "aims at", tuple((li.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()))
