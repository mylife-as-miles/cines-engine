"""lake_town from the air at first sun: close behind and just above a small plain off-white quadcopter with one white strobe
lit, facing the canyon mouth; under it, softer and far down, the town's blocks between big old trees, and the river that
comes out of the canyon and runs down a green strip with the dawn sky in it. No readable person, sign, number or mark
anywhere; the quadcopter is generic (no maker, no logo) and the town is invented: no street plan or landmark of a real place.

The picture comes in parts for a camera move behind the hovering drone: the town alone (camera drone_dawn), the quadcopter
alone on a clear film (drone_only, and drone_only_dark with its strobe off), same camera and light. It has a collection of
its own ("quad"), and everything on it that is partly clear (rotor discs, the strobe's glow) is a plain mix of clear and
given light: its alpha is exact, with nothing for the sampler to guess.

Everything repeated is an instance: nine house designs (painted and roofed by chance from two weighted palettes), five
trees, four cars. Lots, drives, fences, sheds, a school and parks break the grid, and bend() lays the whole of it on
slow curves, so the streets follow the ground the way a real small town's do.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import setkit as sk
import lake_town_geo as g
import lake_town_mats as mt
import lake_town_set as st
from lake_town_geo import Buf

M = mt.M
EYE = (141.0, -34.0, 70.0)
AZ, PITCH, LENS = 270.0, -8.4, 24
_a, _p = math.radians(AZ), math.radians(PITCH)
FWD = np.array((math.sin(_a) * math.cos(_p), math.cos(_a) * math.cos(_p), math.sin(_p)))
RIGHT = np.array((math.cos(_a), -math.sin(_a), 0.0))
UP = np.cross(RIGHT, FWD)
# the quadcopter: where its middle stands in a 1920 x 1080 frame, how far from the lens (m), where it flies, how it leans
DRONE = dict(px=(1150, 690), dist=1.75, heading=257.0, bank=-6.0, pitch=-11.0)
FOCUS = "drone_focus"                     # an empty at the focus distance: scenes/depth.py reads the lens blur from it
CAMERA = dict(loc=EYE, aim=tuple(np.array(EYE) + FWD * 50), lens=LENS, focus=FOCUS, focus_m=DRONE["dist"], fstop=3.2, clip_end=30000.0, shift_y=0.0)
# what lights the quadcopter alone (light linking), so that it stands off the town: the low sun as a rose edge from its side
# (the town's own peach sun leaves it out: on a white shell the two add up to cream), and a soft pale light from above us.
# The rose leans to magenta because the film's print turns reds toward salmon.
RIM = dict(at=(208.0, 13.0), power=10.0, colour=(1.0, 0.20, 0.60), size=1.8)
SOFT = dict(at=(75.0, 52.0), power=1.3, colour=(0.96, 0.98, 1.0), size=70.0)
ROTOR = 0.114                             # the rotors' radius (m)
GLOW = 0.041                              # the radius of the strobe's glow (m): about half of what it was
I0, I1, J0, J1 = -7, 1, -7, 7
ROW = -2                                  # the row of blocks the river has to itself
BRIDGES = (-1, -4)                        # the streets that cross it
R_HALF, R_Z = 12.5, -2.0                  # the river's half width and its level, in town


def seen(x, y, pad=40.0):
    dx, dy = x - EYE[0], y - EYE[1]
    f = dx * FWD[0] + dy * FWD[1]
    r = dx * RIGHT[0] + dy * RIGHT[1]
    return f > -20 and abs(r) < f * 0.80 + pad


# ---------------------------------------------------------------- the town's paints and roofs, dealt by chance
WALLS = (("#EDE6D8", 26), ("#D9CFBC", 12), ("#C3BCAE", 12), ("#CDB592", 11), ("#A9B39A", 11), ("#AFC0CC", 10), ("#E3D6B4", 7), ("#8FA0A8", 5),
         ("#7C8B93", 2), ("#B98A6C", 2), ("#9C5B4C", 1), ("#D8B870", 1))
ROOFS = (("#5C5750", 20), ("#4B5058", 18), ("#6E6156", 16), ("#7D7466", 12), ("#5A4A42", 12), ("#64706C", 7), ("#8A8478", 7), ("#7B5648", 5), ("#3E444C", 3))


def _deal(nt, table, k, o):
    """A colour from a weighted table by the object's own chance (k, o: a different draw for walls and for roofs)."""
    r = mt._math(nt, "FRACT", mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", mt._obj_random(nt), k), o))
    n = mt._n(nt, "ShaderNodeValToRGB")
    ra = n.color_ramp
    ra.interpolation = "CONSTANT"
    tot, at = float(sum(w for _, w in table)), 0.0
    for i, (h, w) in enumerate(table):
        e = ra.elements[i] if i < 2 else ra.elements.new(at / tot)
        e.position, e.color = at / tot, (*mt.lin(h), 1.0)
        at += w
    mt._link(nt, r, n.inputs["Fac"])
    return n.outputs["Color"]


def wall_paint(name, k, o):
    m, nt, b = mt._new(name)
    w = mt._world(nt)
    z = mt._xyz(nt, w)[2]
    c = _deal(nt, WALLS, k, o)
    c = mt._mix(nt, mt._maprange(nt, mt._noise(nt, w, 0.6, 5.0, 0.65), 0.35, 0.7, 0.0, 0.30), c, mt._mix(nt, 1.0, c, (0.62, 0.60, 0.58), blend="MULTIPLY"))
    c = mt._mix(nt, mt._math(nt, "MULTIPLY", mt._lines(nt, z, 0.20, 0.012), 0.45), c, mt._mix(nt, 1.0, c, (0.35, 0.34, 0.36), blend="MULTIPLY"))
    mt._link(nt, c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75
    return m


def roof_shingle(name, k, o):
    m, nt, b = mt._new(name)
    tc = mt._n(nt, "ShaderNodeTexCoord").outputs["Object"]
    x, y, z = mt._xyz(nt, tc)
    cc = mt._n(nt, "ShaderNodeCombineXYZ")
    mt._link(nt, mt._math(nt, "ADD", x, y), cc.inputs[0])
    mt._link(nt, mt._math(nt, "MULTIPLY", z, 1.9), cc.inputs[1])
    br = mt._n(nt, "ShaderNodeTexBrick")
    br.offset = 0.5
    for s, v in (("Scale", 1.0), ("Mortar Size", 0.010), ("Brick Width", 0.34), ("Row Height", 0.15)):
        br.inputs[s].default_value = v
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (0.72, 0.72, 0.74, 1), (1.18, 1.16, 1.12, 1), (0.36, 0.36, 0.38, 1)
    mt._link(nt, cc.outputs[0], br.inputs["Vector"])
    c = mt._mix(nt, 1.0, _deal(nt, ROOFS, k, o), br.outputs["Color"], blend="MULTIPLY")
    old = mt._maprange(nt, mt._noise(nt, mt._world(nt), 0.45, 5.0, 0.65), 0.45, 0.72, 0.0, 0.45)
    c = mt._mix(nt, old, c, mt._mix(nt, 1.0, c, (0.60, 0.62, 0.62), blend="MULTIPLY"))
    mt._link(nt, c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.78
    mt._bump(nt, b, br.outputs["Fac"], 0.5, 0.006)
    return m


# ---------------------------------------------------------------- the town laid on slow curves
def warp(x, y):
    """Where a point of the straight plan really lies. Nothing moves west of the last blocks (the canyon is where it is)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    k = st.smooth((x + 770.0) / 220.0)
    dy = 23.0 * np.sin((x - 128.0) / 143.0) + 5.0 * np.sin((x - 60.0) / 58.0)
    dx = 13.0 * np.sin((y + 17.2) / 96.0) + 4.0 * np.sin((y - x * 0.4) / 61.0)
    return x + dx * k, y + dy * k


def bend(col):
    """Move everything in the collection from the straight plan to its place: ground meshes point by point, instances whole."""
    n = 0
    for ob in list(col.objects):
        if ob.parent is not None or ob.name.startswith("quad"):
            continue
        me = ob.data if ob.type == "MESH" else None
        if me is not None and ob.location.length < 1e-6:
            co = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            co[:, 0], co[:, 1] = warp(co[:, 0], co[:, 1])
            me.vertices.foreach_set("co", co.ravel())
            me.update()
        else:
            x, y = ob.location.x, ob.location.y
            a, b = warp(x, y), warp(x + 1.0, y)
            ob.location.x, ob.location.y = float(a[0]), float(a[1])
            ob.rotation_euler.z += math.atan2(float(b[1] - a[1]), float(b[0] - a[0]))
        n += 1
    return n


def river_y(x):
    """The river's centre line: down the green row in slow bends, up to the canyon mouth at its west end."""
    x = np.asarray(x, float)
    y = -135.0 + 13.0 * np.sin(x / 92.0 + 0.5) + 5.0 * np.sin(x / 37.0 + 1.0)
    k = st.smooth((-x - 690.0) / 230.0)
    return y * (1 - k) + st.canyon_y(x) * k


def river():
    """The river: its bed and banks as one ground strip, the water as a ribbon (UV: metres along, -1..1 across), a
    footpath, and beyond the last blocks a bright thread laid on the canyon's floor."""
    rng = bpy.data.objects.get("range")
    bpy.context.view_layer.update()

    def floor(x, y):
        hit, p, _, _ = rng.ray_cast((x, y, 3000.0), (0, 0, -1)) if rng else (False, None, None, None)
        return p[2] if hit else -0.35
    xs = np.r_[np.arange(215.0, -300.0, -2.5), np.arange(-300.0, -820.0, -4.0), np.arange(-820.0, -2400.0, -12.0)]
    ys = river_y(xs)
    C = np.stack([xs, ys], 1)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    w = R_HALF * (1.0 + 0.16 * np.sin(xs / 61.0) + 0.10 * np.sin(xs / 23.0 + 2.0)) * np.where(xs < -760, 0.85, 1.0)
    z = np.full(len(xs), R_Z)
    for k, x in enumerate(xs):
        if x < -760:
            up = min(1.0, (-760 - x) / 70.0)
            f = max(floor(*(C[k] + N[k] * a))for a in (-9.0, 0.0, 9.0)) + 0.6
            z[k] = R_Z * (1 - up) + max(f, z[k - 1] if up >= 1 else -9) * up
    ac = np.linspace(-1, 1, 15)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    V = [(C[k, 0] + N[k, 0] * a * w[k], C[k, 1] + N[k, 1] * a * w[k], z[k]) for k in range(len(xs)) for a in ac]
    UV = [(s[k], a) for k in range(len(xs)) for a in ac]
    n = len(ac)
    F = [(k * n + j, k * n + j + 1, (k + 1) * n + j + 1, (k + 1) * n + j) for k in range(len(xs) - 1) for j in range(n - 1)]
    a, b, c = (np.array(V[i]) for i in F[0][:3])
    if np.cross(b - a, c - a)[2] < 0:
        F = [f[::-1] for f in F]
    g.obj("river", g.fast_mesh("river", V, F, M["river"], uv=UV, smooth=True))

    def ground(X, Y):
        yr, slope = river_y(X), (river_y(X + 1.0) - river_y(X - 1.0)) / 2
        d = np.abs(Y - yr) / np.sqrt(1 + slope ** 2)
        wd = np.interp(X, xs[::-1], w[::-1])
        rough = 1.3 * np.sin(X / 6.1 + 2 * np.sin(Y / 9.0)) + 0.8 * np.sin(X / 2.7 + Y / 3.3)
        t = st.smooth((d - wd * 0.90 + rough * 0.55) / 8.5)
        lift = np.interp(X, (-830.0, -760.0), (1.6, 0.0))              # the bed climbs to meet the canyon's floor
        return -0.172 * t + (-3.2 + lift) * (1 - t) + 0.10 * np.sin(X / 7.0) * np.sin(Y / 5.0) * t * (1 - t)
    g.grid("river_land", -836.0, 220.0, -200.0, 10.0, 1.6, ground, M["bank"])


def _loft(S, n=36, e=0.60):
    """A closed smooth body through sections (x, half width, top, bottom): superellipses."""
    V = []
    for x, w, t, b in S:
        for j in range(n):
            c, s = math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n)
            mid = (t + b) / 2
            V.append((x, w * math.copysign(abs(c) ** e, c), mid + (t - b) / 2 * math.copysign(abs(s) ** e, s)))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(S) - 1) for j in range(n)]
    return V, F + [tuple(range(n))[::-1], tuple(range((len(S) - 1) * n, len(S) * n))]


def _limb(p0, p1, a, b, sag=0.0, n=18, k=9):
    """An arm: an oval tube from p0 to p1; a, b: (half width, half height) at its ends."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    t = p1 - p0
    t /= np.linalg.norm(t)
    s = np.cross(t, (0, 0, 1.0))
    s /= np.linalg.norm(s)
    u = np.cross(s, t)
    V = []
    for i in range(k):
        f = i / (k - 1)
        q = p0 + (p1 - p0) * f + np.array((0, 0, sag * math.sin(math.pi * f)))
        w, h = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        V += [q + s * w * math.cos(2 * math.pi * j / n) + u * h * math.sin(2 * math.pi * j / n) for j in range(n)]
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
    return V, F + [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))]


def quadcopter():
    """A small plain camera drone, built facing +x with y to its left, 0.33 m from motor to motor across: a smooth matt
    off-white shell with a battery deck, four folding arms with their hinges and motors, rotors spun to thin clear discs,
    legs, a gimbal under the nose, a clip-on white strobe on its back (strobe() lights and darkens it)."""
    e = bpy.data.objects.new("quad", None)
    g.put(e)
    parts = []
    f = LENS / 36 * 1920
    x, y = DRONE["px"]
    d_ = FWD * f + RIGHT * (x - 960) + UP * (540 - y)
    pos = np.array(EYE) + d_ / np.linalg.norm(d_) * DRONE["dist"]
    e.location = pos
    e.rotation_mode = "ZYX"
    e.rotation_euler = (math.radians(DRONE["bank"]), math.radians(-DRONE["pitch"]), math.radians(90 - DRONE["heading"]))
    turn = e.rotation_euler.to_matrix()

    def body(name, S, m, **kw):
        q = Buf(9)
        q.add(*_loft(S, **kw), 0, 0.5)
        parts.append(q.obj(name, m, smooth=True, angle=50))
    body("quad_shell", ((-0.1080, 0.026, 0.014, -0.006), (-0.1065, 0.036, 0.021, -0.014), (-0.101, 0.041, 0.025, -0.019), (-0.080, 0.0445, 0.0275, -0.0235), (-0.040, 0.0460, 0.0285, -0.0255),
                        (0.000, 0.0460, 0.0285, -0.0255), (0.040, 0.0440, 0.0270, -0.0245), (0.075, 0.0390, 0.0230, -0.0215), (0.098, 0.0310, 0.0165, -0.0150), (0.108, 0.0220, 0.0095, -0.0080), (0.1105, 0.012, 0.005, -0.004)), M["shell"])
    # the battery: a deck let into its back, a fine dark gap round it, its button and four small dead lamps
    body("quad_gap", ((-0.1095, 0.0300, 0.0290, 0.004), (0.0165, 0.0300, 0.0290, 0.012)), M["shell_dark"], e=0.32)
    body("quad_deck", ((-0.1125, 0.0245, 0.0290, 0.0085), (-0.1110, 0.0275, 0.0318, 0.006), (-0.104, 0.0285, 0.0336, 0.006), (0.006, 0.0285, 0.0336, 0.012), (0.0135, 0.0275, 0.0318, 0.014), (0.0150, 0.0245, 0.0290, 0.016)), M["shell"], e=0.34)
    b, d = Buf(1), Buf(2)
    b.cyl((-0.066, 0.0, 0.0330), (-0.066, 0.0, 0.0346), 0.0068, 0.0062, n=28)
    d.cyl((-0.066, 0.0, 0.0330), (-0.066, 0.0, 0.0341), 0.0080, 0.0078, n=28)
    for i in range(4):
        d.cyl((-0.052 + 0.0052 * i, 0.0, 0.0332), (-0.052 + 0.0052 * i, 0.0, 0.0339), 0.0012, n=10)
    for sy in (-1, 1):
        for i in range(5):                                                                                      # cooling slots
            d.box((0.026 + i * 0.0060, sy * 0.0150 - 0.0090, 0.0262 - i * 0.0004), (0.0285 + i * 0.0060, sy * 0.0150 + 0.0090, 0.0284 - i * 0.0006))
        for i in range(6):
            d.box((-0.040 + i * 0.010, sy * 0.0452 - 0.0018, -0.0060), (-0.0345 + i * 0.010, sy * 0.0452 + 0.0018, 0.0070))
        d.cyl((0.100, sy * 0.0185, 0.004), (0.1115, sy * 0.0190, 0.004), 0.0060, n=20)
    d.box((-0.1092, -0.0130, -0.0030), (-0.1060, 0.0130, 0.0004))                                               # a vent under the battery
    d.cyl((0.072, 0.0, -0.022), (0.072, 0.0, -0.040), 0.016, 0.012, n=20)
    d.box((0.060, -0.026, -0.060), (0.080, -0.020, -0.030))
    for sx in (-1, 1):
        for sy in (-1, 1):
            r0 = np.array((sx * 0.066, sy * 0.036, 0.012 if sx > 0 else 0.000))
            r1 = np.array((0.137 if sx > 0 else -0.125, sy * 0.165, 0.016 if sx > 0 else 0.004))
            V, F = _limb(r0, r1, (0.0120, 0.0100), (0.0088, 0.0072), 0.004)
            b.add(V, F, 0, 0.5)
            d.cyl(r0 + (0, 0, -0.0125), r0 + (0, 0, 0.0128), 0.0128, n=26)                                     # the hinge
            b.cyl(r0 + (0, 0, 0.0128), r0 + (0, 0, 0.0142), 0.0095, 0.0088, n=26)
            b.cyl(r1 + (0, 0, -0.0125), r1 + (0, 0, 0.0040), 0.0158, 0.0165, n=30)                             # the motor's seat
            d.cyl(r1 + (0, 0, 0.0040), r1 + (0, 0, 0.0052), 0.0150, n=30)
            d.cyl(r1 + (0, 0, 0.0052), r1 + (0, 0, 0.0200), 0.0156, 0.0152, m=1, n=30)                         # its bell, slotted
            for q in range(9):
                an = 2 * math.pi * q / 9
                c_, s_ = math.cos(an), math.sin(an)
                p = r1 + np.array((c_ * 0.0154, s_ * 0.0154, 0.0165))
                d.beam(p - np.array((-s_, c_, 0)) * 0.0028, p + np.array((-s_, c_, 0)) * 0.0028, 0.0022, 0.0050)
            d.cyl(r1 + (0, 0, 0.0200), r1 + (0, 0, 0.0214), 0.0130, 0.0118, m=1, n=30)
            d.cyl(r1 + (0, 0, 0.0214), r1 + (0, 0, 0.0290), 0.0052, 0.0046, n=18)
            blade = 0.7 * sx + 0.4 * sy
            d.cyl(r1 + (0, 0, 0.0250), r1 + (0, 0, 0.0282), 0.0082, 0.0076, n=26)                              # the rotor's round hub
            low = r1 + np.array((sx * 0.004, sy * 0.004, -0.058 if sx > 0 else -0.030))
            V, F = _limb(r1 + (0, 0, -0.010), low, (0.0070, 0.0062), (0.0046, 0.0042), n=14, k=4)
            b.add(V, F, 0, 0.5)
            o = _card(f"quad_prop{sx}{sy}", ROTOR, M["prop"])
            o.location = r1 + (0, 0, 0.0265)
            o.rotation_euler = (0.025 * sy, 0.025 * sx, 0.0)
            o.color = (blade / math.pi % 1.0, 0.0, 0.0, 1.0)                                                    # how far its blades have come round
            parts.append(o)
    parts.append(b.obj("quad_arms", M["shell"], bevel=0.0006, smooth=True, angle=40))
    parts.append(d.obj("quad_dark", [M["shell_dark"], M["bell"]], bevel=0.0005, smooth=True, angle=40))
    c = Buf(3)
    c.box((0.058, -0.019, -0.068), (0.098, 0.019, -0.036), tone=0.5)
    parts.append(c.obj("quad_camera", M["shell"], bevel=0.007, segs=4))
    c = Buf(4)
    c.cyl((0.096, 0.0, -0.052), (0.106, 0.0, -0.052), 0.0125, n=28)
    parts.append(c.obj("quad_lens", M["glass"], bevel=0.002, smooth=True))
    # the strobe: a small clip-on beacon on the back of the deck
    at = np.array((-0.092, 0.0, 0.0336))
    c = Buf(5)
    c.cyl(at, at + (0, 0, 0.0045), 0.0125, 0.0118, n=30)
    parts.append(c.obj("quad_beacon", M["shell_dark"], bevel=0.0008, smooth=True, angle=40))
    for nm, m in (("quad_strobe", "strobe"), ("quad_strobe_off", "strobe_off")):
        s = sk.sphere(nm, 0.0088, tuple(at + (0, 0, 0.0062)), M[m], segs=28)
        s.visible_shadow = False
        parts.append(s)
    parts.append(g.light("quad_strobe_light", "POINT", tuple(at + (0, 0, 0.020)), 0.016, (0.72, 0.86, 1.0), "strobe", size=0.008))
    for p in parts:
        p.parent = e
    # its glow in the lens: a soft card before everything, square to the camera
    c = Vector(pos) + turn @ Vector(at + (0, 0, 0.0062))
    to = (Vector(EYE) - c).normalized()
    o = _card("quad_strobe_halo", GLOW, M["halo_strobe"])
    o.location, o.rotation_mode, o.rotation_quaternion = c + to * 0.12, "QUATERNION", to.to_track_quat("Z", "Y")
    for nm, k in (("quad_rim", RIM), ("quad_soft", SOFT)):
        az, alt = k["at"]
        li = g.light(nm, "SUN", tuple(pos), k["power"], k["colour"], "quad", rot=(math.radians(90.0 - alt), 0.0, math.radians(180.0 - az)), size=k["size"])
        li.light_linking.receiver_collection = bpy.data.collections["quad"]
        li.visible_glossy = nm != "quad_rim"                       # no neon glints on its small dark parts
    strobe(True)
    print("LAKE_TOWN quadcopter at", np.round(pos, 1), flush=True)
    return e


def _card(name, r, m, n=96):
    """A flat round card, seen by the camera and by nothing else: a rotor's disc, a glow."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(0.0, 0.0, 0.0)] + [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0.0) for i in range(n)], [],
                   [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)])
    me.materials.append(m)
    o = g.obj(name, me)
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(o, a, False)
    return o


def leave_out(sun):
    """The town's sun does not shine on the quadcopter (it has its own, RIM)."""
    c = bpy.data.collections.new("all but the quadcopter")
    c.children.link(bpy.data.collections["quad"])
    c.collection_children[0].light_linking.link_state = "EXCLUDE"
    sun.light_linking.receiver_collection = c


def strobe(on):
    """The beacon's lamp and glow, or its dead lens (its light on the deck is trimmed by lake_town.apply_camera)."""
    for nm, k in (("quad_strobe", on), ("quad_strobe_halo", on), ("quad_strobe_off", not on)):
        if nm in bpy.data.objects:
            bpy.data.objects[nm].hide_render = not k


def drone_box(pad=16):
    """The part of the frame the quadcopter fills: left, right, bottom, top in 0..1 from the lower left, `pad` pixels round it."""
    bpy.context.view_layer.update()
    v = np.array([o.matrix_world @ Vector(c) for o in bpy.data.collections["quad"].objects if o.type == "MESH" for c in o.bound_box]) - np.array(EYE)
    k = LENS / 36 * 1920 / (v @ FWD)
    x, y = 960 + k * (v @ RIGHT), 540 + k * (v @ UP)
    return max(0.0, (x.min() - pad) / 1920), min(1.0, (x.max() + pad) / 1920), max(0.0, (y.min() - pad) / 1080), min(1.0, (y.max() + pad) / 1080)


def lot_plates(L):
    """One lawn per lot, a little uneven at its edges, each its own tone (mown, dry, patchy)."""
    V, F, T = [], [], []
    for (x0, x1, y0, y1, t) in L:
        b = len(V)
        V += [(x0, y0, 0.010), (x1, y0, 0.010), (x1, y1, 0.010), (x0, y1, 0.010)]
        F.append((b, b + 1, b + 2, b + 3))
        T += [t] * 4
    return g.obj("lots", g.fast_mesh("lots", V, F, M["lawn_far"], tone=T))


def _paints():
    """Materials only this view uses."""
    M["a_wall"] = wall_paint("aerial walls", 1.0, 0.0)
    M["a_roof"] = roof_shingle("aerial roofs", 7.31, 0.37)
    M["a_flat"] = mt.pbr("gravel roof", mt.lin("#A9A59C"), rough=(0.85, 0.95), nscale=0.35, cvar=0.16, bump=0.4, bscale=6.0)
    M["a_tan"] = mt.pbr("tan block", mt.lin("#B7A488"), rough=(0.7, 0.9), nscale=0.6, cvar=0.12)
    M["a_metal"] = mt.pbr("old metal roof", mt.lin("#8E9896"), rough=(0.38, 0.6), metal=0.35, nscale=0.4, cvar=0.18)
    M["a_barn"] = mt.pbr("barn boards", mt.lin("#7C4A3E"), rough=(0.75, 0.9), nscale=1.2, cvar=0.25)
    # the quadcopter: light and matt, so that it stands off the dark town on a small screen
    M["shell"] = mt.pbr("drone shell, off-white", (0.76, 0.755, 0.74), rough=(0.52, 0.66), nscale=14.0, cvar=0.03, bump=0.06, bscale=300.0)
    M["bell"] = mt.pbr("motor bell", (0.46, 0.46, 0.48), rough=(0.28, 0.40), metal=1.0, nscale=60.0, cvar=0.05)
    M["strobe"] = mt.emit("drone strobe", (0.60, 0.75, 1.0), 45.0, sampling="NONE")
    M["strobe_off"] = mt.pbr("drone strobe, off", (0.50, 0.52, 0.55), rough=(0.22, 0.30), nscale=80.0, cvar=0.03)
    M["prop"] = spun_rotor()
    M["halo_strobe"] = glow_card()


def _clear_mix(name, alpha, colour, strength):
    """Clear where alpha is 0, plain given light where it is 1. alpha, colour, strength: called with the node tree and the
    card's own x, y and radius."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    x, y, _ = mt._xyz(nt, mt._n(nt, "ShaderNodeTexCoord").outputs["Object"])
    r = mt._math(nt, "SQRT", mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", x, x), mt._math(nt, "MULTIPLY", y, y)))
    em, tr, mx = mt._n(nt, "ShaderNodeEmission"), mt._n(nt, "ShaderNodeBsdfTransparent"), mt._n(nt, "ShaderNodeMixShader")
    c = colour(nt, x, y, r)
    if isinstance(c, tuple):
        em.inputs["Color"].default_value = (*c, 1.0)
    else:
        mt._link(nt, c, em.inputs["Color"])
    em.inputs["Strength"].default_value = strength
    mt._link(nt, alpha(nt, x, y, r), mx.inputs[0])
    mt._link(nt, tr.outputs[0], mx.inputs[1])
    mt._link(nt, em.outputs[0], mx.inputs[2])
    mt._link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    m["emitter"] = True
    return m


def glow_card(peak=0.90):
    """The strobe's glow in the lens: cold white, soft to nothing at the card's rim."""
    def a(nt, x, y, r):
        q = mt._math(nt, "DIVIDE", r, GLOW)
        return mt._math(nt, "MULTIPLY", mt._math(nt, "POWER", mt._math(nt, "MAXIMUM", mt._math(nt, "SUBTRACT", 1.0, mt._math(nt, "MULTIPLY", q, q)), 0.0), 2.2), peak)
    return _clear_mix("strobe glow", a, lambda *_: (0.26, 0.40, 1.0), 6.5)            # prints as a cold white


def spun_rotor():
    """A rotor turning fast, as a slow shutter sees it: a thin clear disc, a little denser toward the hub where the blades
    are broad, soft at its rim, and across it the rose streak the low sun leaves on turning blades."""
    glint = math.radians(35.0)

    def streak(nt, x, y, r):
        an = mt._math(nt, "SUBTRACT", mt._math(nt, "ARCTAN2", y, x), glint)
        return mt._math(nt, "MULTIPLY", mt._math(nt, "POWER", mt._math(nt, "ABSOLUTE", mt._math(nt, "COSINE", an)), 26.0), mt._maprange(nt, r, 0.016, 0.050, 0.0, 1.0, smooth=True))

    def a(nt, x, y, r):
        cs = mt._n(nt, "ShaderNodeSeparateColor")
        mt._link(nt, mt._n(nt, "ShaderNodeObjectInfo").outputs["Color"], cs.inputs[0])
        turn = mt._math(nt, "SUBTRACT", mt._math(nt, "ARCTAN2", y, x), mt._math(nt, "MULTIPLY", cs.outputs[0], math.pi))
        sweep = mt._math(nt, "ADD", 0.93, mt._math(nt, "MULTIPLY", mt._math(nt, "COSINE", mt._math(nt, "MULTIPLY", turn, 2.0)), 0.07))
        body = mt._maprange(nt, r, 0.020, 0.070, 0.32, 0.20)
        tip = mt._band(nt, r, 0.0980, 0.0030, 0.0140)
        k = mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", body, sweep), mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", tip, 0.07), mt._math(nt, "MULTIPLY", streak(nt, x, y, r), 0.24)))
        return mt._math(nt, "MULTIPLY", mt._math(nt, "MULTIPLY", k, mt._maprange(nt, r, 0.009, 0.022, 0.0, 1.0, smooth=True)), mt._maprange(nt, r, 0.0985, ROTOR, 1.0, 0.0, smooth=True))

    def c(nt, x, y, r):
        return mt._mix(nt, streak(nt, x, y, r), (0.78, 0.90, 1.18), (1.90, 0.66, 1.18))
    return _clear_mix("spinning rotor", a, c, 1.0)


SPECIAL = {(-2, 1): "school", (-4, 0): "park", (-3, -4): "park", (-3, -1): "shops", (-4, 3): "works", (-6, 1): "pasture",
           (-7, -1): "pasture", (-7, 3): "pasture", (-6, -5): "pasture", (-7, -6): "pasture", (-5, 6): "pasture", (-7, 6): "pasture"}


def _flat(b, x0, x1, y0, y1, h, wall=0, roof=1, vents=4, rs=None):
    """A low building with a flat gravelled roof behind a parapet, a few plain boxes on it."""
    b.box((x0, y0, -0.1), (x1, y1, h), wall, tone=0.5)
    for A, B in (((x0 - 0.15, y0 - 0.15), (x1 + 0.15, y0 + 0.2)), ((x0 - 0.15, y1 - 0.2), (x1 + 0.15, y1 + 0.15)), ((x0 - 0.15, y0), (x0 + 0.2, y1)), ((x1 - 0.2, y0), (x1 + 0.15, y1))):
        b.box((A[0], A[1], h - 0.05), (B[0], B[1], h + 0.6), wall, tone=0.5)
    b.box((x0 + 0.2, y0 + 0.2, h), (x1 - 0.2, y1 - 0.2, h + 0.10), roof, tone=0.6)
    for _ in range(vents):
        u, v = rs.uniform(x0 + 1.5, x1 - 3.5), rs.uniform(y0 + 1.5, y1 - 3)
        b.box((u, v, h), (u + rs.uniform(0.9, 2.4), v + rs.uniform(0.9, 1.9), h + rs.uniform(0.8, 1.5)), 2)


def _gabled(b, x0, x1, y0, y1, h, sl, wall=0, roof=1, ov=0.5):
    """A long building under a low gable, its ridge along x."""
    m, half = (y0 + y1) / 2, (y1 - y0) / 2
    b.box((x0, y0, -0.1), (x1, y1, h), wall, tone=0.5)
    zr = h + half * sl
    b.add([(x0, y0, h), (x0, y1, h), (x0, m, zr), (x1, y0, h), (x1, y1, h), (x1, m, zr)], [(0, 2, 1), (3, 4, 5)], wall, 0.5)
    for sg in (-1, 1):
        lo, z = m + sg * (half + ov), h - ov * sl + 0.05
        P = [(x0 - ov, lo, z), (x1 + ov, lo, z), (x1 + ov, m, zr + 0.05), (x0 - ov, m, zr + 0.05)]
        b.add(P + [(p, q, w + 0.14) for p, q, w in P], g._BOX_F, roof, 0.5)


def _rigid(ob):
    """Buildings are carried whole by bend(): their origin goes to their middle."""
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    c = (co.min(0) + co.max(0)) / 2
    co[:, :2] -= c[:2]
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    ob.location = (float(c[0]), float(c[1]), 0.0)
    return ob


def build(cars):
    rs = np.random.RandomState(2026)
    _paints()
    with g.into("aerial"):
        st.build_streets(I0, I1, J0, J1, river=ROW, bridges=BRIDGES, far_step=8.0)
        river()
        # the valley floor past the blocks (its edges cut fine where they meet the town, so that bend() keeps them shut)
        for k, (a, b, c, d) in enumerate(((-1000, 900, -6500, -199.5), (-1000, 900, 9.5, 6500), (219.5, 900, -199.5, 9.5), (-1000, -835.5, -199.5, 9.5))):
            xs = np.unique(np.r_[a, np.arange(-840.0, 460.0, 8.0)[(np.arange(-840.0, 460.0, 8.0) > a) & (np.arange(-840.0, 460.0, 8.0) < b)], b])
            ys = np.unique(np.r_[c, np.arange(-600.0, 640.0, 8.0)[(np.arange(-600.0, 640.0, 8.0) > c) & (np.arange(-600.0, 640.0, 8.0) < d)], d])
            X, Y = np.meshgrid(xs, ys)
            n = len(xs)
            q = (np.arange(len(ys) - 1)[:, None] * n + np.arange(n - 1)[None]).ravel()
            g.obj(f"valley{k}", g.fast_mesh(f"valley{k}", np.stack([X.ravel(), Y.ravel(), np.full(X.size, -0.172)], 1), np.stack([q, q + 1, q + n + 1, q + n], 1), M["field"]))
        # the two bridges: a concrete deck on two piers, plain parapets
        b = Buf(75)
        for i in BRIDGES:
            x, ya, yb = st.SX + i * st.BX, st.SY + ROW * st.BY + st.HW - 1, st.SY + (ROW + 1) * st.BY - st.HW + 1
            yr = float(river_y(x))
            for y0, y1 in zip(np.linspace(yr - 24, yr + 24, 7)[:-1], np.linspace(yr - 24, yr + 24, 7)[1:]):
                b.box((x - st.HW - 1.9, y0, -0.75), (x + st.HW + 1.9, y1, -0.17), tone=0.5)
                for sx in (-1, 1):
                    b.box((x + sx * (st.HW + 1.7) - 0.14, y0, -0.2), (x + sx * (st.HW + 1.7) + 0.14, y1, 0.92), tone=0.5)
            for y0, y1 in zip(np.linspace(ya, yb, 9)[:-1], np.linspace(ya, yb, 9)[1:]):
                for sx in (-1, 1):
                    b.box((x + sx * (st.HW + 0.75) - 0.75, y0, -0.17), (x + sx * (st.HW + 0.75) + 0.75, y1, -0.02), tone=0.5)
            for q in (-7.5, 7.5):
                b.box((x - st.HW - 1.2, yr + q - 0.5, -4.0), (x + st.HW + 1.2, yr + q + 0.5, -0.7), tone=0.5)
        b.obj("bridges", M["kerb"])
        D = {k: st.cottage(k) for k in range(9)}
        for d in D.values():                                       # painted and roofed by chance, house by house
            d["mesh"].materials[0], d["mesh"].materials[2] = M["a_wall"], M["a_roof"]
        T, S = st.tree_kit()
        kinds = (("sedan", "car_paint_c"), ("suv", "car_paint_b"), ("hatch", "car_paint_d"), ("sedan", "car_paint_d"), ("suv", "car_paint_a"))
    hold = {}
    for k, (kind, paint) in enumerate(kinds):                      # the cars live in collections of their own, instanced
        with g.into(f"aerial_car{k}"):
            cars.vehicle(f"acar{k}", kind, M[paint])
        c = bpy.data.collections[f"aerial_car{k}"]
        bpy.context.scene.collection.children.unlink(c)
        hold[k] = c
    with g.into("aerial"):
        pave, fence, shed, lots = Buf(71), Buf(72), Buf(73), []
        N = dict(h=0, t=0, c=0)

        def near(x, y, r):
            return math.hypot(x - EYE[0], y - EYE[1]) < r

        def car(x, y, hd):
            e = bpy.data.objects.new(f"acar_i{N['c']}", None)
            e.instance_type, e.instance_collection = "COLLECTION", hold[rs.randint(len(hold))]
            g.put(e)
            e.location, e.rotation_euler = (x, y, -0.02), (0, 0, math.radians(hd))
            N["c"] += 1

        def tree(x, y, big=1.0, conifer=0.18, poplar=0.03):
            if not seen(x, y, 45):
                return
            s, u, r = big * (rs.uniform(1.25, 1.65) if rs.uniform() < 0.12 else rs.uniform(0.60, 1.18)), rs.uniform(), rs.uniform(0, 6.28)
            if u < conifer:
                st.plant(f"at{N['t']}", S[rs.randint(2)], x, y, s * 0.92, r)
            elif u < conifer + poplar:                             # a tall narrow poplar
                st.plant(f"at{N['t']}", T[rs.randint(3)], x, y, (s * 0.42, s * 0.42, s * 1.75), r)
            else:
                k = rs.uniform(0.86, 1.18)
                st.plant(f"at{N['t']}", T[rs.randint(3)], x, y, (s * k, s * k, s * rs.uniform(0.86, 1.10)), r)
            N["t"] += 1

        def lawn(F, a0, a1, b0, b1, t):
            P = F.pts([(a0, b0, 0), (a1, b1, 0)])
            lots.append((*sorted((P[0, 0], P[1, 0])), *sorted((P[0, 1], P[1, 1])), t))

        def lot(ox, oy, ux, uy, w, deep):
            """A lot with its house: (ox, oy) the middle of its kerb, u along the kerb, w wide, `deep` to the back fence."""
            F = g.Frame((ox, oy, 0), (ux, uy, 0), (-uy, ux, 0))
            mid = F(0, deep / 2, 0)
            if not seen(mid[0], mid[1], 50):
                return
            lawn(F, -w / 2 + 0.06, w / 2 - 0.06, 3.05, deep, float(np.clip(rs.beta(2.0, 1.6), 0, 1)))
            lawn(F, -w / 2 + 0.06, w / 2 - 0.06, 0.2, 1.5, rs.uniform())
            fits = [k for k, d in D.items() if d["w"] + d["gw"] < w - 1.6]
            old = rs.uniform() < 0.05 or not fits
            sb = rs.uniform(8.6, 15.5)
            for _ in range(rs.randint(1, 4)):                      # the back yard's trees
                p = F(rs.uniform(-w / 2 + 1, w / 2 - 1), deep - rs.uniform(1.0, max(1.5, deep - sb - 12.0)), 0)
                tree(p[0], p[1], 1.05, 0.24)
            if old:                                                # an empty lot, gone to trees
                for _ in range(3):
                    p = F(rs.uniform(-w / 2 + 1, w / 2 - 1), rs.uniform(6, deep - 4), 0)
                    tree(p[0], p[1], 1.0, 0.2)
                return
            d = D[fits[rs.randint(len(fits))]]
            mir = -1 if rs.uniform() < 0.5 else 1
            slack = max(0.0, (w - 1.6 - d["w"] - d["gw"]) / 2)
            off = -(d["side"] * d["gw"] / 2) * mir + rs.uniform(-slack, slack) * 0.7
            p = F(off, sb, 0)
            g.instance(f"ah{N['h']}", d["mesh"], (p[0], p[1], 0.0), rot_z=math.atan2(uy, ux) + rs.normal(0, 0.012), scale=(mir, 1, rs.uniform(0.94, 1.10)))
            N["h"] += 1
            # the drive to the kerb, with its car; the front walk
            if d["side"]:
                a, c = (d["x1"] + 0.7, d["x1"] + d["gw"] - 0.7) if d["side"] > 0 else (d["x0"] - d["gw"] + 0.7, d["x0"] - 0.7)
            else:
                a, c = d["x1"] + 0.6, d["x1"] + 3.4
            a, c = sorted((off + a * mir, off + c * mir))
            if d["side"] or (c < w / 2 and a > -w / 2):
                far = sb + (0.8 if d["side"] else 7.5)
                for z in range(6):
                    pave.box((a, far * z / 6 + 0.012, -0.05), (c, far * (z + 1) / 6 - 0.012, 0.022), 0, F)
                for q in range(2 if c - a > 4 else 1):
                    if rs.uniform() < 0.42 and near(mid[0], mid[1], 560):
                        p = F(a + (c - a) * ((0.27, 0.73)[q] if c - a > 4 else 0.5) + rs.normal(0, 0.1), far - rs.uniform(3.2, 5.0), 0)
                        car(p[0], p[1], math.degrees(math.atan2(uy, ux)) + 90 + rs.normal(0, 1.4) + (180 if rs.uniform() < 0.5 else 0))
            lx = off + (d["lamp"][0] - 0.78) * mir
            for z in range(5):
                y0, y1 = 1.6 + (sb - 4.0) * z / 5, 1.6 + (sb - 4.0) * (z + 1) / 5
                pave.box((lx - 0.55, y0 + 0.012, -0.05), (lx + 0.55, y1 - 0.012, 0.020), 0, F)
            # the back yard: a fence, a shed, a patio
            by = sb + d["d"]
            if rs.uniform() < 0.72:
                for s in (-1, 1):
                    fence.box((s * (w / 2 - 0.06) - 0.03, by - 1.5, 0), (s * (w / 2 - 0.06) + 0.03, deep, 1.75), 0, F)
                fence.box((-w / 2 + 0.06, deep - 0.03, 0), (w / 2 - 0.06, deep + 0.03, 1.75), 0, F)
            if rs.uniform() < 0.5 and deep - by > 6:
                sw, u0, v0 = rs.uniform(2.4, 4.6), rs.uniform(-w / 2 + 1, w / 2 - 5.6), deep - rs.uniform(4.0, 5.5)
                shed.box((u0, v0, 0), (u0 + sw, v0 + 2.6, 2.1), 0, F)
                for s in (-1, 1):
                    P = [(u0 - 0.15, v0 + 1.3 + s * 1.5, 2.02), (u0 + sw + 0.15, v0 + 1.3 + s * 1.5, 2.02), (u0 + sw + 0.15, v0 + 1.3, 2.85), (u0 - 0.15, v0 + 1.3, 2.85)]
                    shed.add(F.pts(P + [(u, v, z + 0.07) for u, v, z in P]), g._BOX_F, 1)
                for u in (u0, u0 + sw):
                    shed.add(F.pts([(u, v0, 2.1), (u, v0 + 2.6, 2.1), (u, v0 + 1.3, 2.8)]), [(0, 1, 2)], 0)
            pave.box((off - 2.2, by, -0.03), (off + 1.8, by + 3.0, 0.024), 0, F)
            if rs.uniform() < 0.5:                                 # a tree in the front yard
                s = rs.choice([-1, 1])
                p = F(s * rs.uniform(w * 0.22, w * 0.46), rs.uniform(4.6, 7.4), 0)
                tree(p[0], p[1], 0.85, 0.30)

        def avenue(bx0, bx1, by0, by1, keep=0.62):
            """Old trees along the four kerbs, in the strip between kerb and walk."""
            for x0, y0, x1, y1 in ((bx0, by0 + 0.8, bx1, by0 + 0.8), (bx0, by1 - 0.8, bx1, by1 - 0.8), (bx0 + 0.8, by0, bx0 + 0.8, by1), (bx1 - 0.8, by0, bx1 - 0.8, by1)):
                L = math.hypot(x1 - x0, y1 - y0)
                k = keep * rs.uniform(0.55, 1.15)
                s = rs.uniform(7, 11)
                while s < L - 6:
                    if rs.uniform() < k:
                        tree(x0 + (x1 - x0) * s / L, y0 + (y1 - y0) * s / L, 1.08, 0.02, 0.02)
                    s += rs.uniform(8.0, 13.0)

        for i in range(I0, I1 + 1):
            for j in range(J0, J1 + 1):
                bx0, bx1 = st.SX + st.HW + i * st.BX, st.SX + (i + 1) * st.BX - st.HW
                by0, by1 = st.SY + st.HW + j * st.BY, st.SY + (j + 1) * st.BY - st.HW
                if j == ROW:                                       # the river's strip: trees along both banks, open lawns
                    for _ in range(54):
                        x, sg = rs.uniform(bx0 - 4, bx1 + 4), rs.choice([-1, 1])
                        y = float(river_y(x)) + sg * (R_HALF + 6.0 + rs.exponential(8.0))
                        if by0 + 1 < y < by1 - 1:
                            tree(x, y, 0.95, 0.08, 0.05)
                    continue
                if not any(seen(a, b, 45) for a in (bx0, bx1) for b in (by0, by1)):
                    continue
                kind = SPECIAL.get((i, j))
                W, H = bx1 - bx0, by1 - by0
                avenue(bx0, bx1, by0, by1, 0.30 if kind in ("pasture", "works", "shops") else 0.62)
                if kind == "school":                               # long low wings, a yard, a car park
                    b = Buf(91)
                    for a in ((10, 74, 14, 28, 4.6), (12, 28, 28, 58, 4.2), (40, 66, 28, 50, 7.4)):
                        _flat(b, bx0 + a[0], bx0 + a[1], by0 + a[2], by0 + a[3], a[4], vents=5, rs=rs)
                    for x in np.arange(12.5, 72, 3.2):
                        b.box((bx0 + x, by0 + 13.95, 1.0), (bx0 + x + 2.2, by0 + 14.02, 3.2), 3, tone=0.5)
                    _rigid(b.obj("school", [M["a_tan"], M["a_flat"], M["galv"], M["glass"]]))
                    _rigid(g.obj("school_lot", g.fast_mesh("school_lot", [(bx0 + 76, by0 + 4, 0.014), (bx1 - 3, by0 + 4, 0.014), (bx1 - 3, by1 - 6, 0.014), (bx0 + 76, by1 - 6, 0.014)], [(0, 1, 2, 3)],
                                                               M["asphalt_far"], uv=[(0, 0), (18, 0), (18, 60), (0, 60)])))
                    lots.append((bx0 + 3.2, bx0 + 75, by0 + 3.2, by1 - 3.2, 0.9))
                    for _ in range(20):
                        tree(rs.uniform(bx0 + 4, bx0 + 74), rs.choice([by0 + 6.5, by1 - 6]) + rs.normal(0, 1.4), 1.0)
                    for q in range(6):
                        car(bx0 + 80 + (q % 2) * 7, by0 + 12 + q * 6.1, 180 * (q % 2))
                    continue
                if kind == "shops":                                # two short rows of plain low buildings, a car park between
                    b = Buf(93)
                    for y0, y1 in ((by0 + 3.4, by0 + 21.0), (by1 - 22.0, by1 - 3.4)):
                        x = bx0 + 4.0
                        while x < bx1 - 16:
                            w = rs.uniform(9, 19)
                            _flat(b, x, min(x + w, bx1 - 4), y0 + rs.uniform(0, 1.0), y1 - rs.uniform(0, 3.0), rs.uniform(4.2, 8.2), wall=int(rs.choice([0, 0, 4, 5])), vents=2, rs=rs)
                            x += w + (0.05 if rs.uniform() < 0.7 else rs.uniform(3, 7))
                    _rigid(b.obj("shops", [M["a_tan"], M["a_flat"], M["galv"], M["glass"], M["ntrim"], M["nbrick"]]))
                    lots.append((bx0 + 3.2, bx1 - 3.2, by0 + 3.2, by1 - 3.2, 0.3))
                    _rigid(g.obj("shops_lot", g.fast_mesh("shops_lot", [(bx0 + 4, by0 + 23, 0.016), (bx1 - 4, by0 + 23, 0.016), (bx1 - 4, by1 - 24, 0.016), (bx0 + 4, by1 - 24, 0.016)], [(0, 1, 2, 3)],
                                                              M["asphalt_far"], uv=[(0, 0), (80, 0), (80, 24), (0, 24)])))
                    for q in range(9):
                        car(bx0 + 12 + q * 8.6 + rs.normal(0, 0.3), (by0 + by1) / 2 + rs.choice([-6.5, 5.5]), 90 * rs.choice([-1, 1]) + rs.normal(0, 2))
                    continue
                if kind == "works":                                # long sheds under low metal roofs, a gravel yard
                    b = Buf(94)
                    _gabled(b, bx0 + 8, bx0 + 60, by0 + 8, by0 + 28, 5.4, 0.22)
                    _gabled(b, bx0 + 30, bx0 + 84, by1 - 26, by1 - 9, 4.8, 0.24, wall=2)
                    _rigid(b.obj("works", [M["ntrim"], M["a_metal"], M["a_tan"]]))
                    lots.append((bx0 + 3.2, bx1 - 3.2, by0 + 3.2, by1 - 3.2, 0.12))
                    for q in range(5):
                        car(bx0 + 66 + (q % 3) * 6, by0 + 12 + q * 4.2, rs.uniform(0, 360))
                    continue
                if kind == "park":
                    lots.append((bx0 + 3.2, bx1 - 3.2, by0 + 3.2, by1 - 3.2, 0.97))
                    for _ in range(44):
                        tree(rs.uniform(bx0 + 5, bx1 - 5), rs.uniform(by0 + 5, by1 - 5), 1.15, 0.30)
                    continue
                if kind == "pasture":                              # open grass at the town's edge, one barn, a line of poplars
                    lots.append((bx0 + 3.2, bx1 - 3.2, by0 + 3.2, by1 - 3.2, rs.uniform(0.2, 0.9)))
                    b, x, y = Buf(95 + i), bx0 + rs.uniform(12, 60), by0 + rs.uniform(14, 40)
                    _gabled(b, x, x + 17, y, y + 10, 4.6, 0.55)
                    _rigid(b.obj(f"barn{i}_{j}", [M["a_barn"], M["a_metal"]]))
                    for q in range(9):
                        tree(bx1 - 6 + rs.normal(0, 0.4), by0 + 8 + q * 6.4, 1.0, 0.0, 0.85)
                    for _ in range(10):
                        tree(rs.uniform(bx0 + 5, bx1 - 5), rs.uniform(by0 + 5, by1 - 5), 1.1, 0.2)
                    continue
                if rs.uniform() < 0.34:                            # houses at both ends face the side streets
                    e = 29.0
                    n = rs.randint(3, 5)
                    for q in range(n):
                        y = by0 + 3 + (H - 6) * (q + 0.5) / n
                        lot(bx0, y, 0, -1, (H - 6) / n, e)
                        lot(bx1, y, 0, 1, (H - 6) / n, e)
                    for sg in (0, 1):
                        for q in range(2):
                            lot(bx0 + e + (W - 2 * e) * (q + 0.5) / 2, by1 if sg else by0, -1 if sg else 1, 0, (W - 2 * e) / 2, H / 2)
                else:
                    for sg in (0, 1):
                        cut = np.cumsum(np.r_[0.0, rs.uniform(0.8, 1.25, rs.choice([4, 5, 5, 6]))])
                        cut = bx0 + 3 + (W - 6) * cut / cut[-1]
                        for a, c in zip(cut[:-1], cut[1:]):
                            lot((a + c) / 2, by1 if sg else by0, -1 if sg else 1, 0, c - a, H / 2)
                for _ in range(rs.randint(1, 5)):                  # the odd car at the kerb
                    x, y = rs.uniform(bx0 + 8, bx1 - 8), by0 - 1.25
                    if seen(x, y, 0) and near(x, y, 460):
                        car(x, y, 180 + rs.normal(0, 0.8))
        # beyond the last blocks: windbreaks and scattered trees up to the foot of the range
        for _ in range(230):
            x, y = rs.uniform(-980, st.SX + I0 * st.BX - 6), rs.uniform(-760, 700)
            for _ in range(rs.randint(1, 8)):
                a, c = x + rs.normal(0, 13), y + rs.normal(0, 13)
                if abs(c - float(river_y(a))) > 26:
                    tree(a, c, 1.1, 0.3)
        pave.obj("aerial_paving", M["kerb"])
        fence.obj("aerial_fences", M["fence"])
        shed.obj("aerial_sheds", [M["fence"], M["a_metal"]])
        lot_plates(lots)
        # the street lamps still on: small points at the crossings
        b = Buf(74)
        for i in range(I0, I1 + 2):
            for j in range(J0, J1 + 2):
                x, y = st.SX + i * st.BX + 5.6, st.SY + j * st.BY + 5.6
                if not seen(x, y, 5) or near(x, y, 60):
                    continue
                b.cyl((x, y, 0), (x, y, 7.4), 0.09, 0.06, n=8)
                b.beam((x, y, 7.4), (x - 1.3, y - 1.3, 7.8), 0.07, 0.07)
                b.box((x - 1.75, y - 1.75, 7.74), (x - 1.2, y - 1.2, 7.86))
                s = sk.sphere(f"alamp{i}_{j}", 0.17, (x - 1.45, y - 1.45, 7.66), M["town_light"], segs=10)
                s.visible_shadow = s.visible_diffuse = False
        b.obj("aerial_lamps", M["galv"])
    n = bend(bpy.data.collections["aerial"])
    with g.into("quad"):
        quadcopter()
        o = bpy.data.objects.new(FOCUS, None)
        g.put(o)
        o.location = np.array(EYE) + FWD * DRONE["dist"]
    print(f"LAKE_TOWN aerial: {N['h']} houses, {N['t']} trees, {N['c']} cars, {n} things laid on the curves", flush=True)
