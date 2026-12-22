"""Geometry of lantern.py: the crew of the film's own invented game world (people in heavy work suits, a caged ship's lamp where the head
would be) and their night freighter: passage, wall, window, plotting table. Lengths in metres; a figure is 1.99 m tall with its lamp
and looks along -Y before it is turned."""
import math

import bpy
import numpy as np
from mathutils import Vector

import setkit as sk
import light_layers as ll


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


def lathe(name, prof, mat, segs=160, loc=(0, 0, 0)):
    t = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    v = [(loc[0] + r * math.cos(a), loc[1] + r * math.sin(a), loc[2] + z) for r, z in prof for a in t]
    f = [(k * segs + i, k * segs + (i + 1) % segs, (k + 1) * segs + (i + 1) % segs, (k + 1) * segs + i) for k in range(len(prof) - 1) for i in range(segs)]
    return mesh(name, v, f, mat)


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


# ---------------------------------------------------------------- limbs

def spline(k, n):
    """Catmull-Rom through rows of numbers, n steps a piece."""
    k = np.asarray(k, float)
    p = np.vstack([2 * k[0] - k[1], k, 2 * k[-1] - k[-2]])
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = p[i - 1:i + 3]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-2]])


def limb(rows, segs=26, n=6, ref=(0, -1, 0), round_=(True, True)):
    """A closed tube along rows of (x, y, z, across, deep): `across` is square to `ref`, `deep` along it."""
    k = spline(rows, n) if n > 1 else np.asarray(rows, float)
    c = k[:, :3]
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    r = np.asarray(ref, float)
    side = np.cross(t, r)
    side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
    deep = np.cross(side, t)
    rings = []
    def ring_(q, s, d, a, b):
        w = np.linspace(0, 2 * np.pi, segs, endpoint=False)[:, None]
        rings.append(q + s * a * np.cos(w) + d * b * np.sin(w))
    if round_[0]:
        for u in (0.985, 0.85, 0.6, 0.3):
            ring_(c[0] - t[0] * min(k[0, 3:5]) * u, side[0], deep[0], k[0, 3] * math.sqrt(1 - u * u), k[0, 4] * math.sqrt(1 - u * u))
    for i in range(len(k)):
        ring_(c[i], side[i], deep[i], k[i, 3], k[i, 4])
    if round_[1]:
        for u in (0.3, 0.6, 0.85, 0.985):
            ring_(c[-1] + t[-1] * min(k[-1, 3:5]) * u, side[-1], deep[-1], k[-1, 3] * math.sqrt(1 - u * u), k[-1, 4] * math.sqrt(1 - u * u))
    v = np.vstack(rings)
    m = len(rings)
    f = [(a * segs + i, a * segs + (i + 1) % segs, (a + 1) * segs + (i + 1) % segs, (a + 1) * segs + i) for a in range(m - 1) for i in range(segs)]
    f += [tuple(range(segs - 1, -1, -1)), tuple((m - 1) * segs + i for i in range(segs))]
    return v, f


def torus(r, q, z, segs=56, ring_=14, flat=1.0, mid=(0.0, 0.0)):
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, segs, endpoint=False), np.linspace(0, 2 * np.pi, ring_, endpoint=False), indexing="ij")
    v = np.stack([mid[0] + (r + q * np.cos(b)) * np.cos(a), mid[1] + (r + q * np.cos(b)) * np.sin(a), z + q * flat * np.sin(b)], -1).reshape(-1, 3)
    f = [(i * ring_ + j, ((i + 1) % segs) * ring_ + j, ((i + 1) % segs) * ring_ + (j + 1) % ring_, i * ring_ + (j + 1) % ring_) for i in range(segs) for j in range(ring_)]
    return v, f


def join(parts):
    v, f, k = [], [], 0
    for pv, pf in parts:
        v.append(np.asarray(pv, float))
        f += [tuple(i + k for i in q) for q in pf]
        k += len(pv)
    return np.vstack(v), f


def skin(parts, voxel, soft):
    """One closed surface round all the parts, smoothed `soft` times -> mesh, points, normals"""
    v, f = join(parts)
    ob = mesh("raw", v, f, None)
    r = ob.modifiers.new("skin", "REMESH")
    r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", voxel, True
    s = ob.modifiers.new("soft", "SMOOTH")
    s.factor, s.iterations = 0.5, soft
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(ob)
    n = len(me.vertices)
    co, no = np.empty(n * 3), np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    me.vertex_normals.foreach_get("vector", no)
    return me, co.reshape(-1, 3), no.reshape(-1, 3)


def hang(me, p, name, mat):
    me.vertices.foreach_set("co", np.asarray(p, float).ravel())
    me.update()
    me.materials.clear()
    me.materials.append(mat)
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------- the crew: people in heavy work suits, a ship's lamp where the head is

NECK, LAMP_Z = 1.555, 1.775
TORSO = np.array([[0.84, .150, .118], [0.93, .188, .146], [1.02, .178, .138], [1.12, .184, .142], [1.26, .212, .156], [1.38, .222, .160], [1.46, .196, .146], [1.53, .130, .118], [1.57, .112, .110]])
# (x is the figure's left, it looks along -Y) knee, ankle, how far the heel is lifted, toes out, elbow, wrist, where the hand points, where the palm looks
POSES = {
    "stand": (dict(knee=(.118, -.020, .50), ankle=(.150, .020, .105), heel=0, out=16, elbow=(.292, .040, 1.150), wrist=(.300, -.055, .905), hand=(.02, -.28, -1), palm=(-1, .1, 0)),
              dict(knee=(-.112, -.034, .50), ankle=(-.122, -.012, .105), heel=0, out=9, elbow=(-.288, .030, 1.150), wrist=(-.292, -.070, .905), hand=(-.02, -.30, -1), palm=(1, .1, 0))),
    "walk": (dict(knee=(.108, -.205, .530), ankle=(.112, -.300, .108), heel=0, out=6, elbow=(.300, .150, 1.170), wrist=(.292, .130, .915), hand=(0, -.10, -1), palm=(-1, .1, 0)),
             dict(knee=(-.108, -.010, .500), ankle=(-.112, .345, .190), heel=34, out=5, elbow=(-.292, -.060, 1.155), wrist=(-.262, -.265, .985), hand=(.05, -.75, -.7), palm=(1, .1, 0))),
    "table": (dict(knee=(.120, -.010, .50), ankle=(.150, .040, .105), heel=0, out=14, elbow=(.330, -.100, 1.180), wrist=(.285, -.330, 1.015), hand=(-.05, -1, -.22), palm=(0, -.2, -1)),
              dict(knee=(-.115, -.022, .50), ankle=(-.130, .010, .105), heel=0, out=10, elbow=(-.330, -.090, 1.180), wrist=(-.290, -.320, 1.015), hand=(.05, -1, -.22), palm=(0, -.2, -1))),
    "speak": (dict(knee=(.118, -.020, .50), ankle=(.150, .020, .105), heel=0, out=16, elbow=(.300, .010, 1.150), wrist=(.215, -.255, 1.205), hand=(-.10, -.85, .45), palm=(-.55, -.2, .8)),
              dict(knee=(-.112, -.034, .50), ankle=(-.122, -.012, .105), heel=0, out=9, elbow=(-.288, .030, 1.150), wrist=(-.292, -.070, .905), hand=(-.02, -.30, -1), palm=(1, .1, 0))),
}


def unit(a):
    a = np.asarray(a, float)
    return a / (np.linalg.norm(a) + 1e-9)


def bent(p, lean):
    """The body from the hips up leans forward by `lean` degrees."""
    p = np.array(p, float)
    h = np.clip(p[..., 2] - 0.93, 0, None)
    p[..., 1] -= h * math.tan(math.radians(lean)) * smooth(h, 0.0, 0.25)
    return p


def torso_front(x, z, side=-1, out=0.0):
    a, b = np.interp(z, TORSO[:, 0], TORSO[:, 1]), np.interp(z, TORSO[:, 0], TORSO[:, 2])
    return side * (b * np.sqrt(np.clip(1 - (x / a) ** 2, 0.02, 1)) + out)


def cloth(pose, seed, lean, voxel):
    """The suit's cloth: one piece from the collar to the boots, with the folds where a body bends it."""
    L, R = POSES[pose]
    parts, bones = [], []
    parts.append(limb([(0, 0, z, a, b) for z, a, b in TORSO], 40, 4))
    bones.append(((0, 0, .90), (0, 0, 1.50), .16))
    for s, q in ((1, L), (-1, R)):
        hip, kn, an = np.array((s * .098, 0, .90)), np.array(q["knee"], float), np.array(q["ankle"], float)
        an2 = an + (kn - an) * 0.22
        parts.append(limb([(*hip, .112, .128), (*(hip * .55 + kn * .45), .101, .110), (*kn, .086, .092), (*(kn * .55 + an2 * .45), .086, .094), (*an2, .083, .090)], 26, 5))
        bones += [(tuple(hip), tuple(kn), .10), (tuple(kn), tuple(an2), .087)]
        sh, el, wr = np.array((s * .212, .004, 1.425)), np.array(q["elbow"], float), np.array(q["wrist"], float)
        parts.append(limb([(s * .10, .004, 1.420, .105, .110), (*(sh * .9 + np.array((0, 0, .143))), .092, .096), (*sh, .090, .092)], 24, 4))
        w2 = wr + (el - wr) * 0.16
        parts.append(limb([(*sh, .089, .092), (*(sh * .5 + el * .5), .072, .076), (*el, .064, .068), (*(el * .5 + w2 * .5), .059, .062), (*w2, .055, .057)], 24, 5))
        bones += [(tuple(sh), tuple(el), .075), (tuple(el), tuple(w2), .06)]
    parts.append(torus(.128, .043, 1.545, flat=0.95))
    me, p, q = skin(parts, voxel, int(round(7 * (0.010 / voxel) ** 2)))
    best, seg, along = np.full(len(p), 9.0), np.zeros(len(p), int), np.zeros(len(p))
    for i, (a, b, r) in enumerate(bones):
        a, b = np.array(a), np.array(b)
        d = b - a
        t = np.clip((p - a) @ d / (d @ d), 0, 1)
        e = np.linalg.norm(p - a - t[:, None] * d, axis=1) - r
        w = e < best
        best[w], seg[w], along[w] = e[w], i, t[w]
    o = seed * 5.17
    d = 0.0040 * fbm(p * 6.0 + o, seed)
    length = np.array([np.linalg.norm(np.array(b) - np.array(a)) for a, b, _ in bones])[seg]
    s_ = along * length
    wrap = np.stack([p[:, 0] * 4.6 + seg * 7.7 + o, p[:, 1] * 4.6, (p[:, 2] + 0.05 * np.sin(p[:, 0] * 14 + o) + 0.04 * noise(p * 7 + o, seed + 3)) * 13.0], 1)
    ridge = (1 - np.abs(noise(wrap, seed + 5))) ** 3 - 0.28
    near = lambda x, w: np.exp(-(x / w) ** 2)
    limbs = seg > 0
    joint = np.maximum(near(s_, 0.10), near(length - s_, 0.12)) * limbs
    waist = near(p[:, 2] - 1.03, 0.07) * (seg == 0)
    d += ridge * (0.0055 + 0.0130 * np.maximum(joint, 0.8 * waist))
    pull = np.stack([(p[:, 0] + 0.55 * p[:, 2]) * 9.0 + o, p[:, 1] * 3.0, (p[:, 2] - 0.55 * p[:, 0]) * 2.4], 1)
    d += 0.0050 * ((1 - np.abs(noise(pull, seed + 11))) ** 4 - 0.18) * (seg == 0) * smooth(p[:, 2], 1.02, 1.12) * (1 - smooth(p[:, 2], 1.44, 1.52))
    a = np.arctan2(p[:, 1], p[:, 0])
    roll = near(p[:, 2] - 1.545, 0.04) * (np.hypot(p[:, 0], p[:, 1]) > 0.10)
    d += 0.0038 * np.sin(a * 17) * roll                                    # the padded collar is quilted
    return me, bent(p + q * d[:, None], lean)


def boot(q, s, M, name):
    """A heavy boot with a thick flat sole, turned and lifted at the heel."""
    rows = [(0, .062, .058, .046, .050), (0, .010, .064, .049, .058), (0, -.075, .052, .053, .046), (0, -.140, .044, .055, .040), (0, -.190, .040, .046, .034)]
    v, f = limb(rows, 26, 5, ref=(0, 0, 1))
    v[:, 2] = np.clip(v[:, 2], 0.004, None)
    sole, g = limb([(0, .078, .014, .046, .013), (0, .0, .014, .045, .013), (0, -.10, .014, .057, .013), (0, -.205, .014, .050, .013)], 20, 5, ref=(0, 0, 1))
    sole[:, 2] = np.clip(sole[:, 2], 0.0, 0.026)
    h, o = math.radians(q["heel"]), math.radians(q["out"]) * s
    toe = np.array((0, -.150, 0.0))
    def place(p):
        p = p - toe
        p = np.stack([p[:, 0], p[:, 1] * math.cos(h) - p[:, 2] * math.sin(h), p[:, 1] * math.sin(h) + p[:, 2] * math.cos(h)], 1) + toe      # (the heel is at +Y)
        p = np.stack([p[:, 0] * math.cos(o) - p[:, 1] * math.sin(o), p[:, 0] * math.sin(o) + p[:, 1] * math.cos(o), p[:, 2]], 1)
        return p
    an, kn = np.array(q["ankle"], float), np.array(q["knee"], float)
    base = np.array((an[0], an[1], 0.0))
    heel = place(np.array([[0, .015, .085]]))[0]
    shift = np.array((an[0] - heel[0], an[1] - heel[1], 0.0))
    foot, sl = place(v) + shift, place(sole) + shift
    low = min(foot[:, 2].min(), sl[:, 2].min())
    foot[:, 2] -= low
    sl[:, 2] -= low
    a2 = np.array((an[0], an[1], heel[2] - low))
    up = unit(kn - a2)
    shaft = limb([(*(a2 - up * .01), .054, .058), (*(a2 + up * .07), .060, .066), (*(a2 + up * .16), .071, .078), (*(a2 + up * .22), .078, .086), (*(a2 + up * .235), .080, .088)], 26, 4)
    me, p, n = skin([(foot, f), shaft], 0.0070, 5)
    t = (p - a2) @ up
    p = p + n * (0.0030 * ((1 - np.abs(noise(np.stack([p[:, 0] * 9, p[:, 1] * 9, t * 32 + s], 1), 3))) ** 3 - 0.25) * smooth(t, -.02, .04))[:, None]
    out = [hang(me, p, f"{name}_boot{s}", M["leather_dark"])]
    out.append(mesh(f"{name}_sole{s}", sl, g, M["rubber"]))
    for k in (.055, .125, .195):                                            # straps with their buckles
        c = a2 + up * k
        r = np.interp(k, (-.01, .07, .16, .235), (.056, .062, .074, .083))
        out.append(mesh(f"{name}_bstrap{s}{k}", *band(c, up, r + .003, r * 1.09 + .003, .017), M["leather"]))
    return out


def band(c, up, a, b, wide, thick=0.004, segs=40):
    """A closed strap round a limb at c."""
    up = unit(up)
    x = unit(np.cross((0, -1, 0), up))
    y = np.cross(up, x)
    w = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    v = []
    for u, k in ((-wide / 2, 0), (wide / 2, 0), (wide / 2, thick), (-wide / 2, thick)):
        v += [c + up * u + x * (a + k) * math.cos(t) + y * (b + k) * math.sin(t) for t in w]
    f = [(r * segs + i, ((r + 1) % 4) * segs + i, ((r + 1) % 4) * segs + (i + 1) % segs, r * segs + (i + 1) % segs) for r in range(4) for i in range(segs)]
    return v, f


def glove(q, s, M, name, lean, curl=1.0, seed=1):
    """A thick work glove with its cuff over the sleeve; fingers bent as they hang."""
    d, el, wr = unit(q["hand"]), np.array(q["elbow"], float), np.array(q["wrist"], float)
    n = np.asarray(q["palm"], float)
    n = unit(n - d * (n @ d))
    x = np.cross(d, n) * 1.0
    at = lambda a, b, c: wr + x * a + n * b + d * c                       # across the hand, toward the palm, along the fingers
    thumb = -1 if (np.cross(d, n) @ np.array((0, -1, 0))) < 0 else 1       # the thumb looks forward (or inward on a table)
    if abs(n[2]) > 0.6:
        thumb = 1 if (x @ np.array((-s, 0, 0))) > 0 else -1
    parts = []
    parts.append(limb([(*at(0, 0, -.020), .032, .027), (*at(0, .002, .02), .038, .025), (*at(0, .004, .06), .044, .021), (*at(0, .006, .092), .043, .018)], 22, 4, ref=n))
    for k, u in enumerate((-.033, -.011, .011, .032)):
        L = (.074, .084, .080, .062)[k] if thumb < 0 else (.062, .080, .084, .074)[k]
        j = 0.30 * curl + 0.07 * k
        a = np.array((u, .006, .088))
        b = a + np.array((u * .08, math.sin(j) * L * .52, math.cos(j) * L * .52))
        c = b + np.array((0, math.sin(j * 2.3) * L * .48, math.cos(j * 2.3) * L * .48))
        parts.append(limb([(*at(*a), .0125, .0125), (*at(*b), .0118, .0118), (*at(*c), .0105, .0105)], 12, 4, ref=n))
    parts.append(limb([(*at(thumb * .026, .006, .012), .0165, .0165), (*at(thumb * .050, .018, .045), .0140, .0140), (*at(thumb * .056, .026, .082), .0118, .0118)], 12, 4, ref=n))
    back = unit(el - wr)
    parts.append(limb([(*(wr + back * .012), .036, .036), (*(wr + back * .05), .050, .051), (*(wr + back * .115), .062, .064), (*(wr + back * .128), .063, .065)], 24, 4))
    me, p, nn = skin(parts, 0.0050, 4)
    p = p + nn * (0.0022 * ((1 - np.abs(noise(p * 34 + seed, 4))) ** 3 - 0.25))[:, None]
    out = [hang(me, bent(p, lean), f"{name}_glove{s}", M["leather_dark"])]
    v, f = band(wr + back * .040, back, .050, .051, .016)
    out.append(mesh(f"{name}_gstrap{s}", bent(np.array(v), lean), f, M["leather"]))
    return out


def ribbon(name, pts, wide, mat, lean, thick=0.0045):
    """A flat strap along points on the body, its width lying on the surface; pts: (x, y, z, nx, ny, nz)"""
    p = np.asarray(pts, float)
    c, n = p[:, :3], p[:, 3:6]
    t = np.gradient(c, axis=0)
    w = np.cross(t, n)
    w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-9
    n = np.cross(w, t)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    n *= np.sign((n * p[:, 3:6]).sum(1))[:, None]
    v = np.vstack([c - w * wide / 2, c + w * wide / 2, c + w * wide / 2 + n * thick, c - w * wide / 2 + n * thick])
    m = len(c)
    f = [(r * m + i, r * m + i + 1, ((r + 1) % 4) * m + i + 1, ((r + 1) % 4) * m + i) for r in range(4) for i in range(m - 1)]
    ob = mesh(name, bent(v, lean), f, mat)
    ob.data.shade_flat()
    return ob


def head(M, name, group, lean, tilt, high=0.0, seen=1.1, thrown=14.0, watt=26.0, bars=8, spine=True):
    """The lamp: a brass foot on the collar, fluted glass in a cage, a vented cap, a dark spine at the back; inside it the filament."""
    objs = []
    def put_(ob):
        objs.append(ob)
        return ob
    foot = [(.086, NECK + .010), (.128, NECK + .012), (.136, NECK + .020), (.136, NECK + .038), (.118, NECK + .050), (.116, NECK + .066), (.128, NECK + .072), (.130, NECK + .082), (.112, NECK + .086), (.080, NECK + .086)]
    put_(lathe("foot", foot, M["brass"], 96))
    z0, z1 = NECK + .084, NECK + .345
    glass = [(.117, z0)] + [(.117 + .010 * math.sin(math.pi * i / 14), z0 + (z1 - z0) * i / 14) for i in range(1, 14)] + [(.117, z1)]
    put_(lathe("glass", glass, M["glass"], 160))
    put_(lathe("frost", [(.070, z0 + .012), (.074, z0 + .03), (.074, z1 - .03), (.070, z1 - .012)], M["frost"], 72))
    cap = [(.100, z1 - .004), (.136, z1 - .002), (.139, z1 + .008), (.139, z1 + .020), (.124, z1 + .030), (.108, z1 + .034), (.104, z1 + .050), (.108, z1 + .056), (.108, z1 + .064), (.086, z1 + .076), (.045, z1 + .086), (.0005, z1 + .089)]
    put_(lathe("cap", cap, M["brass"], 96))
    for k in range(bars):
        a = math.radians(360 * k / bars + 180 / bars)
        put_(tube("bar", [(r * math.cos(a), r * math.sin(a), z) for r, z in ((.124, z0 - .004), (.137, z0 + .020), (.140, (z0 + z1) / 2), (.137, z1 - .018), (.128, z1 + .004))], .0052, M["brass"]))
    for z in (z0 + (z1 - z0) * .30, z0 + (z1 - z0) * .70):
        v, f = torus(.1405, .0042, z, 72, 8)
        put_(mesh("hoop", v, f, M["brass"]))
    if spine:                                                               # the back of the head: a plate, so that it has a side it looks to
        a = np.radians(np.linspace(90 - 27, 90 + 27, 15))
        v = [(r * math.cos(t), r * math.sin(t), z) for r, z in ((.147, z0 - .01), (.149, z0 + .03), (.149, z1 - .03), (.147, z1 + .01)) for t in a]
        put_(mesh("spine", v, [(r * 15 + i, r * 15 + i + 1, (r + 1) * 15 + i + 1, (r + 1) * 15 + i) for r in range(3) for i in range(14)], M["dark_steel"]))
    fil = []
    for u in (-.017, .017):                                                 # two upright coils on their posts
        fil.append(put_(tube("filament", [(u + .0055 * math.cos(6.283 * 11 * t), .0055 * math.sin(6.283 * 11 * t), LAMP_Z - .050 + .100 * t) for t in np.linspace(0, 1, 132)], .0019, M["core"], 8)))
        put_(tube("post", [(u * 1.9, 0, z0), (u * 1.9, 0, LAMP_Z + .045), (u, 0, LAMP_Z + .052)], .0022, M["dark_steel"], 8))
    ll.group(group, objs[2], *fil)
    d = bpy.data.lights.new(f"{name}_light", "POINT")
    d.energy, d.shadow_soft_size = watt, 0.028
    lamp_ = bpy.data.objects.new(d.name, d)
    bpy.context.scene.collection.objects.link(lamp_)
    lamp_.location = (0, 0, LAMP_Z)
    lamp_.visible_camera = lamp_.visible_glossy = False
    ll.group(group, lamp_)
    pivot = bpy.data.objects.new(f"{name}_head", None)
    bpy.context.scene.collection.objects.link(pivot)
    y = -(NECK - 0.93) * math.tan(math.radians(lean))
    pivot.location = (0, y, NECK)
    for o in objs + [lamp_]:
        o.parent = pivot
        o.matrix_parent_inverse.identity()
        o.location = Vector(o.location) - Vector((0, 0, NECK))
    pivot.rotation_euler = (math.radians(lean * 0.6 + tilt[0]), math.radians(tilt[1]), 0)
    return pivot, lamp_


def gear(M, name, lean, seed):
    """Harness, belt with its pouches, the box on the chest, the air case on the back with two hoses to the collar."""
    out = []
    zf = np.linspace(1.00, 1.475, 18)
    for s in (-1, 1):
        def surf(z, side, x):
            y = torso_front(x, z, side, 0.010)
            a, b = np.interp(z, TORSO[:, 0], TORSO[:, 1]), np.interp(z, TORSO[:, 0], TORSO[:, 2])
            n = unit((x / a ** 2, y / b ** 2, 0.25 if z > 1.38 else 0.0))
            return (x, y, z, *n)
        xs = lambda z: s * np.interp(z, (1.0, 1.25, 1.475), (.075, .105, .118))
        front_ = [surf(z, -1, xs(z)) for z in zf]
        over = [(s * .119, -.075, 1.520, 0, -.5, .9), (s * .120, .0, 1.533, 0, 0, 1), (s * .119, .075, 1.520, 0, .5, .9)]
        back_ = [surf(z, 1, xs(z)) for z in zf[::-1]]
        out.append(ribbon(f"{name}_strap{s}", front_ + over + back_, .040, M["leather"], lean))
        out.append(sk.box(f"{name}_buckle{s}", (.050, .010, .034), tuple(bent(np.array((xs(1.20), torso_front(xs(1.20), 1.20, -1, .018), 1.20)), lean)), M["brass"], bevel=.004))
    v, f = band(np.array((0, 0, 1.005)), (0, 0, 1), .186, .147, .055, .007, 64)
    out.append(mesh(f"{name}_belt", bent(np.array(v), lean), f, M["leather"]))
    for x, z, w, h, t in ((.150, .965, .085, .125, 62), (-.155, .970, .075, .115, -64), (-.085, .975, .070, .095, -28)):
        a, b = .186, .147
        ang = math.radians(t)
        c = np.array((a * math.sin(ang), -b * math.cos(ang), z)) + np.array((math.sin(ang), -math.cos(ang), 0)) * .034
        out.append(sk.box(f"{name}_pouch{t}", (w, .052, h), tuple(bent(c, lean)), M["leather_dark"], bevel=.012, rot=(0, 0, ang)))
        out.append(sk.box(f"{name}_flap{t}", (w + .008, .058, .040), tuple(bent(c + np.array((0, 0, h / 2 - .014)), lean)), M["leather"], bevel=.010, rot=(0, 0, ang)))
    c = np.array((0.0, torso_front(0, 1.305, -1, .030), 1.305))
    r = (math.radians(lean), 0, 0)
    out.append(sk.box(f"{name}_chest", (.150, .055, .112), tuple(bent(c, lean)), M["box"], bevel=.010, rot=r))
    for x, z, q in ((-.040, .018, .017), (.004, .020, .012), (.044, .012, .014)):
        p = bent(c + np.array((x, -.032, z)), lean)
        out.append(sk.cyl(f"{name}_dial{x}", q, .012, tuple(p), M["brass"], rot=(math.pi / 2, 0, 0), verts=24))
    # the back
    b = np.array((0.0, torso_front(0, 1.25, 1, .078), 1.245))
    out.append(sk.box(f"{name}_case", (.300, .130, .440), tuple(bent(b, lean)), M["box"], bevel=.028, rot=r))
    out.append(sk.box(f"{name}_lid", (.250, .020, .300), tuple(bent(b + np.array((0, .068, .02)), lean)), M["dark_steel"], bevel=.010, rot=r))
    for s in (-1, 1):
        for z0, z1, q, m in ((1.045, 1.400, .043, "box"), (1.400, 1.430, .034, "brass"), (1.430, 1.462, .016, "brass")):
            p0, p1 = bent(np.array((s * .172, b[1] - .010, z0)), lean), bent(np.array((s * .172, b[1] - .010, z1)), lean)
            out.append(tube(f"{name}_tank{s}{z0}", [tuple(p0), tuple(p1)], q, M[m], 40))
        k = [(s * .172, b[1] - .010, 1.455), (s * .176, b[1] + .005, 1.520), (s * .150, b[1] - .020, 1.580), (s * .128, .060, 1.592), (s * .112, .030, 1.590)]
        out.append(tube(f"{name}_hose{s}", [tuple(bent(np.array(q[:3]), lean)) for q in spline(k, 8)], .0125, M["hose"], 16))
        for z in (1.12, 1.33):
            v, f = band(np.array((s * .172, b[1] - .010, z)), (0, 0, 1), .044, .044, .020, .003, 32)
            out.append(mesh(f"{name}_clamp{s}{z}", bent(np.array(v), lean), f, M["brass"]))
    out.append(tube(f"{name}_grip", [tuple(bent(b + np.array(q), lean)) for q in ((-.06, .0, .215), (-.055, .0, .250), (.055, .0, .250), (.06, .0, .215))], .008, M["dark_steel"], 12))
    return out


def figure(M, name, at, look, pose="stand", seed=1, lean=4.0, tilt=(0, 0), group=None, voxel=0.010, suit="canvas", light=1.0, scale=1.0, **lampkw):
    """One of the crew at `at`, turned to `look`. Its light is the light group `group` (default: l_<name>). -> dict(root, lamp, all)"""
    group = group or f"l_{name}"
    before = set(bpy.data.objects)
    me, p = cloth(pose, seed, lean, voxel)
    hang(me, p, f"{name}_suit", M[suit])
    for s, q in zip((1, -1), POSES[pose]):
        boot(q, s, M, name)
        glove(q, s, M, name, lean, seed=seed)
    gear(M, name, lean, seed)
    _, lamp_ = head(M, name, group, lean, tilt, watt=26.0 * light, **lampkw)
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.parent is None and o is not root:
            o.parent = root
    root.location = (at[0], at[1], 0.0)
    root.rotation_euler.z = math.atan2(look[1] - at[1], look[0] - at[0]) + math.pi / 2
    root.scale = (scale,) * 3
    return dict(root=root, lamp=lamp_, all=new)


# ---------------------------------------------------------------- the freighter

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


def plot_table(M, size=(2.70, 1.15), top=0.93, at=(0.0, 0.0)):
    """The long steel table: a raised rim, a dark chart glass sunk into it, legs with their stays; on it a few things of the trade."""
    x, y = at
    w, d = size
    sk.box("table_top", (w, d, 0.045), (x, y, top - 0.0225), M["table"], bevel=0.012)
    for s in (-1, 1):
        sk.box(f"rim_y{s}", (w, 0.035, 0.030), (x, y + s * (d / 2 - 0.017), top + 0.013), M["table"], bevel=0.008)
        sk.box(f"rim_x{s}", (0.035, d - 0.07, 0.030), (x + s * (w / 2 - 0.017), y, top + 0.013), M["table"], bevel=0.008)
        for t in (-1, 1):
            sk.box(f"leg{s}{t}", (0.085, 0.085, top - 0.045), (x + s * (w / 2 - 0.16), y + t * (d / 2 - 0.14), (top - 0.045) / 2), M["rib"], bevel=0.010)
        sk.box(f"stay{s}", (0.05, d - 0.30, 0.05), (x + s * (w / 2 - 0.16), y, 0.24), M["rib"], bevel=0.008)
    sk.box("apron", (w - 0.24, d - 0.20, 0.10), (x, y, top - 0.095), M["rib"], bevel=0.008)
    sk.box("chart_glass", (w - 0.42, d - 0.34, 0.006), (x, y, top + 0.002), M["pane"], bevel=0.002)
    sk.cyl("mug", 0.042, 0.095, (x - 0.82, y + 0.30, top + 0.048), M["steel"], verts=40)
    sk.box("case", (0.34, 0.20, 0.11), (x + 0.92, y + 0.26, top + 0.055), M["box"], bevel=0.012, rot=(0, 0, 0.35))
    coil = [((0.12 - 0.006 * t) * math.cos(6.283 * t), (0.12 - 0.006 * t) * math.sin(6.283 * t), 0.012 + 0.006 * t) for t in np.linspace(0, 5, 160)]
    tube("coil", [(x + 0.30 + a, y - 0.26 + b, top + c) for a, b, c in coil], 0.0085, M["hose"])
