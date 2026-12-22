"""Stage: the desk telephone (V2 06.09: "...the FBI."), late, at the end of call_room's table. Nobody is there any more.

    desk_phone      its small line lamp dark
    desk_phone_lit  the same picture with the lamp lit, in the film's signal orange, and what it spills on the table

Both are laid from the same light layers (call_room_layers.py), so they match to the pixel: the first of the two to be
rendered leaves its layers in out/stages/.layers, the second takes them from there and removes them.

An old corded office set, modelled here: charcoal plastic gone grey with dust, keys rubbed until nothing on them can be
read, a coiled cord, finger marks. No maker, no print, no letters.
"""
import hashlib
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import bmesh  # noqa: E402
import numpy as np  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import setkit as sk  # noqa: E402
import call_room as room  # noqa: E402
import call_room_layers as ly  # noqa: E402
import call_room_mats as mt  # noqa: E402
import call_room_set as st  # noqa: E402

EXPOSURE = room.EXPOSURE
AT, TURN = (1.84, -0.80), 10.0                                 # where the telephone stands on the table, and how it is turned
SLOPE = math.radians(24.0)                                     # its face
LAMP = (0.1005, 0.104)                                         # the line lamp on the face: right edge, half way up
SEE = dict(loc=(2.132, -1.050, 0.772), aim=(1.877, -0.679, 0.7350), lens=40.0, focus="fx_line", fstop=2.8, beat="06.09")
CAMERAS = {"desk_phone": dict(SEE), "desk_phone_lit": dict(SEE)}
COLD = dict(window=2.0, down=(0.20, 0.21, 0.23), room=0.4, desk_key=(7.0, 7.5, 8.6), desk_cold=0.30)
MIX = {"desk_phone": (COLD, {}), "desk_phone_lit": (COLD, dict(line_face=1.2, line_spill=8.0))}
GONE = ("lap_", "screen_laptop", "speaker", "spk_", "box_", "cable", "cup", "pad", "folder")       # call_room's own things on the table
M = {}


# ---------------------------------------------------------------- materials
def plastic(name, rgb, rough=(0.38, 0.55), dust=0.6, grime=0.6, spec=0.45, handled=0.5):
    """Moulded plastic after years on a desk: grey dust on what faces up, dirt in the corners, skin grease where it is held."""
    m, nt, b = mt._new(name)
    o = mt._obj(nt)
    geo = mt._n(nt, "ShaderNodeNewGeometry")
    sx = mt._n(nt, "ShaderNodeSeparateXYZ")
    mt._link(nt, geo.outputs["Normal"], sx.inputs[0])
    tone = mt._maprange(nt, mt._noise(nt, o, 14.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
    col = mt._mix(nt, tone, tuple(c * 0.86 for c in rgb), tuple(c * 1.16 for c in rgb))
    marks = mt._maprange(nt, mt._noise(nt, o, 105.0, 2.0, 0.5), 0.46, 0.70, 0.0, 1.0)          # finger marks: glossier, wiped
    col = mt._mix(nt, mt._maprange(nt, mt._ao(nt, 0.006), 0.35, 0.95, grime, 0.0), col, tuple(c * 0.30 for c in rgb))
    # hairline scratches, two ways
    acc = None
    for ang in (0.5, -0.9):
        mp = mt._n(nt, "ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, ang)
        mt._link(nt, o, mp.inputs["Vector"])
        n = mt._noise(nt, mp.outputs["Vector"], 1.0, 2.0, 0.45, mapping=(14.0, 900.0, 14.0))
        band = mt._math(nt, "SUBTRACT", 1.0, mt._math(nt, "DIVIDE", mt._math(nt, "ABSOLUTE", mt._math(nt, "SUBTRACT", n, 0.5)), 0.007), clamp=True)
        acc = band if acc is None else mt._math(nt, "MAXIMUM", acc, band)
    scr = mt._math(nt, "MULTIPLY", acc, mt._maprange(nt, mt._noise(nt, o, 24.0, 3.0, 0.55), 0.52, 0.68, 0.0, 1.0))
    col = mt._mix(nt, mt._math(nt, "MULTIPLY", scr, 0.35), col, tuple(min(1.0, c * 3.0 + 0.03) for c in rgb))
    # dust: a film in patches and single grains, on what faces up, less where fingers go
    up = mt._maprange(nt, sx.outputs["Z"], 0.45, 0.92, 0.0, 1.0)
    film = mt._maprange(nt, mt._noise(nt, o, 38.0, 5.0, 0.68), 0.34, 0.72, 0.18, 1.0)
    grain = mt._maprange(nt, mt._noise(nt, o, 1500.0, 2.0, 0.6), 0.62, 0.72, 0.0, 1.0)
    d = mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", film, 0.42), mt._math(nt, "MULTIPLY", grain, 0.55), clamp=True)
    d = mt._math(nt, "MULTIPLY", mt._math(nt, "MULTIPLY", d, up), mt._math(nt, "SUBTRACT", 1.0, mt._math(nt, "MULTIPLY", marks, handled)))
    d = mt._math(nt, "MULTIPLY", d, dust)
    col = mt._mix(nt, d, col, (0.235, 0.225, 0.205))
    mt._link(nt, col, b.inputs["Base Color"])
    r = mt._maprange(nt, tone, 0.0, 1.0, rough[1], rough[0])
    r = mt._math(nt, "SUBTRACT", r, mt._math(nt, "MULTIPLY", marks, 0.13 * handled))
    r = mt._math(nt, "ADD", r, mt._math(nt, "MULTIPLY", d, 0.5), clamp=True)
    mt._link(nt, r, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = spec
    mt._bump(nt, b, mt._math(nt, "SUBTRACT", mt._noise(nt, o, 1700.0, 2.0, 0.6), mt._math(nt, "MULTIPLY", scr, 0.7)), 0.10, 0.00018)
    return m


def rubbed(name):
    """What is left of the print on a key: broken pale flecks, never a sign."""
    m, nt, b = mt._new(name)
    o = mt._vadd(nt, mt._vscale(nt, mt._obj(nt), 1.0), (0.0, 0.0, 0.0))
    cv = mt._n(nt, "ShaderNodeCombineXYZ")
    mt._link(nt, mt._math(nt, "MULTIPLY", mt._rand(nt), 9.0), cv.inputs["X"])
    v = mt._vadd(nt, o, cv.outputs["Vector"])
    x, y, _ = mt._xyz(nt, mt._obj(nt))
    r2 = mt._math(nt, "ADD", mt._math(nt, "POWER", mt._math(nt, "DIVIDE", x, 0.0030), 2.0), mt._math(nt, "POWER", mt._math(nt, "DIVIDE", y, 0.0022), 2.0))
    a = mt._math(nt, "MULTIPLY", mt._maprange(nt, mt._noise(nt, v, 520.0, 3.0, 0.6), 0.57, 0.64, 0.0, 0.40), mt._maprange(nt, r2, 0.10, 1.0, 1.0, 0.0))
    b.inputs["Base Color"].default_value = (0.42, 0.41, 0.38, 1)
    b.inputs["Roughness"].default_value = 0.8
    mt._link(nt, a, b.inputs["Alpha"])
    return m


def stain(name, r0=0.0365, w=0.0032):
    """A coffee ring dried on the lacquer: darkest at its outer line, broken, with a run where the cup was set down again."""
    m, nt, b = mt._new(name)
    o = mt._obj(nt)
    x, y, _ = mt._xyz(nt, o)
    wob = mt._math(nt, "MULTIPLY", mt._math(nt, "SUBTRACT", mt._noise(nt, o, 30.0, 2.0, 0.5), 0.5), 0.0032)
    r = mt._math(nt, "ADD", mt._math(nt, "SQRT", mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", x, x), mt._math(nt, "MULTIPLY", y, y))), wob)
    line = mt._math(nt, "MULTIPLY", mt._maprange(nt, r, r0 - w, r0 - 0.0004, 0.0, 1.0), mt._maprange(nt, r, r0, r0 + 0.0007, 1.0, 0.0))
    line = mt._math(nt, "MULTIPLY", line, mt._maprange(nt, mt._noise(nt, o, 26.0, 3.0, 0.6), 0.36, 0.58, 0.10, 0.80))
    inner = mt._math(nt, "MULTIPLY", mt._maprange(nt, r, r0 - 0.001, r0, 1.0, 0.0), mt._maprange(nt, mt._noise(nt, o, 55.0, 3.0, 0.6), 0.55, 0.75, 0.0, 0.10))
    b.inputs["Base Color"].default_value = (0.016, 0.0075, 0.0035, 1)
    b.inputs["Roughness"].default_value = 0.30
    mt._link(nt, mt._math(nt, "MAXIMUM", line, inner), b.inputs["Alpha"])
    return m


def smoked(name):
    """The line lamp's cap: smoked plastic, dull when it is out; its light is a layer of its own."""
    m, nt, b = mt._new(name)
    b.inputs["Base Color"].default_value = (0.055, 0.030, 0.020, 1)
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Emission Color"].default_value = (*st.AMBER, 1)
    b.inputs["Emission Strength"].default_value = 1.0
    m.cycles.emission_sampling = "NONE"
    return m


def materials():
    M.update(body=plastic("phone body", (0.052, 0.052, 0.054), dust=0.62), plate=plastic("phone face", (0.034, 0.034, 0.036), dust=0.70, handled=0.7),
             handset=plastic("phone handset", (0.030, 0.030, 0.032), rough=(0.26, 0.46), dust=0.42, handled=0.9),
             key=plastic("phone key", (0.150, 0.148, 0.142), rough=(0.30, 0.50), dust=0.22, grime=0.75, handled=0.8),
             fkey=plastic("phone line key", (0.080, 0.080, 0.082), dust=0.30, grime=0.7, handled=0.8), gap=mt.matte("phone gap", (0.004, 0.004, 0.004)),
             glass=mt.black_glass("phone window", rough=(0.16, 0.42)), cord=plastic("phone cord", (0.024, 0.024, 0.026), rough=(0.34, 0.5), dust=0.55, grime=0.4),
             mark=rubbed("phone rubbed print"), ring=stain("coffee ring"), lamp=smoked("phone line lamp"),
             pen=plastic("pen barrel", (0.012, 0.022, 0.060), rough=(0.18, 0.34), dust=0.15, handled=0.9), tip=mt.satin("pen tip", (0.42, 0.40, 0.37), (0.25, 0.4), metal=1.0),
             manila=mt.paper("manila card", (0.200, 0.152, 0.092)), speck=mt.matte("dust grain", (0.36, 0.34, 0.31)))


# ---------------------------------------------------------------- shapes
def outline(w, h, r, seg=5):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / seg)), cy + r * math.sin(math.radians(a0 + 90 * i / seg))) for i in range(seg + 1)]
    return pts


def stack(name, loops, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), smooth=50.0):
    """Skin a pile of same-count loops [(points, z)...], closed on top."""
    bm = bmesh.new()
    rows = [[bm.verts.new((x, y, z)) for x, y in pts] for pts, z in loops]
    n = len(rows[0])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rows[-1])
    ob = st.link_bm(name, bm, m, smooth)
    ob.parent, ob.location, ob.rotation_euler = parent, loc, rot
    return ob


def key(name, u, v, w, h, rise, m, parent, rng, r=0.0022):
    """A key cap with a soft crown, in its own dark slot, never quite level with the next one."""
    stack(f"{name}_slot", [(outline(w + 0.0016, h + 0.0016, r + 0.0006), 0.00125), (outline(w + 0.0015, h + 0.0015, r + 0.0006), 0.00135)], M["gap"], parent, (u, v, 0))
    z = rise + rng.gauss(0, 0.00014)
    ins = ((0.0, 0.0), (0.0, z - 0.0011), (0.0003, z - 0.0005), (0.0009, z - 0.00012), (0.0020, z), (0.0034, z + 0.00008))
    ob = stack(name, [(outline(w - 2 * i, h - 2 * i, max(r - i * 0.6, 0.0006)), q) for i, q in ins], m, parent, (u, v, 0.0013),
               (math.radians(rng.gauss(0, 0.5)), math.radians(rng.gauss(0, 0.5)), math.radians(rng.gauss(0, 0.25))))
    return ob, z + 0.0013


def spline(points, n):
    """Catmull-Rom through `points`, n samples evenly by length."""
    P = [Vector(p) for p in points]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    fine = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(60):
            t = k / 60
            fine.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    fine.append(P[-2])
    s = np.concatenate([[0], np.cumsum([(q - p).length for p, q in zip(fine, fine[1:])])])
    F = np.array([tuple(p) for p in fine])
    u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, F[:, k]) for k in range(3)], 1), s[-1]


def coil(name, points, parent, r=0.0044, wire=0.00125, pitch=0.0029):
    """The coiled cord: a helix laid along a path, here and there pulled open."""
    steps = 13
    _, length = spline(points, 50)
    P, _ = spline(points, 3000)
    ds = length / (len(P) - 1)
    s = np.arange(len(P)) * ds
    rng = np.random.default_rng(5)
    loose = np.interp(s, np.linspace(0, length, 14), 1.0 + np.clip(rng.normal(0.12, 0.30, 14), 0.0, 1.2))
    loose[s < 0.030] = 2.4
    loose[s > length - 0.024] = 2.2
    ph = np.concatenate([[0], np.cumsum(2 * np.pi * ds / (pitch * loose[:-1]))])
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.zeros_like(P)
    N[0] = np.cross(T[0], (0, 0, 1))
    N[0] /= np.linalg.norm(N[0])
    for i in range(1, len(P)):
        v = N[i - 1] - T[i] * (N[i - 1] @ T[i])
        N[i] = v / np.linalg.norm(v)
    B = np.cross(T, N)
    a = np.arange(0, ph[-1], 2 * np.pi / steps)
    sa = np.interp(a, ph, s)

    def at(X):
        return np.stack([np.interp(sa, s, X[:, k]) for k in range(3)], 1)
    H = at(P) + r * (np.cos(a)[:, None] * at(N) + np.sin(a)[:, None] * at(B))
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", wire, 2, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(H) - 1)
    sp.points.foreach_set("co", np.concatenate([H, np.ones((len(H), 1))], 1).ravel().astype(np.float32))
    sp.use_smooth = True
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(M["cord"])
    ob.parent = parent
    return ob


def handset(parent):
    """Lies in its cradle on the left of the face. Stations along it: (v, height, width, thickness)."""
    S = [(-0.0005, 0.0205, 0.030, 0.013), (0.002, 0.0205, 0.041, 0.020), (0.008, 0.0210, 0.0465, 0.0250), (0.030, 0.0215, 0.0480, 0.0265), (0.048, 0.0235, 0.0465, 0.0255),
         (0.062, 0.0300, 0.0395, 0.0220), (0.080, 0.0365, 0.0350, 0.0205), (0.108, 0.0390, 0.0340, 0.0200), (0.136, 0.0365, 0.0350, 0.0205),
         (0.154, 0.0300, 0.0400, 0.0225), (0.168, 0.0240, 0.0475, 0.0260), (0.188, 0.0220, 0.0495, 0.0270), (0.208, 0.0215, 0.0480, 0.0255), (0.214, 0.0210, 0.0425, 0.0205), (0.2165, 0.0210, 0.031, 0.013)]
    A = np.array(S)
    P = [Vector((a[0], a[1], 0)) for a in S]
    keyed = np.concatenate([[0], np.cumsum([(q - p).length for p, q in zip(P, P[1:])])])
    bm, rows, seg = bmesh.new(), [], 36
    for t in np.linspace(0, keyed[-1], 74):
        i = min(max(np.searchsorted(keyed, t) - 1, 0), len(S) - 2)
        f = (t - keyed[i]) / (keyed[i + 1] - keyed[i])
        a, b, c, d = (A[min(max(k, 0), len(S) - 1)] for k in (i - 1, i, i + 1, i + 2))
        v, w, wd, th = 0.5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
        row = []
        for k in range(seg):
            q = 2 * math.pi * k / seg
            cs, sn = math.cos(q), math.sin(q)
            e = 2 / 3.1
            row.append(bm.verts.new((wd / 2 * math.copysign(abs(cs) ** e, cs), v, w + th / 2 * math.copysign(abs(sn) ** e, sn))))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(seg):
            bm.faces.new((a[k], b[k], b[(k + 1) % seg], a[(k + 1) % seg]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = st.link_bm("phone_handset", bm, M["handset"], 60.0)
    ob.parent, ob.location, ob.rotation_euler = parent, (-0.0715, 0.0, 0.0), (0, 0, math.radians(-0.8))
    for v in (0.028, 0.190):
        st.cyl(f"phone_pad{v}", 0.0205, 0.010, (-0.0715, v, 0.0080), M["gap"], verts=48, parent=parent)
    return ob


def telephone():
    """In its own measures: x to the right, y away from whoever uses it, z up; 205 mm wide, 205 deep, 109 high at the back."""
    rng = random.Random(9)
    e = st.empty("phone", (*AT, st.TOP), TURN)
    prof = [(0.0060, 0.0075), (0.0000, 0.0110), (0.0000, 0.0190), (0.0030, 0.0235), (0.1985, 0.1106), (0.2045, 0.1098), (0.2070, 0.1050), (0.2070, 0.0640), (0.1960, 0.0075)]
    bm, X = bmesh.new(), (-0.1025, 0.1025)
    rows = [[bm.verts.new((x, y, z)) for y, z in prof] for x in X]
    bm.faces.new(rows[0])
    bm.faces.new(rows[1][::-1])
    for i in range(len(prof)):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][(i + 1) % len(prof)], rows[0][(i + 1) % len(prof)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b = st.link_bm("phone_body", bm, M["body"], None)
    b.parent = e
    bv = b.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.0032, 4, "ANGLE", math.radians(20)
    b.modifiers.new("wn", "WEIGHTED_NORMAL")
    for p in b.data.polygons:
        p.use_smooth = True
    st.box("phone_base", (0.1985, 0.186, 0.0085), (0, 0.102, 0.0052), M["gap"], bevel=0.002, parent=e)
    f = st.empty("phone_front", (0, 0.0030, 0.0235), 0)
    f.parent, f.rotation_euler = e, (SLOPE, 0, 0)
    stack("phone_cradle", [(outline(0.0560, 0.2060, 0.010), 0.0), (outline(0.0560, 0.2060, 0.010), 0.0028), (outline(0.0545, 0.2045, 0.0093), 0.0036)], M["body"], f, (-0.0715, 0.1065, 0))
    stack("phone_plate", [(outline(0.1330, 0.1965, 0.006), 0.0), (outline(0.1330, 0.1965, 0.006), 0.0009), (outline(0.1322, 0.1957, 0.0056), 0.0013)], M["plate"], f, (0.0290, 0.1055, 0))
    # the window of the display: blank, dull, off
    stack("phone_bezel", [(outline(0.0980, 0.0400, 0.0035), 0.0012), (outline(0.0980, 0.0400, 0.0035), 0.0026), (outline(0.0962, 0.0382, 0.0028), 0.0032)], M["fkey"], f, (0.0150, 0.1800, 0))
    stack("phone_window", [(outline(0.0860, 0.0290, 0.0016), 0.0030), (outline(0.0856, 0.0286, 0.0016), 0.00335)], M["glass"], f, (0.0150, 0.1802, 0))
    for r in range(4):                                         # the number keys
        for c in range(3):
            u, v = -0.0215 + 0.0212 * c, 0.0270 + 0.0190 * r
            k, z = key(f"phone_key{r}{c}", u, v, 0.0160, 0.0118, 0.0030, M["key"], f, rng)
            w = 0.0034
            me = bpy.data.meshes.new("rubbed")
            me.from_pydata([(-w, -w * 0.8, 0), (w, -w * 0.8, 0), (w, w * 0.8, 0), (-w, w * 0.8, 0)], [], [(0, 1, 2, 3)])
            me.materials.append(M["mark"])
            o = bpy.data.objects.new(f"phone_mark{r}{c}", me)
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location = k, (0, 0, z - 0.0013 + 0.00016)
    for c in range(3):                                         # three wide ones under the window
        key(f"phone_soft{c}", -0.0190 + 0.0260 * c, 0.1335, 0.0215, 0.0080, 0.0024, M["fkey"], f, rng)
    for r in range(5):                                         # the lines, down the right side
        key(f"phone_line{r}", 0.0755, 0.0270 + 0.0192 * r, 0.0225, 0.0095, 0.0026, M["fkey"], f, rng, r=0.0018)
        stack(f"phone_led{r}", [(outline(0.0030, 0.0052, 0.0010), 0.0010), (outline(0.0026, 0.0048, 0.0010), 0.0018)], M["glass"], f, (0.0580, 0.0270 + 0.0192 * r, 0))
    # the line lamp: a smoked cap let into the right edge, seen from in front and from the side
    lens = st.box("phone_line_lamp", (0.0084, 0.0230, 0.0078), (LAMP[0] - 0.0004, LAMP[1], -0.0024), M["lamp"], bevel=0.0026, seg=5, parent=f)
    handset(f)
    coil("phone_cord", [(-0.0715, 0.004, 0.0420), (-0.0722, -0.012, 0.0370), (-0.0700, -0.030, 0.0140), (-0.0440, -0.0400, 0.0062), (0.0020, -0.0360, 0.0062), (0.0440, -0.0400, 0.0062),
                        (0.0620, -0.0580, 0.0062), (0.0420, -0.0760, 0.0062), (-0.0060, -0.0700, 0.0062), (-0.0600, -0.0760, 0.0062), (-0.1200, -0.0600, 0.0062), (-0.1560, -0.0100, 0.0062),
                        (-0.1580, 0.050, 0.0062), (-0.1370, 0.104, 0.0062), (-0.1060, 0.130, 0.0190)], e)
    st.empty("fx_line", (0, 0, 0)).parent = lens
    return e, f, lens


def pen(x, y, turn):
    e = st.empty("pen", (x, y, st.TOP + 0.0049), turn)
    flat = (0, math.pi / 2, 0)
    for n, prof, m in (("barrel", [(0.0, -0.066), (0.0034, -0.066), (0.0043, -0.064), (0.0045, -0.030), (0.0046, 0.030), (0.0043, 0.047), (0.0036, 0.052)], "pen"),
                       ("tip", [(0.0037, 0.0518), (0.0031, 0.056), (0.0017, 0.0655), (0.0010, 0.0670), (0.0006, 0.0695), (0.0, 0.0697)], "tip"),
                       ("push", [(0.0, -0.0765), (0.0016, -0.0765), (0.0021, -0.0755), (0.0021, -0.0655)], "tip")):
        st.lathe(f"pen_{n}", prof, (0, 0, 0), M[m], segs=40, parent=e).rotation_euler = flat
    st.box("pen_clip", (0.036, 0.0032, 0.0009), (-0.045, 0.0016, 0.0056), M["tip"], bevel=0.0003, parent=e, rot=(math.radians(-16), 0, 0))
    return e


def crumbs(parent, f):
    """Single grains and a few fibres, on the set and round it: what a lamp from the side finds on any desk."""
    rng, bm = random.Random(21), bmesh.new()
    down = parent.matrix_world.inverted()

    def grain(p, r):
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(p) @ Matrix.Diagonal((1, rng.uniform(0.5, 1), 0.6, 1)))
    for _ in range(330):
        u, v = rng.uniform(-0.035, 0.094), abs(rng.gauss(0, 0.09)) % 0.2
        grain(f.matrix_local @ Vector((u, 0.203 - v, 0.0014)), rng.uniform(0.00006, 0.00019))
    for _ in range(420):
        grain(Vector((rng.uniform(-0.2, 0.32), rng.uniform(-0.18, 0.2), 0.0001)), rng.uniform(0.00006, 0.00022))
    ob = st.link_bm("dust_grains", bm, M["speck"], None)
    ob.parent = parent
    for i in range(16):
        on = i < 7
        x, y = (rng.uniform(-0.03, 0.09), rng.uniform(0.02, 0.19)) if on else (rng.uniform(0.0, 0.26), rng.uniform(-0.16, 0.12))
        pts, a = [], rng.uniform(0, 6.3)
        for k in range(5):
            p = Vector((x + 0.0011 * k * math.cos(a), y + 0.0011 * k * math.sin(a), 0.0017 + 0.0005 * math.sin(k * 1.4)))
            pts.append(f.matrix_local @ p if on else p - Vector((0, 0, 0.0013)))
            a += rng.uniform(-0.7, 0.7)
        st.tube(f"dust_fibre{i}", pts, 0.000035, M["speck"], res=1, parent=parent)
    return down


def build(cast=False):
    room.CAMERAS.update(CAMERAS)
    room.build(cast=False)                                     # nobody in the room, whoever asks
    sc = bpy.context.scene
    for o in [o for o in sc.objects if o.name.startswith(GONE)]:
        bpy.data.objects.remove(o)
    materials()
    e, f, lens = telephone()
    bpy.context.view_layer.update()
    crumbs(e, f)

    def world(x, y, z=0.0):
        return e.matrix_world @ Vector((x, y, z))
    p = world(0.196, 0.132)
    pen(p.x, p.y, TURN + 47.0)
    p = world(0.186, 0.040)
    q = 0.046
    me = bpy.data.meshes.new("coffee_ring")
    me.from_pydata([(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(M["ring"])
    ring = bpy.data.objects.new("coffee_ring", me)
    sc.collection.objects.link(ring)
    ring.location, ring.rotation_euler = (p.x, p.y, st.TOP + 0.00012), (0, 0, 0.7)
    p = world(0.262, 0.262)
    st.folder("folder", p.x, p.y, TURN - 31.0)
    for o in sc.objects:
        if o.name.startswith("folder_") and o.data.materials and o.data.materials[0] == st.M["folder"]:
            o.data.materials[0] = M["manila"]
    # light of its own: a desk lamp out of frame on the left, the window's cold from behind, and the line lamp
    c = world(0.0, 0.10, 0.06)
    ly.group("desk_key", st.area("desk_key", world(-0.50, 0.06, 0.46), (0.10, 0.10), 1.6, st.WARM, spread=120, aim=c))
    ly.group("desk_cold", st.area("desk_cold", world(0.12, 1.05, 0.52), (1.1, 0.5), 5.0, st.COLD, spread=140, aim=c))
    ly.group("line_face", lens)
    w = f.matrix_world @ Vector((LAMP[0] + 0.0075, LAMP[1], 0.0015))
    li = bpy.data.lights.new("line_spill", "POINT")
    li.energy, li.color, li.shadow_soft_size = 0.05, st.AMBER, 0.004
    lo = bpy.data.objects.new("line_spill", li)
    sc.collection.objects.link(lo)
    lo.location, lo.visible_camera = w, False
    ly.group("line_spill", lo)
    install_hook()


# ---------------------------------------------------------------- one render for the two pictures
def _kept(res, args, kw):
    """Where this pair's layers wait: named after the picture's size, its settings and this stage's files."""
    h = hashlib.sha1(repr((tuple(res), args[:1], sorted((k, str(v)) for k, v in kw.items() if k != "exposure"))).encode())
    for f in ("call_room_phone.py", "call_room.py", "call_room_set.py", "call_room_mats.py"):
        h.update(open(os.path.join(HERE, f), "rb").read())
    return os.path.join(HERE, "..", "..", "out", "stages", ".layers", f"desk_phone_{h.hexdigest()[:12]}.npz")


def install_hook():
    orig = sk.render._orig                                     # the kit's own render, under call_room's

    def render(path, *args, **kw):
        sc = bpy.context.scene
        name = room.which_camera()
        res = tuple(args[1] if len(args) > 1 else kw.get("res", (1920, 1080)))
        sc.cycles.sample_clamp_indirect, sc.cycles.use_light_tree, sc.cycles.seed = 6.0, True, 7
        kept = _kept(res, args, kw) if orig.__module__ == "setkit" else None         # the depth pass brings a render of its own
        if kept and os.path.exists(kept):
            z = np.load(kept)
            layers = {k: z[k].astype(np.float32) for k in z.files}
            os.remove(kept)
            print(f"PHONE the partner's layers: {os.path.basename(kept)}", flush=True)
        else:
            layers = ly.render_layers(orig, *args, keep="desk_phone", **kw)
            if kept and name in ("desk_phone", "desk_phone_lit"):
                os.makedirs(os.path.dirname(kept), exist_ok=True)
                np.savez(kept, **{k: a.astype(np.float16) for k, a in layers.items() if k in COLD or k.startswith("line_")})
        cold, signal = MIX[name]
        # through the same half floats either way, or the two would differ in the last digit
        ly.develop({k: a.astype(np.float16).astype(np.float32) for k, a in layers.items()}, cold, kw.get("exposure", EXPOSURE), path, signal=signal)
    render._orig = orig
    sk.render = render


def frame_metadata(name, scene, resolution):
    """For the camera move: the point to hold (the line lamp), in fractions of the frame, and how far it is."""
    out = sk.plate_optics(name, scene, resolution)
    v = world_to_camera_view(scene, scene.camera, bpy.data.objects["fx_line"].matrix_world.translation)
    return {**out, "hold": [round(v.x, 3), round(1 - v.y, 3)], "hold_m": round(v.z, 3)}
