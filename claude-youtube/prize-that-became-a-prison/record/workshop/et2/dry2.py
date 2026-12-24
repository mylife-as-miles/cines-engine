"""Build the evidence table without rendering; report where key things land in each camera's frame, plus checks."""
import importlib, os, sys, time, math
STAGES = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, os.path.dirname(STAGES)); sys.path.insert(0, STAGES)
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk
t0 = time.time()
sk.reset()
mod = importlib.import_module("evidence_table")
mod.build(cast=False)
print(f"DRY build {time.time() - t0:.1f} s", flush=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
KEYS = ["lamp_bulb", "fx_push", "desk-lamp", "open_folder", "sheet_a", "sheet_b", "letter", "passport_front", "pass_1", "pass_2", "photo_1", "photo_2",
        "photo_3", "envelope", "receipt", "receipt_c4", "mug", "pen_root", "highlighter_root", "file-folders", "laptop", "laptop_screen",
        "handbag-tote", "handbag-satchel", "handbag-shoulder", "passport_c2_front", "clip_a", "pass_c2a", "pass_c2b"]
def pts_of(o):
    if o.type == "EMPTY":
        return [c.matrix_world @ Vector(b) for c in o.children_recursive if c.type in ("MESH", "CURVE") for b in c.bound_box]
    return [o.matrix_world @ Vector(b) for b in o.bound_box]
dg = bpy.context.evaluated_depsgraph_get()
def mesh_pts(o):
    out = []
    obs = [c for c in o.children_recursive if c.type == "MESH"] if o.type == "EMPTY" else [o]
    for c in obs:
        ev = c.evaluated_get(dg); me = ev.to_mesh()
        vv = me.vertices; st = max(1, len(vv) // 3000); out += [c.matrix_world @ vv[i].co for i in range(0, len(vv), st)]
        ev.to_mesh_clear()
    return out
for n in mod.CAMERAS:
    c = mod.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    mod.apply_camera(n)
    bpy.context.view_layer.update()
    print(f"CAM {n} beat {c['beat']}")
    for k in KEYS:
        o = bpy.data.objects.get(k)
        if o is None or o.hide_render:
            continue
        ps = mesh_pts(o) if k in ("desk-lamp", "file-folders", "receipt", "receipt_c4") else pts_of(o)
        if not ps:
            continue
        uv = [world_to_camera_view(sc, cam, p) for p in ps]
        u0, u1 = min(p.x for p in uv), max(p.x for p in uv)
        v0, v1 = min(p.y for p in uv), max(p.y for p in uv)
        d = min(p.z for p in uv)
        vis = "IN" if u0 >= 0 and u1 <= 1 and v0 >= 0 and v1 <= 1 else ("OUT" if u1 < 0 or u0 > 1 or v1 < 0 or v0 > 1 or d < 0 else "CUT")
        print(f"   {k:18s} {vis:3s} px x {u0*1280:6.0f}..{u1*1280:6.0f}  y {(1-v1)*720:6.0f}..{(1-v0)*720:6.0f}  dist {d:.2f}")
    fx = bpy.data.objects.get(c.get("focus") or "")
    if fx:
        p = world_to_camera_view(sc, cam, fx.matrix_world.translation)
        print(f"   focus {c['focus']} at px ({p.x*1280:.0f}, {(1-p.y)*720:.0f}) dist {p.z:.2f}")
# geometry checks
for n in ["sheet_a", "sheet_b", "pass_1", "pass_2", "photo_2", "receipt", "receipt_c4", "passport_front", "passport_c2_front", "pass_c2a", "pass_c2b"]:
    o = bpy.data.objects[n]
    ps = mesh_pts(o)
    print(f"GEO {n:16s} z {(min(p.z for p in ps)-mod.TOP)*1000:+7.2f}..{(max(p.z for p in ps)-mod.TOP)*1000:+7.2f} mm  x {min(p.x for p in ps):+.3f}..{max(p.x for p in ps):+.3f} y {min(p.y for p in ps):+.3f}..{max(p.y for p in ps):+.3f}")
# purses: where does the lamp land for candidate marks
for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
    bpy.data.objects.remove(o)
c = mod.CAMERAS["purses"]
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"])
lampo = bpy.data.objects["desk-lamp"]
for cand in [(-0.74, -0.40, -57.0), (-0.70, -0.42, -55.0), (-0.72, -0.36, -60.0), (-0.68, -0.45, -52.0), (-0.66, -0.48, -50.0)]:
    mod.LAMP["ch04"] = cand
    mod.apply_camera("purses")
    bpy.context.view_layer.update()
    ps = mesh_pts(lampo)
    uv = [world_to_camera_view(sc, cam, p) for p in ps]
    inside = [p for p in uv if 0 <= p.y <= 1 and p.z > 0]
    mx = max((p.x for p in inside), default=-9)
    print(f"PURSES lamp {cand}: max px x of lamp points within frame height {mx*1280:.0f} (in frame: {sum(1 for p in inside if 0 <= p.x <= 1)} pts)")
# tote: local bumps near the mark
tote = bpy.data.objects["handbag-tote"]
meshes = [m for m in tote.children_recursive if m.type == "MESH"]
print("TOTE meshes", [(m.name, len(m.data.vertices)) for m in meshes])
mod.LAMP["ch04"] = (-0.74, -0.40, -57.0)
mod.apply_camera("purses")
bpy.context.view_layer.update()
fr = cam.data.view_frame(scene=sc); tr, br, bl, tl = fr
u, v = 991 / 1280, 1 - 271 / 720
p = bl + (br - bl) * u + (tl - bl) * v
d = (cam.matrix_world.to_3x3() @ p).normalized()
hit = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), cam.matrix_world.translation, d)
print("SCENE ray hit", hit[0], hit[4].name if hit[4] else None, tuple(round(x, 4) for x in hit[1]))
o = meshes[0]
me = o.data
import bmesh
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
mw = o.matrix_world
hp = mw.inverted() @ hit[1]
k = mw.to_scale().x
cand = [v for v in bm.verts if (v.co - hp).length * k < 0.03]
res = []
for v in cand:
    nb = [e.other_vert(v) for e in v.link_edges]
    if not nb: continue
    avg = sum((n.co for n in nb), Vector()) / len(nb)
    off = (v.co - avg).dot(v.normal) * k * 1000
    res.append((abs(off), off, (v.co - hp).length * k * 100, v.index))
res.sort(reverse=True)
print("TOTE local bumps (mm off neighbour mean along normal, dist cm):", [(round(r[1], 2), round(r[2], 1)) for r in res[:15]])
print("TOTE mean edge length near hit (mm):", sum(e.calc_length() for v in cand for e in v.link_edges) / max(1, sum(len(v.link_edges) for v in cand)) * k * 1000)
