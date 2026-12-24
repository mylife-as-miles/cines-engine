"""Build the stage without rendering and report where key points land in candidate cameras (u, v in 0..1, v up)."""
import sys, os, time, math, json
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, S); sys.path.insert(0, S + "/stages")
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
t0 = time.time()
sk.reset()
import detention_corridor as dc
dc.build()
print("BUILD", round(time.time() - t0, 1), "s; objects", len(bpy.data.objects))
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
st = dc.st
def bbox(prefix):
    pts = []
    for o in bpy.data.objects:
        if o.name.startswith(prefix) and o.type in ("MESH", "CURVE"):
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return pts
cands = json.loads(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else {}
pts = {
 "chair": {"shade_top": (0, 15.55, st.PEND_Z + 0.24), "cord_2.3": (0, 15.55, 2.3), "rimL": (-0.2, 15.55, st.PEND_Z), "rimR": (0.2, 15.55, st.PEND_Z),
           "env": (dc.ENVELOPE[0], dc.ENVELOPE[1], st.TOP), "tbl_nearL": (-0.55, 15.2, st.TOP), "tbl_nearR": (0.55, 15.2, st.TOP),
           "tbl_farL": (-0.55, 15.9, st.TOP), "tbl_farR": (0.55, 15.9, st.TOP), "foot_nearL": (-0.47, 15.27, 0), "foot_nearR": (0.47, 15.27, 0),
           "shadow_near": (0, 14.9, 0), "shadow_nearL": (-1.05, 14.9, 0), "shadow_nearR": (1.05, 14.9, 0), "floor_front": (0.0, 14.5, 0),
           "clock": st.CLOCK, "vent": (-0.95, st.RY1, 0.34), "bd_lever": (st.BD_X - 0.457 + 0.137, st.RY1 - 0.05, 1.05),
           "bd_L": (st.BD_X - 0.46, st.RY1, 1.0), "bd_top": (st.BD_X, st.RY1, 2.1), "backwall_L": (-1.8, st.RY1, 1.0), "backwall_R": (1.8, st.RY1, 1.0),
           "ceil_back": (0, st.RY1, 2.7)},
 "door": {"win_hinge_top": (1.25, 7.6 + 0.19, 1.72), "win_latch_bot": (1.25, 7.6 - 0.19, 1.28), "hinge_edge": (1.25, 8.1, 1.5),
          "trim_hinge_out": (1.25, 7.6 + 0.6, 1.5), "latch_edge": (1.25, 7.1, 1.5), "hatch": (1.25, 7.6, 0.9), "bunk_top_near": (1.9, 7.2, 1.75),
          "bunk_top_far": (3.4, 7.2, 1.75), "night": (2.9, 6.43, 2.2), "rake": (1.10, 8.22, 1.45), "door_top": (1.25, 7.6, 2.1)},
}
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.name.startswith("visitor-chair") and o.parent is None:
        top = []
        for mo in o.children_recursive:
            if mo.type == "MESH":
                me = mo.evaluated_get(dg).to_mesh()
                top += [mo.matrix_world @ v.co for v in me.vertices]
                mo.evaluated_get(dg).to_mesh_clear()
        zt = max(p.z for p in top)
        tt = [p for p in top if p.z > zt - 0.03]
        c = sum(tt, Vector()) / len(tt)
        xs = [p.x for p in tt]
        print("CHAIRTOP", o.name, tuple(round(v, 3) for v in c), "x", round(min(xs), 2), round(max(xs), 2))
        nm = "near" if o.name.endswith("001") else "far"
        pts["chair"][nm + "_top"] = tuple(c)
        pts["chair"][nm + "_topL"] = (min(xs), c.y, c.z)
        pts["chair"][nm + "_topR"] = (max(xs), c.y, c.z)
for k, v in cands.items():
    dc.CAMERAS[k] = v
    pts[k] = pts[v.pop("pts")]
for n, c in dc.CAMERAS.items():
    if n not in pts:
        continue
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    dc.apply_camera(n)
    sx, sy = c.get("shift", (0, 0)); cam.data.shift_x, cam.data.shift_y = sx, sy
    bpy.context.view_layer.update()
    print("CAM", n, c)
    for k, p in pts[n].items():
        co = world_to_camera_view(sc, cam, Vector(p))
        flag = "" if 0 <= co.x <= 1 and 0 <= co.y <= 1 else "  OUT"
        print(f"   {k:16s} u {co.x:6.3f} v {co.y:6.3f} depth {co.z:6.2f}{flag}")
    for pre in (("near chair", "visitor-chair.001"), ("far chair", "visitor-chair")):
        pass
# chairs' bboxes
for o in bpy.data.objects:
    if o.name.startswith("visitor-chair") and o.parent is None:
        pp = [m.matrix_world @ Vector(c) for m in o.children_recursive if m.type == "MESH" for c in m.bound_box]
        print("CHAIR", o.name, "x", round(min(p.x for p in pp),2), round(max(p.x for p in pp),2), "y", round(min(p.y for p in pp),2), round(max(p.y for p in pp),2))
