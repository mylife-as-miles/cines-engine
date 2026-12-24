"""Build the inspection room (with cast) and check every camera's framing by projection and ray casts (no render).

    <bpy python> -I layout_check.py -- [cam ...] [--set name=x,y,z ...]
"""
import os
import sys

PROJ = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, os.path.join(PROJ, "..", "noir-kit"))
sys.path.insert(0, os.path.join(PROJ, "scenes"))
sys.path.insert(0, os.path.join(PROJ, "scenes", "stages"))
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
cams = [a for a in args if not a.startswith("--") and "=" not in a]
nocast = "--nocast" in args

sk.reset()
import inspection_room as ir  # noqa: E402
for a in args:  # overrides: wide.loc=2.5,-2.3,2.35
    if "=" in a and "." in a.split("=")[0]:
        k, v = a.split("=")
        cam, key = k.split(".")
        vals = tuple(float(x) for x in v.split(","))
        ir.CAMERAS[cam][key] = vals if len(vals) > 1 else vals[0]
ir.build(cast=not nocast)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
dg = bpy.context.evaluated_depsgraph_get()

# --- one-off facts
scn = bpy.data.objects["xray-scanner"]
pts = [o.matrix_world @ Vector(c) for o in scn.children_recursive if o.type == "MESH" for c in o.bound_box]
print("FACT scanner bbox", [round(min(p[i] for p in pts), 3) for i in range(3)], [round(max(p[i] for p in pts), 3) for i in range(3)])
tw = bpy.data.objects["luggage_tag_twine"]
me = tw.evaluated_get(dg).to_mesh()
if me.uv_layers:
    us = [d.uv[0] for d in me.uv_layers[0].data]
    vs = [d.uv[1] for d in me.uv_layers[0].data]
    print("FACT twine uv", me.uv_layers[0].name, round(min(us), 3), round(max(us), 3), round(min(vs), 3), round(max(vs), 3))
else:
    print("FACT twine has no uv")
tw.evaluated_get(dg).to_mesh_clear()
print("FACT twist", bpy.data.materials["twine"].node_tree.nodes["twist"].outputs[0].default_value)
for n in ("Dawn_female_elegantsuit01",):
    o = bpy.data.objects.get(n)
    if o:
        for s in o.material_slots:
            nt = s.material.node_tree
            print("FACT", n, s.material.name, [(l.from_node.type, l.to_socket.name) for l in nt.links])


def cat(o):
    n = o.name
    for pre, c in (("OfficerA", "A"), ("OfficerB", "B"), ("Dawn", "D"), ("hat_OfficerA", "A"), ("hat_OfficerB", "B")):
        if n.startswith(pre):
            return c
    p = o
    while p.parent:
        p = p.parent
    if p.name.startswith("OfficerA"):
        return "A"
    if p.name.startswith("OfficerB"):
        return "B"
    if p.name.startswith("Dawn"):
        return "D"
    if p.name == "dawn-suitcase":
        return "S"
    if p.name.startswith("extra-bag"):
        return "X"
    if p.name.startswith("handbag-tote"):
        return "T"
    if p.name.startswith("handbag"):
        return "h"
    if p.name == "xray-scanner" or n.startswith("scanner") or n.startswith("belt"):
        return "K"
    if n.startswith("luggage_tag"):
        return "t"
    if n.startswith("bench"):
        return "b"
    if n.startswith("wall"):
        return "w"
    if n == "floor":
        return "_"
    if n.startswith("troffer") and "lens" in n:
        return "L"
    if n.startswith("door"):
        return "d"
    if n.startswith("tile") or n.startswith("tbar"):
        return "c"
    return "."


def visible(o):
    p = o
    while p:
        if p.hide_render:
            return False
        p = p.parent
    if not o.visible_camera:
        return False
    return o.name != "haze"


def first_hit(origin, direction, maxd=50.0):
    o = origin.copy()
    for _ in range(12):
        ok, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, o, direction, distance=maxd)
        if not ok:
            return None, None
        ob = ob.original if hasattr(ob, "original") else ob
        if visible(ob):
            return ob, loc
        o = loc + direction * 1e-4
    return None, None


def mesh_bbox_ndc(holder, cam):
    xs, ys = [], []
    for o in [holder] + list(holder.children_recursive):
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(dg)
        m = ev.to_mesh()
        mw = o.matrix_world
        for i, v in enumerate(m.vertices):
            if i % 7:
                continue
            p = world_to_camera_view(sc, cam, mw @ v.co)
            if p.z > 0:
                xs.append(p.x)
                ys.append(p.y)
        ev.to_mesh_clear()
    return (min(xs), max(xs), min(ys), max(ys)) if xs else None


def px(p, cam):
    v = world_to_camera_view(sc, cam, Vector(p))
    return (round(v.x * 1280), round((1 - v.y) * 720))


for name in (cams or list(ir.CAMERAS)):
    c = ir.CAMERAS[name]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    bpy.context.view_layer.update()
    ir.apply_camera(name)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    print(f"\n===== {name}  loc {c['loc']} aim {c['aim']} lens {c.get('lens')}")
    mw = cam.matrix_world
    origin = mw.translation
    # ASCII map, 80 x 30
    W, H = 80, 30
    fr = cam.data.view_frame(scene=sc)
    tr, br_, bl, tl = fr
    rows = []
    for j in range(H):
        row = ""
        for i in range(W):
            u, v = (i + 0.5) / W, (j + 0.5) / H
            local = tl + (tr - tl) * u + (bl - tl) * v
            d = (mw.to_3x3() @ local).normalized()
            ob, loc = first_hit(origin, d)
            row += cat(ob) if ob else " "
        rows.append(row)
    print("\n".join("|" + r + "|" for r in rows))
    # people
    for n, h in ir._STATE.get("holders", {}).items():
        if h.hide_render or not c.get("cast", True):
            continue
        bb = mesh_bbox_ndc(h, cam)
        if bb:
            print(f"  {n:9s} x {bb[0] * 1280:7.0f}..{bb[1] * 1280:6.0f}  y(top-down) {(1 - bb[3]) * 720:6.0f}..{(1 - bb[2]) * 720:6.0f}")
        rig = bpy.data.objects[h["rig"]]
        for bone in ("head", "neck", "hand_fk.L", "hand_fk.R"):
            if bone in rig.pose.bones:
                pb = rig.pose.bones[bone]
                w = rig.matrix_world @ pb.tail
                d = (w - origin).normalized()
                ob, loc = first_hit(origin, d)
                hitc = cat(ob) if ob else "-"
                occl = (loc - origin).length < (w - origin).length - 0.06 if loc else False
                print(f"     {bone:10s} world {tuple(round(x, 2) for x in w)} px {px(w, cam)} first-hit {hitc}{' OCCLUDED' if occl and hitc != n[0] and not (n.startswith('Officer') and hitc == n[-1]) else ''}")
    # props and set marks
    for n in ("dawn-suitcase", "handbag-tote", "extra-bag-closed", "extra-bag-open", "xray-scanner"):
        h = bpy.data.objects.get(n)
        if h and not h.hide_render:
            pts = [o.matrix_world @ Vector(cc) for o in h.children_recursive if o.type == "MESH" for cc in o.bound_box]
            ss = [px(p, cam) for p in pts]
            print(f"  {n:18s} px x {min(s[0] for s in ss)}..{max(s[0] for s in ss)} y {min(s[1] for s in ss)}..{max(s[1] for s in ss)}")
    print("  tote spot", px((0.0, -0.23, ir.TOP), cam), " bench corners", [px((sx, sy, ir.TOP), cam) for sx in (-1, 1) for sy in (-0.4, 0.4)])
    for n in ("troffer_bench_lens", "troffer_scanner_lens"):
        o = bpy.data.objects[n]
        ss = [px(o.matrix_world @ Vector(cc), cam) for cc in o.bound_box]
        print(f"  {n} px x {min(s[0] for s in ss)}..{max(s[0] for s in ss)} y {min(s[1] for s in ss)}..{max(s[1] for s in ss)}")
    for n in ("tag_hole_focus", "tag_focus"):
        o = bpy.data.objects.get(n)
        if o:
            print(f"  {n} px {px(o.matrix_world.translation, cam)} dist {(o.matrix_world.translation - origin).length:.3f}")
