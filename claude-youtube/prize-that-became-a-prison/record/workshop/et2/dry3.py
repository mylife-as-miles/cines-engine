import importlib, os, sys, math
STAGES = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, os.path.dirname(STAGES)); sys.path.insert(0, STAGES)
import bpy, bmesh
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
import setkit as sk
sk.reset()
mod = importlib.import_module("evidence_table")
mod.build(cast=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
dg = bpy.context.evaluated_depsgraph_get()
c = mod.CAMERAS["purses"]
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"])
lampo = bpy.data.objects["desk-lamp"]
lm = [m for m in lampo.children_recursive if m.type == "MESH"][0]
def lamp_pts():
    mw = lm.matrix_world
    return [mw @ v.co for v in lm.data.vertices]
for cand in [(-0.80, -0.40, -57.0), (-0.84, -0.38, -58.0), (-0.86, -0.42, -55.0), (-0.80, -0.48, -52.0), (-0.90, -0.40, -56.0)]:
    mod.LAMP["ch04"] = cand
    mod.apply_camera("purses")
    bpy.context.view_layer.update()
    uv = [world_to_camera_view(sc, cam, p) for p in lamp_pts()]
    inside = [p for p in uv if 0 <= p.y <= 1 and p.z > 0 and p.x >= 0]
    mx = max((p.x for p in uv if 0 <= p.y <= 1 and p.z > 0), default=-9)
    # irradiance proxy at the bag fronts and the receipt from the spot (spot cone + inverse square + incidence)
    spot = bpy.data.objects["lamp_spot"]
    sp = spot.matrix_world.translation
    ax = -(spot.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    half = spot.data.spot_size / 2
    c0 = math.cos(half)
    def E(p, n):
        l = sp - p; d = l.length; l = l / d
        t = max(0, min(1, (ax.dot(-l) - c0) / (spot.data.spot_blend * (1 - c0))))
        return spot.data.energy * t * t * (3 - 2 * t) * max(0, n.dot(l)) / (d * d)
    camdir = (cam.matrix_world.translation - Vector((0, 0, 0)))
    out = []
    for nm in ("handbag-shoulder", "handbag-satchel", "handbag-tote"):
        h = bpy.data.objects[nm]
        n = (cam.matrix_world.translation - h.matrix_world.translation); n.z = 0; n.normalize()
        p = h.matrix_world.translation + n * 0.07 + Vector((0, 0, 0.13))
        out.append(f"{nm[8:13]} {E(p, n):.1f}")
    rc = bpy.data.objects["receipt_c4"].matrix_world.translation
    print(f"PURSES lamp {cand}: lamp max px x {mx*1280:.0f} ({len(inside)} pts in frame) | {' | '.join(out)} | receipt {E(rc + Vector((0,0,0.001)), Vector((0,0,1))):.1f}")
# tote probe on its own mesh
tote = bpy.data.objects["handbag-tote"]
o = [m for m in tote.children_recursive if m.type == "MESH"][0]
me = o.data
tree = BVHTree.FromPolygons([v.co for v in me.vertices], [list(p.vertices) for p in me.polygons])
fr = cam.data.view_frame(scene=sc); tr, br, bl, tl = fr
inv = o.matrix_world.inverted()
k = o.matrix_world.to_scale().x
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.normal_update()
for px, py in [(991, 271), (985, 268), (998, 272)]:
    u, v = px / 1280, 1 - py / 720
    p = bl + (br - bl) * u + (tl - bl) * v
    d = (cam.matrix_world.to_3x3() @ p).normalized()
    hit = tree.ray_cast(inv @ cam.matrix_world.translation, (inv.to_3x3() @ d).normalized())
    hp = hit[0]
    near = [vv for vv in bm.verts if (vv.co - hp).length * k < 0.025]
    res = []
    for vv in near:
        nb = [e.other_vert(vv) for e in vv.link_edges]
        avg = sum((n.co for n in nb), Vector()) / len(nb)
        res.append(((vv.co - avg).dot(vv.normal) * k * 1000, (vv.co - hp).length * k * 1000, vv.index))
    res.sort(key=lambda r: -abs(r[0]))
    el = [e.calc_length() * k * 1000 for vv in near for e in vv.link_edges]
    print(f"TOTE px {px},{py}: hit {tuple(round(x, 4) for x in hp)}, {len(near)} verts within 25 mm, edge len mm mean {np.mean(el):.1f}; top bumps (mm, dist mm):",
          [(round(a, 2), round(b)) for a, b, _ in res[:10]])
