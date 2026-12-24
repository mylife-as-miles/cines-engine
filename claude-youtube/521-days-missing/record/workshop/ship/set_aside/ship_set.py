"""Geometry of ship.py: the crew's space suits (the figures of Among Us, built as worn heavy cloth), the round table with the
emergency button, the ship's walls, corridor and window. Lengths in metres; a figure is 1.10 m tall and looks along -Y before it is turned."""
import math

import bpy
import numpy as np
from mathutils import Vector

import setkit as sk
import ship_mats as mt

H = 1.10
EYE = 0.80                       # the middle of the visor
SUITS = {}


# ---------------------------------------------------------------- numbers

def hashed(ix, iy, iz, seed):
    h = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFFFF) / float(0xFFFFFF)


def noise(p, seed=1):
    """Smooth value noise, -1..1, for an (n, 3) array."""
    f = np.floor(p).astype(np.int64)
    t = p - f
    t = t * t * t * (t * (t * 6 - 15) + 10)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
                out = out + w * hashed(f[:, 0] + dx, f[:, 1] + dy, f[:, 2] + dz, seed)
    return out * 2 - 1


def fbm(p, seed=1, octaves=3):
    return sum(noise(p * 2.03 ** k, seed + k) * 0.5 ** k for k in range(octaves))


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- the body's shape

def half_width(z):
    z = np.asarray(z, float)
    dome = np.sqrt(np.clip(1 - (np.clip(z - 0.775, 0, None) / (H - 0.775)) ** 2.25, 0, 1))
    belly = np.interp(z, [0.18, 0.30, 0.46, 0.62, 0.775, 2], [0.318, 0.338, 0.343, 0.332, 0.314, 0.314])
    return belly * dome


def half_depth(z):
    return half_width(z) * 0.80


def front(x, z, n=2.25):
    """y of the body's front at (x, z)."""
    return -half_depth(z) * np.clip(1 - (np.abs(x) / np.maximum(half_width(z), 1e-6)) ** n, 0, 1) ** (1 / n)


def mesh(name, v, f, mat, slots=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, a)) for a in v], [], f)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in (mat if isinstance(mat, (list, tuple)) else [mat]):
        if m is not None:
            me.materials.append(m)
    if slots is not None:
        me.polygons.foreach_set("material_index", slots)
    me.shade_smooth()
    return ob


def loft(sections, segs=96):
    """(cx, cy, z, a, b, n) rings of a superellipse, closed at both ends -> vertices, faces"""
    t = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    v, f = [], []
    for cx, cy, z, a, b, n in sections:
        c, s = np.cos(t), np.sin(t)
        v += list(zip(cx + a * np.sign(c) * np.abs(c) ** (2 / n), cy + b * np.sign(s) * np.abs(s) ** (2 / n), np.full(segs, z)))
    for r in range(len(sections) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            f.append((r * segs + i, r * segs + j, (r + 1) * segs + j, (r + 1) * segs + i))
    f.append(tuple(range(segs - 1, -1, -1)))
    f.append(tuple((len(sections) - 1) * segs + i for i in range(segs)))
    return v, f


def join(parts):
    v, f = [], []
    for pv, pf in parts:
        k = len(v)
        v += pv
        f += [tuple(i + k for i in q) for q in pf]
    return v, f


def suit_mesh(seed, voxel=0.0095):
    """The bean with its two short legs, as heavy cloth: one skin over all, folded over the hips and behind the knees."""
    if (seed, voxel) in SUITS:
        return SUITS[seed, voxel]
    zs = np.concatenate([np.linspace(0.205, 0.30, 6), np.linspace(0.34, 0.95, 20), np.linspace(0.97, 1.0985, 22)])
    trunk = [(0, 0, z, max(float(half_width(z)), 0.004), max(float(half_depth(z)), 0.004), 2.25) for z in zs]
    trunk[0] = (0, 0, 0.205, 0.300, 0.236, 2.25)
    parts = [loft(trunk)]
    for s in (-1, 1):
        legs = []
        for z, k in ((0.0, 0.90), (0.012, 0.965), (0.035, 0.99), (0.06, 1.0), (0.12, 0.985), (0.20, 0.99), (0.30, 0.97), (0.40, 0.80), (0.45, 0.55)):
            legs.append((s * 0.187, -0.004, z, 0.150 * k, 0.238 * k, 2.5))
        parts.append(loft(legs, 64))
    v, f = join(parts)
    ob = mesh("suit raw", v, f, None)
    r = ob.modifiers.new("skin", "REMESH")
    r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", voxel, True
    s = ob.modifiers.new("cloth", "SMOOTH")
    s.factor, s.iterations = 0.5, int(round(9 * (0.0095 / voxel) ** 2))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(ob)
    n = len(me.vertices)
    co, no = np.empty(n * 3), np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    me.vertex_normals.foreach_get("vector", no)
    p, q = co.reshape(-1, 3), no.reshape(-1, 3)
    z = p[:, 2]
    side = np.arctan2(p[:, 1], p[:, 0])
    o = seed * 7.31
    # slack: big soft dents; folds that lie across the hips and the legs; tension folds from the crotch; gathers round the visor
    d = 0.0050 * fbm(p * 5.2 + o, seed)
    lay = 1 - np.abs(noise(np.stack([p[:, 0] * 3.2 + o, p[:, 1] * 3.2, (z + 0.035 * np.sin(side * 3 + o)) * 15.0], 1), seed + 5))
    hips = smooth(z, 0.07, 0.16) * (1 - smooth(z, 0.30, 0.52))
    d += 0.0135 * (lay ** 4 - 0.25) * hips
    lay2 = 1 - np.abs(noise(np.stack([p[:, 0] * 2.1, p[:, 1] * 2.1 + o, z * 8.0], 1), seed + 9))
    d += 0.0050 * (lay2 ** 5 - 0.15) * smooth(z, 0.40, 0.55) * (1 - smooth(z, 0.86, 1.02))
    cr = np.hypot(p[:, 0], z - 0.235)
    fan = np.sin(np.arctan2(z - 0.225, np.abs(p[:, 0]) + 1e-6) * 9 + noise(p * 9, seed) * 1.6)
    d += 0.0050 * fan * np.exp(-((cr - 0.13) / 0.075) ** 2) * (z > 0.21)
    e = np.hypot(p[:, 0] / 0.262, (z - EYE) / 0.150)
    ang = np.arctan2((z - EYE) / 0.150, p[:, 0] / 0.262)
    d += 0.0034 * np.sin(ang * 23 + 2.2 * noise(p * 14, seed + 2)) * np.exp(-np.clip(e - 1.02, 0, None) / 0.16) * (p[:, 1] < 0.02) * (e > 0.98)
    d *= smooth(z, 0.02, 0.07)
    # the soles stay flat and hard, a welt above them
    d += 0.0050 * np.exp(-((z - 0.052) / 0.010) ** 2)
    p += q * d[:, None]
    me.vertices.foreach_set("co", p.ravel())
    me.update()
    zc = np.empty(len(me.polygons) * 3)
    me.polygons.foreach_get("center", zc)
    slot = (zc.reshape(-1, 3)[:, 2] < 0.040).astype(np.int32)
    me.materials.append(None)
    me.materials.append(None)
    me.polygons.foreach_set("material_index", slot)
    me.shade_smooth()
    SUITS[seed, voxel] = me
    return me


VR = (0.243, 0.172, 0.128)       # the visor's half sizes
VC = (0.0, -0.168, EYE)


def rounded(a, n=2.7):
    return np.sign(a) * np.abs(a) ** (2 / n)


def visor_mesh(mat):
    seg, rings, n = 128, 44, 2.45                                            # n > 2: flatter in the middle, so that the glass mirrors a whole figure
    ph = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    v = [(VC[0], VC[1] - VR[1], VC[2])]
    for k in range(1, rings + 1):
        s = math.sin(0.5 * np.pi * k / (rings - 1)) if k < rings else 0.96
        y = VC[1] - VR[1] * max(0.0, 1 - s ** n) ** (1 / n) if k < rings else VC[1] + 0.03
        v += list(zip(VC[0] + VR[0] * s * rounded(np.cos(ph)), np.full(seg, y), VC[2] + VR[2] * s * rounded(np.sin(ph))))
    f = [(0, 1 + (i + 1) % seg, 1 + i) for i in range(seg)]
    for k in range(rings - 1):
        for i in range(seg):
            j = (i + 1) % seg
            a, b = 1 + k * seg, 1 + (k + 1) * seg
            f.append((a + i, a + j, b + j, b + i))
    return mesh("visor", v, f, mat)


def gasket(mat, r=0.0165, grow=1.012):
    """The thick rubber lip that holds the glass in the cloth."""
    seg, side = 128, 14
    ph = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    x, z = VR[0] * grow * rounded(np.cos(ph)), VC[2] + VR[2] * grow * rounded(np.sin(ph))
    c = np.stack([x, front(x, z) - 0.006, z], 1)
    t = np.roll(c, -1, 0) - np.roll(c, 1, 0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    out = np.stack([x, np.zeros(seg), z - VC[2]], 1)
    out -= t * np.sum(out * t, 1, keepdims=True)
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    b = np.cross(t, out)
    v, f = [], []
    for i in range(seg):
        for k in range(side):
            a = 2 * math.pi * k / side
            v.append(c[i] + r * (math.cos(a) * out[i] * 1.15 + math.sin(a) * b[i] * 0.95))
    for i in range(seg):
        for k in range(side):
            j, m = (i + 1) % seg, (k + 1) % side
            f.append((i * side + k, i * side + m, j * side + m, j * side + k))
    ob = mesh("gasket", v, f, mat)
    return ob


def pack_mesh(mat, seed):
    """The box on the back: soft edges, a little sunk under its own weight."""
    zc, hz, n = 0.590, 0.235, 5.0
    s = []
    for u in np.sin(np.linspace(-0.5 * np.pi, 0.5 * np.pi, 34)) * 0.999:
        k = (1 - abs(u) ** n) ** (1 / n)
        s.append((0, 0.268, zc + hz * u, 0.238 * k, 0.140 * (0.35 + 0.65 * k) * (1.05 - 0.10 * u), 4.2))
    v, f = loft(s, 72)
    v = np.array(v)
    v[:, 1] += 0.006 * fbm(v * 6 + seed * 3.3, seed + 3)
    v[:, 0] *= 1 + 0.02 * noise(v * 4 + seed, seed)
    return mesh("pack", v, f, mat)


def crewmate(name, rgb, at, look, seed=1, lean=0.0, tilt=0.0, scale=1.0, voxel=0.0095, mats=None, dark=False):
    """One of the crew at `at` = (x, y), turned so that it looks at the point `look` = (x, y). -> dict of its parts"""
    M = mats
    root = bpy.data.objects.new(f"crew_{name}", None)
    bpy.context.scene.collection.objects.link(root)
    cloth = mt.suit(f"suit {name}", rgb, seed)
    pack = mt.suit(f"pack {name}", tuple(c * 0.86 for c in rgb), seed + 11, pack=True)
    me = suit_mesh(seed % 3 + 1, voxel).copy()
    me.materials[0], me.materials[1] = cloth, M["rubber"]
    skin = bpy.data.objects.new(f"suit_{name}", me)
    bpy.context.scene.collection.objects.link(skin)
    parts = [skin, visor_mesh(M["visor"]), gasket(M["rubber"]), pack_mesh(pack, seed)]
    for o in parts:
        o.parent = root
    root.location = (at[0], at[1], 0.0)
    heading = math.atan2(look[1] - at[1], look[0] - at[0]) + 0.5 * math.pi
    root.rotation_euler = (math.radians(lean), math.radians(tilt), heading)
    root.scale = (scale,) * 3
    return dict(root=root, suit=skin, visor=parts[1], gasket=parts[2], pack=parts[3], all=parts)


# ---------------------------------------------------------------- the ship

def ring(name, r0, r1, z, mat, segs=160, loc=(0, 0)):
    t = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    v = [(loc[0] + r * math.cos(a), loc[1] + r * math.sin(a), z) for r in (r0, r1) for a in t]
    return mesh(name, v, [(i, (i + 1) % segs, segs + (i + 1) % segs, segs + i) for i in range(segs)], mat)


def arcs(name, r0, r1, z, mat, n, gap, turn=4.0, segs=14):
    """A ring in `n` pieces, `gap` degrees of dark between them."""
    v, f = [], []
    for k in range(n):
        a0, a1 = 360.0 * k / n + gap / 2 + turn, 360.0 * (k + 1) / n - gap / 2 + turn
        b = len(v)
        for i in range(segs + 1):
            a = math.radians(a0 + (a1 - a0) * i / segs)
            v += [(r0 * math.cos(a), r0 * math.sin(a), z), (r1 * math.cos(a), r1 * math.sin(a), z)]
        f += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(segs)]
    return mesh(name, v, f, mat)


def lathe(name, prof, mat, segs=160, loc=(0, 0, 0)):
    t = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    v = [(loc[0] + r * math.cos(a), loc[1] + r * math.sin(a), loc[2] + z) for r, z in prof for a in t]
    f = [(k * segs + i, k * segs + (i + 1) % segs, (k + 1) * segs + (i + 1) % segs, (k + 1) * segs + i) for k in range(len(prof) - 1) for i in range(segs)]
    return mesh(name, v, f, mat)


def table(M, top=0.50, r=0.92):
    """The round table: thick worn steel, a sunk ring of light, and in the middle the emergency button under its dome."""
    edge = [(0.20, 0.0), (0.24, 0.02), (0.26, top - 0.16), (r - 0.10, top - 0.10), (r - 0.012, top - 0.085), (r, top - 0.070), (r, top - 0.014), (r - 0.004, top - 0.004),
            (r - 0.014, top), (r - 0.120, top), (r - 0.123, top - 0.004), (r - 0.124, top - 0.022)]
    lathe("table", edge, M["table"])
    arcs("ring_light", r - 0.196, r - 0.128, top - 0.020, M["ring"], 12, 7.0)          # (in pieces: an unbroken ring draws a smile in every visor)
    ring("ring_bed", r - 0.200, r - 0.124, top - 0.022, M["dark"])
    lathe("table_in", [(r - 0.200, top - 0.022), (r - 0.201, top - 0.004), (r - 0.204, top), (0.30, top), (0.24, top), (0.236, top + 0.006), (0.225, top + 0.010)], M["table"])
    lathe("button_base", [(0.225, top + 0.010), (0.218, top + 0.034), (0.206, top + 0.040), (0.150, top + 0.044)], M["hazard"])
    lathe("button_well", [(0.150, top + 0.044), (0.140, top + 0.050), (0.128, top + 0.050), (0.120, top + 0.036), (0.0005, top + 0.036)], M["dark"])
    ring("button_glow", 0.100, 0.124, top + 0.038, M["bglow"])
    lathe("button", [(0.098, top + 0.036), (0.098, top + 0.072), (0.094, top + 0.084), (0.080, top + 0.094), (0.050, top + 0.1015), (0.0005, top + 0.104)], M["button"])
    dome = [(0.178 * math.cos(a), top + 0.040 + 0.135 * math.sin(a)) for a in np.linspace(0, 0.5 * math.pi, 28)]
    lathe("button_dome", dome, M["cover"])
    for k in range(6):
        a = math.radians(60 * k + 12)
        sk.cyl(f"bolt{k}", 0.010, 0.010, (0.190 * math.cos(a), 0.190 * math.sin(a), top + 0.044), M["steel"], verts=6)


def round_wall(M, r=3.7, a0=0, a1=360, step=15, height=3.0):
    """The wall round the room: tall panels between ribs, a kick rail, a pipe that runs along it."""
    for a in np.arange(a0, a1, step):
        m = math.radians(a + step / 2)
        w = 2 * r * math.sin(math.radians(step / 2))
        turn = (0, 0, m + math.pi / 2)
        c, s = math.cos(m), math.sin(m)
        sk.box(f"panel{a:.0f}", (w, 0.06, height), ((r + 0.05) * c, (r + 0.05) * s, height / 2), M["wall"], rot=turn)
        for z0, z1 in ((0.16, 1.02), (1.10, 2.16)):
            sk.box(f"plate{a:.0f}_{z0}", (w * 0.80, 0.05, z1 - z0), ((r + 0.01) * c, (r + 0.01) * s, (z0 + z1) / 2), M["wall2"], bevel=0.018, rot=turn)
        e = math.radians(a)
        sk.box(f"rib{a:.0f}", (0.10, 0.16, height), ((r - 0.02) * math.cos(e), (r - 0.02) * math.sin(e), height / 2), M["rib"], bevel=0.02, rot=(0, 0, e + math.pi / 2))
        for z, h, d in ((0.07, 0.14, 0.12), (1.06, 0.05, 0.10), (2.24, 0.10, 0.14)):
            sk.box(f"rail{a:.0f}_{z}", (w * 1.02, d, h), ((r - 0.02) * c, (r - 0.02) * s, z), M["rib"], bevel=0.012, rot=turn)
    n = 72
    for z, q, rr in ((2.46, 0.055, r - 0.12), (2.60, 0.030, r - 0.10)):
        t = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        tube(f"pipe{z}", [(rr * math.cos(b), rr * math.sin(b), z) for b in t], q, M["pipe"])


def tube(name, pts, r, mat, side=14):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, side // 4, True
    s = cu.splines.new("POLY")
    s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts):
        p.co = (*q, 1.0)
        p.radius = 1.0
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    s.use_smooth = True
    return ob


def floor(M, size=16.0, y=0.0):
    ob = sk.box("floor", (size, size, 0.04), (0, y, -0.02), M["floor"])
    return ob


def corridor(M, w=2.3, h=2.15, y0=-3.0, y1=13.0, step=1.35):
    """A long passage along +Y with cut corners, ribs, cables under the ceiling and a grating in the floor."""
    n = int((y1 - y0) / step)
    cut = 0.42
    ring_ = [(-w / 2, 0), (-w / 2, h - cut), (-w / 2 + cut, h), (w / 2 - cut, h), (w / 2, h - cut), (w / 2, 0)]
    for (xa, za), (xb, zb), nm in zip(ring_[:-1], ring_[1:], ("left", "cut_l", "ceil", "cut_r", "right")):
        v = [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)]
        mesh(f"skin_{nm}", v, [(0, 1, 2, 3)], M["wall"]).data.shade_flat()
    for k in range(n + 1):
        y = y0 + k * step
        for (xa, za), (xb, zb) in zip(ring_[:-1], ring_[1:]):
            dx, dz = xb - xa, zb - za
            L = math.hypot(dx, dz)
            c = ((xa + xb) / 2 * 0.985, y, (za + zb) / 2 - (0.03 if za == zb else 0.0))
            sk.box(f"crib{k}_{xa:.1f}_{za:.1f}", (L + 0.05, 0.13, 0.11), c, M["rib"], bevel=0.018, rot=(0, -math.atan2(dz, dx), 0))
        for s in (-1, 1):
            sk.box(f"cplate{k}_{s}", (0.05, step * 0.74, 1.05), (s * (w / 2 - 0.018), y + step / 2, 0.80), M["wall2"], bevel=0.02)
            sk.box(f"ckick{k}_{s}", (0.10, step - 0.13, 0.16), (s * (w / 2 - 0.05), y + step / 2, 0.08), M["rib"], bevel=0.015)
    for x, z, r in ((-0.52, h - 0.10, 0.045), (-0.40, h - 0.08, 0.022), (-0.33, h - 0.08, 0.022), (0.50, h - 0.11, 0.055)):
        tube(f"cpipe{x}", [(x, y0, z), (x, y1, z)], r, M["pipe"])
    floor(M, 30.0, 5.0)


def window_wall(M, w=5.2, h=1.75, sill=0.42, y=0.0, r=0.36, wide=11.0, high=3.0):
    """A wall across the picture with one wide window in it; round corners, a deep frame, two mullions."""
    seg = 14
    def outline(gw, gh, rr):
        pts = []
        for cx, cz, a in ((gw / 2 - rr, gh - rr, 0), (-gw / 2 + rr, gh - rr, 90), (-gw / 2 + rr, rr, 180), (gw / 2 - rr, rr, 270)):
            pts += [(cx + rr * math.cos(math.radians(a + 90 * i / seg)), sill + cz + rr * math.sin(math.radians(a + 90 * i / seg))) for i in range(seg + 1)]
        return pts
    inner, mid = outline(w, h, r), outline(w + 0.30, h + 0.30, r + 0.15)
    mid = [(x, z - 0.15) for x, z in mid]
    n = len(inner)
    outer = []
    for x, z in mid:                                                    # out to the wall's rectangle
        k = min((wide / 2) / max(abs(x), 1e-6), ((high - (sill + h / 2)) if z > sill + h / 2 else (sill + h / 2)) / max(abs(z - (sill + h / 2)), 1e-6))
        outer.append((x * k, sill + h / 2 + (z - (sill + h / 2)) * k))
    v, f, slot = [], [], []
    for pts, yy in ((outer, y), (mid, y), (mid, y - 0.07), (inner, y - 0.07), (inner, y + 0.42)):
        v += [(x, yy, z) for x, z in pts]
    for k, s in ((0, 0), (1, 1), (2, 1), (3, 1)):
        for i in range(n):
            j = (i + 1) % n
            f.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
            slot.append(s)
    ob = mesh("window_wall", v, f, [M["wall"], M["rib"]], slot)
    ob.data.shade_flat()
    for x in (-w / 6, w / 6):
        sk.box(f"mullion{x:.1f}", (0.07, 0.16, h + 0.1), (x, y + 0.20, sill + h / 2), M["rib"], bevel=0.02)
    for k, x in enumerate(np.linspace(-w / 2 - 0.02, w / 2 + 0.02, 15)):
        for z in (sill - 0.075, sill + h + 0.075):
            sk.cyl(f"wbolt{k}_{z:.1f}", 0.016, 0.02, (x * 0.97, y - 0.075, z), M["steel"], rot=(math.pi / 2, 0, 0), verts=6)
    sk.box("sill_rail", (wide, 0.14, 0.10), (0, y - 0.06, 0.16), M["rib"], bevel=0.02)
    return ob


def monster(name="shadow_card", s=1.0):
    """The shape that throws the red one's other shadow: the same body with its belly torn open, rows of teeth in the gap."""
    out = []
    for z in np.linspace(0.0, 0.20, 5):
        out.append((0.335, z))
    out += [(float(half_width(z)), z) for z in np.linspace(0.24, 1.099, 40)]
    right = [(x * (1.0 + 0.02 * math.sin(z * 31)), z) for x, z in out]
    loop = right + [(-x * (1.0 + 0.03 * math.sin(z * 27 + 1)), z) for x, z in reversed(out)]
    loop += [(-0.040, 0.0), (-0.036, 0.17), (0.0, 0.205), (0.036, 0.17), (0.040, 0.0)]
    # the mouth: from the left side over to the right one, teeth from above and below
    mouth = []
    N = 9
    for i in range(N + 1):
        x = -0.300 + 0.640 * i / N
        lip = 0.655 + 0.070 * math.sin(i / N * math.pi) - 0.05 * i / N
        mouth.append((x, lip))
        if i < N:
            mouth.append((x + 0.032, lip - (0.085 if i % 2 else 0.120) * (0.55 + 0.45 * math.sin((i + 0.5) / N * math.pi))))
    for i in range(N, -1, -1):
        x = -0.300 + 0.640 * i / N
        lip = 0.455 - 0.085 * math.sin(i / N * math.pi) + 0.02 * i / N
        mouth.append((x, lip))
        if i > 0:
            mouth.append((x - 0.036, lip + (0.095 if i % 2 else 0.070) * (0.55 + 0.45 * math.sin((i - 0.5) / N * math.pi))))
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", 0.004
    for pts in (loop, mouth):
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, (x, z) in zip(sp.points, pts):
            p.co = (x * s, z * s, 0, 1)
        sp.use_cyclic_u = True
    cu.materials.append(mt.nothing())
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    return ob
