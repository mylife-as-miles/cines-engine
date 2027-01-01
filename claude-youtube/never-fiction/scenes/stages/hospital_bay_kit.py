"""Geometry and shader helpers shared by the four places of his world (hospital_bay, lockers, student_room, pavement).

Real sizes in metres, Z up, floor at z = 0. Everything is made here in Python: no downloaded models, no scans.

    mesh / grid / rbox / span / tube / lathe / prism / sweep / text     solids, all with bevelled or rounded edges
    Mat("name", ...)                                                    a small writer for Cycles node trees
    cache(name, fn, *key)                                               keeps slow results (cloth) beside the renders
"""
import hashlib
import inspect
import math
import os

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import setkit as sk  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "out", "stages")
M = {}                                             # materials by name, for every stage of this family


# ---------------------------------------------------------------- objects
def coll():
    return bpy.context.scene.collection


def add(ob, parent=None, loc=None, rot=None):
    if ob.name not in coll().objects:
        coll().objects.link(ob)
    if parent is not None:
        ob.parent = parent
    if loc is not None:
        ob.location = loc
    if rot is not None:
        ob.rotation_euler = rot
    return ob


def holder(name, loc=(0, 0, 0), rz=0.0, parent=None):
    h = bpy.data.objects.new(name, None)
    return add(h, parent, loc, (0, 0, math.radians(rz)))


def spot(name, loc, faces):
    """A marked place for a person: an empty at the height of the seat or the floor. Its -Y looks the way they face, so a figure
    that looks along -Y (every figure of the cast does) takes the empty's location and rotation as they are. faces: (x, y)."""
    o = add(bpy.data.objects.new(name, None), None, loc)
    o.rotation_euler.z = math.atan2(faces[0], -faces[1])
    o.empty_display_type, o.empty_display_size = "ARROWS", 0.30
    return o


def only(tag, *roots):
    """Things that are there for some cameras only: a camera names them in `show` (see hands() in the stages)."""
    for r in roots:
        for o in [r, *r.children_recursive]:
            o["only"] = tag
    return roots


PEOPLE = {}                                                                         # who stands in the set: {name: cast_link.Person}


def person(who, pose, at, cameras, tag=None):
    """Somebody of the cast on a marked place (scenes/cast_link.py), loaded only when a camera of this run has the tag (their name) in
    its `show`. None while they are not made yet; a final of such a camera is refused then."""
    import sys
    tag, a = tag or who, sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    run = a[1].split(",") if len(a) > 1 and a[1] != "all" else list(cameras)
    see = [n for n in run if n in cameras and tag in cameras[n].get("show", ())]
    if not see:
        return None
    sys.path.insert(0, os.path.join(HERE, ".."))
    import cast_link
    if pose not in cast_link.poses().get(who, []):
        if len(a) > 2 and os.path.basename(a[2]).startswith("final"):
            raise SystemExit(f"{see}: {who} ({pose}) is not made yet, so no final of this camera")
        print(f"PERSON {who} ({pose}) is not made yet: {see} without them", flush=True)
        return None
    if os.path.exists(os.path.join(cast_link.OUT, f"{who}-{pose}-folds.blend")):       # the same pose with real folds in the cloth
        pose += "-folds"
    p = PEOPLE[who] = cast_link.place(who, pose, at=at)
    for o in p.objects:
        if not o.get("never_rendered"):
            o["only"] = tag
    print(f"PERSON {who} ({pose}) at {at}: " + ", ".join(f"{n} {p.behind(cameras[n]['loc']):.0f} degrees from their front" for n in see), flush=True)
    return p


def mesh(name, V, F, m=None, smooth=35.0, uv=None, idx=None, parent=None, loc=None, rot=None, attrs=None):
    """V (n, 3); F an (k, 3|4) int array or a list of tuples; uv per vertex; smooth: sharp edges over this angle, None flat."""
    V = np.asarray(V, np.float32).reshape(-1, 3)
    me = bpy.data.meshes.new(name)
    if isinstance(F, np.ndarray) and F.ndim == 2:
        n, k = F.shape
        me.vertices.add(len(V))
        me.vertices.foreach_set("co", V.ravel())
        me.loops.add(n * k)
        me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
        me.polygons.add(n)
        me.polygons.foreach_set("loop_start", np.arange(0, n * k, k, dtype=np.int32))
        me.update(calc_edges=True)
        loops = F.ravel()
    else:
        me.from_pydata(V.tolist(), [], [tuple(int(i) for i in f) for f in F])
        me.update()
        loops = np.array([i for f in F for i in f])
    if uv is not None:
        lay = me.uv_layers.new(name="UVMap")
        lay.data.foreach_set("uv", np.asarray(uv, np.float32).reshape(-1, 2)[loops].ravel())
    for m_ in (m if isinstance(m, (list, tuple)) else [m]):
        if m_ is not None:
            me.materials.append(m_)
    if idx is not None:
        me.polygons.foreach_set("material_index", np.asarray(idx, np.int32))
    for k_, a in (attrs or {}).items():
        a = np.asarray(a, np.float32)
        if a.ndim == 1:
            me.attributes.new(k_, "FLOAT", "POINT").data.foreach_set("value", a)
        else:
            me.attributes.new(k_, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", a.ravel())
    if smooth is not None:
        me.shade_smooth()
        if smooth < 179:
            me.set_sharp_from_angle(angle=math.radians(smooth))
    return add(bpy.data.objects.new(name, me), parent, loc, rot)


def dup(ob, parent=None, loc=None, rot=None, name=None):
    """The same mesh once more (modifiers copied)."""
    o = ob.copy()
    o.name = name or ob.name
    o.parent = None
    coll().objects.link(o)
    return add(o, parent, loc, rot)


def quads(h, w, wrap_u=False, wrap_v=False):
    """Faces of an (h rows, w columns) grid of points, row-major."""
    r, c = np.meshgrid(np.arange(h - (not wrap_v)), np.arange(w - (not wrap_u)), indexing="ij")
    r, c = r.ravel(), c.ravel()
    r1, c1 = (r + 1) % h, (c + 1) % w
    return np.stack([r * w + c, r * w + c1, r1 * w + c1, r1 * w + c], 1)


def grid(name, P, m, uv=None, thick=0.0, smooth=179.0, parent=None, offset=0.0, rim=True, attrs=None, sub=0):
    """A sheet from an (h, w, 3) array of points."""
    h, w, _ = P.shape
    if uv is None:
        u, v = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h))
        uv = np.stack([u, v], -1)
    ob = mesh(name, P.reshape(-1, 3), quads(h, w), m, smooth=smooth, uv=uv.reshape(-1, 2), parent=parent, attrs=attrs)
    if sub:
        ob.modifiers.new("sub", "SUBSURF").levels = sub
        ob.modifiers["sub"].render_levels = sub
    if thick:
        s = ob.modifiers.new("thick", "SOLIDIFY")
        s.thickness, s.offset, s.use_rim = thick, offset, rim
    return ob


def bevel(ob, r, seg=3, angle=30.0, weighted=True):
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = r, seg, "ANGLE", math.radians(angle)
    bv.harden_normals = False
    if weighted:
        ob.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    return ob


def rbox(name, size, loc, m, r=0.003, seg=3, rot=(0, 0, 0), parent=None):
    """A box with rounded edges, its middle at loc."""
    x, y, z = (s / 2 for s in size)
    V = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = mesh(name, V, F, m, smooth=60.0, parent=parent, loc=loc, rot=rot)
    if r:
        bevel(ob, min(r, 0.49 * min(size)), seg)
    return ob


def span(name, x, y, z, m, r=0.0, seg=3, parent=None):
    """A box from ranges (x0, x1), (y0, y1), (z0, z1)."""
    return rbox(name, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2), m, r, seg, parent=parent)


def round_rect(w, h, r, n=6):
    """Outline of a rounded rectangle about the origin, counter-clockwise."""
    P = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            P.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return P


def prism(name, outline, h, m, r=0.0, seg=3, parent=None, loc=None, rot=None, smooth=40.0, angle=40.0):
    """A flat outline in XY pushed up to z = h."""
    n = len(outline)
    V = [(x, y, 0.0) for x, y in outline] + [(x, y, h) for x, y in outline]
    F = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    ob = mesh(name, V, F, m, smooth=smooth, parent=parent, loc=loc, rot=rot)
    if r:
        bevel(ob, r, seg, angle)
    return ob


def loft(name, rings, m, parent=None, loc=None, rot=None, caps=True, smooth=40.0, uv=False):
    """Closed rings of equal length (k, n, 3) joined in order."""
    R = np.asarray(rings, np.float32)
    k, n, _ = R.shape
    F = [tuple(f) for f in quads(k, n, wrap_u=True)]
    V = R.reshape(-1, 3)
    if caps:
        F += [tuple(reversed(range(n))), tuple(range((k - 1) * n, k * n))]
    return mesh(name, V, F, m, smooth=smooth, parent=parent, loc=loc, rot=rot)


def lathe(name, prof, m, seg=64, parent=None, loc=None, rot=None, smooth=35.0, arc=None):
    """Spin a profile [(r, z)] about Z. Points on the axis (r = 0) close the shape."""
    prof = [(max(r, 0.0), z) for r, z in prof]
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False) if arc is None else np.linspace(arc[0], arc[1], seg)
    V, rows = [], []
    for r, z in prof:
        if r < 1e-7:
            rows.append([len(V)] * seg)
            V.append((0, 0, z))
        else:
            rows.append(list(range(len(V), len(V) + seg)))
            V.extend((r * c, r * s, z) for c, s in zip(np.cos(a), np.sin(a)))
    F = []
    for A, B in zip(rows, rows[1:]):
        for i in range(seg if arc is None else seg - 1):
            j = (i + 1) % seg
            q = []
            for v in (A[i], A[j], B[j], B[i]):
                if v not in q:
                    q.append(v)
            if len(q) > 2:
                F.append(tuple(q))
    return mesh(name, V, F, m, smooth=smooth, parent=parent, loc=loc, rot=rot)


def fillet(P, r, n=7):
    """A polyline with its corners rounded to radius r (a number or one per inner point)."""
    P = [Vector(p) for p in P]
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        ri = r[i - 1] if isinstance(r, (list, tuple)) else r
        u, v = (a - b), (c - b)
        lu, lv = u.length, v.length
        u, v = u / lu, v / lv
        ang = u.angle(v)
        if ang > math.pi - 1e-3 or ri <= 0:
            out.append(b)
            continue
        d = min(ri / math.tan(ang / 2), 0.49 * lu, 0.49 * lv)
        rr = d * math.tan(ang / 2)
        p, q = b + u * d, b + v * d
        cen = b + (u + v).normalized() * (rr / math.sin(ang / 2))
        s, e = p - cen, q - cen
        tot = s.angle(e)
        ax = s.cross(e).normalized()
        for k in range(n + 1):
            out.append(cen + (Matrix.Rotation(tot * k / n, 3, ax) @ s))
    out.append(P[-1])
    return out


def frames(P, closed=False, up=(0, 0, 1)):
    """Tangent, side and up at every point, turned as little as possible along the way."""
    P = [Vector(p) for p in P]
    n = len(P)
    T = []
    for i in range(n):
        a, b = (P[(i - 1) % n], P[(i + 1) % n]) if closed else (P[max(i - 1, 0)], P[min(i + 1, n - 1)])
        T.append((b - a).normalized())
    u = Vector(up)
    if abs(u.dot(T[0])) > 0.95:
        u = Vector((1, 0, 0)) if abs(T[0].x) < 0.9 else Vector((0, 1, 0))
    s = T[0].cross(u).normalized()
    S, U = [], []
    for i in range(n):
        if i:
            q = T[i - 1].rotation_difference(T[i])
            s = (q @ s)
            s = (s - T[i] * s.dot(T[i])).normalized()
        S.append(s.copy())
        U.append(s.cross(T[i]).normalized())
    return T, S, U


def tube(name, P, r, m, bend=0.0, seg=14, closed=False, parent=None, caps=True, n=7, smooth=60.0, loc=None, rot=None):
    """A round bar along a polyline; r a number or one radius per point of P (between them it changes evenly)."""
    Q = [Vector(p) for p in P]
    P = fillet(P, bend, n) if bend else Q
    R = list(r) if isinstance(r, (list, tuple, np.ndarray)) else [r] * len(P)
    if len(R) != len(P):
        far = lambda A: np.concatenate([[0.0], np.cumsum([(b - a).length for a, b in zip(A, A[1:])])])
        a, b = far(Q), far(P)
        R = [float(v) for v in np.interp(b / b[-1], a / a[-1], R)]
    T, S, U = frames(P, closed)
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V = []
    for p, s, u, rr in zip(P, S, U, R):
        V.extend(p + s * (rr * math.cos(t)) + u * (rr * math.sin(t)) for t in a)
    k = len(P)
    F = [tuple(f) for f in quads(k, seg, wrap_u=True, wrap_v=closed)]
    if caps and not closed:
        F += [tuple(reversed(range(seg))), tuple(range((k - 1) * seg, k * seg))]
    return mesh(name, [tuple(v) for v in V], F, m, smooth=smooth, parent=parent, loc=loc, rot=rot)


def sweep(name, path, section, m, closed=False, parent=None, smooth=35.0, flip=False):
    """A moulding: the closed section [(d, z)] (d to the right of the way along `path`, in plan) carried along a polyline
    [(x, y)] with mitred corners."""
    P = [Vector((x, y)) for x, y in path]
    n = len(P)
    rows = []
    for i in range(n):
        a = P[(i - 1) % n] if (i or closed) else None
        b = P[(i + 1) % n] if (i < n - 1 or closed) else None
        d1 = (P[i] - a).normalized() if a is not None else None
        d2 = (b - P[i]).normalized() if b is not None else None
        d1, d2 = d1 or d2, d2 or d1
        n1, n2 = Vector((d1.y, -d1.x)), Vector((d2.y, -d2.x))
        mid = (n1 + n2)
        mid = mid / max(mid.dot(n1), 1e-6) if mid.length > 1e-6 else n1
        if flip:
            mid = -mid
        rows.append([(P[i].x + mid.x * d, P[i].y + mid.y * d, z) for d, z in section])
    k = len(section)
    F = [tuple(f) for f in quads(n, k, wrap_u=True, wrap_v=closed)]
    if not closed:
        F += [tuple(reversed(range(k))), tuple(range((n - 1) * k, n * k))]
    ob = mesh(name, [p for r in rows for p in r], F, m, smooth=smooth, parent=parent)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.shade_smooth()
    ob.data.set_sharp_from_angle(angle=math.radians(smooth))
    return ob


_FONTS = {}


def text(name, s, size, m, font="/usr/share/fonts/opentype/inter/Inter-Medium.otf", parent=None, loc=None, rot=None, depth=0.0):
    """Letters as a mesh, centred. Only for a clock's numerals: nothing else in these places can be read."""
    cu = bpy.data.curves.new(name, "FONT")
    if font not in _FONTS or _FONTS[font].name not in bpy.data.fonts:
        _FONTS[font] = bpy.data.fonts.load(font)
    cu.font, cu.body, cu.size = _FONTS[font], s, size
    cu.align_x, cu.align_y, cu.extrude, cu.resolution_u = "CENTER", "CENTER", depth, 12
    ob = add(bpy.data.objects.new(name, cu), parent, loc, rot)
    cu.materials.append(m)
    return ob


def union_sharp(ob, cutter, op="DIFFERENCE"):
    md = ob.modifiers.new("cut", "BOOLEAN")
    md.operation, md.object, md.solver = op, cutter, "EXACT"
    cutter.hide_render = True
    cutter.hide_viewport = True
    return ob


def light(name, kind, loc, energy, rgb, size=None, aim=None, spread=180, radius=0.05, parent=None, seen=False, rot=None, cone=None, blend=0.5):
    """kind AREA (size (w, h)), POINT, SPOT. Not seen by the camera or in mirrors unless `seen`."""
    li = bpy.data.lights.new(name, kind)
    li.energy, li.color = energy, rgb
    if kind == "AREA":
        li.shape, li.size, li.size_y, li.spread = "RECTANGLE", size[0], size[1], math.radians(spread)
    else:
        li.shadow_soft_size = radius
    if kind == "SPOT":
        li.spot_size, li.spot_blend = math.radians(cone), blend
    o = add(bpy.data.objects.new(name, li), parent, loc, rot)
    if aim is not None:
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y")
    o.visible_camera = seen
    o.visible_glossy = seen
    return o


# ---------------------------------------------------------------- noise and easing on arrays
def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Noise:
    """Smooth value noise on a repeating lattice, for shaping meshes (numpy)."""
    def __init__(self, seed=0, n=256):
        self.n = n
        self.g = np.random.RandomState(seed).uniform(-1, 1, (n, n))

    def __call__(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
        u, v = x - xi, y - yi
        u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10)
        n, g = self.n, self.g
        a, b, c, d = g[xi % n, yi % n], g[(xi + 1) % n, yi % n], g[xi % n, (yi + 1) % n], g[(xi + 1) % n, (yi + 1) % n]
        return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v

    def fbm(self, x, y, octaves=4, rough=0.5):
        s, a, t = 0.0, 1.0, 0.0
        for k in range(octaves):
            s = s + a * self(np.asarray(x) * 2 ** k + 17.3 * k, np.asarray(y) * 2 ** k - 9.1 * k)
            t += a
            a *= rough
        return s / t


def cache(stage, name, fn, *args):
    """fn(*args) -> dict of arrays, kept in out/stages/<stage>/cache until its own code or arguments change."""
    src = inspect.getsource(fn) + repr(args)
    key = hashlib.sha1(src.encode()).hexdigest()[:12]
    d = os.path.join(OUT, stage, "cache")
    p = os.path.join(d, f"{name}_{key}.npz")
    if os.path.exists(p):
        with np.load(p) as z:
            return {k: z[k] for k in z.files}
    r = fn(*args)
    os.makedirs(d, exist_ok=True)
    for old in os.listdir(d):
        if old.startswith(name + "_") and len(old) == len(name) + 17:
            os.remove(os.path.join(d, old))
    np.savez_compressed(p, **r)
    return r


# ---------------------------------------------------------------- shaders
class Mat:
    """Writes one Principled material. Colours are linear RGB tuples; every method takes sockets or numbers."""
    def __init__(self, name, rgb=(0.5, 0.5, 0.5), rough=0.6, metal=0.0, spec=0.5):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.b = self.nt.nodes["Principled BSDF"]
        self.out = self.nt.nodes["Material Output"]
        self.set(base=rgb, rough=rough, metal=metal, spec=spec)
        M[name] = self.m

    NAMES = dict(base="Base Color", rough="Roughness", metal="Metallic", spec="Specular IOR Level", alpha="Alpha", coat="Coat Weight", coat_rough="Coat Roughness",
                 sheen="Sheen Weight", sheen_rough="Sheen Roughness", sheen_tint="Sheen Tint", emit="Emission Color", emit_k="Emission Strength", normal="Normal",
                 trans="Transmission Weight", ior="IOR", sss="Subsurface Weight", sss_r="Subsurface Radius", sss_scale="Subsurface Scale", aniso="Anisotropic")

    def set(self, **kw):
        for k, v in kw.items():
            self.put(self.b.inputs[self.NAMES[k]], v)
        return self

    def put(self, sock, v):
        if isinstance(v, (int, float)):
            if sock.type == "RGBA":
                sock.default_value = (v, v, v, 1)
            else:
                sock.default_value = v
        elif isinstance(v, (tuple, list)):
            sock.default_value = (*v[:3], 1) if sock.type == "RGBA" else tuple(v)
        else:
            self.nt.links.new(v, sock)

    def n(self, kind, **kw):
        n = self.nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    # numbers
    def math(self, op, a, b=0.0, c=None, clamp=False):
        n = self.n("ShaderNodeMath", operation=op)
        n.use_clamp = clamp
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        if c is not None:
            self.put(n.inputs[2], c)
        return n.outputs[0]

    def add(self, *v):
        r = v[0]
        for x in v[1:]:
            r = self.math("ADD", r, x)
        return r

    def mul(self, *v):
        r = v[0]
        for x in v[1:]:
            r = self.math("MULTIPLY", r, x)
        return r

    def sub(self, a, b): return self.math("SUBTRACT", a, b)
    def inv(self, a): return self.math("SUBTRACT", 1.0, a)
    def abs(self, a): return self.math("ABSOLUTE", a)
    def lo(self, a, b): return self.math("MINIMUM", a, b)
    def hi(self, a, b): return self.math("MAXIMUM", a, b)
    def clip(self, a, lo=0.0, hi=1.0): return self.lo(self.hi(a, lo), hi)
    def pow(self, a, b): return self.math("POWER", a, b)
    def sin(self, a): return self.math("SINE", a)
    def floor(self, a): return self.math("FLOOR", a)
    def fract(self, a): return self.math("FRACT", a)

    def mr(self, v, a, b, c, d, soft=False):
        n = self.n("ShaderNodeMapRange")
        n.clamp = True
        if soft:
            n.interpolation_type = "SMOOTHSTEP"
        for k, x in (("Value", v), ("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
            self.put(n.inputs[k], x)
        return n.outputs["Result"]

    def band(self, v, at, half, soft):
        """1 where |v - at| < half, falling to 0 over `soft`."""
        return self.mr(self.abs(self.sub(v, at)), half, half + soft, 1.0, 0.0)

    def lerp(self, f, a, b):
        return self.add(self.mul(a, self.inv(f)) if not isinstance(f, (int, float)) else self.mul(a, 1 - f), self.mul(b, f))

    # colours
    def mix(self, f, a, b, blend="MIX"):
        n = self.n("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        for name, v in (("Factor", f), ("A", a), ("B", b)):
            kind = "VALUE" if name == "Factor" else "RGBA"
            self.put([i for i in n.inputs if i.name == name and i.type == kind][0], v)
        return [o for o in n.outputs if o.type == "RGBA"][0]

    def tint(self, col, rgb): return self.mix(1.0, col, rgb, "MULTIPLY")

    def hsv(self, col, h=0.5, s=1.0, v=1.0):
        n = self.n("ShaderNodeHueSaturation")
        for k, x in (("Hue", h), ("Saturation", s), ("Value", v), ("Color", col)):
            self.put(n.inputs[k], x)
        return n.outputs[0]

    def ramp(self, v, stops, interp="LINEAR"):
        n = self.n("ShaderNodeValToRGB")
        r = n.color_ramp
        r.interpolation = interp
        while len(r.elements) < len(stops):
            r.elements.new(0.5)
        for e, (p, c) in zip(r.elements, stops):
            e.position = p
            e.color = (*c, 1) if isinstance(c, (tuple, list)) else (c, c, c, 1)
        self.put(n.inputs["Fac"], v)
        return n.outputs["Color"]

    # where
    def world(self): return self.n("ShaderNodeNewGeometry").outputs["Position"]
    def true_normal(self): return self.n("ShaderNodeNewGeometry").outputs["True Normal"]
    def obj(self): return self.n("ShaderNodeTexCoord").outputs["Object"]
    def gen(self): return self.n("ShaderNodeTexCoord").outputs["Generated"]
    def uv(self): return self.n("ShaderNodeUVMap", uv_map="UVMap").outputs["UV"]
    def rnd(self): return self.n("ShaderNodeObjectInfo").outputs["Random"]
    def pointy(self): return self.n("ShaderNodeNewGeometry").outputs["Pointiness"]
    def attr(self, name, out="Fac"): return self.n("ShaderNodeAttribute", attribute_name=name).outputs[out]

    def ao(self, dist=0.1, samples=4, inside=False):
        n = self.n("ShaderNodeAmbientOcclusion")
        n.samples, n.inside = samples, inside
        n.inputs["Distance"].default_value = dist
        return n.outputs["AO"]

    def xyz(self, v):
        n = self.n("ShaderNodeSeparateXYZ")
        self.put(n.inputs[0], v)
        return n.outputs[0], n.outputs[1], n.outputs[2]

    def comb(self, x=0.0, y=0.0, z=0.0):
        n = self.n("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            self.put(n.inputs[i], v)
        return n.outputs[0]

    def move(self, v, scale=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0)):
        n = self.n("ShaderNodeMapping")
        self.put(n.inputs["Vector"], v)
        n.inputs["Scale"].default_value, n.inputs["Location"].default_value, n.inputs["Rotation"].default_value = scale, loc, rot
        return n.outputs[0]

    def vadd(self, a, b, k=1.0):
        s = self.n("ShaderNodeVectorMath", operation="SCALE")
        self.put(s.inputs[0], b)
        self.put(s.inputs["Scale"], k)
        n = self.n("ShaderNodeVectorMath", operation="ADD")
        self.put(n.inputs[0], a)
        self.nt.links.new(s.outputs[0], n.inputs[1])
        return n.outputs[0]

    # patterns
    def noise(self, v, scale, detail=2.0, rough=0.5, map=None, at=None, color=False, warp=0.0):
        if map or at:
            v = self.move(v, map or (1, 1, 1), at or (0, 0, 0))
        n = self.n("ShaderNodeTexNoise")
        self.put(n.inputs["Vector"], v)
        for k, x in (("Scale", scale), ("Detail", detail), ("Roughness", rough), ("Distortion", warp)):
            self.put(n.inputs[k], x)
        return n.outputs["Color" if color else "Fac"]

    def vor(self, v, scale, feature="F1", out="Distance", rand=1.0):
        n = self.n("ShaderNodeTexVoronoi", feature=feature)
        self.put(n.inputs["Vector"], v)
        n.inputs["Scale"].default_value = scale
        n.inputs["Randomness"].default_value = rand
        return n.outputs[out]

    def white(self, *v):
        n = self.n("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
        self.nt.links.new(self.comb(*v), n.inputs["Vector"])
        return n.outputs["Value"]

    def image(self, img, v, color=False, extend="EXTEND"):
        n = self.n("ShaderNodeTexImage", extension=extend, interpolation="Linear")
        n.image = img
        self.put(n.inputs["Vector"], v)
        return n.outputs["Color"]

    def bump(self, h, strength=0.5, dist=0.001, normal=None, last=True):
        n = self.n("ShaderNodeBump")
        self.put(n.inputs["Strength"], strength)
        n.inputs["Distance"].default_value = dist
        self.put(n.inputs["Height"], h)
        if normal is not None:
            self.nt.links.new(normal, n.inputs["Normal"])
        if last:
            self.nt.links.new(n.outputs[0], self.b.inputs["Normal"])
        return n.outputs[0]

    # endings
    def cheap(self, rgb):
        """Only the camera and mirrors need a surface's detail: diffuse bounces meet a plain surface of its average colour."""
        src = self.out.inputs["Surface"].links[0].from_socket
        lp, mx, df = self.n("ShaderNodeLightPath"), self.n("ShaderNodeMixShader"), self.n("ShaderNodeBsdfDiffuse")
        df.inputs["Color"].default_value = (*rgb, 1)
        self.nt.links.new(self.math("MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"]), mx.inputs[0])
        self.nt.links.new(df.outputs[0], mx.inputs[1])
        self.nt.links.new(src, mx.inputs[2])
        self.nt.links.new(mx.outputs[0], self.out.inputs["Surface"])
        return self

    def surface(self, shader):
        self.nt.links.new(shader, self.out.inputs["Surface"])
        return self


def picture(name, path):
    """An image file as plain data."""
    im = bpy.data.images.load(path, check_existing=True)
    im.name = name
    im.colorspace_settings.name = "Non-Color"
    return im


def project(cam, points, res=(1920, 1080)):
    """Where points land in a camera dict's frame (pixels from the top left) without rendering: for planning."""
    loc, aim = Vector(cam["loc"]), Vector(cam["aim"])
    f = (aim - loc).normalized()
    r = f.cross(Vector((0, 0, 1))).normalized()
    u = r.cross(f)
    k = cam.get("lens", 35) / 36.0 * res[0]
    sx, sy = cam.get("shift", (0, 0))
    out = []
    for p in points:
        d = Vector(p) - loc
        z = d.dot(f)
        out.append((round(res[0] / 2 + k * d.dot(r) / z - sx * res[0], 1), round(res[1] / 2 - k * d.dot(u) / z + sy * res[0], 1), round(z, 2)))
    return out
