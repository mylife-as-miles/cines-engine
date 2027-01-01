"""Stage: a university teaching lab, a winter noon. Cold daylight from tall windows, tubes that come on one after another.

One island bench with five microscopes and a long row of stools, more stools under the windows, a side bench with a sink, coats on
hooks, a wiped board. No maker's mark, no word, nothing that teaches anything.

Cameras: him (across the room: many stools, one of them taken, his back a quarter of the picture), bench (along the microscopes, the
tubes waking), stool (his, empty), wide, scope, stools. him_size: `him` with a stand-in. Place: student_spot, on his stool.
Light groups: day (the windows), t1 t2 t3 (the tubes, near to far), far (the batten by the door and the corridor behind its glass).
States beside a final of `bench`: _on0 .. _on3 (no row of tubes yet, the far one, two, all three).

    heavy <bpy python> -I scenes/shoot.py -- teaching_lab him out/stages/teaching_lab/prev.png --res 960x540 --spp 24
"""
import math
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import hospital_bay_layers as ll  # noqa: E402
import hospital_bay_mats as mats  # noqa: E402
import setkit as sk  # noqa: E402
import teaching_lab_scope as sc  # noqa: E402
from hospital_bay_kit import M, OUT, Mat, Noise, grid, holder, lathe, light, loft, mesh, only, person, picture, rbox, round_rect, span, spot, tube  # noqa: E402

GRADE = ll.GRADE
EXPOSURE = -2.0
XL, XR, Y0, Y1, H = -3.35, 3.60, -1.9, 7.20, 2.95
DAY, TUBE = (0.86, 0.95, 1.00), (0.88, 1.00, 0.88)
WINS = [(0.35, 2.05), (2.45, 4.15), (4.55, 6.25)]
SILL, HEAD = 1.13, 2.62
BX, BY, TOP = (-0.45, 0.45), (0.20, 4.60), 0.900
SCOPES = [(0.00, 0.98, 84), (0.03, 1.53, 97), (-0.02, 2.28, 88), (0.02, 3.03, 93), (0.01, 3.78, 90)]
HIS = (0.97, 3.62)                                                                   # his stool, drawn out a little
STOOLS = [(0.80, 0.52, 12), (0.98, 1.05, 40), (0.72, 1.60, -18), (0.90, 2.12, 5), (1.22, 2.58, 66), (0.76, 3.04, 21), (*HIS, 33), (0.78, 4.18, -8), (0.20, 5.02, 15), (-0.42, 5.14, 50),
          (1.74, 3.06, 20), (1.62, 3.78, -12), (1.78, 4.42, 44), (1.70, 5.10, 8), (1.58, 5.84, 31),
          (-2.34, 0.72, 9), (-2.22, 1.34, 47), (-2.40, 1.92, -20), (-2.26, 4.48, 30), (-2.38, 5.06, 3)]


def image(kind):
    p = os.path.join(OUT, "teaching_lab", "tex", kind + ".png")
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        subprocess.run([mats.GFXPY, os.path.join(HERE, "teaching_lab_tex.py"), kind, p], check=True)
    return picture("lab " + kind, p)


# ---------------------------------------------------------------- materials
def bench_top():
    """Solid phenolic board, petrol blue: fine scratches every way, rings where wet glass stood, a bleach spot, a polish by sleeves."""
    m = Mat("bench top", (0.018, 0.052, 0.064), 0.26)
    p = m.world()
    a = m.noise(p, 2.2, 6.0, 0.64)
    col = m.mix(m.mr(a, 0.32, 0.70, 0.0, 1.0), (0.014, 0.042, 0.053), (0.026, 0.068, 0.082))
    s = 0.0
    for r, sc_, lo in ((0.3, 0.9, 0.642), (1.4, 1.0, 0.648), (2.5, 0.8, 0.640)):
        q = m.move(p, rot=(0, 0, r))
        s = m.hi(s, m.mr(m.noise(q, sc_, 4.0, 0.72, map=(3.0, 420.0, 1.0)), lo, lo + 0.03, 0.0, 1.0))
    s = m.mul(s, m.mr(m.noise(p, 3.1, 3.0), 0.44, 0.60, 0.0, 1.0))
    col = m.mix(m.mul(s, 0.50), col, (0.150, 0.215, 0.225))
    d = m.vor(p, 4.6)
    pick = m.mr(m.xyz(m.vor(p, 4.6, out="Color"))[0], 0.70, 0.72, 0.0, 1.0)
    ring = m.mul(m.band(d, 0.20, 0.010, 0.022), pick, m.mr(m.noise(p, 17.0, 3.0), 0.40, 0.58, 0.0, 1.0))
    col = m.mix(m.mul(ring, 0.55), col, (0.170, 0.230, 0.235))
    spill = m.mr(m.noise(p, 1.9, 5.0, 0.68, at=(9, 4, 0)), 0.660, 0.690, 0.0, 1.0)
    col = m.mix(m.mul(spill, 0.35), col, (0.120, 0.060, 0.120))
    dust = m.mr(m.noise(p, 11.0, 6.0, 0.7), 0.44, 0.74, 0.0, 0.16)
    col = m.mix(dust, col, (0.22, 0.26, 0.26))
    m.set(base=col, rough=m.clip(m.add(0.20, m.mul(s, 0.16), m.mul(ring, 0.2), m.mul(dust, 0.9), m.mul(m.sub(a, 0.5), 0.14)), 0.12, 0.7), spec=0.5)
    n = m.bump(m.noise(p, 1.3, 2.0), 0.6, 0.0011, last=False)
    m.bump(m.add(m.mul(s, -1.0), m.mul(m.noise(p, 380.0, 2.0), 0.35)), 0.2, 0.0004, normal=n)
    return m.cheap((0.030, 0.072, 0.086)).m


def laminate(name, rgb, seed=0.0):
    """Cupboard fronts: melamine with handled edges and shoe marks low down."""
    m = Mat(name, rgb, 0.40)
    p, o = m.world(), m.obj()
    z = m.xyz(p)[2]
    a = m.noise(p, 2.6, 5.0, 0.62, at=(seed, 0, 0))
    col = m.mix(m.mr(a, 0.34, 0.70, 0.0, 1.0), tuple(0.90 * c for c in rgb), tuple(min(1, 1.07 * c) for c in rgb))
    col = m.mix(m.mr(m.rnd(), 0.0, 1.0, 0.0, 0.12), col, tuple(0.7 * c for c in rgb))
    low = m.mul(m.mr(m.add(z, m.mul(m.sub(a, 0.5), 0.3)), 0.10, 0.42, 1.0, 0.0), m.mr(m.noise(p, 24.0, 5.0, 0.7), 0.44, 0.62, 0.0, 1.0))
    col = m.mix(m.mul(low, 0.6), col, (0.055, 0.060, 0.060))
    gr = m.mul(m.mr(m.ao(0.05, 3), 0.25, 0.9, 0.5, 0.0), 1.0)
    col = m.mix(gr, col, tuple(0.3 * c for c in rgb))
    edge = m.mr(m.pointy(), 0.52, 0.62, 0.0, 1.0)
    col = m.mix(m.mul(edge, m.mr(m.noise(o, 40.0, 4.0), 0.5, 0.62, 0.0, 0.7)), col, (0.16, 0.13, 0.11))
    m.set(base=col, rough=m.add(0.36, m.mul(a, 0.10), m.mul(low, 0.2)))
    m.bump(m.noise(p, 300.0, 2.0), 0.08, 0.0004)
    return m.cheap(rgb).m


def whiteboard():
    m = Mat("board face", (0.660, 0.680, 0.665), 0.16)
    r, g, b = m.xyz(m.image(image("board"), m.uv()))
    col = m.mix(m.mul(g, 0.20), (0.660, 0.680, 0.665), (0.420, 0.460, 0.480))
    col = m.mix(m.mul(r, 0.62), col, (0.060, 0.120, 0.240))
    m.set(base=col, rough=m.add(0.14, m.mul(g, 0.16)), coat=0.5, coat_rough=0.06)
    m.bump(m.add(m.mul(m.noise(m.world(), 1.1, 2.0), 1.0), m.mul(b, -0.02)), 0.7, 0.0020)
    return m.m


def coat_cloth():
    m = Mat("coat cloth", (0.640, 0.655, 0.640), 0.88, spec=0.15)
    o = m.obj()
    a = m.noise(o, 5.0, 5.0, 0.64)
    m.set(base=m.mix(m.mr(a, 0.36, 0.72, 0.0, 0.7), (0.660, 0.670, 0.655), (0.460, 0.480, 0.480)))
    n = m.bump(m.noise(o, 9.0, 4.0, 0.6), 0.6, 0.0070, last=False)
    m.bump(m.noise(o, 1.0, 2.0, 0.5, map=(900.0, 900.0, 700.0)), 0.3, 0.0004, normal=n)
    return m.m


def outside():
    m = Mat("outside")
    e = m.n("ShaderNodeEmission")
    g = m.n("ShaderNodeGamma")                                                      # drawn in display values, shown as light
    m.put(g.inputs["Color"], m.image(image("outside_wide"), m.uv(), color=True))
    g.inputs["Gamma"].default_value = 2.2
    m.put(e.inputs["Color"], g.outputs[0])
    e.inputs["Strength"].default_value = 4.8
    m.surface(e.outputs[0])
    m.m.cycles.emission_sampling = "NONE"
    return m.m


def bare_tube(name, rgb, strength, half, seen):
    """A T8 tube with no cover: even white, dark for a hand's breadth of a thumb at its ends."""
    m = Mat(name)
    y = m.xyz(m.obj())[1]
    e = m.n("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*rgb, 1)
    lp = m.n("ShaderNodeLightPath")
    fade = m.mr(m.sub(half, m.abs(y)), 0.0, 0.055, 0.12, 1.0, soft=True)
    m.put(e.inputs["Strength"], m.mul(strength, fade, m.mr(lp.outputs["Is Camera Ray"], 0.0, 1.0, 1.0, seen)))
    m.surface(e.outputs[0])
    m.m.cycles.emission_sampling = "NONE"
    return m.m


def frosted(name, rgb, liquid=None):
    """A squeeze bottle: milky plastic, what is in it showing as a level of colour."""
    m = Mat(name, rgb, 0.34)
    z = m.xyz(m.obj())[2]
    col = rgb if liquid is None else m.mix(m.mr(z, 0.094, 0.096, 1.0, 0.0), rgb, liquid)
    m.set(base=col, sss=0.0)
    m.bump(m.noise(m.obj(), 500.0, 2.0), 0.1, 0.0004)
    return m.m


def build_mats():
    mats.vinyl("lab floor", (0.218, 0.246, 0.256), (XL, Y0, XR - XL, Y1 - Y0), ((-1.35, "x"), (0.65, "x"), (2.65, "x"), (4.9, "y")), ("floor", 11))
    mats.paint("lab wall y", (0.565, 0.610, 0.545), "y", 0.13, ("wall", 7), scuff=0.7)
    mats.paint("lab wall x", (0.060, 0.205, 0.240), "x", 0.37, ("wall", 7), scuff=0.6, clean=0.2)
    mats.paint("lab reveal", (0.640, 0.660, 0.620), "y", 0.63, ("wall", 7), scuff=0.4)
    mats.ceiling_tile("lab ceiling", (0.640, 0.645, 0.610))
    bench_top()
    laminate("cupboard", (0.300, 0.435, 0.475))
    laminate("cupboard dark", (0.055, 0.110, 0.135), 4.0)
    whiteboard()
    coat_cloth()
    outside()
    sc.build_mats()
    M["cover vinyl"] = mats.plastic("cover vinyl", (0.050, 0.170, 0.300), 0.26, 0.2, 200.0, dirt=0.4)
    mats.plastic("stool seat", (0.330, 0.034, 0.046), 0.34, 0.45, 500.0, dirt=0.45, age=0.1)
    mats.metal("steel", (0.58, 0.61, 0.615), 0.24, dull=0.24)
    mats.metal("alu", (0.54, 0.57, 0.575), 0.36, 0.25, dull=0.2)
    mats.enamel("frame white", (0.500, 0.560, 0.535), 0.36, 0.35, dirt=0.5)
    mats.plastic("white plastic", (0.580, 0.630, 0.600), 0.34, 0.2, dirt=0.35)
    mats.black("black plastic")
    mats.plastic("sink", (0.560, 0.610, 0.590), 0.18, 0.05, dirt=0.7)
    mats.plastic("tray teal", (0.020, 0.180, 0.190), 0.4, 0.4, dirt=0.4)
    mats.plastic("box plum", (0.170, 0.030, 0.090), 0.5, 0.3, dirt=0.3)
    mats.plastic("box blue", (0.030, 0.110, 0.300), 0.5, 0.3, dirt=0.3)
    mats.enamel("slat", (0.420, 0.520, 0.510), 0.36, 0.05, dirt=0.35)
    mats.lens_glass("pane", 0.03, 0.01)
    frosted("bottle blue", (0.480, 0.560, 0.560), (0.050, 0.180, 0.420))
    frosted("bottle pink", (0.480, 0.560, 0.560), (0.480, 0.090, 0.220))
    frosted("bottle clear", (0.470, 0.550, 0.545), (0.330, 0.430, 0.430))
    mats.plastic("cap red", (0.380, 0.020, 0.030), 0.36, 0.1)
    mats.plastic("paper cover", (0.040, 0.140, 0.150), 0.6, 0.3, dirt=0.3)
    mats.plastic("paper edge", (0.520, 0.560, 0.530), 0.9, 0.2, dirt=0.2)
    v = Mat("void", (0.006, 0.008, 0.009), 0.9)
    del v


# ---------------------------------------------------------------- the room
def shell():
    mesh("floor", [(XL, Y0, 0), (XR, Y0, 0), (XR, Y1, 0), (XL, Y1, 0)], [(0, 1, 2, 3)], M["lab floor"], smooth=None)
    # window wall: piers and strips round three openings, with their returns
    V, F, RV, RF = [], [], [], []

    def q(A, Q, pts):
        k = len(A)
        A += pts
        Q.append((k, k + 1, k + 2, k + 3))
    ys = [Y0] + [v for w in WINS for v in w] + [Y1]
    for a, b in zip(ys, ys[1:]):
        for c, d in ((0, SILL), (SILL, HEAD), (HEAD, H)):
            if (a, b) in WINS and c == SILL:
                continue
            q(V, F, [(XL, a, c), (XL, a, d), (XL, b, d), (XL, b, c)])
    dp = 0.17
    for a, b in WINS:
        o = XL - dp
        q(RV, RF, [(XL, a, SILL), (o, a, SILL), (o, a, HEAD), (XL, a, HEAD)])
        q(RV, RF, [(o, b, SILL), (XL, b, SILL), (XL, b, HEAD), (o, b, HEAD)])
        q(RV, RF, [(XL, a, HEAD), (o, a, HEAD), (o, b, HEAD), (XL, b, HEAD)])
    mesh("window wall", V, F, M["lab wall y"], smooth=None)
    mesh("reveals", RV, RF, M["lab reveal"], smooth=None)
    mesh("end wall", [(XL, Y1, 0), (XL, Y1, H), (XR, Y1, H), (XR, Y1, 0)], [(0, 1, 2, 3)], M["lab wall x"], smooth=None)
    mesh("right wall", [(XR, Y0, 0), (XR, Y1, 0), (XR, Y1, H), (XR, Y0, H)], [(0, 1, 2, 3)], M["lab wall y"], smooth=None)
    mesh("back wall", [(XL, Y0, 0), (XR, Y0, 0), (XR, Y0, H), (XL, Y0, H)], [(0, 1, 2, 3)], M["lab wall x"], smooth=None)
    span("skirting", (XL, XR), (Y1 - 0.014, Y1), (0, 0.11), M["black plastic"], 0.004, 2)
    # ceiling: 0.6 m tiles in a white grid, each its own age
    rng = random.Random(8)
    V, F, tone, wet = [], [], [], []
    for i in range(int((XR - XL) / 0.6) + 2):
        for j in range(int((Y1 - Y0) / 0.6) + 2):
            x, y = XL - 0.2 + 0.6 * i, Y0 - 0.1 + 0.6 * j
            k = len(V)
            V += [(x + 0.012, y + 0.012, H), (x + 0.012, y + 0.588, H), (x + 0.588, y + 0.588, H), (x + 0.588, y + 0.012, H)]
            F.append((k, k + 1, k + 2, k + 3))
            tone += [rng.random()] * 4
            wet += [1.0 if rng.random() < 0.05 else 0.0] * 4
    mesh("tiles", V, F, M["lab ceiling"], smooth=None, attrs=dict(tone=tone, wet=wet))
    for i in range(int((XR - XL) / 0.6) + 2):
        x = XL - 0.2 + 0.6 * i
        span("tee", (x - 0.012, x + 0.012), (Y0, Y1), (H - 0.0015, H + 0.02), M["frame white"])
    for j in range(int((Y1 - Y0) / 0.6) + 2):
        y = Y0 - 0.1 + 0.6 * j
        span("tee", (XL, XR), (y - 0.012, y + 0.012), (H - 0.0012, H + 0.02), M["frame white"])
    windows()
    door()
    board()


def windows():
    f = M["frame white"]
    for k, (a, b) in enumerate(WINS):
        x0, x1 = XL - 0.145, XL - 0.085
        t = 0.055
        mid = a + (b - a) * 0.5
        tr = HEAD - 0.46
        for y in (a + t / 2, b - t / 2):
            span("frame", (x0, x1), (y - t / 2, y + t / 2), (SILL, HEAD), f, 0.004, 2)
        for z in (SILL + t / 2, HEAD - t / 2):
            span("frame", (x0, x1), (a, b), (z - t / 2, z + t / 2), f, 0.004, 2)
        span("mullion", (x0, x1), (mid - 0.034, mid + 0.034), (SILL, HEAD), f, 0.004, 2)
        span("transom", (x0, x1 - 0.002), (a, b), (tr - 0.030, tr + 0.030), f, 0.004, 2)
        for c, d in ((a + t, mid - 0.034), (mid + 0.034, b - t)):                   # top lights that open, each with its handle
            e = 0.040
            for r in ((c, c + e, tr + 0.03, HEAD - t), (d - e, d, tr + 0.03, HEAD - t), (c, d, tr + 0.03, tr + 0.03 + e), (c, d, HEAD - t - e, HEAD - t)):
                span("sash", (x0 + 0.02, x1 + 0.014), r[:2], r[2:], f, 0.005, 2)
            span("catch", (x1 + 0.014, x1 + 0.034), ((c + d) / 2 - 0.045, (c + d) / 2 + 0.045), (tr + 0.042, tr + 0.056), M["alu"], 0.003, 2)
            for z0, z1 in ((SILL + t, tr - 0.03), (tr + 0.03, HEAD - t)):
                mesh("pane", [(x0 + 0.03, c, z0), (x0 + 0.03, d, z0), (x0 + 0.03, d, z1), (x0 + 0.03, c, z1)], [(0, 1, 2, 3)], M["pane"], smooth=None)
        span("sill board", (XL - 0.16, XL + 0.045), (a - 0.03, b + 0.03), (SILL - 0.028, SILL), M["white plastic"], 0.006, 3)
        # venetian blinds: one well down, one half, one pulled up
        n = (16, 27, 7)[k]
        zt = HEAD - 0.035
        span("blind box", (XL - 0.060, XL - 0.022), (a + 0.02, b - 0.02), (HEAD - 0.036, HEAD - 0.002), M["slat"], 0.003, 2)
        u = np.linspace(-1, 1, 7)
        rng = random.Random(20 + k)
        tilt = math.radians((28, 12, 40)[k])
        for i in range(n):
            z = zt - 0.022 - 0.0225 * i
            if k == 2:
                z = zt - 0.02 - 0.0050 * i
            P = np.zeros((2, 7, 3))
            for s, y in enumerate((a + 0.025, b - 0.025)):
                w = 0.0125 * u
                P[s, :, 0] = XL - 0.041 + w * math.cos(tilt)
                P[s, :, 1] = y
                P[s, :, 2] = z + w * math.sin(tilt) + 0.0016 * (1 - u ** 2) + rng.gauss(0, 0.0011) + (0.010 if (k, i, s) == (1, 19, 1) else 0)
            grid("slat", P, M["slat"], smooth=60)
        zb = z - 0.022
        span("blind foot", (XL - 0.054, XL - 0.028), (a + 0.025, b - 0.025), (zb - 0.008, zb + 0.004), M["slat"], 0.003, 2)
        for y in (a + 0.22, mid, b - 0.22):
            tube("blind cord", [(XL - 0.041, y, zt), (XL - 0.041, y, zb)], 0.0008, M["white plastic"], seg=5)
        tube("blind wand", [(XL - 0.018, b - 0.10, zt), (XL - 0.014, b - 0.098, zt - 0.72)], 0.0042, M["white plastic"], seg=8)
    w, h = 90.0, 90.0 * 1152 / 6144                                                 # the far row, thirty metres away across the lawn
    x, y, z = XL - 30.0, 30.0, 14.0 - h / 2
    mesh("view", [(x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2), (x, y + w / 2, z + h / 2), (x, y - w / 2, z + h / 2)], [(0, 1, 2, 3)], M["outside"], smooth=None, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def door():
    """The way out: a plain door with a tall pane, the corridor's tube behind it."""
    a, b, t = -3.16, -2.30, 2.06
    f = M["frame white"]
    for x0, x1, z0, z1 in ((a - 0.06, a, 0, t + 0.06), (b, b + 0.06, 0, t + 0.06), (a - 0.06, b + 0.06, t, t + 0.06)):
        span("door frame", (x0, x1), (Y1 - 0.035, Y1 + 0.02), (z0, z1), f, 0.004, 2)
    d = M["cupboard"]
    y0, y1 = Y1 - 0.016, Y1 - 0.002
    g0, g1 = b - 0.30, b - 0.14
    for x0, x1, z0, z1 in ((a + 0.003, g0, 0.006, t - 0.004), (g1, b - 0.003, 0.006, t - 0.004), (g0, g1, 0.006, 0.86), (g0, g1, 1.84, t - 0.004)):
        span("door leaf", (x0, x1), (y0, y1), (z0, z1), d)
    for x0, x1, z0, z1 in ((g0 - 0.014, g0 + 0.004, 0.846, 1.854), (g1 - 0.004, g1 + 0.014, 0.846, 1.854), (g0, g1, 0.846, 0.864), (g0, g1, 1.836, 1.854)):
        span("door bead", (x0, x1), (y0 - 0.008, y0 + 0.002), (z0, z1), M["alu"], 0.002, 1)
    mesh("door pane", [(g0, Y1 - 0.01, 0.86), (g1, Y1 - 0.01, 0.86), (g1, Y1 - 0.01, 1.84), (g0, Y1 - 0.01, 1.84)], [(0, 1, 2, 3)], M["pane"], smooth=None)
    m = Mat("beyond")
    e = m.n("ShaderNodeEmission")
    z = m.xyz(m.gen())[2]
    e.inputs["Color"].default_value = (0.66, 0.92, 0.80, 1)
    m.put(e.inputs["Strength"], m.mr(z, 0.1, 1.0, 0.18, 1.25))
    m.surface(e.outputs[0])
    m.m.cycles.emission_sampling = "NONE"
    p = mesh("corridor", [(g0 - 0.1, Y1 + 0.012, 0.8), (g1 + 0.1, Y1 + 0.012, 0.8), (g1 + 0.1, Y1 + 0.012, 1.9), (g0 - 0.1, Y1 + 0.012, 1.9)], [(0, 1, 2, 3)], m.m, smooth=None)
    ll.group("far", p)
    span("push plate", (b - 0.105, b - 0.025), (y0 - 0.002, y0), (0.96, 1.26), M["alu"], 0.001, 1)
    span("kick plate", (a + 0.02, b - 0.02), (y0 - 0.002, y0), (0.02, 0.24), M["alu"], 0.001, 1)


def board():
    x0, x1, z0, z1, y = -1.02, 1.42, 0.98, 2.16, Y1 - 0.022
    mesh("board", [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], M["board face"], smooth=None, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for a, b, c, d in ((x0 - 0.018, x1 + 0.018, z0 - 0.018, z0 + 0.004), (x0 - 0.018, x1 + 0.018, z1 - 0.004, z1 + 0.018), (x0 - 0.018, x0 + 0.004, z0, z1), (x1 - 0.004, x1 + 0.018, z0, z1)):
        span("board frame", (a, b), (y - 0.008, Y1), (c, d), M["alu"], 0.003, 2)
    span("pen tray", (x0 + 0.5, x1 - 0.5), (y - 0.070, y), (z0 - 0.022, z0 - 0.016), M["alu"], 0.002, 1)
    for i, (x, c) in enumerate(((-0.28, "box blue"), (-0.12, "cap red"), (0.30, "black plastic"))):
        tube("board pen", [(x, y - 0.035, z0 - 0.008), (x + 0.118, y - 0.032 + 0.006 * i, z0 - 0.008)], 0.0078, M["white plastic"], seg=14)
        tube("board pen cap", [(x + 0.080, y - 0.0335, z0 - 0.008), (x + 0.122, y - 0.032 + 0.006 * i, z0 - 0.008)], 0.0088, M[c], seg=14)
    rbox("wiper", (0.145, 0.052, 0.034), (0.62, y - 0.036, z0 + 0.002), M["box blue"], 0.006, 2)
    # coats on hooks between the door and the board
    rail = (-2.08, -1.22)
    span("hook rail", rail, (Y1 - 0.024, Y1), (1.735, 1.815), M["cupboard dark"], 0.004, 2)
    for k, x in enumerate((-1.98, -1.76, -1.54, -1.32)):
        tube("hook", [(x, Y1 - 0.024, 1.79), (x, Y1 - 0.075, 1.785), (x, Y1 - 0.088, 1.815)], 0.005, M["steel"], bend=0.02, seg=10)
        tube("hook", [(x, Y1 - 0.024, 1.765), (x, Y1 - 0.050, 1.745), (x, Y1 - 0.060, 1.765)], 0.005, M["steel"], bend=0.015, seg=10)
        if k != 2:
            coat(x, k)


def coat(x, k):
    """A white coat by its loop: the collar pinched at the hook, long folds falling from it, two empty sleeves."""
    N = Noise(40 + k)
    nz, na = 70, 90
    P = np.zeros((nz, na, 3))
    L = 1.02 + 0.03 * k
    rng = random.Random(k)
    ph = rng.uniform(0, 6)
    for i in range(nz):
        t = i / (nz - 1)
        w = np.interp(t, [0, 0.04, 0.10, 0.22, 0.6, 1.0], [0.035, 0.10, 0.16, 0.185, 0.215, 0.245])
        d = np.interp(t, [0, 0.04, 0.12, 0.4, 1.0], [0.022, 0.045, 0.060, 0.062, 0.070])
        for j in range(na):
            a = 2 * math.pi * j / na
            f = 1 + (0.10 + 0.26 * t ** 0.6) * math.sin(6 * a + ph + 1.1 * t) * (0.5 + 0.5 * math.cos(a * 0.5 + ph) ** 2) + 0.20 * (float(N.fbm(np.array(3 + 1.2 * math.cos(a)), np.array(3 + 1.2 * math.sin(a) + 1.3 * t), 3)))
            P[i, j] = (x + w * f * math.cos(a) + 0.02 * math.sin(3 * t + k), Y1 - 0.085 + d * f * math.sin(a), 1.80 - L * t - 0.012 * math.sin(2 * a + ph) * t)
    P[..., 1] = np.minimum(P[..., 1], Y1 - 0.006)
    Q = np.concatenate([P, P[:, :1]], 1)
    grid("coat", Q, M["coat cloth"], smooth=179, thick=0.0012)
    for s in (-1, 1):
        K = [(x + s * 0.105, Y1 - 0.085, 1.700), (x + s * 0.175, Y1 - 0.115, 1.56), (x + s * 0.190, Y1 - 0.125, 1.36), (x + s * 0.178, Y1 - 0.120, 1.14), (x + s * 0.170, Y1 - 0.125, 1.06)]
        R = []
        S = sc.spline(K, 9)
        for i, c in enumerate(S):
            t = i / (len(S) - 1)
            a = np.linspace(0, 2 * math.pi, 26, endpoint=False)
            r = 1 + 0.16 * np.sin(3 * a + 7 * t + k) + 0.12 * np.sin(11 * t + 2 * a)
            R.append([(float(c[0] + 0.058 * (1 - 0.15 * t) * q * math.cos(b)), float(min(c[1] + 0.036 * q * math.sin(b), Y1 - 0.004)), float(c[2] + 0.010 * math.sin(b * 2 + 9 * t))) for q, b in zip(r, a)])
        loft("coat sleeve", R, M["coat cloth"], smooth=179)


# ---------------------------------------------------------------- benches
def carcass(x0, x1, y0, y1, faces, top=TOP):
    """A run of cupboards along y; faces: +1 doors look to +x, -1 to -x."""
    fx = x1 if faces > 0 else x0
    s = faces
    span("carcass", (x0 + 0.02, x1 - 0.02), (y0 + 0.01, y1 - 0.01), (0.11, top - 0.032), M["cupboard dark"])
    span("plinth", (x0 + (0.05 if s < 0 else 0.02), x1 - (0.05 if s > 0 else 0.02)), (y0 + 0.02, y1 - 0.02), (0.0, 0.11), M["black plastic"])
    n = max(1, round((y1 - y0) / 0.50))
    w = (y1 - y0) / n
    for k in range(n):
        a, b = y0 + k * w + 0.002, y0 + (k + 1) * w - 0.002
        zz = ((0.118, 0.690), (0.694, top - 0.036)) if k % 3 else ((0.118, 0.400), (0.404, 0.690), (0.694, top - 0.036))
        for c, d in zz:
            span("front", tuple(sorted((fx - s * 0.019, fx))), (a, b), (c, d), M["cupboard"], 0.0015, 2)
            zp, L = (d - 0.045, 0.13)
            hx = fx + s * 0.026
            ym = (a + b) / 2 if d - c < 0.5 else (b - 0.05 if k % 2 else a + 0.05)
            if d - c < 0.5:
                tube("pull", [(fx, ym - L / 2, zp), (hx, ym - L / 2, zp), (hx, ym + L / 2, zp), (fx, ym + L / 2, zp)], 0.0046, M["alu"], bend=0.010, seg=10)
            else:
                tube("pull", [(fx, ym, d - 0.06), (hx, ym, d - 0.06), (hx, ym, d - 0.06 - L), (fx, ym, d - 0.06 - L)], 0.0046, M["alu"], bend=0.010, seg=10)


def island():
    (x0, x1), (y0, y1) = BX, BY
    rbox("bench top", (x1 - x0, y1 - y0, 0.026), ((x0 + x1) / 2, (y0 + y1) / 2, TOP - 0.013), M["bench top"], 0.0035, 3)
    carcass(x0 + 0.03, 0.02, y0 + 0.05, y1 - 0.05, -1)
    # knee side: gables, a rail of drawers under the top, a back panel in shade, a foot rail
    span("modesty", (0.004, 0.022), (y0 + 0.05, y1 - 0.05), (0.11, TOP - 0.032), M["cupboard"], 0.0)
    n = 4
    ys = np.linspace(y0 + 0.05, y1 - 0.05, n + 1)
    for y in ys:
        span("gable", (0.02, x1 - 0.045), (y - 0.014, y + 0.014), (0.0, TOP - 0.028), M["cupboard"], 0.0015, 2)
    for a, b in zip(ys, ys[1:]):
        m = (a + b) / 2
        for c, d in ((a + 0.016, m - 0.002), (m + 0.002, b - 0.016)):
            span("drawer", (x1 - 0.060, x1 - 0.042), (c, d), (TOP - 0.142, TOP - 0.032), M["cupboard"], 0.0015, 2)
            q = (c + d) / 2
            tube("pull", [(x1 - 0.042, q - 0.065, TOP - 0.085), (x1 - 0.016, q - 0.065, TOP - 0.085), (x1 - 0.016, q + 0.065, TOP - 0.085), (x1 - 0.042, q + 0.065, TOP - 0.085)], 0.0046, M["alu"], bend=0.010, seg=10)
        span("drawer box", (0.05, x1 - 0.06), (a + 0.03, b - 0.03), (TOP - 0.13, TOP - 0.03), M["cupboard dark"])
    tube("foot rail", [(x1 - 0.10, y0 + 0.06, 0.20), (x1 - 0.10, y1 - 0.06, 0.20)], 0.014, M["steel"], seg=16)
    # sockets on low pillars, gas taps between
    for y in (1.16, 2.66, 4.16):
        rbox("pillar", (0.085, 0.235, 0.150), (-0.335, y, TOP + 0.075), M["white plastic"], 0.008, 3)
        for s in (-1, 1):
            rbox("socket", (0.006, 0.088, 0.088), (-0.290, y + s * 0.052, TOP + 0.085), M["white plastic"], 0.003, 2)
            rbox("rocker", (0.006, 0.014, 0.022), (-0.2865, y + s * 0.052 + 0.024, TOP + 0.108), M["cap red" if s > 0 else "white plastic"], 0.001, 1)
            for dy, dz in ((0, 0.012), (-0.012, -0.014), (0.012, -0.014)):
                rbox("pin hole", (0.001, 0.006, 0.0085 if dy == 0 else 0.004), (-0.2868, y + s * 0.052 - 0.010 + dy, TOP + 0.082 + dz), M["void"])
    for y in (1.91, 3.41):
        lathe("gas post", [(0.030, 0), (0.030, 0.006), (0.014, 0.014), (0.012, 0.075), (0.019, 0.082), (0.019, 0.108), (0.010, 0.116), (0, 0.117)], M["steel"], 32, loc=(-0.335, y, TOP))
        for s in (-1, 1):
            tube("gas nozzle", [(-0.335, y + s * 0.014, TOP + 0.096), (-0.335, y + s * 0.050, TOP + 0.098), (-0.335, y + s * 0.085, TOP + 0.086)], [0.0075, 0.0070, 0.0045], M["steel"], seg=14)
            rbox("gas lever", (0.045, 0.010, 0.010), (-0.317, y + s * 0.032, TOP + 0.117), M["tray teal"], 0.003, 2)


def island_two():
    """The bench beside it, its knee side to the first: the microscopes are under their covers, nobody works here today."""
    x0, x1, y0, y1 = 2.02, 2.92, 2.75, 6.35
    rbox("bench top", (x1 - x0, y1 - y0, 0.026), ((x0 + x1) / 2, (y0 + y1) / 2, TOP - 0.013), M["bench top"], 0.0035, 3)
    k = x0 + 0.43
    carcass(k, x1 - 0.03, y0 + 0.05, y1 - 0.05, 1)
    span("modesty", (k - 0.022, k - 0.004), (y0 + 0.05, y1 - 0.05), (0.11, TOP - 0.032), M["cupboard"], 0.0)
    for y in (y0 + 0.030, y1 - 0.048):
        span("end panel", (k - 0.022, x1 - 0.030), (y, y + 0.018), (0.0, TOP - 0.028), M["cupboard"], 0.0015, 2)
    ys = np.linspace(y0 + 0.05, y1 - 0.05, 5)
    for y in ys:
        span("gable", (x0 + 0.045, k - 0.02), (y - 0.014, y + 0.014), (0.0, TOP - 0.028), M["cupboard"], 0.0015, 2)
    for a, b in zip(ys, ys[1:]):
        m = (a + b) / 2
        for c, d in ((a + 0.016, m - 0.002), (m + 0.002, b - 0.016)):
            span("drawer", (x0 + 0.042, x0 + 0.060), (c, d), (TOP - 0.142, TOP - 0.032), M["cupboard"], 0.0015, 2)
            q = (c + d) / 2
            tube("pull", [(x0 + 0.042, q - 0.065, TOP - 0.085), (x0 + 0.016, q - 0.065, TOP - 0.085), (x0 + 0.016, q + 0.065, TOP - 0.085), (x0 + 0.042, q + 0.065, TOP - 0.085)], 0.0046, M["alu"], bend=0.010, seg=10)
        span("drawer box", (x0 + 0.06, k - 0.05), (a + 0.03, b - 0.03), (TOP - 0.13, TOP - 0.03), M["cupboard dark"])
    tube("foot rail", [(x0 + 0.10, y0 + 0.06, 0.20), (x0 + 0.10, y1 - 0.06, 0.20)], 0.014, M["steel"], seg=16)
    for y in (3.58, 5.10):
        rbox("pillar", (0.085, 0.235, 0.150), (x1 - 0.17, y, TOP + 0.075), M["white plastic"], 0.008, 3)
        for s in (-1, 1):
            rbox("socket", (0.006, 0.088, 0.088), (x1 - 0.215, y + s * 0.052, TOP + 0.085), M["white plastic"], 0.003, 2)
            rbox("rocker", (0.006, 0.014, 0.022), (x1 - 0.2185, y + s * 0.052 + 0.024, TOP + 0.108), M["cap red" if s > 0 else "white plastic"], 0.001, 1)
    for i, (x, y, rz) in enumerate(((2.45, 3.14, -84), (2.50, 3.92, -97), (2.43, 4.66, -90), (2.48, 5.52, -80))):
        sc.cover((x, y, TOP), rz, seed=11 + i)


def sidebench():
    x0, x1, y0, y1 = XL, XL + 0.62, 0.05, 6.45
    t = M["bench top"]
    sy, sw, sd = 3.30, 0.46, 0.40                                                   # the sink's hole
    sx0, sx1 = x0 + 0.12, x0 + 0.12 + sd
    for a, b, c, d in ((x0, x1, y0, sy - sw / 2), (x0, x1, sy + sw / 2, y1), (x0, sx0, sy - sw / 2, sy + sw / 2), (sx1, x1, sy - sw / 2, sy + sw / 2)):
        span("side top", (a, b), (c, d), (TOP - 0.026, TOP), t, 0.0)
    carcass(x0, x1 - 0.03, y0, y1, 1)
    span("upstand", (x0, x0 + 0.018), (y0, y1), (TOP, TOP + 0.10), t, 0.003, 2)
    R = []
    for z, e in ((TOP + 0.004, -0.012), (TOP + 0.005, 0.0), (TOP - 0.004, 0.006), (TOP - 0.17, 0.014), (TOP - 0.19, 0.030), (TOP - 0.196, 0.10)):
        R.append([((sx0 + sx1) / 2 + a, sy + b, z) for a, b in round_rect(sd - 2 * e, sw - 2 * e, 0.05, 7)][::-1])
    loft("sink", R, M["sink"], smooth=45, caps=True)
    lathe("waste", [(0, 0.002), (0.022, 0.002), (0.026, 0.0), (0.028, -0.002)], M["steel"], 32, loc=((sx0 + sx1) / 2, sy, TOP - 0.194))
    lathe("tap foot", [(0.026, 0), (0.026, 0.008), (0.016, 0.014), (0.0135, 0.05)], M["steel"], 32, loc=(x0 + 0.065, sy, TOP))
    tube("swan neck", [(x0 + 0.065, sy, TOP + 0.01), (x0 + 0.065, sy, TOP + 0.30), (x0 + 0.095, sy, TOP + 0.385), (x0 + 0.175, sy, TOP + 0.395), (x0 + 0.225, sy, TOP + 0.335), (x0 + 0.230, sy, TOP + 0.265)], 0.0105, M["steel"], bend=0.09, seg=18)
    lathe("tap nozzle", [(0.0115, 0.0), (0.0125, -0.006), (0.0090, -0.040), (0.0065, -0.052), (0.0045, -0.052)], M["steel"], 24, loc=(x0 + 0.230, sy, TOP + 0.268))
    for s in (-1, 1):
        tube("tap lever", [(x0 + 0.065, sy + s * 0.012, TOP + 0.060), (x0 + 0.072, sy + s * 0.050, TOP + 0.066), (x0 + 0.085, sy + s * 0.125, TOP + 0.074)], [0.008, 0.006, 0.0075], M["steel"], seg=12)
        lathe("tap dot", [(0, 0.001), (0.005, 0.0)], M["cap red" if s > 0 else "box blue"], 16, loc=(x0 + 0.086, sy + s * 0.120, TOP + 0.083))
    # what was left there
    for k, (x, y, c) in enumerate(((-3.14, 3.80, "bottle blue"), (-3.20, 3.93, "bottle pink"), (-3.10, 4.05, "bottle clear"), (-3.17, 1.95, "bottle clear"), (-3.10, 2.08, "bottle blue"))):
        bottle(x, y, c, 20 * k)
    for k, (x, y, r, c) in enumerate(((-3.05, 4.62, 4, "tray teal"), (-3.06, 4.63, -3, "tray teal"), (-3.03, 4.61, 6, "tray teal"))):
        h = holder("tray", (x, y, TOP + 0.022 * k), r)
        R = [[(a, b, z) for a, b in round_rect(w, d, 0.03, 5)] for z, w, d in ((0.0, 0.29, 0.37), (0.002, 0.30, 0.38), (0.045, 0.325, 0.405), (0.047, 0.340, 0.420), (0.045, 0.340, 0.420), (0.043, 0.318, 0.398), (0.006, 0.294, 0.374))]
        loft("tray", R, M[c], parent=h, smooth=40)
    for k, (y, c, w) in enumerate(((5.22, "box plum", 0.085), (5.315, "box blue", 0.075), (5.40, "box blue", 0.075), (5.49, "box plum", 0.085), (5.60, "cupboard dark", 0.09))):
        o = rbox("box file", (0.265, w - 0.004, 0.345), (XL + 0.17, y, TOP + 0.1735), M[c], 0.003, 2)
        if k == 4:
            o.rotation_euler.x = math.radians(-9)
            o.location.z -= 0.001
            o.location.y += 0.03
    lathe("beaker", [(0.0, 0.003), (0.043, 0.003), (0.046, 0.008), (0.046, 0.115), (0.049, 0.121), (0.050, 0.121), (0.0475, 0.115), (0.0475, 0.006), (0.044, 0.0), (0, 0)], M["slide glass"], 48, loc=(-3.0, 2.62, TOP))
    lathe("beaker", [(0.0, 0.003), (0.030, 0.003), (0.033, 0.008), (0.033, 0.080), (0.036, 0.086), (0.037, 0.086), (0.0345, 0.080), (0.0345, 0.006), (0.031, 0.0), (0, 0)], M["slide glass"], 48, loc=(-2.93, 2.75, TOP))


def bottle(x, y, c, rz):
    """A wash bottle with its bent spout."""
    h = holder("bottle", (x, y, TOP), rz)
    lathe("bottle body", [(0, 0.002), (0.034, 0.002), (0.038, 0.006), (0.0385, 0.030), (0.0385, 0.120), (0.036, 0.138), (0.024, 0.156), (0.0175, 0.160), (0.0175, 0.168)], M[c], 48, parent=h, smooth=45)
    lathe("bottle cap", [(0.0205, 0.162), (0.0210, 0.164), (0.0210, 0.180), (0.0195, 0.183), (0.006, 0.186), (0, 0.186)], M["cap red" if c == "bottle pink" else "white plastic"], 40, parent=h)
    tube("bottle spout", [(0, 0, 0.180), (0, 0, 0.222), (0.016, 0, 0.246), (0.062, 0, 0.238), (0.088, 0, 0.226)], [0.0036, 0.0036, 0.0034, 0.0026, 0.0014], M["white plastic"], bend=0.012, parent=h, seg=10)


def stool():
    """A lab stool: a dished seat of red plastic on four steel legs with a ring for the feet."""
    h = holder("stool", (0, 0, -5))
    z = 0.625
    lathe("stool seat", [(0, -0.012), (0.090, -0.0095), (0.140, -0.0030), (0.160, 0.0015), (0.168, 0.0), (0.172, -0.006), (0.170, -0.016), (0.160, -0.022), (0.030, -0.026), (0, -0.026)], M["stool seat"], 96, parent=h, loc=(0, 0, z), smooth=60)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        c, s = math.cos(a), math.sin(a)
        tube("stool leg", [(0.03 * c, 0.03 * s, z - 0.030), (0.118 * c, 0.118 * s, z - 0.032), (0.200 * c, 0.200 * s, 0.006)], 0.0112, M["steel"], bend=0.045, parent=h, seg=14)
        lathe("stool foot", [(0, 0), (0.014, 0), (0.0155, 0.003), (0.0145, 0.030), (0.0112, 0.032)], M["black plastic"], 20, parent=h, loc=(0.2005 * c, 0.2005 * s, 0))
    r = 0.118 + (0.200 - 0.118) * (z - 0.032 - 0.235) / (z - 0.038)
    tube("stool ring", [((r - 0.011) * math.cos(t), (r - 0.011) * math.sin(t), 0.235) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], 0.0085, M["steel"], closed=True, parent=h, seg=12)
    return h


def on_bench():
    first = None
    for k, (x, y, rz) in enumerate(SCOPES):
        if k == 4:
            sc.cover((x, y, TOP), rz)
            continue
        if first is None:
            first = sc.scope("scope", (x, y, TOP), rz, turn=1, head=6)
        else:
            sc.copy(first, (x, y, TOP), rz, head=(0, -9, 14, 3)[k])
        a = math.radians(rz)
        b = np.array([x, y]) + np.array([-math.sin(a), math.cos(a)]) * 0.15
        ys = {0: 1.108, 1: 1.212, 2: 2.608, 3: 2.712}[k]
        tube("lead", [(b[0] + 0.02, b[1], TOP + 0.022), (b[0] - 0.02, b[1] + 0.005, TOP + 0.006), (b[0] - 0.08, (b[1] + ys) / 2 + (0.07 if k % 2 else -0.06), TOP + 0.0035), (-0.235, ys + (0.06 if k % 2 else -0.05), TOP + 0.004), (-0.262, ys, TOP + 0.045), (-0.272, ys, TOP + 0.080)], 0.0032, M["black plastic"], bend=0.05, seg=10)
        rbox("plug", (0.030, 0.046, 0.046), (-0.271, ys - 0.006, TOP + 0.082), M["black plastic"], 0.008, 3)
    # slides in their folder, dishes, a notebook, a pencil
    h = holder("slide tray", (0.250, 1.262, TOP), 7)
    rbox("slide tray", (0.205, 0.335, 0.011), (0, 0, 0.0055), M["tray teal"], 0.003, 2, parent=h)
    for i in range(2):
        for j in range(8):
            if (i, j) in ((1, 2), (0, 6)):
                continue
            rbox("tray slide", (0.076, 0.0255, 0.0011), (-0.046 + 0.092 * i, -0.136 + 0.0388 * j, 0.0120), M["slide glass"], 0, parent=h)
            lathe("tray stain", [(0, 0.0004), (0.0058, 0.0003), (0.006, 0)], M["stain"], 20, parent=h, loc=(-0.046 + 0.092 * i, -0.136 + 0.0388 * j, 0.0126))
    for k, (x, y, n) in enumerate(((0.27, 2.62, 4), (0.315, 2.735, 2))):
        for i in range(n):
            lathe("dish", [(0, 0.0012), (0.0440, 0.0012), (0.0448, 0.0022), (0.0448, 0.0138), (0.0455, 0.0142), (0.0458, 0.0138), (0.0458, 0.0010), (0.0448, 0.0), (0, 0)], M["slide glass"], 56, loc=(x + 0.0012 * (i % 2), y + 0.001 * i, TOP + 0.0150 * i))
    h = holder("notebook", (0.265, 1.93, TOP), 96)
    rbox("book cover", (0.176, 0.250, 0.0016), (0, 0, 0.0008), M["paper cover"], 0.0006, 1, parent=h)
    rbox("book pages", (0.172, 0.246, 0.0090), (0.001, 0, 0.0062), M["paper edge"], 0.0005, 1, parent=h)
    rbox("book cover", (0.176, 0.250, 0.0016), (0, 0, 0.0115), M["paper cover"], 0.0006, 1, parent=h)
    tube("pencil", [(0.22, 2.085, TOP + 0.0042), (0.375, 2.120, TOP + 0.0042), (0.392, 2.124, TOP + 0.0036)], [0.0040, 0.0040, 0.0008], M["cap red"], seg=6)


# ---------------------------------------------------------------- light
def batten(name, x, y0, y1, strength, seen):
    """A twin-tube fitting on two wires, no cover."""
    L, ym, z = y1 - y0, (y0 + y1) / 2, 2.66
    h = holder("batten", (x, ym, z))
    sec = [(-0.055, 0.012), (-0.060, 0.000), (-0.050, -0.006), (-0.012, -0.024), (0.012, -0.024), (0.050, -0.006), (0.060, 0.000), (0.055, 0.012), (0.030, 0.045), (-0.030, 0.045)]
    loft("batten body", [[(a, s * L / 2, b) for a, b in sec] for s in (-1, 1)], M["frame white"], parent=h, smooth=30)
    nm = f"bare {name}"
    if nm not in M:
        bare_tube(nm, TUBE, strength, L / 2 - 0.045, seen)
    out = []
    for s in (-1, 1):
        out.append(tube("bare tube", [(s * 0.040, -L / 2 + 0.05, -0.034), (s * 0.040, L / 2 - 0.05, -0.034)], 0.0130, M[nm], parent=h, seg=18, caps=False))
        for e in (-1, 1):
            rbox("lamp holder", (0.030, 0.022, 0.044), (s * 0.040, e * (L / 2 - 0.022), -0.024), M["white plastic"], 0.004, 2, parent=h)
            lathe("tube cap", [(0.0132, 0), (0.0132, 0.020)], M["alu"], 20, parent=h, loc=(s * 0.040, e * (L / 2 - 0.045) - 0.010, -0.034), rot=(math.radians(-90), 0, 0))
    for e in (-1, 1):
        tube("batten wire", [(0, e * L * 0.34, 0.045), (0, e * L * 0.34, H - z)], 0.0013, M["steel"], parent=h, seg=6)
    return out, (x, ym, z - 0.055), L


def lamps():
    """Three rows of tubes across the room, each row a group, so that they can come on one after another; the one by the door; the day."""
    for g, x, a, b in (("t1", 0.0, 0.05, 1.55), ("t2", 0.0, 2.05, 3.55), ("t3", 0.0, 4.05, 5.55), ("t1", 2.45, 0.05, 1.55), ("t2", 2.45, 2.05, 3.55), ("t3", 2.45, 4.05, 5.55), ("far", -1.75, 5.60, 7.10)):
        tubes, at, L = batten(g, x, a, b, 62.0, 0.11)
        li = light(f"batten {g}", "AREA", at, 92.0, TUBE, (0.12, L), rot=(0, 0, 0), spread=175)
        ll.group(g, li, *tubes)
    for k, (a, b) in enumerate(WINS):
        li = light(f"window {k}", "AREA", (XL - 0.19, (a + b) / 2, (SILL + HEAD) / 2), 480.0, DAY, (HEAD - SILL, b - a), rot=(0, math.radians(-90), 0), spread=165)
        ll.group("day", li)
    ll.group("day", bpy.data.objects["view"])


def look(c):
    for o in bpy.data.objects:
        if o.get("only"):
            o.hide_render = o["only"] not in c.get("show", ())


DOOR = 0.4                                                                          # the batten by the door burns all day, and weakly
ON = [dict(t1=a, t2=b, t3=c, far=DOOR) for a, b, c in ((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 1.0), (1.0, 1.0, 1.0))]
WAKE = {f"on{k}": g for k, g in enumerate(ON)}
DAYLIGHT = ON[0]                                                                    # only the one by the door is on
CAMERAS = {
    "him": dict(loc=(2.75, -1.30, 1.42), aim=(-0.70, 4.90, 1.42), lens=32, focus="student_spot", fstop=3.2, shift=(0.0, -0.055), gains=DAYLIGHT, states=WAKE, show=("student",), before=look),
    "bench": dict(loc=(0.66, -0.80, 1.26), aim=(-0.26, 4.60, 1.26), lens=30, focus="scope b", fstop=3.5, shift=(0.0, 0.010), gains=DAYLIGHT, states=WAKE, before=look),
    "stool": dict(loc=(2.40, 1.55, 1.10), aim=(0.72, 3.90, 0.74), lens=42, focus="student_spot", fstop=2.5, gains=DAYLIGHT, states=WAKE, before=look),
    "wide": dict(loc=(1.45, -0.55, 1.36), aim=(-1.90, 5.75, 1.36), lens=35, focus="scope b", fstop=3.5, shift=(0.0, -0.030), states=WAKE, before=look),
    "scope": dict(loc=(0.78, 0.66, 1.18), aim=(-0.62, 1.86, 1.06), lens=50, focus="scope b", fstop=2.8, states=WAKE, before=look),
}
CAMERAS["him_size"] = dict(CAMERAS["him"], show=("figure",))


def build(cast=True):
    import hospital_bay_props as hp
    build_mats()
    mats.plastic("dark plastic", (0.045, 0.055, 0.060), 0.46, 0.3)
    hp.extra_mats()
    shell()
    island()
    island_two()
    sidebench()
    s = stool()
    for x, y, r in STOOLS:
        sc.copy(s, (x, y, 0), r)
    for o in [s, *s.children]:
        o.hide_render = True
    on_bench()
    lamps()
    holder("scope b", (SCOPES[1][0], SCOPES[1][1], TOP + 0.22))
    f = (-0.90, 0.44)                                                               # to the bench and a little away from us
    spot("student_spot", (*HIS, 0.625), f)
    only("figure", hp.figure(dict(loc=(*HIS, 0.640), faces=f), phone=False))
    person("student", "stool", "student_spot", CAMERAS)
    sk.render = ll.renderer(CAMERAS, EXPOSURE, GRADE)
