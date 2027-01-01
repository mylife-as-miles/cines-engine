"""Stage: the evidence table, the film's place of record. Dark old oak, one desk lamp, and the record itself laid down piece by
piece: paper with torn and cut edges, a plain watch, a phone without a maker, the judge's printed remarks. Real sizes, seen from
a hand's breadth away. No people. Nothing on it is invented: times and words are the court record's (design/FACTS.md).

THE TWO THREADS. The time of his arrest, 3.42am, is printed on a slip, and the slip is torn through the figures. One half is his,
the other belongs to the people looking for her. His lies in the moving light of a television, theirs in the light of a window.
Whenever the film comes back to the table the night is later and the halves are closer, in the white light of the lamp; at 3.42
they meet and the time can be read. The tear stays visible. STATE holds the night: one entry per return.

Cameras
  threads   the torn time, the watch, the slips laid so far (state: TABLE_STATE, default "2.40")
  record    a page of the judge's remarks, one sentence in focus
  phone     the phone leaning on the papers, one message on it
  wide      the table with its lamp
  rows, dial   the two other ideas for the threads, kept as sketches

    <bpy python> -I scenes/shoot.py -- evidence_table threads out/gfx/looks/x.png --res 960x540 --spp 24 --nograde
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", "..", "noir-kit"), os.path.join(HERE, "..", "..", "gfx", "table"), HERE): sys.path.insert(0, p)
import bpy  # noqa: E402
import bmesh  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import setkit as sk  # noqa: E402
import evidence_mats as mt  # noqa: E402
import tear as T  # noqa: E402

MM = .001
EXPOSURE = -1.0
NOISE_THRESHOLD = .02
LAMP_RGB, GOLD_RGB, TV_RGB = (1.0, .865, .70), (1.0, .55, .16), (.12, .40, 1.0)
# the film's print for this table: a soft shoulder, blue-black shade, fine grain; the lamp stays white, the gold stays gold
GRADE = ("curves=r='0/0.006 0.25/0.235 0.5/0.512 0.78/0.815 1/0.99':g='0/0.010 0.25/0.238 0.5/0.505 0.78/0.800 1/0.98':"
         "b='0/0.022 0.25/0.248 0.5/0.498 0.78/0.775 1/0.955',eq=saturation=1.10,format=rgb24,vignette=angle=PI/5.2,noise=alls=3:allf=u")

# the night: how far apart the halves lie (mm), how each is turned, and the slips already on the table
STATE = {
    "10.22": dict(h=(10, 22), gap=46.0, top=(9.0, 5.5), bot=(-10.0, -5.0), his=(), theirs=()),
    "12.50": dict(h=(12, 50), gap=36.0, top=(7.5, 4.6), bot=(-8.0, -4.2), his=("1250am",), theirs=()),
    "1.05": dict(h=(1, 5), gap=27.0, top=(6.0, 3.9), bot=(-6.5, -3.4), his=("1250am", "105am"), theirs=()),
    "2.20": dict(h=(2, 20), gap=17.5, top=(4.4, 3.2), bot=(-5.0, -2.8), his=("1250am", "105am"), theirs=("220am",)),
    "2.40": dict(h=(2, 40), gap=12.5, top=(3.0, 2.5), bot=(-3.6, -2.1), his=("1250am", "105am"), theirs=("220am", "240am")),
    "3.35": dict(h=(3, 35), gap=3.2, top=(.8, .9), bot=(-.9, -.7), his=("1250am", "105am", "335am"), theirs=("220am", "240am")),
    "3.42": dict(h=(3, 42), gap=0.0, top=(0.0, 0.0), bot=(0.0, 0.0), his=("1250am", "105am", "335am"), theirs=("220am", "240am")),
}
HIS = {"1250am": (-38, -38.5, -3.4), "105am": (1.5, -41.0, 2.2), "335am": (40.5, -38.0, -2.0)}
THEIRS = {"220am": (-20, 40.0, 2.6), "240am": (20.5, 42.5, -2.4)}


def orbit(aim, dist, elev, yaw=0.0):
    e, y = math.radians(elev), math.radians(yaw)
    return tuple(a + dist * d for a, d in zip(aim, (math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e))))


_TH = (22 * MM, 14 * MM, 0.0)
CAMERAS = {
    "threads": dict(loc=orbit(_TH, .356, 41, -3), aim=_TH, lens=60, focus="fx_tear", fstop=11.0, show=("threads", "clock", "gold", "tv")),
    "rows": dict(loc=orbit((0, 0, 0), .300, 47, -6), aim=(4 * MM, 0, 0), lens=60, focus="fx_tear", fstop=13.0, show=("rows", "pool")),
    "dial": dict(loc=orbit((0, 4 * MM, 4 * MM), .300, 52, 0), aim=(0, 4 * MM, 4 * MM), lens=64, focus="fx_tear", fstop=14.0, show=("dial", "two")),
}
G, LIGHTS = {}, {}


# ---------------------------------------------------------------- making things
def put(group, ob):
    G.setdefault(group, []).append(ob); return ob


def mesh(name, v, f, m, uv=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], [tuple(int(i) for i in q) for q in f]); me.update()
    if uv is not None:
        u = me.uv_layers.new(name="uv"); idx = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", idx); u.data.foreach_set("uv", np.asarray(uv, np.float32)[idx].ravel())
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(m); return ob


def grid(nu, nv):
    i = np.arange(nu * nv).reshape(nv, nu + 0)
    return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)


def place(ob, x, y, rot=0.0, z=0.0, tilt=(0.0, 0.0)):
    ob.matrix_world = Matrix.Translation((x * MM, y * MM, z * MM)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Rotation(math.radians(tilt[0]), 4, "X") @ Matrix.Rotation(math.radians(tilt[1]), 4, "Y")
    return ob


def half(side):
    """One half of the torn slip, flat in its own plane with the slip's centre as origin (mm). The edge follows the tear and stands up
    a little from it; the last 2 mm are only hairs (the picture's alpha)."""
    nx, ny = 340, 60; x = np.linspace(-T.W / 2 - .3, T.W / 2 + .3, nx); u = np.linspace(0, 1, ny) ** 1.7
    line = T.tear if side > 0 else T.face; e = line(x); far = side * (T.H / 2 + .3)
    d = u[:, None] * np.abs(far - e)[None] * 1.0                                  # distance from the tear
    d = np.concatenate([np.linspace(-2.2, -.05, 7)[:, None] * np.ones((1, nx)), d]); ny = len(d)
    Y = e[None] + side * d; X = np.repeat(x[None], ny, 0)
    s = 71 if side > 0 else 83; lift = .55 + .65 * (.5 + .5 * T.noise1(x, 26, s)) + .25 * T.noise1(x, 7, s + 1)
    near = np.maximum(d, 0); z = lift[None] * np.exp(-(near / 3.6) ** 1.25) + np.minimum(d, 0) * .34 * (-.6)     # curled up, hairs hanging over
    z += .16 * (T.noise1(x, 33, s + 2)[None] * .5 + .5) * np.sin(np.clip(near / 17, 0, 1) * np.pi)
    c = np.hypot(np.maximum(np.abs(X) - T.W / 2 + 9, 0), np.maximum(np.abs(Y) - T.H / 2 + 8, 0)); z += .9 * (c / 12) ** 2.2
    z = np.maximum(z, .02) + .10
    hm = T.H + 2 * T.PAD; wm = T.W + 2 * T.PAD
    uv = np.stack([(X + wm / 2) / wm, (Y + hm / 2) / hm], -1).reshape(-1, 2); f = grid(nx, ny)
    if side < 0: f = f[:, ::-1]
    return mesh("half_top" if side > 0 else "half_bot", np.stack([X, Y, z], -1).reshape(-1, 3) * MM, f, M["half_top" if side > 0 else "half_bot"], uv)


def sheet(name, w, h, m, seed, step=1.2, wave=.18, corner=.8, pad=0.0):
    """A cut piece of paper w x h mm: nearly flat, each corner a little up."""
    nx, ny = int(w / step) + 2, int(h / step) + 2; x, y = np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, ny); X, Y = np.meshgrid(x, y)
    r = np.random.default_rng(seed); z = np.zeros_like(X)
    for _ in range(4):
        a, k, p = r.uniform(0, 6.28), 6.28 / r.uniform(.45, 1.3) / max(w, h), r.uniform(0, 6.28); z += r.uniform(.3, 1) * np.sin(k * (X * np.cos(a) + Y * np.sin(a)) + p)
    z = wave * (z - z.min()) / 2.4; q = min(w, h)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        t = np.clip((sx * X / w + sy * Y / h) * 2 - (1 - .55) * 2 + 1 - 1, 0, None); z += corner * r.uniform(.2, 1) * np.clip((sx * 2 * X / w + sy * 2 * Y / h) / 2 - .45, 0, None) ** 2 * 3.3
    return mesh(name, np.stack([X, Y, z + .08], -1).reshape(-1, 3) * MM, grid(nx, ny), m, np.stack([X / w + .5, Y / h + .5], -1).reshape(-1, 2))


def lathe(name, prof, m, segs=96):
    p = np.array(prof, float); a = np.linspace(0, 2 * np.pi, segs, endpoint=False); n = len(p)
    v = np.stack([p[:, 0, None] * np.cos(a), p[:, 0, None] * np.sin(a), np.repeat(p[:, 1, None], segs, 1)], -1).reshape(-1, 3)
    i = np.arange(n * segs).reshape(n, segs); j = np.roll(i, -1, 1); f = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)
    ob = mesh(name, v * MM, f, m); es = ob.modifiers.new("edges", "EDGE_SPLIT"); es.split_angle = math.radians(38); return ob


def solid(name, pts, z0, z1, m, bevel=0.0, segs=3):
    """A flat outline (mm, counter-clockwise) given height."""
    bm = bmesh.new(); vs = [bm.verts.new((x * MM, y * MM, z0 * MM)) for x, y in pts]; f = bm.faces.new(vs); bmesh.ops.recalc_face_normals(bm, faces=[f])
    e = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[q for q in e["geom"] if isinstance(q, bmesh.types.BMVert)], vec=(0, 0, (z1 - z0) * MM))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(m)
    if bevel:
        b = ob.modifiers.new("bevel", "BEVEL"); b.width, b.segments, b.limit_method, b.angle_limit = bevel * MM, segs, "ANGLE", math.radians(40); ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return ob


def rounded(w, h, r, n=10):
    out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * k / n)), cy + r * math.sin(math.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return out


def parent(name, obs, group):
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    for o in obs: o.parent = root; put(group, o)
    return root


def watch(h, m, sec=None, group="watch"):
    """A plain wristwatch, 37 mm, lying on its back: steel, a white face with strokes, no name on it."""
    obs = [lathe("watch_case", [(0, 0), (15.8, 0), (17.6, .9), (18.5, 2.6), (18.6, 5.2), (18.0, 6.6), (17.5, 7.2), (16.6, 7.55), (15.9, 7.35), (15.55, 6.7), (15.45, 5.6)], M["steel"]),
           lathe("watch_dial", [(0, 5.55), (15.5, 5.55)], M["dial"], 72)]
    d = obs[1].data; uv = d.uv_layers.new(name="uv")
    for l in d.loops: p = d.vertices[l.vertex_index].co; uv.data[l.index].uv = (p.x / (30 * MM) + .5, p.y / (30 * MM) + .5)
    hand = lambda n, L, w, tail, z, a: place(solid(n, [(-w / 2, -tail), (w / 2, -tail), (w / 2 * .92, L * .86), (0, L), (-w / 2 * .92, L * .86)], 0, .22, M["hand"], .05, 2), 0, 0, -a, z)
    mm = m + (sec or 0) / 60
    obs += [hand("watch_hour", 8.3, 1.45, 2.0, 5.95, 30 * (h % 12 + mm / 60)), hand("watch_minute", 12.7, 1.05, 2.4, 6.3, 6 * mm), hand("watch_second", 13.4, .24, 4.0, 6.65, 6 * (sec if sec is not None else 22)),
            lathe("watch_boss", [(0, 7.05), (.55, 7.0), (.8, 6.8), (.8, 5.9)], M["steel"], 32), lathe("watch_glass", [(0, 8.0), (6, 7.93), (12, 7.68), (15.9, 7.3)], M["glass"], 96)]
    obs[-1].visible_shadow = False
    crown = lathe("watch_crown", [(0, 0), (2.0, 0), (2.3, .3), (2.3, 2.6), (1.9, 2.9), (0, 2.95)], M["steel"], 40); crown.matrix_world = Matrix.Translation((18.3 * MM, 0, 3.9 * MM)) @ Matrix.Rotation(math.radians(90), 4, "Y"); obs.append(crown)
    for sy in (1, -1):
        for sx in (1, -1): obs.append(solid("watch_lug", [(sx * 9.0 - 1.2, sy * 13.5), (sx * 9.0 + 1.2, sy * 13.5), (sx * 8.9 + 1.1, sy * 21.3), (sx * 8.9 - 1.1, sy * 21.3)][::sy], 1.0, 5.2, M["steel"], .7))
        n = 46; t = np.linspace(0, 1, n); y = sy * (18.6 + 74 * t); w = 7.6 - 1.0 * t; z = 2.9 * np.exp(-t * 9) + 1.2 + .5 * np.sin(t * 5 + sy)
        v, f = [], []
        for k in range(n):
            th = 1.25 - .35 * t[k]
            for a, b in ((-1, -1), (-.86, 1), (-.55, 1.25), (.55, 1.25), (.86, 1), (1, -1)): v.append((a * w[k], y[k], z[k] + b * th))
        for k in range(n - 1): f += [(6 * k + i, 6 * k + (i + 1) % 6, 6 * k + 6 + (i + 1) % 6, 6 * k + 6 + i) for i in range(6)]
        s = mesh("watch_strap", np.array(v) * MM, [q if sy > 0 else q[::-1] for q in f], M["leather"]); obs.append(s)
    return parent("watch", obs, group)


def stand_matrix(R=42.0):
    """Stands the clock up: its parts are made lying on their backs."""
    return Matrix.Translation((0, 0, (R + 3.2) * MM)) @ Matrix.Rotation(math.radians(90 - 7), 4, "X")


def clock(h, m, sec=None, group="clock"):
    """A plain table clock, 84 mm: a dark enamelled case worn at its edges, a white face with strokes, nothing written on it. It stands on
    the table, its face along -Y, leaning back a little. Its parts are modelled face up and then stood up together."""
    R = 42.0; face = lathe("clock_face", [(0, 29.0), (37.6, 29.0)], M["dial"], 96); d = face.data; uv = d.uv_layers.new(name="uv")
    for l in d.loops: p = d.vertices[l.vertex_index].co; uv.data[l.index].uv = (p.x / (75.4 * MM) + .5, p.y / (75.4 * MM) + .5)
    obs = [lathe("clock_case", [(0, 0), (30, 0), (37, 2.2), (40.6, 6.5), (R, 12), (R, 31.0), (41.5, 33.2), (40.4, 34.3)], M["enamel"], 128), lathe("clock_ring", [(40.5, 34.2), (40.0, 35.0), (38.9, 35.2), (38.0, 34.2), (37.7, 32.0), (37.6, 29.0)], M["steel"], 128), face]
    mm = m + (sec or 0) / 60
    hand = lambda n, L, w, tail, z, a, tip=.72: place(solid(n, [(-w / 2, -tail), (w / 2, -tail), (w / 2, L * .5), (w / 2 * tip, L), (-w / 2 * tip, L), (-w / 2, L * .5)], 0, .45, M["hand"], .1, 2), 0, 0, -a, z)
    obs += [hand("clock_hour", 20.5, 3.3, 6.0, 30.0, 30 * (h % 12 + mm / 60)), hand("clock_minute", 31.0, 2.3, 7.0, 31.1, 6 * mm), hand("clock_second", 32.5, .55, 9.5, 32.1, 6 * (sec if sec is not None else 24), .6),
            lathe("clock_boss", [(0, 33.2), (1.5, 33.1), (1.9, 32.6), (1.9, 30.0)], M["hand"], 40), lathe("clock_glass", [(0, 36.6), (14, 36.1), (28, 34.9), (38.2, 33.4)], M["glass"], 96)]
    obs[-1].visible_shadow = False
    stand = stand_matrix()
    for o in obs: o.matrix_world = stand @ o.matrix_world
    for sx in (-1, 1):
        f = lathe("clock_foot", [(0, 0), (2.9, .4), (3.6, 1.6), (3.4, 4.0), (2.3, 7.5), (2.0, 11)], M["steel"], 32); f.matrix_world = Matrix.Translation((sx * 21 * MM, -25 * MM, 0)) @ Matrix.Rotation(math.radians(sx * -20), 4, "Y"); obs.append(f)
    f = lathe("clock_foot", [(0, 0), (2.9, .4), (3.4, 1.6), (3.2, 4.0), (2.3, 12)], M["steel"], 32); f.matrix_world = Matrix.Translation((0, 3 * MM, 0)); obs.append(f)
    return parent("clock", obs, group)


def phone(tex=None, group="threads"):
    """His telephone: a plain dark slab, 73 x 150 mm, no maker, no buttons to recognise. Origin at its middle, on the table."""
    body = solid("phone_body", rounded(73, 150, 10.5), 0, 7.4, M["phone"], 1.9, 5); glass = solid("phone_glass", rounded(70.6, 147.6, 9.6), 7.3, 7.62, M["black_glass"], .18, 2)
    w, h = 66.0, 142.0; o = rounded(w, h, 7.0, 12); pts = [(0, 0)] + o; n = len(o)
    s = mesh("phone_screen", [(x * MM, y * MM, 7.66 * MM) for x, y in pts], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], M["screen_" + tex] if tex else M["black_glass"], [(x / w + .5, y / h + .5) for x, y in pts], False)
    slit = solid("phone_slit", [(x, y + 71.9) for x, y in rounded(11, 1.1, .5, 4)], 7.6, 7.68, M["phone"])
    return parent("phone", [body, glass, s, slit], group)


# ---------------------------------------------------------------- light
def spot(name, at, to, watts, rgb, deg, blend, radius, group):
    l = bpy.data.lights.new(name, "SPOT"); l.energy, l.color, l.spot_size, l.spot_blend, l.shadow_soft_size = watts, rgb, math.radians(deg), blend, radius
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation(at) @ (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    return put(group, o)


def area(name, at, to, size, watts, rgb, group, spread=180):
    o = sk.area_light(name, (0, 0, 0), size, watts, rgb, spread); o.matrix_world = Matrix.Translation(at) @ (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    o.visible_camera = False; return put(group, o)


def window(name, at, along, up, cols, rows, azim, elev, watts, rgb, group, bar=4.0, dist=.45, far=2.4, src=.012):
    """The light of a window, drawn where it falls: `at` = the patch's near left corner on the table (mm), `along` and `up` = its two sides
    (mm), cols x rows panes with glazing bars `bar` wide. The frame that throws it hangs between the table and a small far source, so
    everything that stands or curls on the table breaks the pattern as it should."""
    a, e = math.radians(azim), math.radians(elev); d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); A, U, V = (Vector((*q, 0)) * MM for q in (at, along, up)); mid = A + U / 2 + V / 2
    S = mid + d * far; area(name, S, mid, (src, src), watts, rgb, group, 24); c = mid + d * dist
    hit = lambda u, v: (lambda p: S + (p - S) * ((c - S).dot(d) / (p - S).dot(d)))(A + U * u + V * v)
    bu, bv = bar * MM / U.length / 2, bar * MM / V.length / 2; a, b = .30 * far / U.length, .30 * far / V.length; q = [(-a, 0, -b, b), (1, 1 + a, -b, b), (0, 1, -b, 0), (0, 1, 1, 1 + b)]
    q += [(i / cols - bu, i / cols + bu, 0, 1) for i in range(1, cols)] + [(0, 1, i / rows - bv, i / rows + bv) for i in range(1, rows)]
    v = [hit(*p) for u0, u1, v0, v1 in q for p in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    g = mesh(name + "_frame", v, np.arange(len(v)).reshape(-1, 4), M["black"], smooth=False); g.visible_camera = g.visible_diffuse = g.visible_glossy = g.visible_transmission = False
    put(group, g); LIGHTS[name + "_frame"] = g; return g


def only(light, blockers):
    """Light linking: `blockers` throw a shadow in the named light alone."""
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name != light:
            c = o.light_linking.blocker_collection
            if c is None: c = bpy.data.collections.new(o.name + " blockers"); o.light_linking.blocker_collection = c
            for b in blockers:
                if b.name not in c.objects: c.objects.link(b)
                c.collection_objects[list(c.objects).index(b)].light_linking.link_state = "EXCLUDE"


# ---------------------------------------------------------------- the set
M = {}


def materials():
    M.clear()
    M.update(wood=mt.oak(), steel=mt.metal("watch steel", (.56, .555, .54), .26), enamel=mt.enamel("clock enamel"), hand=mt.lacquer("watch hands", (.010, .010, .012), .30), leather=mt.leather("watch strap"), glass=mt.thin_glass("watch glass"),
             dial=mt.printed("watch face", "dial", glow=0, rough=.5, tooth=.02), phone=mt.lacquer("phone body", (.018, .020, .023), .38), black_glass=mt.lacquer("phone glass", (.0025, .0026, .003), .07, .55),
             brass=mt.metal("pin brass", (.80, .60, .30), .26), black=mt.lacquer("black", (0, 0, 0), 1.0, 0.0), half_top=mt.printed("their half", "half_top", True), half_bot=mt.printed("his half", "half_bot", True))
    for s in ("1022pm", "1250am", "105am", "220am", "240am", "335am", "342am"): M["slip_" + s] = mt.printed("slip " + s, "slip_" + s, True)
    for s in ("days", "keys", "idle"): M["screen_" + s] = mt.screen("screen " + s, "screen_" + s, .55)
    return M


def table():
    """The table's top: three wide boards with open joints, running a little aslant to the camera."""
    bm = bmesh.new(); L, w, t = 1.9, .243, .04
    for i in range(4): bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, (i - 1.72) * (w + .0009), -t / 2)) @ Matrix.Diagonal((L, w, t, 1)))
    me = bpy.data.meshes.new("table_top"); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new("table_top", me); bpy.context.scene.collection.objects.link(ob); me.materials.append(M["wood"])
    b = ob.modifiers.new("arris", "BEVEL"); b.width, b.segments = .0016, 3; ob.modifiers.new("wn", "WEIGHTED_NORMAL"); ob.rotation_euler = (0, 0, math.radians(7.0)); return ob


def threads(state):
    s = STATE[state]; top, bot = put("threads", half(1)), put("threads", half(-1))
    place(top, s["top"][0], s["gap"] / 2, s["top"][1]); place(bot, s["bot"][0], -s["gap"] / 2, s["bot"][1], .16)
    for names, at in ((s["his"], HIS), (s["theirs"], THEIRS)):
        for n in names:
            x, y, r = at[n]; y += (s["gap"] - 12.5) / 2 * (1 if at is THEIRS else -1); place(put("threads", sheet("slip_" + n, 33, 11.5, M["slip_" + n], 40 + len(n) * 7 + int(n[0]), .8, .12, .7)), x, y, r)
    k = clock(*s["h"]); place(k, 97, 24, -20); k.matrix_world = k.matrix_world @ Matrix.Scale(.80, 4)


def rows():
    """The second idea: the times themselves in two rows, his below, theirs above, drawn in to one."""
    for n, x, y, r in (("1022pm", -62, 0, 1.5), ("1250am", -24, -27, -5), ("105am", 11, -21, 3.5), ("335am", 41, -12.5, -2), ("220am", -6, 26, 4), ("240am", 30, 19, -3), ("342am", 73, 0, 1)):
        place(put("rows", sheet("row_" + n, 33, 11.5, M["slip_" + n], 60 + int(n[0]), .8, .12, .7)), x, y, r)


def dial():
    """The third idea: one pin, two lights. Each light's shadow is filled by the other light, so the pin has a blue hand and a gold one."""
    M["card"] = mt.printed("card", "card", True, glow=0); place(put("dial", sheet("card", 122, 122, M["card"], 5, 2.0, .25, .0)), 0, 0)
    p = lathe("pin", [(0, 0), (.9, 0), (.9, 27), (.7, 28.2), (0, 28.6)], M["brass"], 32); put("dial", p)


def lights():
    """The lamp's white pool in the middle; the searchers' half in the light of a window; his half in a band of television light, as it
    would come through a door left ajar. What each puts on the table (W/m2, measured): lamp about 4, window about 5, television about 5."""
    LIGHTS["lamp"] = spot("lamp", (-.170, -.055, .365), (.030, .004, .008), 11.0, LAMP_RGB, 27, 1.0, .028, "always")
    w = window("gold", (-27, 1.0), (88, 2.5), (-20, 70), 3, 2, 17, 33, 3.7, GOLD_RGB, "gold", bar=3.4)
    v = window("tv", (-118, -63), (186, 7), (10, 47), 1, 1, -118, 30, 2.0, TV_RGB, "tv", bar=0, dist=.36, far=1.2, src=.055)
    a = lambda az, el, d: Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))) * d
    spot("pool", (-.10, .12, .38), (.060, 0, 0), 4.2, LAMP_RGB, 19, .9, .022, "pool")
    spot("two_gold", a(52, 31, .6), (0, 0, 0), 9.5, GOLD_RGB, 30, .9, .008, "two"); spot("two_tv", a(-64, 31, .6), (0, 0, 0), 9.5, TV_RGB, 30, .9, .008, "two")
    only("gold", [w]); only("tv", [v])


def hook():
    plain = getattr(sk.render, "_plain", sk.render)

    def render(out, samples=64, res=(1920, 1080), exposure=EXPOSURE, **kw):
        cam = bpy.context.scene.camera; c = CAMERAS[cam["stage_camera"]]; show = ("always",) + tuple(c["show"])
        for g, obs in G.items():
            for o in obs: o.hide_render = g not in show
        bpy.data.objects["lamp"].hide_render = cam["stage_camera"] in ("rows", "dial")
        cam.data.clip_start = .01; sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 12; sc.cycles.sample_clamp_indirect = 4.0; sc.cycles.blur_glossy = .6
        cam.data.dof.aperture_blades = 9
        return plain(out, samples, res, exposure=exposure, world=c.get("world", .010), **kw)
    render._plain = plain; sk.render = render


def build(cast=True):
    G.clear(); LIGHTS.clear(); materials(); table(); threads(os.environ.get("TABLE_STATE", "2.40")); rows()
    if os.path.exists(os.path.join(mt.TEX, "card.png")): dial()
    lights(); e = bpy.data.objects.new("fx_tear", None); bpy.context.scene.collection.objects.link(e); e.location = (4 * MM, 2 * MM, .6 * MM)
    w = bpy.data.worlds.new("night"); hook()
