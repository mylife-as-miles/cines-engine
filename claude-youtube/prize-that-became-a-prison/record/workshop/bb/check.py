import sys, time, math
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, S); sys.path.insert(0, S + "/stages")
import bpy
from mathutils import Vector
import numpy as np
import setkit as sk
sk.reset()
t0 = time.time()
import baggage_belt as bb
bb.build()
print("BUILD", round(time.time() - t0, 1), "s; objects", len(bpy.data.objects))

def project(cam, p, W=1280, H=720):
    loc, aim, lens = Vector(cam["loc"]), Vector(cam["aim"]), cam["lens"]
    f = (aim - loc).normalized()
    r = f.cross(Vector((0, 0, 1)))
    if r.length < 1e-6:
        r = Vector((1, 0, 0))   # straight down with up = +Y: right = +X
    r.normalize()
    u = r.cross(f)
    d = Vector(p) - loc
    z = d.dot(f)
    if z <= 0: return None
    return (W / 2 + d.dot(r) / z * lens / 36 * W, H / 2 - d.dot(u) / z * lens / 36 * W, z)

def extent(cam, objs):
    pts = []
    for o in objs:
        if o.type not in ("MESH", "CURVE"): continue
        for c in o.bound_box:
            q = project(cam, o.matrix_world @ Vector(c))
            if q: pts.append(q)
    if not pts: return None
    a = np.array(pts)
    return [int(a[:,0].min()), int(a[:,0].max()), int(a[:,1].min()), int(a[:,1].max()), round(float(a[:,2].min()),2)]

for cam, c in bb.CAMERAS.items():
    bb.set_layout(cam)
    print("==", cam)
    for name in bb.LAYOUT[cam]:
        r = bb._STATE["roots"][name]
        print("  bag", name, extent(c, bb._meshes(r)), "half", [round(v,3) for v in r["half"]])
    for pre in ("batten0_", "batten1_", "batten2_", "batten3_", "batten4_", "batten5_", "panel_body", "bulk_panel_lens", "eye_head_0", "sodium_housing", "fdoor_panel", "fexit_face", "chute_bed", "diverter_blade", "drive_motor", "extinguisher", "landing_stop", "pullswitch_0", "estop_box"):
        objs = [o for o in bpy.data.objects if o.name.startswith(pre) and o.type == "MESH"]
        e = extent(c, objs)
        if e and e[1] > 0 and e[0] < 1280 and e[3] > 0 and e[2] < 720:
            print("  ", pre, e)
    for n in ("focus_curtain", "focus_belt", "focus_over"):
        print("  ", n, [round(v, 2) for v in bpy.data.objects[n].location])
# strips draped?
bb.set_layout("curtain")
for s in bb.st.STRIPS[:8]:
    me = s["ob"].data
    xs = [v.co.x for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    print("strip", s["ob"].name, "x", round(min(xs),3), round(max(xs),3), "z", round(min(zs),3), round(max(zs),3))
for name, r in bb._STATE["roots"].items():
    t = [o for o in r.children if o.name.startswith("tag_")]
    print("tag", name, [len(o.data.vertices) for o in t])
