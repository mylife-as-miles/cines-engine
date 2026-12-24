import sys, math, os
S = os.environ["S"]; R = S + "/dev/scenes/stages"; RT = os.environ["ROOT"]
sys.path[:0] = [R, RT + "/scenes", RT + "/../noir-kit"]
os.environ["TIME"] = "night"; sys.argv = ["x", "--", "lake_town", "street_night", "x"]
import bpy, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
import setkit as sk
sk.reset()
import lake_town as lt
lt.build()
c = lt.CAMERAS["street"]; co = sk.camera(c["loc"], c["aim"], c["lens"]); lt.apply_camera("street"); sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
for cc in sc.collection.children: cc.hide_viewport = cc.hide_render
bpy.context.view_layer.update()
eye = Vector(c["loc"])
rows = []
for l in lt.g.LIGHTS:
    o = l["ob"]; p = o.matrix_world.translation
    if o.users_collection and o.users_collection[0].hide_render: continue
    q = w2c(sc, co, p); rows.append(((p - eye).length, o.name, o.data.type, l["group"], round(o.data.energy, 1), tuple(round(v, 1) for v in p), tuple(round(v, 2) for v in o.data.color), (round(q.x * 1920), round((1 - q.y) * 1080), round(q.z, 1)), round(math.degrees(o.data.spot_size)) if o.data.type == "SPOT" else ""))
for r in sorted(rows)[:40]: print("L", round(r[0], 1), *r[1:])
# the cars: name, where, px of their lamps
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if ("tail" in o.name or "head" in o.name or "plate" in o.name) and o.type == "MESH" and o.users_collection and not o.users_collection[0].hide_render:
        p = o.matrix_world.translation; q = w2c(sc, co, p)
        if 0 < q.x < 1 and 0 < q.y < 1 and 0 < q.z < 90: print("CAR", o.name, tuple(round(v, 1) for v in p), "px", round(q.x * 1920), round((1 - q.y) * 1080), "d", round(q.z, 1))
def px(p): q = w2c(sc, co, Vector(p)); return round(q.x * 1920), round((1 - q.y) * 1080), round(q.z, 2)
for x in (40, 38, 36, 34, 30, 26):
    print("ROAD x", x, [("y", y, px((x, y, -0.148 + 0.075 * (1 - (abs(y + 17.2) / 4) ** 2)))) for y in (-21.2, -19, -17.2, -15, -13.2)])
