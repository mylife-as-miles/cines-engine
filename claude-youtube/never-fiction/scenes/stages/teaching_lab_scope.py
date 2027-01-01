"""A teaching microscope of no make, the size of a real one (0.20 x 0.27 x 0.40 m): cast white stand, black stage, four objectives with
their coloured rings, two eyepieces. No plate, no name, no number.

Local space: on the bench at z = 0, the optical axis at x = y = 0, whoever looks through it sits at -y; the arm stands at +y.
scope(...) builds one; copy(...) sets another beside it with its own small differences.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from hospital_bay_kit import M, Mat, Noise, holder, lathe, loft, mesh, prism, quads, rbox, round_rect, tube
from hospital_bay_mats import enamel, lens_glass, metal, plastic

PARFOCAL, TOP = 0.045, 0.1530                                                       # shoulder of an objective over the slide; the stage's upper face
OBJ = (("red", 0.0270, 0.0062, (0.520, 0.020, 0.028)), ("amber", 0.0345, 0.0044, (0.620, 0.330, 0.020)), ("sky", 0.0442, 0.0026, (0.045, 0.330, 0.640)), ("pale", 0.0448, 0.0022, (0.640, 0.670, 0.660)))


def build_mats():
    enamel("scope white", (0.560, 0.605, 0.585), 0.30, 0.16, base=(0.16, 0.165, 0.165), scale=1.6, dirt=0.42)
    enamel("scope slate", (0.040, 0.082, 0.098), 0.34, 0.2, base=(0.20, 0.21, 0.21), scale=1.6, dirt=0.3)
    plastic("scope black", (0.013, 0.0145, 0.016), 0.36, 0.5, 900.0, dirt=0.25)
    enamel("stage black", (0.012, 0.0135, 0.015), 0.38, 0.75, base=(0.34, 0.36, 0.36), scale=2.2, dirt=0.2)
    plastic("eye rubber", (0.010, 0.011, 0.012), 0.72, 0.4, 700.0, dirt=0.35)
    metal("scope steel", (0.62, 0.645, 0.65), 0.20, 0.5, dull=0.2)
    metal("scope satin", (0.50, 0.53, 0.535), 0.34, 0.3, dull=0.25)
    for n, *_, rgb in OBJ:
        enamel("ring " + n, rgb, 0.3, 0.1, dirt=0.1)
    g = Mat("lens front", (0.010, 0.018, 0.024), 0.03, spec=0.8)
    g.set(coat=1.0, coat_rough=0.02)
    lens_glass("slide glass", 0.02, 0.01)
    s = Mat("stain", (0.300, 0.030, 0.165), 0.5)
    o = s.obj()
    s.set(base=s.mix(s.mr(s.noise(o, 420.0, 5.0, 0.66), 0.40, 0.62, 0.0, 1.0), (0.440, 0.110, 0.300), (0.150, 0.020, 0.150)))
    w = Mat("lamp lens", (0.44, 0.48, 0.47), 0.18)
    w.set(coat=1.0, coat_rough=0.05)


def cog(r, n=42, d=0.00065, pts=6):
    """The outline of a knurled knob."""
    a = np.linspace(0, 2 * math.pi, n * pts, endpoint=False)
    k = r + d * np.clip(1.7 * np.sin(n * a), -1, 1)
    return [(float(q * math.cos(t)), float(q * math.sin(t))) for q, t in zip(k, a)]


def along(path, sizes, r, n=7):
    """Rounded-rectangle sections square to a path in the y-z plane: rings for loft(). sizes: (width along x, depth)."""
    P = np.array(path, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    rings = []
    for (y, z), (ty, tz), (w, d), q in zip(P, T, sizes, r):
        rings.append([(a, y + b * -tz, z + b * ty) for a, b in round_rect(w, d, q, n)])
    return rings


def spline(K, n):
    """Catmull-Rom through K, n steps between two keys."""
    K = np.array(K, float)
    E = np.vstack([2 * K[0] - K[1], K, 2 * K[-1] - K[-2]])
    out = []
    for i in range(1, len(E) - 2):
        a, b, c, d = E[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [K[-1]])


def objective(p, name, L, tip):
    """Hangs from its shoulder at the origin along -z."""
    s, b = M["scope steel"], M["scope black"]
    r = 0.0118
    a = min(0.018, L * 0.55)
    prof = [(0, 0.0), (r, 0.0), (r, -0.0035), (r - 0.0006, -0.0042), (r - 0.0006, -a + 0.0035)]
    lathe("objective", prof + [(r, -a + 0.0028), (r, -a), (r - 0.0022, -a - 0.0016)], s, 40, parent=p, smooth=35)
    lathe("objective knurl", [(r + 0.0004, -0.0062), (r + 0.0006, -0.0066), (r + 0.0006, -0.0102), (r + 0.0004, -0.0106), (r - 0.002, -0.0106), (r - 0.002, -0.0062)], b, 40, parent=p, smooth=30)
    lathe("objective ring", [(r - 0.0003, -a + 0.0062), (r, -a + 0.0059), (r, -a + 0.0044), (r - 0.0003, -a + 0.0041)], M["ring " + name], 40, parent=p, smooth=30)
    t = r - 0.0022
    q = L - a
    lathe("objective nose", [(t, -a - 0.0014), (t, -a - q * 0.38), (t - 0.0012, -a - q * 0.44), ((t + tip) / 2, -a - q * 0.80), (tip + 0.0012, -L + 0.0004), (tip + 0.0006, -L), (tip * 0.72, -L), (tip * 0.70, -L + 0.0006)], s, 40, parent=p, smooth=35)
    lathe("objective glass", [(0, -L + 0.0002), (tip * 0.4, -L + 0.0003), (tip * 0.72, -L + 0.0007)], M["lens front"], 24, parent=p, smooth=80)


def scope(name, loc, rz=0.0, turn=1, head=0.0, parent=None, seed=1):
    """turn: which objective looks down; head: the binocular head's turn in degrees."""
    h = holder(name, loc, rz, parent)
    W, S, B, K = M["scope white"], M["scope slate"], M["scope black"], M["scope steel"]
    # foot: a low casting, wider at the front, hollow under its edge
    rings = []
    for z, inset in ((0.004, 0.0035), (0.0062, 0.0005), (0.009, 0.0), (0.031, 0.0), (0.040, 0.0022), (0.0455, 0.0068), (0.0478, 0.0135)):
        y0, y1 = -0.130 + inset, 0.128 - inset
        out = []
        for a, b in round_rect(1.0, 1.0, 0.13, 9):
            y = y0 + (b + 0.5) * (y1 - y0)
            w = (0.184 - 0.030 * (b + 0.5)) - 2 * inset
            out.append((a * w, y, z - 0.0035 * max(0.0, -(y + 0.07) / 0.06) * (z > 0.03)))
        rings.append(out)
    loft("scope foot", rings, W, parent=h, smooth=50)
    for x in (-0.068, 0.068):
        for y in (-0.105, 0.105):
            lathe("scope pad", [(0, 0), (0.010, 0), (0.011, 0.001), (0.011, 0.006), (0, 0.006)], M["eye rubber"], 20, parent=h, loc=(x * (1 - 0.1 * (y > 0)), y, 0))
    # illuminator
    lathe("field ring", [(0.0300, 0.0470), (0.0300, 0.0560), (0.0292, 0.0572), (0.0262, 0.0576), (0.0255, 0.0560), (0.0250, 0.0548)], B, 56, parent=h, smooth=35)
    lathe("field glass", [(0, 0.0585), (0.012, 0.0578), (0.021, 0.0560), (0.0252, 0.0546)], M["lamp lens"], 48, parent=h, smooth=80)
    # arm: one swan of cast metal
    K0 = spline([(0.094, 0.030), (0.093, 0.085), (0.0935, 0.140), (0.091, 0.186), (0.078, 0.224), (0.050, 0.247), (0.014, 0.2555), (-0.026, 0.2560)], 6)
    n = len(K0)
    u = np.linspace(0, 1, n)
    wid = np.interp(u, [0, 0.3, 0.6, 0.85, 1], [0.074, 0.062, 0.058, 0.064, 0.066])
    dep = np.interp(u, [0, 0.3, 0.6, 0.85, 1], [0.062, 0.050, 0.046, 0.042, 0.040])
    rr = along(K0, list(zip(wid, dep)), np.minimum(wid, dep) * 0.34)
    cap = np.array(rr[-1])
    for f, d in ((0.96, 0.0045), (0.86, 0.0085), (0.66, 0.0110)):                   # a rounded nose
        c = cap.mean(0)
        q = c + (cap - c) * f
        q[:, 1] -= d
        rr.append([tuple(v) for v in q])
    loft("scope arm", rr, W, parent=h, smooth=55)
    # focus: coarse and fine on one shaft, both sides
    for s in (-1, 1):
        q = holder("focus", (s * 0.030, 0.0925, 0.083), 0, h)
        q.rotation_euler = (0, math.radians(90) * s, 0)
        lathe("focus boss", [(0.0200, 0.0), (0.0195, 0.0070), (0.0180, 0.0085), (0, 0.0085)], W, 40, parent=q)
        prism("coarse", cog(0.0235), 0.0165, B, 0.0006, 1, parent=q, loc=(0, 0, 0.0095), smooth=25)
        lathe("coarse face", [(0.0232, 0.0258), (0.0205, 0.0268), (0.012, 0.0268), (0, 0.0268)], B, 48, parent=q)
        prism("fine", cog(0.0140, 34), 0.0130, B, 0.0005, 1, parent=q, loc=(0, 0, 0.0270), smooth=25)
        lathe("fine face", [(0.0138, 0.0398), (0.0120, 0.0407), (0.0040, 0.0407), (0.0030, 0.0400), (0, 0.0400)], K, 40, parent=q)
    # stage with its bracket, slide holder, slide, and the two stacked knobs under its right side
    z = TOP
    rbox("stage bracket", (0.066, 0.044, 0.036), (0, 0.060, z - 0.029), B, 0.006, 3, parent=h)
    prism("stage", [(a, b - 0.006) for a, b in round_rect(0.148, 0.136, 0.007, 5)], 0.0085, M["stage black"], 0.0012, 3, parent=h, loc=(0, 0, z - 0.0085))
    rbox("stage plate", (0.120, 0.100, 0.0035), (0, 0.000, z - 0.0100), B, 0.001, 2, parent=h)
    lathe("stage hole", [(0, 0.0002), (0.0145, 0.0002), (0.0150, 0.0)], M["lamp lens"], 36, parent=h, loc=(0, 0, z))
    rbox("slide rail", (0.142, 0.014, 0.0085), (0.0, 0.0445, z + 0.0045), B, 0.0012, 2, parent=h)
    rbox("slide rail rule", (0.120, 0.0030, 0.0004), (0.0, 0.0395, z + 0.0089), K, 0, parent=h)
    rbox("slide arm", (0.086, 0.0090, 0.0036), (0.004, 0.0240, z + 0.0021), K, 0.0006, 2, parent=h)
    rbox("slide stop", (0.0070, 0.0330, 0.0032), (-0.0430, 0.0080, z + 0.0019), K, 0.0006, 2, parent=h)
    tube("slide finger", [(0.0450, 0.0230, z + 0.0026), (0.0500, 0.0060, z + 0.0026), (0.0410, -0.0080, z + 0.0026), (0.0375, -0.0125, z + 0.0026)], 0.0015, K, bend=0.006, parent=h, seg=10)
    rbox("slide", (0.0760, 0.0255, 0.0010), (-0.0012, 0.0052, z + 0.0008), M["slide glass"], 0, parent=h)
    rbox("cover slip", (0.0215, 0.0215, 0.0002), (0.0, 0.0045, z + 0.0015), M["slide glass"], 0, parent=h)
    N = Noise(seed + 30)
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    rad = 0.0058 * (1 + 0.28 * np.array([float(N.fbm(np.array(2 + 1.3 * math.cos(t)), np.array(2 + 1.3 * math.sin(t)), 3)) for t in a]))
    mesh("stained cut", [(float(r * math.cos(t)), 0.0045 + float(r * 0.8 * math.sin(t)), z + 0.00138) for r, t in zip(rad, a)], [tuple(range(40))], M["stain"], smooth=None, parent=h)
    tube("stage shaft", [(0.0560, 0.0250, z - 0.008), (0.0560, 0.0250, z - 0.078)], 0.0032, K, parent=h, seg=12)
    for zz, r, L in ((z - 0.058, 0.0125, 0.0150), (z - 0.079, 0.0105, 0.0165)):
        prism("stage knob", cog(r, 30, 0.0005), L, B, 0.0005, 1, parent=h, loc=(0.0560, 0.0250, zz), smooth=25)
    # condenser
    lathe("condenser", [(0, z - 0.0115), (0.0190, z - 0.0115), (0.0205, z - 0.0130), (0.0205, z - 0.0260), (0.0228, z - 0.0268), (0.0228, z - 0.0345), (0.0200, z - 0.0355), (0.0185, z - 0.0420), (0.0160, z - 0.0430), (0, z - 0.0400)], B, 48, parent=h, smooth=35)
    tube("iris lever", [(0.0, -0.0215, z - 0.0306), (0.0, -0.0350, z - 0.0312)], [0.0016, 0.0024], K, parent=h, seg=10)
    rbox("condenser arm", (0.030, 0.050, 0.010), (0, 0.040, z - 0.0300), B, 0.002, 2, parent=h)
    # revolving nosepiece: its own axis leans back, so that one objective stands upright on the light's axis
    lean, R = math.radians(15), 0.0205
    zs = TOP + PARFOCAL + 0.0012
    c = Vector((0, R * math.cos(lean), zs + R * math.sin(lean)))
    np_ = holder("nosepiece", tuple(c), 0, h)
    np_.rotation_euler = (lean, 0, 0)
    lathe("turret", [(0, 0.0235), (0.0180, 0.0230), (0.0265, 0.0205), (0.0325, 0.0150), (0.0345, 0.0110), (0.0345, 0.0040), (0.0335, 0.0022), (0.0300, 0.0004), (0.0150, -0.0030), (0, -0.0040)], B, 64, parent=np_, smooth=40)
    lathe("turret grip", [(0.0352, 0.0105), (0.0357, 0.0100), (0.0357, 0.0050), (0.0352, 0.0045), (0.0335, 0.0045), (0.0335, 0.0105)], K, 64, parent=np_, smooth=30)
    for i, (n_, L, tip, _) in enumerate(OBJ):
        q = math.radians(-90 + 90 * (i - turn))
        o = holder("seat " + n_, (R * math.cos(q), R * math.sin(q), 0), 0, np_)
        ax = Vector((-math.sin(q), math.cos(q), 0))                                 # lean outwards about the tangent
        o.rotation_euler = Matrix.Rotation(-lean, 3, ax).to_euler()
        objective(o, n_, L, tip)
    lathe("turret neck", [(0.0240, zs + 0.0130), (0.0240, 0.2420)], B, 40, parent=h, loc=(0, 0.008, 0))
    # binocular head
    q = holder("head", (0, 0, 0), head, h)
    lathe("head dovetail", [(0.0300, 0.2740), (0.0300, 0.2800), (0.0292, 0.2810), (0.0272, 0.2815), (0.0272, 0.2860), (0.0330, 0.2868), (0.0330, 0.2900)], K, 56, parent=q, smooth=30)
    R_ = []
    for z_, w, d, y, r in ((0.2885, 0.066, 0.070, 0.000, 0.026), (0.2915, 0.072, 0.077, 0.000, 0.028), (0.3060, 0.076, 0.083, -0.003, 0.028), (0.3260, 0.076, 0.080, -0.007, 0.027), (0.3400, 0.072, 0.070, -0.009, 0.026), (0.3475, 0.062, 0.056, -0.010, 0.022), (0.3505, 0.046, 0.040, -0.010, 0.016)):
        R_.append([(a_, b_ + y, z_) for a_, b_ in round_rect(w, d, r, 9)])
    loft("head body", R_, W, parent=q, smooth=55)
    d30 = math.radians(30)
    for s in (-1, 1):
        w = holder("eye", (s * 0.0315, -0.0240, 0.3220), 0, q)
        w.rotation_euler = (math.radians(90) - d30, 0, 0)                           # its +z looks up along the tube
        loft("eye wing", [[(a_ - s * 0.004, b_, zz) for a_, b_ in round_rect(ww, dd, rr_, 8)] for zz, ww, dd, rr_ in ((-0.012, 0.050, 0.046, 0.020), (0.016, 0.050, 0.046, 0.020), (0.0225, 0.047, 0.043, 0.0195), (0.0262, 0.040, 0.037, 0.018))], W, parent=w, smooth=50)
        lathe("eye tube", [(0.0158, 0.0240), (0.0158, 0.0560), (0.0150, 0.0565)], K, 48, parent=w, smooth=30)
        lathe("eye ring", [(0.0164, 0.0300), (0.0172, 0.0306), (0.0172, 0.0400), (0.0164, 0.0406)], B, 48, parent=w, smooth=30)
        lathe("eyepiece", [(0.0150, 0.0560), (0.0182, 0.0562), (0.0184, 0.0570), (0.0184, 0.0700), (0.0176, 0.0730), (0.0176, 0.0850), (0.0160, 0.0870), (0.0118, 0.0872), (0.0112, 0.0862)], B, 48, parent=w, smooth=30)
        lathe("eye glass", [(0, 0.0872), (0.006, 0.0868), (0.0112, 0.0860)], M["lens front"], 36, parent=w, smooth=80)
        lathe("eye cup", [(0.0178, 0.0800), (0.0186, 0.0806), (0.0190, 0.0870), (0.0206, 0.0950), (0.0198, 0.0954), (0.0176, 0.0880), (0.0166, 0.0872)], M["eye rubber"], 48, parent=w, smooth=40)
    # switch, dimmer, the cable leaving at the back
    lathe("dimmer", [(0, 0.0110), (0.0085, 0.0108), (0.0098, 0.0094), (0.0102, 0.0), (0, 0.0)], B, 32, parent=h, loc=(-0.0885, -0.0620, 0.0215), rot=(0, math.radians(-90), 0))
    rbox("switch", (0.0040, 0.0160, 0.0100), (-0.0845, 0.0420, 0.0215), B, 0.001, 2, rot=(math.radians(0), 0, math.radians(0)), parent=h)
    lathe("cable gland", [(0, 0.016), (0.0040, 0.0155), (0.0055, 0.0), (0, 0)], B, 20, parent=h, loc=(0.020, 0.1265, 0.0220), rot=(math.radians(-90), 0, 0))
    del S
    return h


def copy(h, loc, rz, head=None, turn=None, parent=None):
    """Another one: the same meshes, its head turned a little differently."""
    made = {}

    def walk(o, p):
        q = bpy.data.objects.new(o.name.split(".")[0], o.data)
        q.matrix_local = o.matrix_local.copy()
        q.parent = p
        q.location, q.rotation_mode, q.rotation_euler, q.scale = o.location, o.rotation_mode, o.rotation_euler, o.scale
        bpy.context.scene.collection.objects.link(q)
        for m in o.modifiers:
            n = q.modifiers.new(m.name, m.type)
            for k in m.bl_rna.properties:
                if not k.is_readonly and k.identifier not in ("name", "type"):
                    try:
                        setattr(n, k.identifier, getattr(m, k.identifier))
                    except (AttributeError, TypeError):
                        pass
        made[o.name] = q
        for c in o.children:
            walk(c, q)
        return q
    q = walk(h, parent or h.parent)
    q.location, q.rotation_euler.z = loc, math.radians(rz)
    for k, v in made.items():
        if head is not None and k.split(".")[0] == "head" and v.type == "EMPTY":
            v.rotation_euler.z = math.radians(head)
    del turn
    return q


def cover(loc, rz, seed=4, parent=None):
    """One of them has its dust cover on: soft blue vinyl, pulled down over the eyepieces."""
    h = holder("dust cover", loc, rz, parent)
    N = Noise(seed)
    nz, na = 46, 120
    P = np.zeros((nz, na, 3))
    for i in range(nz):
        t = i / (nz - 1)
        z = 0.418 * (1 - t) + 0.0004 * t
        w = np.interp(t, [0, 0.03, 0.10, 0.3, 0.7, 1.0], [0.030, 0.085, 0.112, 0.128, 0.190, 0.222])
        d = np.interp(t, [0, 0.03, 0.10, 0.3, 0.7, 1.0], [0.060, 0.140, 0.180, 0.210, 0.262, 0.292])
        yc = np.interp(t, [0, 0.1, 0.4, 1.0], [-0.050, -0.045, -0.005, 0.0])
        for j in range(na):
            a = 2 * math.pi * j / na
            e = 0.62
            x, y = math.copysign(abs(math.cos(a)) ** e, math.cos(a)), math.copysign(abs(math.sin(a)) ** e, math.sin(a))
            f = 1 + 0.055 * t * math.sin(5 * a + 1.2 + 1.5 * t) + 0.06 * (0.3 + t) * float(N.fbm(np.array(2 + math.cos(a) * 1.1), np.array(3 + math.sin(a) * 1.1 + t * 1.4), 3))
            P[i, j] = (x * w / 2 * f, yc + y * d / 2 * f, z - 0.02 * (1 - t) * (abs(math.cos(a)) * 0.6))
    P[0] = P[0].mean(0) + (P[0] - P[0].mean(0)) * 0.2
    V = P.reshape(-1, 3)
    F = [tuple(f) for f in quads(nz, na, wrap_u=True)] + [tuple(range(na))]
    o = mesh("vinyl cover", V, [f[::-1] for f in F], M["cover vinyl"], smooth=60, parent=h)
    return o
