import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import setkit as sk

W_, H_ = 1280, 720


def camera(c):
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    bpy.context.view_layer.update()
    return cam


def cat(o):
    p = o
    while p.parent:
        p = p.parent
    n, r = o.name, p.name
    for pre, c in (("OfficerA", "A"), ("OfficerB", "B"), ("Dawn", "D")):
        if r.startswith(pre) or n.startswith(pre) or n.startswith("hat_" + pre):
            return c
    if r == "dawn-suitcase":
        return "S"
    if r.startswith("extra-bag"):
        return "X"
    if r.startswith("handbag-tote"):
        return "T"
    if r.startswith("handbag"):
        return "h"
    if r == "xray-scanner" or n.startswith("scanner") or n.startswith("belt"):
        return "K"
    if n.startswith("luggage_tag"):
        return "t"
    if n.startswith("bench") or n.startswith("shelf"):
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
    return o.visible_camera and o.name != "haze"


def first_hit(origin, direction, maxd=50.0):
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    o = origin.copy()
    for _ in range(16):
        ok, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, o, direction, distance=maxd)
        if not ok:
            return None, None
        ob = ob.original if hasattr(ob, "original") else ob
        if visible(ob):
            return ob, loc
        o = loc + direction * 1e-4
    return None, None


def px(cam, p):
    v = world_to_camera_view(bpy.context.scene, cam, Vector(p))
    return (round(v.x * W_), round((1 - v.y) * H_))


def bbox_px(cam, holder):
    dg = bpy.context.evaluated_depsgraph_get()
    xs, ys = [], []
    for o in [holder] + list(holder.children_recursive):
        if o.type != "MESH" or o.hide_render:
            continue
        ev = o.evaluated_get(dg)
        m = ev.to_mesh()
        mw = o.matrix_world
        for i, v in enumerate(m.vertices):
            if i % 5:
                continue
            p = world_to_camera_view(bpy.context.scene, cam, mw @ v.co)
            if p.z > 0:
                xs.append(p.x * W_)
                ys.append((1 - p.y) * H_)
        ev.to_mesh_clear()
    return (round(min(xs)), round(max(xs)), round(min(ys)), round(max(ys))) if xs else None


def report_people(cam, holders, bones):
    origin = cam.matrix_world.translation
    for n, h in holders.items():
        if h.hide_render:
            continue
        print(f"  {n:9s} bbox x/y {bbox_px(cam, h)}")
        rig = bpy.data.objects[h["rig"]]
        for bone in bones:
            if bone not in rig.pose.bones:
                continue
            w = rig.matrix_world @ rig.pose.bones[bone].tail
            d = (w - origin).normalized()
            ob, loc = first_hit(origin, d)
            c = cat(ob) if ob else "-"
            dist_ok = loc is not None and (loc - origin).length >= (w - origin).length - 0.08
            vis = "visible" if (c == n[0] or (n.startswith("Officer") and c == n[-1]) or dist_ok) else f"hidden by {c}"
            print(f"     {bone:14s} {tuple(round(x, 2) for x in w)} px {px(cam, w)} {vis}")


def report_props(cam, names):
    for n in names:
        h = bpy.data.objects.get(n)
        if h and not h.hide_render:
            print(f"  {n:18s} bbox x/y {bbox_px(cam, h)}")


def ascii(cam, W=64, H=24):
    sc = bpy.context.scene
    mw = cam.matrix_world
    origin = mw.translation
    tr, br, bl, tl = cam.data.view_frame(scene=sc)
    rows = []
    for j in range(H):
        row = ""
        for i in range(W):
            u, v = (i + 0.5) / W, (j + 0.5) / H
            d = (mw.to_3x3() @ (tl + (tr - tl) * u + (bl - tl) * v)).normalized()
            ob, loc = first_hit(origin, d)
            row += cat(ob) if ob else " "
        rows.append("|" + row + "|")
    print("\n".join(rows))
