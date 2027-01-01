"""The small things themselves, in real sizes, with real thickness: no name, no word, no brand on any of them.
Each builder makes one thing at the origin, its resting face down at z = 0, ready for clutter_lay.Around.put; those that bend to the ground take the Around.

Rule: no small dark red-brown thing on a light ground, in any place: in this film a dark fleck on a pale cloth or floor is read as blood. Crumbs are paler than
what they fell from, earth and leaves are grey or sandy, coins are of the pale kind, hair ties are slate.
Nut shell may be golden brown, because it lies by the nuts and is read with them: never where no nuts are beside it."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import hospital_bay_kit as kit
import hospital_bay_mats as mats
from clutter_lay import LAID, curve, even
from hospital_bay_kit import Noise, grid, holder, loft, mesh, prism, quads, rbox, round_rect, tube

PALETTE = {  # name: kind, colour (linear), roughness
    "graphite": ("plastic", (0.030, 0.031, 0.034), 0.45), "cedar": ("plastic", (0.420, 0.255, 0.140), 0.80), "pencil green": ("plastic", (0.020, 0.075, 0.050), 0.24),
    "pencil black": ("plastic", (0.014, 0.015, 0.018), 0.22), "pencil blue": ("plastic", (0.025, 0.060, 0.130), 0.24), "pencil dip": ("plastic", (0.300, 0.310, 0.300), 0.30),
    "pen cap": ("plastic", (0.018, 0.030, 0.085), 0.30), "rubber grey": ("plastic", (0.360, 0.365, 0.350), 0.85), "band": ("plastic", (0.330, 0.215, 0.120), 0.62),
    "wire": ("metal", (0.52, 0.53, 0.54), 0.24), "nickel coin": ("metal", (0.460, 0.455, 0.430), 0.34), "key steel": ("metal", (0.420, 0.410, 0.380), 0.30),
    "cable black": ("plastic", (0.016, 0.017, 0.019), 0.48), "cable white": ("plastic", (0.480, 0.485, 0.465), 0.45), "plug black": ("plastic", (0.018, 0.019, 0.021), 0.40),
    "plug white": ("plastic", (0.500, 0.505, 0.485), 0.38), "cord": ("cloth", (0.030, 0.038, 0.050), 0.95), "hair tie": ("cloth", (0.034, 0.040, 0.052), 0.95), "lens cloth": ("cloth", (0.110, 0.125, 0.140), 0.95),
    "tea towel": ("cloth", (0.210, 0.200, 0.175), 0.95), "beech": ("plastic", (0.330, 0.190, 0.095), 0.70), "crumb": ("plastic", (0.480, 0.375, 0.235), 0.95),
    "earth": ("plastic", (0.066, 0.064, 0.058), 0.98), "grit": ("plastic", (0.150, 0.140, 0.125), 0.95), "fluff": ("cloth", (0.165, 0.165, 0.165), 1.0), "card": ("plastic", (0.300, 0.310, 0.300), 0.75),
    "note cover": ("plastic", (0.050, 0.060, 0.066), 0.60), "pages": ("plastic", (0.500, 0.495, 0.450), 0.95), "tissue": ("cloth", (0.620, 0.620, 0.600), 1.0), "dead leaf": ("plastic", (0.185, 0.155, 0.095), 0.60),
    "box": ("plastic", (0.150, 0.190, 0.190), 0.62), "peg wood": ("plastic", (0.400, 0.265, 0.145), 0.80), "nut shell": ("plastic", (0.400, 0.266, 0.126), 0.90), "herb leaf": ("plastic", (0.045, 0.095, 0.035), 0.60),
    "twine": ("plastic", (0.440, 0.320, 0.170), 0.90), "damp leaf": ("plastic", (0.120, 0.102, 0.062), 0.34), "card crumb": ("plastic", (0.330, 0.275, 0.190), 0.95), "honesty": ("plastic", (0.520, 0.460, 0.340), 0.42),
}


def V3(x, y, z):
    return Vector((x, y, z))


def M(name):
    """A material of this file, made the first time it is asked for."""
    full = "small " + name
    if full in bpy.data.materials:
        return bpy.data.materials[full]
    kind, rgb, rough = PALETTE[name]
    if kind == "metal":
        m = mats.metal(full, rgb, rough, dull=0.18)
        if "coin" in name:
            coin_face(m)
        return m
    if kind == "plastic":
        return mats.plastic(full, rgb, rough, 0.2, 900.0, dirt=0.25)
    w = kit.Mat(full, rgb, rough, spec=0.12)                                         # cloth: a fine nap, its threads only as relief
    o = w.obj()
    f = w.noise(o, 1500.0, 3.0, 0.7)
    col = w.mix(w.mr(w.noise(o, 60.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), mats.k(rgb, 0.82), mats.k(rgb, 1.16))
    w.set(base=w.mix(w.mr(f, 0.42, 0.66, 0.0, 0.4), col, mats.k(rgb, 1.6)), sheen=0.25, sheen_rough=0.5)
    w.bump(f, 0.4, 0.0004)
    return w.m


def coin_face(m):
    """A struck face worn flat: soft relief in the middle, grime in the hollow by the rim. Nobody's head, no figure."""
    w = kit.Mat.__new__(kit.Mat)
    w.m, w.nt = m, m.node_tree
    w.b, w.out = w.nt.nodes["Principled BSDF"], w.nt.nodes["Material Output"]
    o = w.obj()
    w.bump(w.noise(o, 420.0, 4.0, 0.55), 0.55, 0.00025)


# ---------------------------------------------------------------- the desk
def pencil(name="pencil", L=0.142, paint="pencil green", dip="pencil dip"):
    """Six-sided, 7 mm, sharpened by a turned sharpener: the scallops come from the cone meeting the flats."""
    f, n = 0.0035, 36
    th = np.linspace(0, 2 * math.pi, n, endpoint=False) + math.pi / 6
    hexa = np.minimum(f / np.cos((th + math.pi / 6) % (math.pi / 3) - math.pi / 6), 0.00386)
    xs = np.r_[0, 0.0008, 0.0021, 0.004, np.linspace(0.006, 0.0205, 16), np.arange(0.026, L - 0.012, 0.006), L - 0.0095, L - 0.0090, L - 0.0006, L]
    R, idx = [], []
    for d in xs:
        r = np.minimum(hexa, 0.00030 + 0.215 * d) * (1.0 if d < L else 0.93)
        R.append(np.column_stack([np.full(n, L / 2 - d), r * np.sin(th), r * np.cos(th) + f]))
    for i in range(len(xs) - 1):
        d = (xs[i] + xs[i + 1]) / 2
        cone = 0.00030 + 0.215 * d
        for j in range(n):
            h = (hexa[j] + hexa[(j + 1) % n]) / 2
            idx.append(0 if cone < 0.00085 else 1 if cone < h else 3 if d > L - 0.0092 else 2)
    R = np.array(R)
    k = len(xs)
    F = [tuple(q) for q in quads(k, n, wrap_u=True)] + [tuple(reversed(range(n))), tuple(range((k - 1) * n, k * n))]
    return mesh(name, R.reshape(-1, 3), F, [M("graphite"), M("cedar"), M(paint), M(dip)], smooth=28, idx=idx + [0, 1])


def pen_cap(name="pen cap", colour="pen cap"):
    """The cap of a ballpoint, lying on its side with the clip up."""
    h = holder(name)
    r, L = 0.0048, 0.056
    prof = [(0, 0), (0.0030, 0.0), (0.0040, 0.0012), (0.0044, 0.006), (r, 0.030), (r, L - 0.0012), (r - 0.0004, L), (r - 0.0010, L), (r - 0.0011, 0.012), (0, 0.011)]
    o = kit.lathe("cap", prof, M(colour), 28, parent=h, loc=(-L / 2, 0, r), rot=(0, math.pi / 2, 0), smooth=40)
    c = rbox("cap clip", (0.037, 0.0030, 0.0011), (-0.0055, 0.0, 0.0), M(colour), 0.0005, 2, parent=h)
    e = rbox("cap clip root", (0.004, 0.0030, 0.0030), (-0.0225, 0.0, 0.0), M(colour), 0.0006, 2, parent=h)
    a = math.radians(34)
    for q, d in ((c, r + 0.0016), (e, r + 0.0004)):
        q.location.y, q.location.z = d * math.cos(a), r + d * math.sin(a)
        q.rotation_euler.x = a - math.pi / 2
    del o
    return h


def paper_clip(name="paper clip", s=1.0):
    """32 mm of bent wire, a millimetre thick, flat on its side."""
    def arc(cx, cy, r, a, b, n=10):
        return [(cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t))) for t in np.linspace(a, b, n)]
    P = [(-6, 4)] + arc(12, 0, 4, 90, -90) + arc(-12.7, -0.7, 3.3, 270, 90) + arc(6.5, 0.1, 2.5, 90, -90) + [(-5, -2.4)]
    return tube(name, [(x * 0.001 * s, y * 0.001 * s, 0.0005) for x, y in P], 0.0005, M("wire"), seg=8)


def coin(name="coin", d=0.0245, t=0.00185, metal="nickel coin", sides=0):
    """A raised rim, a worn field. sides: 7 or 12 for the coins that are not round."""
    n = 84 if sides else 60
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    out = np.ones(n)
    if sides:                                                                       # corners a little further out than the sides, and rounded
        q = (th + math.pi / sides) % (2 * math.pi / sides) - math.pi / sides
        out = 1 - 0.022 * (0.5 - 0.5 * np.cos(q * sides + math.pi)) * (7 / sides)
    R = d / 2
    prof = [(0.0, 0.0), (R - 0.0011, 0.0), (R - 0.0009, -0.0), (R - 0.00025, 0.0), (R, 0.00025), (R, t - 0.00025), (R - 0.00025, t), (R - 0.0009, t), (R - 0.0012, t - 0.00018), (0.0, t - 0.00018)]
    V, k = [], len(prof)
    for r, z in prof:
        V.append(np.column_stack([r * np.cos(th) * out, r * np.sin(th) * out, np.full(n, z)]))
    F = [tuple(q) for q in quads(k, n, wrap_u=True)][n:-n] + [tuple(reversed(range(n, 2 * n))), tuple(range((k - 2) * n, (k - 1) * n))]
    return mesh(name, np.concatenate(V), F, M(metal), smooth=25)


def eraser(name="eraser"):
    """Worn round at one end."""
    o = kit.prism(name, round_rect(0.041, 0.019, 0.004, 6), 0.0115, M("rubber grey"), 0.0028, 4)
    return o


def notebook(name="notebook", a=0.148, b=0.210, t=0.011, cover="note cover"):
    """A plain soft-covered notebook, its corners round with use; the cover bows a little off the pages."""
    h = holder(name)
    prism("note low", round_rect(a, b, 0.006, 5), 0.0007, M(cover), 0.0002, 1, parent=h)
    prism("note pages", round_rect(a - 0.004, b - 0.004, 0.005, 5), t - 0.0014, M("pages"), 0, parent=h, loc=(-0.001, 0, 0.0007))
    U, W = np.meshgrid(np.linspace(-0.5, 0.5, 25), np.linspace(-0.5, 0.5, 31))
    lift = 0.0045 * np.clip(U + 0.5 - 0.35, 0, 1) ** 2.2 * (1.2 + W)                    # the free edge has curled
    P = np.stack([U * a, W * b, t - 0.0006 + lift], -1)
    grid("note high", P, M(cover), thick=0.0006, parent=h, offset=1.0)
    rbox("note back", (0.0016, b, t), (-a / 2, 0, t / 2), M(cover), 0.0007, 3, parent=h)
    return h


# ---------------------------------------------------------------- cables and bands
def line_of(a, name, path, r, m, z, closed=False, seg=8, sag=5.0, start=None):
    """A soft line laid on the ground. start: a point in the air it comes from (a plug), falling to the ground over the first centimetres."""
    P = a.line(path, r, z, closed=closed, sag=sag)
    if start is not None:
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]
        k = np.clip(s / (2.6 * max(start - z, 0.004)), 0, 1)
        P[:, 2] = np.maximum(P[:, 2], P[:, 2] * k + start * (1 - k) - (start - z) * 0.35 * np.sin(math.pi * k) * k)
    o = tube(name, [tuple(p) for p in P], r, M(m), seg=seg, closed=closed)
    m_ = P[len(P) // 2]
    a.mark(o, m_[0], m_[1], m_[2] + 0.001)
    return o, P


def coil(at, R, loops, seed, way_in=None, way_out=None, start=0.0):
    """Plan of a cable wound round a hand and let go: rings that never quite meet, its two ends led off to where they go."""
    g = np.random.RandomState(seed)
    n = int(loops * 40)
    th = start + np.linspace(0, 2 * math.pi * loops, n)
    N = Noise(seed)
    r = R * (1 + 0.20 * N.fbm(th * 0.33, 0.5, 3)) * (1 + 0.05 * np.sin(2 * th + 1))
    cx, cy = R * 0.16 * N(th * 0.14, 3.3), R * 0.16 * N(th * 0.14, 9.1)
    P = np.column_stack([at[0] + cx + r * np.cos(th), at[1] + cy + 0.90 * r * np.sin(th)])
    del g

    def lead(P, to):                                                                # leaves the ring along itself and bends to its end
        p, d = P[-1], P[-1] - P[-4]
        d = d / np.linalg.norm(d)
        to = [np.array(t, float) for t in to]
        far = np.linalg.norm(to[0] - p)
        return np.vstack([P[:-1], curve([p, p + d * 0.45 * far, *to], 16)])
    if way_out:
        P = lead(P, way_out)
    if way_in:
        P = lead(P[::-1], way_in)[::-1]
    return P


def lead_end(a, P, cable, m="cable black", first=False):
    """The little plug at the end of a charging cable."""
    p, q = (P[0], P[5]) if first else (P[-1], P[-6])
    rz = math.degrees(math.atan2(p[1] - q[1], p[0] - q[0]))
    h = holder("lead end", (0, 0, 0))
    rbox("lead grip", (0.019, 0.0105, 0.0058), (0.0085, 0, 0.0029), M(m), 0.0022, 4, parent=h)
    rbox("lead tip", (0.0068, 0.0083, 0.0026), (0.0212, 0, 0.0029), M("wire"), 0.0012, 4, parent=h)
    return a.put(h, (p[0], p[1], p[2] - 0.0017), rz=rz, turn=0, gap=None, lean=6, tries=1, com=(0.008, 0), joins=(cable,))


def wall_plug(name="wall plug", colour="plug black"):
    """A British three-pin charger, dropped on its side. Its cable comes out of the face away from the pins, at -x, 24 mm up."""
    h = holder(name)
    rbox("plug body", (0.030, 0.050, 0.046), (0, 0, 0.023), M(colour), 0.0045, 4, parent=h)
    rbox("plug face", (0.004, 0.047, 0.043), (0.0160, 0, 0.023), M(colour), 0.0015, 3, parent=h)
    for y, z, s in ((-0.0111, 0.012, (0.0177, 0.0064, 0.0040)), (-0.0111, 0.034, (0.0177, 0.0064, 0.0040)), (0.0112, 0.023, (0.0227, 0.0080, 0.0040))):
        y_, z_ = y, z
        rbox("pin", (s[0], s[2] if s[0] > 0.02 else s[1], s[1] if s[0] > 0.02 else s[2]), (0.0180 + s[0] / 2, y_, z_), M("key steel"), 0.0005, 2, parent=h)
        rbox("pin sleeve", (0.009, (s[2] if s[0] > 0.02 else s[1]) + 0.0003, (s[1] if s[0] > 0.02 else s[2]) + 0.0003), (0.0225, y_, z_), M("plug black"), 0.0005, 2, parent=h)
    rbox("plug grip", (0.014, 0.0120, 0.0070), (-0.021, 0, 0.024), M(colour.replace("plug", "cable")), 0.0026, 4, parent=h)
    return h


def rubber_band(a, name, at, z, size=0.019, colour="band", r=0.00085):
    g = a.rng(name)
    P = [(at[0] + size * g.uniform(0.62, 1.15) * math.cos(t), at[1] + size * g.uniform(0.62, 1.15) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 8)[:-1]]
    return line_of(a, name, curve(P, 12, closed=True), r, colour, z, closed=True, seg=6)[0]


def hair_tie(a, name, at, z, size=0.023):
    g = a.rng(name)
    P = [(at[0] + size * g.uniform(0.84, 1.10) * math.cos(t), at[1] + size * g.uniform(0.84, 1.10) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
    return line_of(a, name, curve(P, 10, closed=True), 0.0021, "hair tie", z, closed=True, seg=12)[0]


# ---------------------------------------------------------------- cloth and wood
def folded(name, a=0.16, b=0.14, layers=4, t=0.0016, m="lens cloth", seed=1, puff=1.0, loose=0.0, band=None):
    """A cloth folded in a zigzag and put down: soft round folds on two sides, open edges that do not quite meet on the others.
    loose: how far (m) the layers lie off each other; band: the colour of two woven bands across its upper end."""
    N = Noise(seed)
    g = np.random.RandomState(seed)
    gap = t * 1.25
    S = []
    for i in range(layers):
        x0, x1 = -a / 2 + g.uniform(0, 0.004), a / 2 - g.uniform(0, 0.004)
        xs = np.linspace(x0, x1, 22)
        S += [(x, i * gap, i) for x in (xs if i % 2 == 0 else xs[::-1])]
        if i < layers - 1:
            s = 1 if i % 2 == 0 else -1
            S += [(x1 * 1.0 + 0.5 * gap * puff * 1.6 * math.sin(q) if s > 0 else x0 - 0.5 * gap * puff * 1.6 * math.sin(q), i * gap + gap * (1 - math.cos(q)) / 2, i + q / math.pi) for q in (0.5, 1.05, 1.57, 2.1, 2.65)]
    S = np.array(S)
    ys = np.linspace(-b / 2, b / 2, 30)
    P = np.zeros((len(ys), len(S), 3))
    for j, y in enumerate(ys):
        up = S[:, 1] / max(gap * (layers - 1), 1e-6)
        wave = (N.fbm(S[:, 0] * 22 + 4, y * 22 + 0.6 * S[:, 2], 3) + 1) * 0.0016 * puff * up
        P[j] = np.column_stack([S[:, 0] + 0.0012 * N(y * 60, S[:, 2] * 1.3), np.full(len(S), y * (1 - 0.012 * S[:, 2])) + 0.0015 * N(S[:, 0] * 40, S[:, 2] * 2.1), S[:, 1] + wave + t / 2])
    if loose:
        k, x, y = S[:, 2][None, :], P[..., 0].copy(), P[..., 1].copy()
        off = np.array([g.uniform(-1, 1, 3) for _ in range(layers + 1)])
        d = np.stack([np.interp(k, np.arange(layers + 1), off[:, i]) for i in range(3)], -1)
        P[..., 0] = x + loose * (0.5 * d[..., 0] + 5.0 * d[..., 2] * y)
        P[..., 1] = y + loose * (d[..., 1] - 5.0 * d[..., 2] * x + 0.5 * N(x * 9 + 3, k * 0.7))
    o = grid(name, P, M(m), thick=t)
    o.modifiers["thick"].offset = 0.0
    if band:
        banded(o, np.repeat((S[:, 2] >= layers - 1.02)[None, :] * (a / 2 - S[:, 0])[None, :], len(ys), 0), band)
    return o


def banded(o, d, rgb):
    """Two woven bands across a cloth; d is each point's way from the cloth's end (0: none of it)."""
    o.data.attributes.new("from_end", "FLOAT", "POINT").data.foreach_set("value", np.ascontiguousarray(d, np.float32).ravel())
    m = o.data.materials[0].copy()
    o.data.materials[0] = m
    nt = m.node_tree
    at, ramp, mix = (nt.nodes.new("ShaderNode" + k) for k in ("Attribute", "ValToRGB", "Mix"))
    at.attribute_name = "from_end"
    e = ramp.color_ramp
    e.interpolation = "CONSTANT"
    for q, v in ((0.030, 1), (0.046, 0), (0.054, 1), (0.059, 0)):
        e.elements.new(q).color = (v, v, v, 1)
    e.elements[0].color = e.elements[-1].color = (0, 0, 0, 1)
    nt.links.new(at.outputs["Fac"], ramp.inputs[0])
    mix.data_type = "RGBA"
    base = nt.nodes["Principled BSDF"].inputs["Base Color"]
    nt.links.new(ramp.outputs[0], mix.inputs[0])
    nt.links.new(base.links[0].from_socket, mix.inputs[6])
    mix.inputs[7].default_value = (*rgb, 1)
    nt.links.new(mix.outputs[2], base)


def spoon(name="wooden spoon", L=0.300):
    """Turned beech, the bowl darker with use; it lies on the back of its bowl and the end of its handle."""
    n = 28
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    R = []
    xs = np.r_[np.linspace(-L / 2, -L / 2 + 0.006, 5), np.linspace(-L / 2 + 0.012, L / 2 - 0.085, 24), np.linspace(L / 2 - 0.08, L / 2, 26)]
    for x in xs:
        q = (x - (L / 2 - 0.034)) / 0.034                                           # -1 .. 1 over the bowl
        bowl = math.sqrt(max(0.0, 1 - min(1.0, abs(q)) ** 2.2))
        end = min(1.0, math.sqrt(max(0.0, 1 - max(0.0, (-L / 2 + 0.006 - x) / 0.006) ** 2)) + 0.05)
        shaft = (0.0048 + 0.0012 * (x + L / 2) / L) * end if q < 0.4 else 0.0
        w, d = max(shaft, 0.0215 * bowl, 0.0006), max(shaft, 0.0085 * bowl, 0.0005)
        y, z = w * np.cos(th), d * np.sin(th)
        if bowl > 0.2:
            z = np.where(z > 0, z * 0.55 - 0.0095 * np.clip(1 - (y / (w * 0.90)) ** 2, 0, 1) * bowl ** 2, z)
        R.append(np.column_stack([np.full(n, x), y, z + 0.0085 * (1 - 0.30 * (L / 2 - x) / L)]))
    o = loft(name, R, M("beech"), smooth=60)
    o.data.transform(Matrix.Translation((0, 0, -min(float(r[:, 2].min()) for r in R))))
    return o


def peg(name="peg", m="peg wood"):
    """A wooden clothes peg lying on its side: two halves that part towards the hand, a wire spring round both."""
    p = holder(name)
    w = 0.0095
    for s in (-1, 1):
        side = [(-0.036, 0.0010), (-0.030, 0.0004), (-0.012, 0.0004), (-0.006, 0.0016), (0.002, 0.0004), (0.010, 0.0010), (0.036, 0.0052), (0.036, 0.0088), (0.030, 0.0094), (0.004, 0.0076), (-0.030, 0.0066), (-0.036, 0.0046)]
        prism(name + " half", [(x, s * y) for x, y in side][::s], w, M(m), 0.0007, 2, parent=p)
    for z in (-0.0006, w + 0.0006):
        tube(name + " spring", [(0.0035, -0.0086, z), (-0.0040, -0.0078, z), (-0.0052, 0.0, z), (-0.0040, 0.0078, z), (0.0035, 0.0086, z)], 0.00062, M("wire"), bend=0.002, parent=p, seg=8)
    tube(name + " coil", [(0.0035, -0.0094, -0.0006), (0.0035, -0.0094, w + 0.0006)], 0.0017, M("wire"), parent=p, seg=12)
    for o in p.children:
        o.location.z += 0.0023
    return p


def pod(name="honesty pod", L=0.034, W=0.026, m="honesty"):
    """The silver skin of a honesty seed: a flat oval, its rim a thread, its face not quite flat."""
    N = Noise(len(name) * 7 + int(L * 1e4))
    R, n = [], 40
    for f in (0.0001, 0.3, 0.55, 0.78, 0.93, 1.0):
        th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        edge = 1 + 0.05 * np.array([N(3 * math.cos(a), 3 * math.sin(a)) for a in th]) + 0.10 * np.maximum(0, np.cos(th)) ** 24
        x, y = L / 2 * f * np.cos(th) * edge, W / 2 * f * np.sin(th) * edge
        R.append(np.column_stack([x, y, 0.0011 * f ** 2 * (1 + np.cos(th)) + 0.0006 * np.array([N(a * 90, b * 90) + 1 for a, b in zip(x, y)]) * f]))
    o = mesh(name, np.concatenate(R), quads(len(R), n, wrap_u=True), M(m), smooth=60)
    low = min(float(r[:, 2].min()) for r in R)
    o.data.transform(Matrix.Translation((0, 0, -low + 0.00015)))
    o.modifiers.new("thick", "SOLIDIFY").thickness = 0.00025
    o.modifiers["thick"].offset = 0.0
    return o


# ---------------------------------------------------------------- paper, a box, keys
def tissue_box(name="tissue box", a=0.228, b=0.118, h=0.082):
    """A plain box, one tissue pulled up through its slit and left standing."""
    p = holder(name)
    rbox("tissue card", (a, b, h), (0, 0, h / 2), M("box"), 0.0012, 2, parent=p)
    prism("tissue slit", [(min(0.060, 0.40 * a) * math.cos(t), min(0.014, 0.16 * b) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)[:-1]], 0.0003, M("graphite"), parent=p, loc=(0, 0, h))
    N, k = Noise(12), min(1.0, 1.35 * a / 0.228)
    U, W = np.meshgrid(np.linspace(-1, 1, 54), np.linspace(0, 1, 30))
    wide = 0.040 + 0.030 * W ** 0.8
    y = 0.006 * np.sin(U * 5.2 + 0.5) * (0.35 + 1.9 * W) + 0.010 * N.fbm(U * 1.8, W * 1.6, 3) * W + 0.030 * W ** 2.2 * (0.4 + 0.5 * U)
    z = h - 0.004 + 0.078 * W * (1 - 0.25 * np.abs(U) ** 1.6) - 0.030 * W ** 3 * (0.5 + 0.5 * np.sin(2.3 * U + 1))
    grid("tissue", np.stack([k * U * wide, k * y, h + k * (z - h)], -1), M("tissue"), thick=0.00012, parent=p)
    return p


def key(name, m="key steel", seed=1, L=0.052, bow=0.0120):
    """A cylinder key: round bow with its hole, a grooved blade cut for a lock that does not exist. Hole at the origin, blade to -y, its thickness along z."""
    g = np.random.RandomState(seed)
    w, blade = 0.0040, []
    z = -0.014
    right = [(w, z)]
    for k in range(5):                                                              # the cuts
        d = g.uniform(0.0004, 0.0030)
        right += [(w, z - 0.0052 * k - 0.0042), (w - d, z - 0.0052 * k - 0.0058), (w - d, z - 0.0052 * k - 0.0070), (w, z - 0.0052 * k - 0.0086)]
    tip = -L + 0.010
    right = [(x, max(q, tip + 0.003)) for x, q in right] + [(w, tip + 0.0026), (0.0008, tip), (-w, tip + 0.0030), (-w, z)]
    cy = -0.0050
    a0 = math.asin(w / bow)
    arc = [(bow * math.sin(t), cy - bow * math.cos(t)) for t in np.linspace(-a0, -2 * math.pi + a0, 40)]
    ol = right + arc
    del blade
    o = prism(name, [(x, y) for x, y in ol][::-1], 0.0022, M(m), 0.0, smooth=30)
    c = kit.lathe("hole", [(0.0, -0.002), (0.0030, -0.002), (0.0030, 0.005), (0.0, 0.005)], None, 24)
    kit.union_sharp(o, c)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    bpy.data.objects.remove(c)
    me.transform(Matrix.Translation((0, 0, -0.0011)))        # its middle plane at z = 0
    kit.bevel(o, 0.0003, 2, 35)
    return o


def keys_on_hook(name, at, out, side, metal=0.0042, drop=0.060, metals=("key steel", "key steel"), seed=3, tag=None):
    """Two keys on a ring on a loop of cord, hung over a hook. at: the lowest point of the hook's hollow, top of the metal (a bar of radius `metal`); out: from the wall to the room;
    side: along the wall. All of it hangs straight down, so nothing leans on anything but the cord on the hook."""
    o_, s_, up = V3(*out).normalized(), V3(*side).normalized(), V3(0, 0, 1)
    at = V3(*at)
    h = holder(name, at)
    r, top, low = 0.0012, metal + 0.0012, 0.0031                                    # over the round of the hook above, round the ring below
    pts = [(top * math.sin(q), top * math.cos(q) - metal) for q in np.linspace(-1.45, 1.45, 15)]
    pts += [(low * math.sin(q), low * math.cos(q) + low - drop) for q in np.linspace(1.45, 2 * math.pi - 1.45, 15)]
    pts = even(np.array(pts), 0.0016, closed=True)
    N = Noise(seed)
    pts = [s_ * x + up * z + o_ * (0.0011 * N(z * 60, 0.5 + x * 90) * min(1.0, max(0.0, -z * 40))) for x, z in pts]
    tube("key cord", [tuple(p) for p in pts], r, M("cord"), seg=8, closed=True, parent=h)
    R, w = 0.0125, 0.0009
    mid = up * (r + w - drop - R)                                               # the ring hangs in the cord's low end, its plane across the cord's
    for k in (-1, 1):                                                               # a split ring: two turns of wire side by side
        tube("key ring", [tuple(mid + (o_ * math.cos(t) + up * math.sin(t)) * R + s_ * (k * w)) for t in np.linspace(0, 2 * math.pi, 49)[:-1]], w, M("wire"), seg=8, closed=True, parent=h)
    g = np.random.RandomState(seed)
    for i, m in enumerate(metals):                                                  # the keys hang from the ring's low side, next to each other, flat to the wall
        a = math.radians((-16, 15, 0)[i])
        foot = mid + (o_ * math.sin(a) - up * math.cos(a)) * R
        q = key(f"key {i + 1}", m, seed + i, 0.050 + 0.004 * i)
        tw = math.radians(g.uniform(-9, 9))
        x, y = s_ * math.cos(tw) + o_ * math.sin(tw), up
        z = x.cross(y)
        q.parent = h
        q.matrix_local = Matrix.Translation(foot - up * 0.0022) @ Matrix((x, y, z)).transposed().to_4x4()
    for q in h.children_recursive if tag else ():
        q["only"] = tag
    LAID.append(h.name)
    return h


# ---------------------------------------------------------------- what gathers by itself
def fluff(a, name, at, z, size=(0.022, 0.014, 0.008), n=90):
    """Dust that has rolled itself together: curled hairs and lint, more air than anything; pressed against whatever stopped it."""
    g = np.random.RandomState(a.rng(name).randrange(2 ** 31))
    V, F, k, half = [], [], 0, np.array(size) / 2
    for _ in range(int(n * 1.7)):
        c = g.normal(0, 0.40, 3)
        L, t, bend, tilt = g.uniform(0.008, 0.026), g.uniform(0, 2 * math.pi), g.uniform(-230, 230), g.uniform(-0.3, 0.3)
        P, lim = [c * half], 1.45 * g.uniform(0.12, 1.0) ** 0.5                     # some hairs stay deep in, a few stand out: no hard edge
        for _ in range(11):
            t += bend * L / 11 + g.normal(0, 0.22)
            tilt = 0.8 * tilt + g.normal(0, 0.15)
            p = P[-1] + np.array([math.cos(t), math.sin(t), tilt]) * L / 11
            out = np.linalg.norm(p / half)
            P.append(p * (1 if out < lim else 0.5 + 0.5 * lim / out))            # what rolls on a floor keeps its hairs in
        P = np.array(P)
        P[:, 2] = np.abs(P[:, 2] + half[2] * 0.7)
        r = g.uniform(0.00003, 0.00008)
        for p in P:
            V += [p + (r, 0, 0), p + (-r * 0.5, r * 0.87, 0), p + (-r * 0.5, 0, r)]
        for i in range(11):
            for j in range(3):
                F.append((k + 3 * i + j, k + 3 * i + (j + 1) % 3, k + 3 * i + 3 + (j + 1) % 3, k + 3 * i + 3 + j))
        k += 36
    V = np.array(V)
    V[:, 2] = np.maximum(V[:, 2], 0) + a.heights(V[:1] * 0 + (at[0], at[1], 0), z + 0.03)[0] + 0.00005
    V[:, :2] += at[:2]
    for nx, ny, d in a.walls(at[0], at[1], z, 0.05):                                # never into a wall
        over = np.maximum(V[:, 0] * nx + V[:, 1] * ny - d, 0)
        V[:, 0] -= over * nx
        V[:, 1] -= over * ny
    o = mesh(name, V, np.array(F), M("fluff"), smooth=None)
    return a.mark(o, at[0], at[1], z + 0.02)


def leaf(a, name, at, z, L=0.062, W=0.036, rz=0.0, curl=0.006, seed=1, m="dead leaf"):
    """A dead leaf lying flat on the ground, its tip and one edge lifted a little; the stalk touches too."""
    N = Noise(seed)
    nu, nv = 27, 15
    P = np.zeros((nv, nu, 3))
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    for i, u in enumerate(np.linspace(0, 1, nu)):
        w = W / 2 * (math.sin(math.pi * min(1.0, u ** 0.72)) ** 0.85) * (1 + 0.10 * N(u * 9, 0.3)) + 0.0003
        for j, v in enumerate(np.linspace(-1, 1, nv)):
            x, y = (u - 0.5) * L, v * w + 0.10 * L * u * u - 0.05 * L
            lift = curl * (max(0.0, u - 0.62) / 0.38) ** 2 * (0.6 + 0.4 * v) + curl * 0.8 * max(0.0, v - 0.45) ** 2 * (1 + N(u * 5, 2.0)) + 0.0006 * (1 + N.fbm(u * 7, v * 3, 3)) + 0.0008 * abs(v) * 0.5
            P[j, i] = (at[0] + c * x - s * y, at[1] + s * x + c * y, lift)
    P = a.soft(P, z)
    o = grid(name, P, M(m), thick=0.00035, offset=1.0)
    q = P[nv // 2, 0]
    d = np.array([-c, -s])
    st = [(q[0] + d[0] * t + 0.004 * math.sin(40 * t) * s, q[1] + d[1] * t, z) for t in np.linspace(0, 0.022, 6)]
    t, _ = line_of(a, name + " stalk", [(p[0], p[1]) for p in st], 0.0007, m, z, seg=6)
    return a.mark(o, at[0], at[1], float(P[..., 2].max()) + 0.01), t
