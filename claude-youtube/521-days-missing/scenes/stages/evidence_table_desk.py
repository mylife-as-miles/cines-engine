"""What dresses the record's close shot (camera `page`) in colour: a green desk blotter held in oxblood leather, and a
brass desk lamp with a green glass shade reaching into the frame's top-left corner. Both are shown for that camera only.

The record itself does not move: the blotter is a skin 0.08 mm above the wood, under the sheet (which rests 0.2 mm above
it), and the lamp neither covers the sheet nor throws a shadow on it. No marks, no maker, no tooling that reads as text.
"""
import math

import bpy  # noqa: F401
import bmesh
from mathutils import Matrix, Vector

import setkit as sk
import evidence_table_mats as mt
import evidence_table_paper as pp

TOP = pp.TOP
BLOTTER = dict(at=(0.055, -0.274), turn=-3.0, size=(0.456, 0.340))      # centre, degrees, w x h
STRIP = 0.040                                                             # the leather side bars
SHADE = dict(at=(-0.196, -0.186, TOP + 0.205), turn=27.0, tilt=10.0, L=0.250, W=0.135, H=0.074)
BASE = (-0.250, -0.112)


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _obj(name, bm, m, smooth=True):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = _link(bpy.data.objects.new(name, me))
    ob.data.materials.append(m)
    return ob


def _bevel(ob, w, segs=3):
    b = ob.modifiers.new("bevel", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = w, segs, "ANGLE", math.radians(35)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    return ob


def blotter():
    """The pad: a sheet of bottle-green blotting paper, its two ends slipped under leather bars with a stitched edge,
    a brass cap on each outer corner."""
    w, h = BLOTTER["size"]
    fr = Matrix.Translation((*BLOTTER["at"], TOP)) @ Matrix.Rotation(math.radians(BLOTTER["turn"]), 4, "Z")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=2, y_segments=2, size=0.5, matrix=Matrix.Diagonal((w, h, 1.0, 1.0)))
    felt = _obj("blotter", bm, mt.blotter("blotter green"))
    felt.matrix_world = fr @ Matrix.Translation((0.0, 0.0, 0.00008))
    out = [felt]
    lea, brs, thr = mt.leather("oxblood leather"), mt.brass("desk brass"), mt.matte("linen thread", (0.62, 0.45, 0.22), 0.8)
    for sx in (-1, 1):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((STRIP, h + 0.006, 0.0022, 1.0)))
        bar = _bevel(_obj("blotter_bar", bm, lea), 0.0009)
        bar.matrix_world = fr @ Matrix.Translation((sx * (w / 2 - STRIP / 2 + 0.003), 0.0, 0.0011))
        out.append(bar)
        # the stitches along the bar's inner edge: 5 mm long, 7 mm apart
        bm = bmesh.new()
        n = int((h - 0.012) / 0.007)
        for i in range(n):
            y = -((n - 1) / 2 - i) * 0.007
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.0, y, 0.0)) @ Matrix.Rotation(0.09, 4, "Z")
                                  @ Matrix.Diagonal((0.0007, 0.0047, 0.0005, 1.0)))
        st = _bevel(_obj("blotter_stitches", bm, thr), 0.0002, 2)
        st.matrix_world = fr @ Matrix.Translation((sx * (w / 2 - STRIP + 0.0068), 0.0, 0.0023))
        out.append(st)
        for sy in (-1, 1):
            bm = bmesh.new()
            a = 0.027
            v = [bm.verts.new((x, y, z)) for z in (0.0, 0.0032) for x, y in ((0, 0), (-sx * a, 0), (0, -sy * a))]
            for f in ((0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)):
                bm.faces.new([v[i] for i in f])
            cap = _bevel(_obj("blotter_corner", bm, brs), 0.0009)
            cap.matrix_world = fr @ Matrix.Translation((sx * (w / 2 + 0.0042), sy * (h / 2 + 0.0042), 0.0))
            out.append(cap)
    return out


def lamp(rgb, watts=3.6):
    """The lamp: a turned brass foot and column, a yoke, and a long shade of green cased glass, lit from inside by a
    pale-gold bulb: the glass glows deepest green at its ends and yellower over the bulb."""
    s = SHADE
    fr = Matrix.Translation(s["at"]) @ Matrix.Rotation(math.radians(s["turn"]), 4, "Z") @ Matrix.Rotation(math.radians(s["tilt"]), 4, "X")
    glass, brs = mt.lamp_glass("green glass shade", s["L"]), mt.brass("lamp brass")
    bm = bmesh.new()
    nu, nv = 56, 28
    rows = []
    for i in range(nu + 1):
        u = -1 + 2 * i / nu
        u = math.copysign(abs(u) ** 0.8, u)                      # finer toward the rounded ends
        k = max(0.0, 1.0 - abs(u) ** 5.0) ** 0.42
        k = 0.10 + 0.90 * k
        row = []
        for j in range(nv + 1):
            v = math.radians(-88 + 176 * j / nv)
            row.append(bm.verts.new((u * s["L"] / 2, s["W"] / 2 * math.sin(v) * (0.5 + 0.5 * k) * (1 if abs(u) < 1 else 1), s["H"] * math.cos(v) * k)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(nv):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    shade = _obj("green_shade", bm, glass)
    so = shade.modifiers.new("shell", "SOLIDIFY")
    so.thickness, so.offset = 0.0032, -1.0
    shade.matrix_world = fr
    out = [shade]

    def turned(name, prof, mw):
        ob = pp._solid_of_revolution(name, prof, brs, 48)
        ob.matrix_world = mw
        out.append(ob)
    # the finial and collar over the bulb, and the two end knobs of the yoke
    top = s["H"]
    turned("shade_finial", [(0.0, -0.002), (0.0135, -0.002), (0.0150, 0.0), (0.0145, 0.0028), (0.0085, 0.0045), (0.0055, 0.0075), (0.0070, 0.0105),
                            (0.0074, 0.0135), (0.0050, 0.0165), (0.0, 0.0175)], fr @ Matrix.Translation((0.0, 0.0, top)))
    for sx in (-1, 1):
        turned("shade_knob", [(0.0, -0.004), (0.0062, -0.004), (0.0070, 0.0), (0.0062, 0.0035), (0.0040, 0.006), (0.0048, 0.009), (0.0, 0.0115)],
               fr @ Matrix.Translation((sx * s["L"] / 2, 0.0, 0.006)) @ Matrix.Rotation(math.radians(90 * sx), 4, "Y"))
    # the foot and the column up into the shade
    turned("lamp_foot", [(0.0, 0.0), (0.0640, 0.0), (0.0660, 0.0025), (0.0655, 0.0060), (0.0600, 0.0085), (0.0560, 0.0095), (0.0540, 0.0125), (0.0400, 0.0170),
                         (0.0220, 0.0220), (0.0140, 0.0290), (0.0110, 0.0380), (0.0125, 0.0430), (0.0, 0.0440)], Matrix.Translation((*BASE, TOP)))
    a, b = Vector((*BASE, TOP + 0.042)), fr @ Vector((0.0, 0.0, top * 0.55))
    col = sk.cyl("lamp_column", 0.0062, (b - a).length, tuple((a + b) / 2), brs, verts=32)
    col.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    out.append(col)
    # its own light under the glass: the pool on the walnut round the foot (the record's key is the stage's spot, which
    # stands higher on the same side)
    pl = bpy.data.lights.new("green_lamp_light", "POINT")
    pl.energy, pl.color, pl.shadow_soft_size = watts, rgb, 0.018
    pt = _link(bpy.data.objects.new("green_lamp_light", pl))
    pt.location = fr @ Vector((0.0, 0.0, 0.020))
    out.append(pt)
    return out


def no_shadow_from(light, obs):
    """These objects do not shade this light (the shade stands between the record and its key)."""
    c = bpy.data.collections.new(light.name + " blockers")
    for o in obs:
        if o.type == "MESH":
            c.objects.link(o)
    light.light_linking.blocker_collection = c
    for co in c.collection_objects:
        co.light_linking.link_state = "EXCLUDE"
