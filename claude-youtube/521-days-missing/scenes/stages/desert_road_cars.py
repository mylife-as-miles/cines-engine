"""Generic vehicles for the desert road, modelled in Python at real sizes: no make, no badge, no insignia, no text,
blank plates. Built at the origin facing +X (+Y is the car's left), parented to a holder empty that `place` puts on
the ground (z, roll and pitch from the four wheel contacts).

    vehicle(name, kind)       kind: "suv" (the dark generic vehicle) | "patrol" (a generic marked sedan)
    set_lamps(holder, ...)    head lamps, tail lamps and (patrol) the light bar, per camera

Lower body: a convex hull through stations along the length, bevelled, wheel arches cut by booleans with dark
liners. Glasshouse: explicit panes (a bowed windscreen, side glass split by pillars, the rear glass) with a black
frit border, painted pillars and roof. Wheels: rounded tyre, rim, cap. The patrol car carries a light bar (black
extrusion, clear lens, LED modules in cold white and blue, never red, never amber), a push bar, an A-pillar
spotlight, roof and trunk antennas and a dark side band on white paint.
"""
import math

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import setkit as sk
import desert_road_mats as mt

M = mt.M

SPEC = {
    "suv": dict(L=4.95, hw=0.97, r=0.39, wb=2.95, wx=-0.12,
                body=[(2.47, 0.84, 0.50, 0.84), (2.40, 0.93, 0.42, 1.02), (2.0, 0.96, 0.40, 1.10), (0.95, 0.97, 0.38, 1.16),
                      (-2.2, 0.97, 0.40, 1.17), (-2.42, 0.95, 0.44, 1.14), (-2.48, 0.90, 0.52, 1.08)],
                belt=(0.92, -2.40, 1.15), roof=(0.02, -2.30, 1.82, 0.80), pillars=[(-0.42, -0.38), (-1.62, -1.58)],
                paint="car dark"),
    "patrol": dict(L=5.05, hw=0.95, r=0.34, wb=2.95, wx=0.05,
                   body=[(2.53, 0.80, 0.42, 0.68), (2.44, 0.90, 0.30, 0.80), (2.10, 0.94, 0.27, 0.86), (1.05, 0.95, 0.26, 0.97),
                         (-1.55, 0.95, 0.26, 0.99), (-2.25, 0.93, 0.28, 0.98), (-2.45, 0.90, 0.32, 0.95), (-2.54, 0.84, 0.42, 0.86)],
                   belt=(1.02, -1.52, 0.965), roof=(0.15, -0.98, 1.44, 0.70), pillars=[(-0.30, -0.28)],
                   paint="car white"),
}


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _hull(name, pts, m, bevel=0.0, angle=25):
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    res = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)],
                     context="VERTS")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = _link(bpy.data.objects.new(name, me))
    for mm in (m if isinstance(m, (list, tuple)) else [m]):
        me.materials.append(mm)
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = bevel, 3, "ANGLE"
        bv.angle_limit = math.radians(angle)
    me.shade_smooth()
    return ob


def _quad_grid(name, c00, c10, c11, c01, m, nu=1, nv=1, bulge=0.0):
    """A pane from four corners (u along c00->c10, v along c00->c01) with UVs 0..1; optionally bowed outward."""
    c00, c10, c11, c01 = (np.array(c, float) for c in (c00, c10, c11, c01))
    n = np.cross(c10 - c00, c01 - c00)
    n /= np.linalg.norm(n)
    V, UV = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv
            p = (1 - u) * (1 - v) * c00 + u * (1 - v) * c10 + u * v * c11 + (1 - u) * v * c01
            p = p + n * bulge * math.sin(math.pi * u) * (0.35 + 0.65 * math.sin(math.pi * v))
            V.append(tuple(p))
            UV.append((u, v))
    F = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            F.append((a, a + 1, a + nu + 2, a + nu + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = UV[me.loops[li].vertex_index]
    me.materials.append(m)
    me.shade_smooth()
    return _link(bpy.data.objects.new(name, me))


def _strip(name, a, b, w, t, m, bevel=0.006):
    """A pillar or trim strip from a to b, w the width vector, t the thickness vector."""
    a, b, w, t = (np.array(v, float) for v in (a, b, w, t))
    pts = [a, b, a + w, b + w]
    pts += [p + t for p in pts]
    return _hull(name, [tuple(p) for p in pts], m, bevel=bevel, angle=30)


def _box(name, size, loc, m, bevel=0.0, rot=(0, 0, 0)):
    return sk.box(name, size, loc, m, bevel=bevel, rot=rot)


def _cyl(name, r, depth, loc, m, rot=(0, 0, 0), verts=24, r2=None, bevel=0.0):
    ob = sk.cyl(name, r, depth, loc, m, rot=rot, verts=verts, r2=r2)
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = bevel, 3, "ANGLE"
        bv.angle_limit = math.radians(40)
    return ob


def _top_z(s, x):
    """The lower body's top height at x (stations interpolated)."""
    xs = [b[0] for b in s["body"]][::-1]
    zs = [b[3] for b in s["body"]][::-1]
    return float(np.interp(x, xs, zs))


def vehicle(name, kind):
    s = SPEC[kind]
    paint = M[s["paint"]]
    holder = _link(bpy.data.objects.new(name, None))
    parts, lamps = [], {}
    L2 = s["L"] / 2
    # ---------------- lower body
    pts = []
    for x, hw, zb, zt in s["body"]:
        for sy in (-1, 1):
            pts += [(x, sy * hw, zb), (x, sy * hw, zt - 0.05), (x, sy * (hw - 0.07), zt)]
    body = _hull(f"{name}_body", pts, paint, bevel=0.06)
    r = s["r"]
    axles = (s["wx"] + s["wb"] / 2, s["wx"] - s["wb"] / 2)
    for i, ax in enumerate(axles):
        cut = sk.cyl(f"{name}_archcut{i}", r + 0.075, s["hw"] * 2 + 0.4, (ax, 0, r + 0.03), M["black trim"],
                     rot=(math.pi / 2, 0, 0), verts=40)
        cut.hide_render = True
        cut.display_type = "WIRE"
        bo = body.modifiers.new(f"arch{i}", "BOOLEAN")
        bo.operation, bo.object, bo.solver = "DIFFERENCE", cut, "EXACT"
        parts.append(cut)
        parts.append(sk.cyl(f"{name}_liner{i}", r + 0.07, s["hw"] * 2 - 0.14, (ax, 0, r + 0.03), M["black trim"],
                            rot=(math.pi / 2, 0, 0), verts=40))
    body.modifiers.new("wn", "WEIGHTED_NORMAL")
    parts.append(body)
    if kind == "patrol":
        # the dark band along each side at door height, and the dark rocker
        for sy in (-1, 1):
            parts.append(_box(f"{name}_band{sy}", (3.3, 0.01, 0.24), (-0.25, sy * (s["hw"] + 0.002), 0.64), M["car band"], bevel=0.004))
            parts.append(_box(f"{name}_rocker{sy}", (2.2, 0.02, 0.1), (-0.2, sy * (s["hw"] - 0.01), 0.31), M["black trim"], bevel=0.01))
    # ---------------- glasshouse
    bxf, bxr, bz = s["belt"]
    rxf, rxr, rz, rhw = s["roof"]
    ghw = s["hw"] - 0.075
    zr_b = _top_z(s, bxr)
    gl = M["car glass"]
    ws = _quad_grid(f"{name}_windscreen", (bxf, -ghw + 0.03, bz), (bxf, ghw - 0.03, bz), (rxf, rhw - 0.01, rz),
                    (rxf, -rhw + 0.01, rz), gl, nu=10, nv=6, bulge=0.035)
    parts.append(ws)
    parts.append(_quad_grid(f"{name}_rearglass", (bxr, ghw - 0.03, zr_b), (bxr, -ghw + 0.03, zr_b), (rxr, -rhw + 0.01, rz + 0.005),
                            (rxr, rhw - 0.01, rz + 0.005), gl, nu=6, nv=4, bulge=0.02))
    # side glass, split at the pillars
    cuts_b = [bxf] + [p[0] for p in s["pillars"]] + [bxr]
    cuts_r = [rxf] + [p[1] for p in s["pillars"]] + [rxr]
    for sy in (-1, 1):
        for k in range(len(cuts_b) - 1):
            zb0 = bz if k == 0 else _top_z(s, cuts_b[k])
            zb1 = _top_z(s, cuts_b[k + 1]) if k + 1 < len(cuts_b) - 1 else zr_b
            parts.append(_quad_grid(f"{name}_side{sy}_{k}", (cuts_b[k], sy * ghw, zb0), (cuts_b[k + 1], sy * ghw, zb1),
                                    (cuts_r[k + 1], sy * rhw, rz), (cuts_r[k], sy * rhw, rz), gl))
        # A pillar (paint), B/C pillars (black), the rear (C/D) pillar (paint)
        a0, a1 = np.array((bxf, sy * ghw, bz)), np.array((rxf, sy * rhw, rz))
        parts.append(_strip(f"{name}_apillar{sy}", a0 + (0.0, -sy * 0.04, 0.0), a1 + (0.0, -sy * 0.03, 0.0),
                            (-0.075, 0, 0.012), (0.0, sy * 0.022, 0.012), paint))
        for k, (pb, pr) in enumerate(s["pillars"]):
            zb_ = _top_z(s, pb)
            parts.append(_strip(f"{name}_pillar{sy}_{k}", (pb + 0.045, sy * (ghw + 0.004), zb_), (pr + 0.04, sy * (rhw + 0.004), rz),
                                (-0.09, 0, 0), (0, sy * 0.008, 0), M["black trim"], bevel=0.003))
        parts.append(_strip(f"{name}_cpillar{sy}", (bxr + 0.12, sy * (ghw + 0.004), zr_b), (rxr + 0.05, sy * (rhw + 0.004), rz),
                            (-0.14, 0, 0), (0, sy * 0.012, 0), paint))
        # window surround: a thin black rubber line along the belt
        parts.append(_box(f"{name}_beltline{sy}", (bxf - bxr, 0.012, 0.02), ((bxf + bxr) / 2, sy * (ghw + 0.01), (bz + zr_b) / 2),
                          M["rubber"]))
    # roof skin over the panes' top edge
    roof_pts = []
    for sy in (-1, 1):
        roof_pts += [(rxf + 0.02, sy * (rhw + 0.015), rz - 0.012), (rxr - 0.02, sy * (rhw + 0.015), rz - 0.006),
                     (rxf - 0.06, sy * (rhw - 0.05), rz + 0.03), (rxr + 0.05, sy * (rhw - 0.05), rz + 0.036)]
    parts.append(_hull(f"{name}_roof", roof_pts, paint, bevel=0.018))
    # a dark cabin box behind the glass, so the panes have something to sit in front of
    parts.append(_box(f"{name}_cabin", (bxf - bxr - 0.15, ghw * 2 - 0.12, rz - bz - 0.06),
                      ((bxf + bxr) / 2, 0, (bz + rz) / 2 - 0.02), M["interior"]))
    # wipers resting at the base of the windscreen
    for k, (y0, y1) in enumerate(((-0.62, 0.05), (0.05, 0.72))):
        w = _box(f"{name}_wiper{k}", (0.018, y1 - y0, 0.014), (bxf - 0.05, (y0 + y1) / 2, bz + 0.03), M["black trim"], bevel=0.004)
        w.rotation_euler = (0, math.radians(-12), math.radians(-6))
        parts.append(w)
    parts.append(_box(f"{name}_cowl", (0.12, ghw * 2 - 0.1, 0.02), (bxf + 0.02, 0, bz + 0.005), M["black trim"], bevel=0.006))
    # ---------------- details on the body
    zt_hood = _top_z(s, 1.6)
    for sy in (-1, 1):
        # mirrors on stalks
        mx = bxf - 0.16
        parts.append(_box(f"{name}_mirror{sy}", (0.11, 0.17, 0.12), (mx, sy * (s["hw"] + 0.12), bz + 0.11), M["black trim"], bevel=0.025))
        parts.append(_box(f"{name}_mirrorarm{sy}", (0.06, 0.12, 0.03), (mx + 0.02, sy * (s["hw"] + 0.03), bz + 0.07), M["black trim"], bevel=0.008))
        # door seams and handles
        seams = [bxf - 0.02] + [p[0] for p in s["pillars"]] + ([-1.45] if kind == "patrol" else [-2.2])
        for k, sx in enumerate(seams):
            zt = _top_z(s, sx)
            parts.append(_box(f"{name}_seam{sy}_{k}", (0.007, 0.006, zt - 0.36), (sx, sy * (s["hw"] + 0.0005), (zt + 0.36) / 2 + 0.01),
                              M["rubber"]))
        for k, sx in enumerate(seams[:-1]):
            parts.append(_box(f"{name}_handle{sy}_{k}", (0.15, 0.025, 0.03), (sx - 0.18 if k == 0 else seams[k + 1] + 0.2, sy * (s["hw"] + 0.01),
                                                                               _top_z(s, sx) - 0.11), M["black trim"], bevel=0.008))
        # hood shut lines
        parts.append(_box(f"{name}_hoodline{sy}", (2.4 - bxf - 0.1, 0.006, 0.004),
                          ((2.35 + bxf) / 2, sy * (s["hw"] - 0.16), zt_hood + 0.003), M["rubber"]))
    # ---------------- wheels
    for ax in axles:
        for sy in (-1, 1):
            y = sy * (s["hw"] - 0.135)
            parts.append(_cyl(f"{name}_tyre", r, 0.235, (ax, y, r), M["tyre"], rot=(math.pi / 2, 0, 0), verts=40, bevel=0.05))
            parts.append(sk.cyl(f"{name}_rim", r * 0.64, 0.02, (ax, y + sy * 0.108, r),
                                M["steel wheel" if kind == "patrol" else "rim"], rot=(math.pi / 2, 0, 0), verts=32))
            parts.append(sk.cyl(f"{name}_cap", r * 0.26, 0.03, (ax, y + sy * 0.118, r),
                                M["chrome" if kind == "patrol" else "black trim"], rot=(math.pi / 2, 0, 0), verts=20))
    # ---------------- lamps, grille, bumpers, blank plates
    zf = _top_z(s, L2 - 0.15) - 0.11
    zr = _top_z(s, -L2 + 0.1) - 0.14
    head, tail = [], []
    for sy in (-1, 1):
        head.append(_box(f"{name}_head{sy}", (0.08, 0.36, 0.11), (L2 - 0.10, sy * (s["hw"] - 0.24), zf), M["lens off"], bevel=0.022))
        tw = 0.30 if kind == "patrol" else 0.2
        th = 0.13 if kind == "patrol" else 0.26
        tail.append(_box(f"{name}_tail{sy}", (0.06, tw, th), (-L2 + 0.03, sy * (s["hw"] - 0.06 - tw / 2), zr), M["tail off"], bevel=0.015))
        tail.append(_box(f"{name}_tailwrap{sy}", (0.16, 0.04, th * 0.9), (-L2 + 0.13, sy * (s["hw"] - 0.015), zr), M["tail off"], bevel=0.012))
    parts += head + tail
    lamps["head"], lamps["tail"] = head, tail
    parts.append(_box(f"{name}_grille", (0.05, 0.9, 0.17), (L2 - 0.06, 0, zf - 0.05), M["black trim"], bevel=0.015))
    zb0, zb1 = s["body"][0][2], s["body"][-1][2]
    parts.append(_box(f"{name}_bumperf", (0.16, s["hw"] * 1.9, 0.18), (L2 - 0.03, 0, zb0 + 0.02), M["black trim"], bevel=0.05))
    parts.append(_box(f"{name}_bumperr", (0.16, s["hw"] * 1.9, 0.18), (-L2 + 0.03, 0, zb1 + 0.02), M["black trim"], bevel=0.05))
    parts.append(_box(f"{name}_platef", (0.01, 0.3, 0.15), (L2 + 0.055, 0, zb0 + 0.04), M["plate"], bevel=0.004))
    parts.append(_box(f"{name}_plater", (0.01, 0.3, 0.15), (-L2 - 0.03, 0, zr - 0.2), M["plate"], bevel=0.004))
    # ---------------- lights (Blender lamps), energies set per camera
    lights = {}
    for sy in (-1, 1):
        li = bpy.data.lights.new(f"{name}_beam{sy}", "SPOT")
        li.energy, li.color = 0.0, (0.88, 0.92, 1.0)
        li.spot_size, li.spot_blend, li.shadow_soft_size = math.radians(48), 0.55, 0.06
        lo = _link(bpy.data.objects.new(f"{name}_beam{sy}", li))
        lo.location, lo.rotation_euler = (L2 + 0.02, sy * (s["hw"] - 0.24), zf), (0, math.radians(-86.0), 0)
        lo.visible_camera = False
        parts.append(lo)
        lights.setdefault("beam", []).append(lo)
    li = bpy.data.lights.new(f"{name}_tailglow", "AREA")
    li.shape, li.size, li.size_y = "RECTANGLE", 0.25, s["hw"] * 1.6
    li.energy, li.color = 0.0, mt.TAIL
    lo = _link(bpy.data.objects.new(f"{name}_tailglow", li))
    lo.location, lo.rotation_euler = (-L2 - 0.08, 0, zr), (0, math.radians(80.0), 0)
    lo.visible_camera = False
    parts.append(lo)
    lights["tailglow"] = lo
    if kind == "patrol":
        bar_parts, bar_lights = light_bar(name, rz + 0.036)
        parts += bar_parts
        lights.update(bar_lights)
        # push bar
        for sy in (-1, 1):
            parts.append(_box(f"{name}_push_up{sy}", (0.06, 0.07, 0.62), (L2 + 0.16, sy * 0.36, 0.63), M["black trim"], bevel=0.012))
            parts.append(_box(f"{name}_push_pad{sy}", (0.03, 0.08, 0.5), (L2 + 0.205, sy * 0.36, 0.66), M["rubber"], bevel=0.01))
        for z in (0.52, 0.86):
            parts.append(_box(f"{name}_push_x{int(z * 100)}", (0.05, 0.82, 0.05), (L2 + 0.15, 0, z), M["black trim"], bevel=0.01))
        parts.append(_box(f"{name}_push_mount", (0.22, 0.5, 0.06), (L2 + 0.05, 0, 0.44), M["black trim"], bevel=0.01))
        # driver-side A-pillar spotlight: a round housing pointing ahead, a stalk through the pillar
        sx, sy_, sz = bxf - 0.08, ghw + 0.11, bz + 0.13
        parts.append(_cyl(f"{name}_spot", 0.068, 0.15, (sx, sy_, sz), M["black trim"], rot=(0, math.pi / 2, 0), verts=24, bevel=0.012))
        parts.append(sk.cyl(f"{name}_spotlens", 0.058, 0.01, (sx + 0.078, sy_, sz), M["lens off"], rot=(0, math.pi / 2, 0), verts=24))
        parts.append(sk.cyl(f"{name}_spotstalk", 0.012, 0.12, (sx - 0.03, sy_ - 0.06, sz - 0.03), M["chrome"], rot=(math.pi / 2, 0, 0), verts=10))
        # antennas: a whip on the roof behind the bar, one on the trunk, a low puck
        parts.append(sk.cyl(f"{name}_ant_base1", 0.018, 0.02, (rxr + 0.25, -0.25, rz + 0.04), M["black trim"], verts=12))
        parts.append(sk.cyl(f"{name}_ant1", 0.0028, 0.62, (rxr + 0.25, -0.25, rz + 0.35), M["black trim"], verts=6, r2=0.0015))
        parts.append(sk.cyl(f"{name}_ant_base2", 0.016, 0.02, (-2.0, 0.42, _top_z(s, -2.0) + 0.01), M["black trim"], verts=12))
        parts.append(sk.cyl(f"{name}_ant2", 0.0025, 0.5, (-2.0, 0.42, _top_z(s, -2.0) + 0.26), M["black trim"], verts=6, r2=0.0013))
        parts.append(_box(f"{name}_puck", (0.12, 0.08, 0.03), (rxr + 0.32, 0.25, rz + 0.045), M["black trim"], bevel=0.012))
    else:
        # roof rails on the dark vehicle
        for sy in (-1, 1):
            parts.append(_box(f"{name}_rail{sy}", (rxf - rxr - 0.2, 0.035, 0.035), ((rxf + rxr) / 2, sy * (rhw - 0.08), rz + 0.05),
                              M["black trim"], bevel=0.01))
    for p in parts:
        if p.parent is None:
            p.parent = holder
    holder["kind"] = kind
    holder["parts"] = [p.name for p in parts]
    holder["lamps_head"] = [p.name for p in lamps["head"]]
    holder["lamps_tail"] = [p.name for p in lamps["tail"]]
    holder["lights"] = {k: ([o.name for o in v] if isinstance(v, list) else v.name) for k, v in lights.items()}
    return holder


BAR_SEGS = (-0.57, -0.38, -0.19, 0.0, 0.19, 0.38, 0.57)


def light_bar(name, z0):
    """Roof light bar: feet clamped to the roof, a black extrusion, LED modules in a front and a rear row behind a
    clear lens. A still shows one moment of the flash: the blues on one side hot, the other side between flashes."""
    s = SPEC["patrol"]
    rxf, rxr, rz, rhw = s["roof"]
    bx = rxf - 0.36
    parts = []
    for sy in (-1, 1):
        parts.append(_box(f"{name}_barfoot{sy}", (0.12, 0.06, 0.05), (bx, sy * 0.6, z0 + 0.01), M["bar housing"], bevel=0.01))
        parts.append(_box(f"{name}_barclamp{sy}", (0.08, 0.04, 0.09), (bx, sy * (rhw + 0.02), z0 - 0.03), M["bar housing"], bevel=0.008))
    parts.append(_box(f"{name}_barbase", (0.32, 1.30, 0.05), (bx, 0, z0 + 0.06), M["bar housing"], bevel=0.016))
    parts.append(_box(f"{name}_barspine", (0.05, 1.27, 0.058), (bx, 0, z0 + 0.114), M["bar housing"], bevel=0.008))
    mods = {}
    for row, dx in (("front", 0.075), ("rear", -0.075)):
        for k, y in enumerate(BAR_SEGS):
            kindc = "white" if abs(y) < 0.2 else "blue"
            if kindc == "blue":
                mname = "led blue a" if y > 0 else "led blue b"
            else:
                mname = "led white"
            sgn = 1 if dx > 0 else -1
            parts.append(_box(f"{name}_mod_{row}{k}_back", (0.05, 0.175, 0.05), (bx + dx - sgn * 0.02, y, z0 + 0.114),
                              M["module back"], bevel=0.004))
            led = _box(f"{name}_mod_{row}{k}", (0.008, 0.165, 0.042), (bx + dx + sgn * 0.008, y, z0 + 0.114), M[mname], bevel=0.002)
            parts.append(led)
            mods.setdefault(kindc, []).append(led)
    for sy in (-1, 1):
        parts.append(_box(f"{name}_alley{sy}", (0.18, 0.008, 0.04), (bx, sy * 0.635, z0 + 0.114), M["led white side"], bevel=0.002))
    lens = _box(f"{name}_barlens", (0.31, 1.30, 0.075), (bx, 0, z0 + 0.118), M["bar lens"], bevel=0.03)
    parts.append(lens)
    lights = {}
    for key, y, col in (("bar_blue_a", 0.47, mt.BLUE), ("bar_blue_b", -0.47, mt.BLUE), ("bar_white", 0.0, mt.COLD)):
        li = bpy.data.lights.new(f"{name}_{key}", "POINT")
        li.energy, li.color, li.shadow_soft_size = 0.0, col, 0.06
        lo = _link(bpy.data.objects.new(f"{name}_{key}", li))
        lo.location = (bx, y, z0 + 0.12)
        lo.visible_camera = False
        lights[key] = lo
        parts.append(lo)
    return parts, lights


# ---------------------------------------------------------------- placing and lamp states
def _children(holder):
    return [bpy.data.objects[n] for n in holder["parts"] if n in bpy.data.objects]


def show(holder, visible):
    holder.hide_render = not visible
    for o in _children(holder):
        if not o.name.endswith(("archcut0", "archcut1")):
            o.hide_render = not visible


def place(holder, x, y, heading_deg, ground):
    """Put the car on the ground: z, roll and pitch from the ground height under its four wheels."""
    s = SPEC[holder["kind"]]
    h = math.radians(heading_deg)
    fwd = np.array([math.cos(h), math.sin(h)])
    left = np.array([-math.sin(h), math.cos(h)])
    axles = (s["wx"] + s["wb"] / 2, s["wx"] - s["wb"] / 2)
    yw = s["hw"] - 0.135
    z = {}
    for ax in axles:
        for sy in (-1, 1):
            p = np.array([x, y]) + fwd * ax + left * sy * yw
            z[(ax, sy)] = float(ground(p[0], p[1]))
    zf = (z[(axles[0], 1)] + z[(axles[0], -1)]) / 2
    zr = (z[(axles[1], 1)] + z[(axles[1], -1)]) / 2
    zl = (z[(axles[0], 1)] + z[(axles[1], 1)]) / 2
    zrt = (z[(axles[0], -1)] + z[(axles[1], -1)]) / 2
    pitch = math.atan2(zf - zr, s["wb"])
    roll = math.atan2(zl - zrt, 2 * yw)
    zc = (zf + zr) / 2 - 0.012 + (zf - zr) / s["wb"] * (0 - (axles[0] + axles[1]) / 2)
    holder.rotation_mode = "ZYX"
    holder.rotation_euler = (roll, -pitch, h)
    holder.location = (x, y, zc)
    for o in _children(holder):
        o["ground_z"] = zc


def set_lamps(holder, head=0.0, tail=0.0, beam=0.0, tailglow=0.0, bar=None):
    """head/tail: lens emission strengths (0 = off); beam: each headlight spot's energy (W); tailglow: the area
    light behind the tail lamps (W); bar (patrol): dict(blue_a, blue_b, white, side, lights) or None = off."""
    for n in holder["lamps_head"]:
        o = bpy.data.objects[n]
        o.active_material = _lens(f"head lamp {holder.name}", "head lamp", head) if head > 0 else M["lens off"]
    for n in holder["lamps_tail"]:
        o = bpy.data.objects[n]
        o.active_material = _lens(f"tail lamp {holder.name}", "tail lamp", tail) if tail > 0 else M["tail off"]
    lights = holder["lights"]
    for n in lights.get("beam", []):
        bpy.data.objects[n].data.energy = beam
    bpy.data.objects[lights["tailglow"]].data.energy = tailglow
    if holder["kind"] == "patrol":
        b = bar or dict(blue_a=0.0, blue_b=0.0, white=0.0, side=0.0, lights=0.0)
        prefix = holder.name + "_mod_"
        for o in _children(holder):
            if o.name.startswith(prefix) and not o.name.endswith("_back"):
                mname = o.active_material.name.split(" @")[0]
                key = {"led blue a": "blue_a", "led blue b": "blue_b", "led white": "white"}[mname]
                o.active_material = _led(mname, holder.name, b[key])
            if o.name.startswith(holder.name + "_alley"):
                o.active_material = _led("led white side", holder.name, b["side"])
        for key, lk in (("blue_a", "bar_blue_a"), ("blue_b", "bar_blue_b"), ("white", "bar_white")):
            bpy.data.objects[lights[lk]].data.energy = b["lights"] * (b[key] / 60.0 if key != "white" else b[key] / 40.0)


def _lens(name, base, strength):
    m = bpy.data.materials.get(name)
    if m is None:
        m = M[base].copy()
        m.name = name
    m.node_tree.nodes["strength"].outputs[0].default_value = strength
    return m


def _led(base, owner, strength):
    name = f"{base} @{owner}"
    m = bpy.data.materials.get(name)
    if m is None:
        m = M[base].copy()
        m.name = name
    m.node_tree.nodes["strength"].outputs[0].default_value = strength
    return m
