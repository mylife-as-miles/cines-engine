"""Build the courtroom stage (no render) and report framing and sun hits."""
import math, os, sys, time
ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path.insert(0, os.path.join(ROOT, "..", "..", "noir-kit"))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "stages"))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
t0 = time.time()
sk.reset()
import ast
import courtroom as mod
import courtroom_set as _st
if os.environ.get("SEATS"):
    _st.DEF_SEATS = eval(os.environ["SEATS"])
mod.build()
if os.environ.get("CANDS"):
    mod.CAMERAS = eval(os.environ["CANDS"])
st = mod.st
print(f"BUILD {time.time()-t0:.1f}s objects {len(bpy.data.objects)}", flush=True)
sc = bpy.context.scene
W, Hh = 1280, 720
sc.render.resolution_x, sc.render.resolution_y = W, Hh
dg = bpy.context.evaluated_depsgraph_get()

def world_pts(prefixes):
    pts = []
    for o in bpy.data.objects:
        if o.type != "MESH" or not any(o.name.startswith(p) for p in prefixes):
            continue
        pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return pts

GROUPS = {
    "bench": ["bench_"], "judge_chair": ["judge-chair"], "def_table": ["def_"], "def_chair1": ["chair_def1"],
    "def_chair0": ["chair_def0"], "clerk_chair": ["clerk_chair"], "pro_table": ["pro_"], "lectern": ["lect_"], "clerk": ["clerk_"],
    "witness": ["wit_"], "jury": ["jury_"], "win0": ["win0_glass"], "win1": ["win1_glass"], "win2": ["win2_glass"],
    "bar": ["bar_"], "rail3_L": ["pew13_backrail"], "rail3_R": ["pew12_backrail"], "rail2_L": ["pew9_backrail"],
    "rail2_R": ["pew8_backrail"], "pew14_rail": ["pew14_backrail"],
    "back_wall": ["feat_", "bw_"], "cap_top": ["bench_cap1"], "witness_box": ["wit_"], "lit_cans": ["can_-1.2_+3.8_lens", "can_+1.2_+3.8_lens", "can_-1.2_+6.0_lens"],
}
# the prop holders are empties with children: gather children meshes for names that are props
def prop_pts(name):
    pts = []
    for o in bpy.data.objects:
        if o.name.startswith(name) and o.type == "EMPTY":
            for c in o.children_recursive:
                if c.type == "MESH":
                    pts += [c.matrix_world @ Vector(v) for v in c.bound_box]
    return pts

for cname, c in mod.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=c.get("focus"), fstop=c.get("fstop", 4))
    bpy.context.view_layer.update()
    print(f"\n== {cname}  lens {c['lens']}", flush=True)
    for g, pre in GROUPS.items():
        pts = world_pts(pre) + (prop_pts(pre[0]) if g in ("judge_chair", "def_chair1", "def_chair0", "clerk_chair") else [])
        if not pts:
            print(f"  {g:12s} (none)"); continue
        pr = [world_to_camera_view(sc, cam, p) for p in pts]
        pr = [p for p in pr if p.z > 0]
        if not pr:
            print(f"  {g:12s} behind"); continue
        xs = [p.x * W for p in pr]; ys = [(1 - p.y) * Hh for p in pr]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        inside = not (x1 < 0 or x0 > W or y1 < 0 or y0 > Hh)
        cut = inside and (x0 < 0 or x1 > W or y0 < 0 or y1 > Hh)
        print(f"  {g:12s} x {x0:7.0f}..{x1:7.0f}  y {y0:6.0f}..{y1:6.0f}  {'IN' if inside else 'out'}{' CUT' if cut else ''}  d {min(p.z for p in pr):.1f}", flush=True)

if os.environ.get("NOSUN"):
    sys.exit(0)
# sun hits
sun = bpy.data.objects["sun"]
d = (sun.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
print("\nsun travel dir", tuple(round(v, 3) for v in d))
def lit(p):
    o = Vector(p); tries = 0
    while tries < 20:
        hit, loc, nrm, idx, ob, mat = sc.ray_cast(dg, o + (-d) * 0.002, -d)
        if not hit:
            return "SUN"
        if any(k in ob.name for k in ("glass", "sky", "haze")) or ob.name.startswith("win") and "glass" in ob.name:
            o = loc; tries += 1; continue
        return f"blocked by {ob.name}"
    return "?"
pts = {"def table top centre": (-2.05, 0.08, st.TABLE_Z + 0.01), "def table top L": (-2.8, 0.2, st.TABLE_Z + 0.01),
       "def table top R": (-1.2, 0.0, st.TABLE_Z + 0.01), "def chair1 seat": (-1.42, -1.12, 0.5),
       "pro table": (2.0, 0.1, st.TABLE_Z + 0.01), "lectern top": (0, 1.55, 1.08),
       "judge chair top": (st.JUDGE[0], st.JUDGE[1], st.DAIS_Z + 1.3), "judge chair seat": (st.JUDGE[0], st.JUDGE[1] - 0.2, st.DAIS_Z + 0.5),
       "bench cap centre": (0, st.BENCH_Y - 0.1, st.CAP_Z + 0.01), "bench cap L": (-1.8, st.BENCH_Y + 0.1, st.CAP_Z + 0.01),
       "fascia low": (-0.5, st.BENCH_Y - 0.16, 0.6), "clerk top": (1.3, 3.3, st.TABLE_Z + 0.01),
       "back wall L": (-3.5, st.Y1 - 0.1, 1.5), "back wall C": (-1.0, st.Y1 - 0.12, 2.5),
       "floor aisle": (0, -1.0, 0.01), "floor well": (-1.5, 2.0, 0.01), "floor well2": (-3.0, 2.5, 0.01),
       "left wall 1.5m y0": (-5.99, 0.5, 1.5), "left wall 1.5m y3": (-5.99, 3.0, 1.5), "left wall y-3": (-5.99, -3.0, 1.0)}
for k, p in pts.items():
    print(f"  {k:22s} {lit(p)}")
# a coarse floor map of sun on the floor: x across, y along
print("\nfloor sun map (rows y from 7 down to -8, cols x -6..6 step 0.5): # = sun")
for y in [7 - i * 0.5 for i in range(31)]:
    row = ""
    for x in [-5.9 + j * 0.5 for j in range(24)]:
        row += "#" if lit((x, y, 0.01)) == "SUN" else "."
    print(f"  {y:5.1f} {row}")
