"""Generic vehicles for the house exterior, modelled in Python at real sizes, no make, no badge, no text.

    vehicle(name, kind, loc, heading_deg, paint)   kind: "suv" (the dark parked vehicle) | "patrol" (a marked sedan)

Built at the origin facing +X, then parented to a holder empty that is moved and turned. The lower body and the
glasshouse are convex hulls through stations along the length, bevelled, with the wheel arches cut by booleans;
wheels are tyre, sidewall and rim. A patrol car carries a light bar (cold white and blue emitters, never red),
a push bar and a side band; plates are blank.
"""
import math

import bpy
import bmesh
from mathutils import Matrix, Vector

import setkit as sk

SPEC = {
    # length, half width, wheel radius, wheelbase, rear-axle offset, body stations (x, half width, z bottom, z top),
    # glasshouse (x0, x1 at the belt, x0, x1 at the roof, roof z, roof half width)
    "suv": dict(L=4.95, hw=0.97, r=0.39, wb=2.95, wx=-0.15,
                body=[(2.47, 0.86, 0.48, 0.86), (2.36, 0.95, 0.40, 1.06), (1.0, 0.97, 0.38, 1.16),
                      (-2.3, 0.97, 0.40, 1.16), (-2.47, 0.92, 0.48, 1.10)],
                glass=(0.95, -2.42, 0.05, -2.34, 1.84, 0.82)),
    "patrol": dict(L=5.05, hw=0.95, r=0.34, wb=2.95, wx=0.05,
                   body=[(2.52, 0.84, 0.40, 0.70), (2.38, 0.92, 0.30, 0.86), (1.05, 0.95, 0.28, 0.98),
                         (-1.55, 0.95, 0.28, 0.99), (-2.40, 0.92, 0.32, 0.96), (-2.52, 0.86, 0.40, 0.86)],
                   glass=(1.05, -1.55, 0.12, -1.0, 1.44, 0.7)),
}


def _hull(name, pts, m, bevel=0.0):
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    res = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)],
                     context="VERTS")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if isinstance(m, (list, tuple)):
        for mm in m:
            me.materials.append(mm)
    else:
        me.materials.append(m)
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = bevel, 3, "ANGLE"
        bv.angle_limit = math.radians(25)
    for p in me.polygons:
        p.use_smooth = True
    return ob


def _parent(ob, holder):
    ob.parent = holder
    return ob


def vehicle(name, kind, loc, heading_deg, M, paint="car_dark"):
    s = SPEC[kind]
    holder = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(holder)
    parts = []
    # lower body
    pts = []
    for x, hw, zb, zt in s["body"]:
        for sy in (-1, 1):
            pts += [(x, sy * hw, zb), (x, sy * hw, zt), (x, sy * (hw - 0.05), zt + 0.025)]
    body = _hull(f"{name}_body", pts, M[paint], bevel=0.07)
    # wheel arches
    r = s["r"]
    axles = (s["wx"] + s["wb"] / 2, s["wx"] - s["wb"] / 2)
    for i, ax in enumerate(axles):
        cut = sk.cyl(f"{name}_arch{i}", r + 0.07, s["hw"] * 2 + 0.4, (ax, 0, r + 0.02), M["plastic"], rot=(math.pi / 2, 0, 0), verts=32)
        cut.hide_render = True
        cut["cutter"] = True
        cut.display_type = "WIRE"
        bo = body.modifiers.new(f"arch{i}", "BOOLEAN")
        bo.operation, bo.object, bo.solver = "DIFFERENCE", cut, "EXACT"
        parts.append(cut)
        # the arch liner, dark, so the cut reads as a recess
        liner = sk.cyl(f"{name}_liner{i}", r + 0.065, s["hw"] * 2 - 0.12, (ax, 0, r + 0.02), M["plastic"], rot=(math.pi / 2, 0, 0), verts=32)
        parts.append(liner)
    body.modifiers.new("wn", "WEIGHTED_NORMAL")
    parts.append(body)
    # glasshouse: glass on the slopes and sides, paint on the roof
    bx0, bx1, rx0, rx1, rz, rhw = s["glass"]
    zt = max(b[3] for b in s["body"]) - 0.01
    ghw = s["hw"] - 0.06
    gp = []
    for sy in (-1, 1):
        gp += [(bx0, sy * ghw, zt), (bx1, sy * ghw, zt), (rx0, sy * rhw, rz), (rx1, sy * rhw, rz)]
    gh = _hull(f"{name}_glass", gp, [M["car_glass"], M[paint]], bevel=0.04)
    for p in gh.data.polygons:
        if p.normal.z > 0.92:
            p.material_index = 1
    parts.append(gh)
    # roof skin (paint) a hair over the roof face, and pillars
    roof_len = rx0 - rx1
    parts.append(sk.box(f"{name}_roof", (roof_len + 0.06, rhw * 2 + 0.02, 0.04), ((rx0 + rx1) / 2, 0, rz - 0.005), M[paint], bevel=0.018))
    if kind == "suv":
        # roof rails on four low feet: they catch the sky along the roofline
        for sy in (-1, 1):
            yy = sy * (rhw - 0.07)
            parts.append(sk.box(f"{name}_rail{sy}", (roof_len - 0.1, 0.035, 0.03), ((rx0 + rx1) / 2, yy, rz + 0.075),
                                M["dark_metal"], bevel=0.012))
            for fx in (rx0 - 0.12, rx1 + 0.12):
                parts.append(sk.box(f"{name}_railfoot{sy}", (0.1, 0.04, 0.06), (fx, yy, rz + 0.035), M["plastic"], bevel=0.012))
    bpx = (bx0 + bx1) / 2 + 0.15
    for sy in (-1, 1):
        # B pillar, a dark strip between the windows
        t = (bpx - rx1) / max(1e-3, (rx0 - rx1))
        hw_mid = (ghw + rhw) / 2
        parts.append(sk.box(f"{name}_bpil{sy}", (0.09, 0.03, rz - zt - 0.02), (bpx, sy * (hw_mid + 0.005), (zt + rz) / 2), M["plastic"],
                            rot=(sy * math.atan2(ghw - rhw, rz - zt), 0, 0)))
        # mirrors
        parts.append(sk.box(f"{name}_mirror{sy}", (0.12, 0.16, 0.11), (bx0 - 0.15, sy * (s["hw"] + 0.06), zt + 0.12), M["plastic"], bevel=0.02))
        # door handles, door seams as thin dark strips
        parts.append(sk.box(f"{name}_seam{sy}", (0.012, 0.004, zt - 0.45), (bpx, sy * (s["hw"] + 0.001), (zt + 0.45) / 2), M["plastic"]))
    # wheels
    for ax in axles:
        for sy in (-1, 1):
            y = sy * (s["hw"] - 0.13)
            parts.append(sk.cyl(f"{name}_tyre", r, 0.24, (ax, y, r), M["tyre"], rot=(math.pi / 2, 0, 0), verts=40))
            parts.append(sk.cyl(f"{name}_rim", r * 0.62, 0.02, (ax, y + sy * 0.115, r), M["rim"], rot=(math.pi / 2, 0, 0), verts=32))
            parts.append(sk.cyl(f"{name}_hub", r * 0.18, 0.03, (ax, y + sy * 0.125, r), M["dark_metal"], rot=(math.pi / 2, 0, 0), verts=16))
    # lamps (off), grille, bumpers, blank plates
    L2 = s["L"] / 2
    zf = s["body"][1][3] - 0.12
    for sy in (-1, 1):
        parts.append(sk.box(f"{name}_head{sy}", (0.06, 0.32, 0.11), (L2 - 0.12, sy * (s["hw"] - 0.24), zf), M["lens_off"], bevel=0.02))
        parts.append(sk.box(f"{name}_tail{sy}", (0.05, 0.22, 0.16), (-L2 + 0.04, sy * (s["hw"] - 0.2), s["body"][-1][3] - 0.12), M["lens_off"], bevel=0.02))
    parts.append(sk.box(f"{name}_grille", (0.05, 0.9, 0.16), (L2 - 0.07, 0, zf - 0.04), M["plastic"], bevel=0.015))
    parts.append(sk.box(f"{name}_bumperf", (0.14, s["hw"] * 1.9, 0.16), (L2 - 0.04, 0, s["body"][0][2] + 0.04), M["plastic"], bevel=0.04))
    parts.append(sk.box(f"{name}_bumperr", (0.14, s["hw"] * 1.9, 0.16), (-L2 + 0.04, 0, s["body"][-1][2] + 0.04), M["plastic"], bevel=0.04))
    parts.append(sk.box(f"{name}_platef", (0.01, 0.3, 0.15), (L2 + 0.035, 0, s["body"][0][2] + 0.06), M["plate"], bevel=0.004))
    parts.append(sk.box(f"{name}_plater", (0.01, 0.3, 0.15), (-L2 - 0.035, 0, s["body"][-1][2] + 0.22), M["plate"], bevel=0.004))
    if kind == "patrol":
        # light bar across the roof: housing, white end/centre segments, blue between; push bar; a blank side band
        bz = rz + 0.06
        bxp = (rx0 + rx1) / 2 + 0.15
        parts.append(sk.box(f"{name}_barbase", (0.3, 1.3, 0.05), (bxp, 0, bz), M["bar_housing"], bevel=0.015))
        segs = [("bar_white", -0.55), ("bar_blue", -0.33), ("bar_white", -0.11), ("bar_white", 0.11), ("bar_blue", 0.33), ("bar_white", 0.55)]
        for k, (mm, y) in enumerate(segs):
            parts.append(sk.box(f"{name}_bar{k}", (0.24, 0.2, 0.08), (bxp, y, bz + 0.065), M[mm], bevel=0.02))
        for sy in (-1, 1):
            parts.append(sk.box(f"{name}_foot{sy}", (0.1, 0.05, 0.06), (bxp, sy * 0.6, bz - 0.04), M["bar_housing"]))
        parts.append(sk.box(f"{name}_push", (0.08, 1.2, 0.5), (L2 + 0.14, 0, 0.62), M["plastic"], bevel=0.03))
        for sy in (-1, 1):
            parts.append(sk.box(f"{name}_band{sy}", (2.9, 0.006, 0.16), (-0.15, sy * (s["hw"] + 0.003), 0.66), M["car_dark"]))
            # small grille lamps (cold white), off in the body, lit in the push bar
            parts.append(sk.box(f"{name}_pushlamp{sy}", (0.03, 0.12, 0.05), (L2 + 0.19, sy * 0.35, 0.8), M["bar_white"]))
        lb = sk.area_light(f"{name}_barlight", (bxp, 0, bz + 0.25), (0.25, 1.3), 30.0, colour=(0.6, 0.72, 1.0), rot=(0, 0, 0))
        lb.rotation_euler = (math.pi, 0, 0)  # pointing up would be useless: aim down at the roof and around
        lb.data.spread = math.radians(160)
        parts.append(lb)
    for p in parts:
        _parent(p, holder)
    holder.location = loc
    holder.rotation_euler = (0, 0, math.radians(heading_deg))
    return holder
