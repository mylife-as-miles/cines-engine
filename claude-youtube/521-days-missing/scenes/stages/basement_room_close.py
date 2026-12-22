"""The close camera on the phone (05.02): the blanket under it rebuilt as real woven cloth, the phone turned on it, its lamps.

basement_room.py uses this for the cameras phone_close_dark, _on and _signal, and builds it only when one of them is
rendered, so no other frame changes. It is laid out in the picture's own floor plan: `a` metres to the picture's right, `b`
metres away from us, both from the middle of the display (the camera looks along the world's -Y: a = -X, b = -Y).

The wool is the wool of basement_room_mats (same dye, pitch, twill and stripe), but here every yarn is modelled: 2.1 mm warp
and weft going over two and under two, each with its own path, thickness, dye and twist, and loose fibres on top. The
blanket's far edge is one fold; its other edges lie outside the frame."""
import math

import numpy as np

import basement_room_mats as mt

PITCH, STEPS = 0.0021, 6                           # the yarns; samples across one
LENS, DOWN, HEAD, WIDE, AT = 60.0, 37.0, 26.0, 0.40, (0.485, 0.585)       # lens; how far down and how far round we look (degrees); the display's width and centre in the frame
SQUARE = 2.5                                       # the phone lies this many degrees off the weave
END = 0.237                                        # from the display's centre to the blanket's hem, along the cloth
EDGE, TURN_R = 0.214, 0.0150                       # the far fold: how far away, its radius
DISPLAY_Z, WOOL_Z = 0.0935, 0.0863                 # the glass (basement_room_set.DISPLAY_Z); the top of the yarns under the phone
DISPLAY, BODY = (0.0690, 0.1490), (0.0750, 0.1550)
RISE, ROUND = 0.17 * PITCH, 0.36 * PITCH           # a yarn's way up and down over the others; its own roundness
OBJ = {}


# ---------------------------------------------------------------- the camera

def _axes(ray, d):
    r = np.array([1.0, 0.0, 0.0])
    t, s = math.atan((AT[1] - 0.5) * 20.25 / LENS), math.atan((AT[0] - 0.5) * 36.0 / LENS)
    f = ray * math.cos(t) + np.cross(r, ray) * math.sin(t)
    f = f * math.cos(s) - r * math.sin(s)
    r = np.cross(f, (0.0, 0.0, 1.0))                                       # level, as Blender holds it
    r /= np.linalg.norm(r)
    return -ray * d, f, r


def camera(centre):
    """loc, aim (world) for a display centred at `centre`: the display WIDE of the frame, its centre at AT."""
    p, h = math.radians(DOWN), math.radians(HEAD)
    ray = np.array([0.0, math.cos(p), -math.sin(p)])                       # (a, b, z) from the eye to the display
    w, l = DISPLAY[0] / 2, DISPLAY[1] / 2
    pts = np.array([(x * math.cos(h) - y * math.sin(h), x * math.sin(h) + y * math.cos(h), 0.0) for x, y in ((-w, l), (w, l), (w, -l), (-w, -l))])
    lo, hi = 0.2, 1.5
    for _ in range(60):
        d = (lo + hi) / 2
        eye, f, r = _axes(ray, d)
        x = (pts - eye) @ r / ((pts - eye) @ f) * LENS / 36.0
        lo, hi = (d, hi) if x.max() - x.min() > WIDE else (lo, d)
    return tuple(_world(eye, centre)), tuple(_world(eye + f * d, centre))


def _world(p, at):
    """Plan to world; `at` is the display's centre there. Heights are the room's own (0 for a plan height of 0) unless at has three numbers."""
    p = np.asarray(p, float)
    return np.stack([at[0] - p[..., 0], at[1] - p[..., 1], p[..., 2] + (at[2] if len(at) > 2 else 0.0)], -1)


# ---------------------------------------------------------------- the cloth

def to_weave(a, b):
    """Plan to cloth: u across the blanket, v along it, both from the display's centre."""
    h = math.radians(HEAD + SQUARE)
    return a * math.cos(h) + b * math.sin(h), -a * math.sin(h) + b * math.cos(h)


def in_view(P, margin=0.03):
    """Which plan points the camera sees."""
    eye = np.array(camera((0.0, 0.0, DISPLAY_Z)))
    eye = eye * (-1.0, -1.0, 1.0)                                          # back to the plan
    f = (eye[1] - eye[0]) / np.linalg.norm(eye[1] - eye[0])
    r = np.cross(f, (0.0, 0.0, 1.0)) / math.cos(math.asin(-f[2]))
    q = P - eye[0]
    d = q @ f
    return (np.abs(q @ r / d * LENS / 36.0) < 0.5 + margin) & (np.abs(q @ np.cross(r, f) / d * LENS / 20.25) < 0.5 + margin)


def to_plan(u, v):
    h = math.radians(HEAD + SQUARE)
    return u * math.cos(h) - v * math.sin(h), u * math.sin(h) + v * math.cos(h)


def waves(x, y, seed, scale, n=9):
    """A smooth wander in -1..1 (a few sines in random directions)."""
    r = np.random.RandomState(seed)
    out = 0.0
    for _ in range(n):
        q, k, ph = r.uniform(0, 2 * math.pi), (2 * math.pi / scale) * r.uniform(0.6, 1.7), r.uniform(0, 6.28)
        out = out + np.sin((x * math.cos(q) + y * math.sin(q)) * k + ph)
    return out / math.sqrt(n) / 1.6


def _table(k, seed, lo, hi):
    """One random number per yarn (k: whole numbers, any sign)."""
    return np.random.RandomState(seed).uniform(lo, hi, 4096)[np.asarray(k, np.int64) % 4096]


def yarns(u, v):
    """The weave at (u, v): height below its highest point, whether the warp lies on top, the yarn's number, the place on it
    (across: -0.5 to 0.5, along: in yarn widths). A yarn wanders, is thicker here and thinner there, swells where it lies on
    top of the others and narrows where it dives."""
    def sines(k, x, seed, a, b, slow=(0.55, 1.05), fast=(1.6, 2.4)):
        return a * np.sin(x * _table(k, seed, *slow) + _table(k, seed + 1, 0, 6.28)) + b * np.sin(x * _table(k, seed + 2, *fast) + _table(k, seed + 3, 0, 6.28))

    def way(x):                                                           # over two, under two
        x = np.clip(1.25 * np.cos(0.5 * math.pi * x), -1.0, 1.0)
        return x * (1.5 - 0.5 * x * x)

    def body(f, k, x, up, seed):
        half = _table(k, seed, 0.53, 0.60) * (1.0 + sines(k, x, seed + 70, 0.060, 0.035, (0.8, 1.5), (2.4, 3.6))) * (0.87 + 0.1755 * np.clip(0.5 + 0.5 * up, 0, 1))
        return RISE * up + ROUND * np.sqrt(np.maximum(1 - (f / half) ** 2, 0.0)) * _table(k, seed + 2, 0.88, 1.08)
    s, t = u / PITCH, v / PITCH
    s, t = s + sines(np.floor(s), t, 50, 0.050, 0.025), t + sines(np.floor(t), s, 60, 0.050, 0.025)
    i, j = np.floor(s), np.floor(t)
    fu, fv = s - i - 0.5, t - j - 0.5
    zw, zf = body(fu, i, t, way(t - 1.0 + i), 1), body(fv, j, s, way(s - 3.0 + j), 2)
    k = 0.15 * PITCH                                                      # felted: they run into each other a little
    d = np.clip(0.5 + 0.5 * (zw - zf) / k, 0.0, 1.0)
    z = zf + (zw - zf) * d + k * d * (1 - d)
    top = zw > zf
    return z - (RISE + 1.08 * ROUND), top, np.where(top, i, j + 2000.0), np.where(top, fu, fv), np.where(top, t, s)


def phone_distance(a, b, grow=0.0):
    """Metres from the phone's outline (inside it: below 0)."""
    h = math.radians(HEAD)
    qx = np.abs(a * math.cos(h) + b * math.sin(h)) - BODY[0] / 2 - grow
    qy = np.abs(-a * math.sin(h) + b * math.cos(h)) - BODY[1] / 2 - grow
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)


def edge(a):
    """How far away the fold runs."""
    return EDGE + 0.040 * a + 0.0016 * waves(a, a * 0, 21, 0.24) + 0.0006 * waves(a, a * 0, 22, 0.07)


def sheet(a, t):
    """The tops of the yarns at plan (a, t), t running on over the fold and down behind it: (a, b, height)."""
    e = edge(a)
    b = np.minimum(t, e)
    d = np.maximum(phone_distance(a, b), 0.0)
    q = np.clip((d - 0.012) / 0.085, 0, 1)
    calm = q * q * (3 - 2 * q) * (1 - 0.6 * np.clip((b - (e - 0.09)) / 0.09, 0, 1))      # flat under the phone, quiet at the fold
    z = WOOL_Z + 0.0011 * (1 - np.exp(-d / 0.012)) + calm * (0.0026 * waves(a, b, 31, 0.21) + 0.0009 * waves(a, b, 32, 0.085))
    s = np.clip((b - (e - 0.050)) / 0.050, 0, 1)                           # the fold's shoulder; the turn takes its slope over
    z = z - 0.0050 * s ** 2.4
    th0 = math.atan(0.0050 * 2.4 / 0.050)
    th = np.clip((t - e) / TURN_R, 0.0, 2.6) + th0
    over = t > e
    return a, np.where(over, e + TURN_R * (np.sin(th) - math.sin(th0)), b), np.where(over, z - TURN_R * (math.cos(th0) - np.cos(th)), z)


def grid():
    """The yarns' own grid over what the camera sees and a hand's breadth round it: points (plan), normals, quads, and per
    point (u, distance from the hem, red), (warp on top, height 0-1, dye), (across, along, yarn)."""
    h = PITCH / STEPS
    U, V = to_weave(np.array([-0.30, 0.30, 0.30, -0.30]), np.array([-0.15, -0.15, 0.30, 0.30]))
    u, v = np.meshgrid(np.arange(math.floor(U.min() / h), math.ceil(U.max() / h) + 1) * h, np.arange(math.floor(V.min() / h), math.ceil(V.max() / h) + 1) * h, indexing="ij")
    a, t = to_plan(u, v)
    use = (np.abs(a) < 0.180 + 0.30 * (t + 0.10)) & (t > -0.125) & (t < edge(a) + TURN_R * 2.4)
    q = use[:-1, :-1] & use[1:, :-1] & use[1:, 1:] & use[:-1, 1:]
    idx = np.arange(u.size).reshape(u.shape)
    F = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1)[q]
    used = np.zeros(u.size, bool)
    used[F.ravel()] = True
    F = (np.cumsum(used) - 1)[F].astype(np.int32)
    u, v = u.ravel()[used], v.ravel()[used]
    # every yarn wanders a little, the cloth more than the yarn
    a, t = to_plan(u + 0.00042 * waves(u, v, 41, 0.050) + 0.00010 * waves(u * 9, v, 42, 0.030), v + 0.00042 * waves(u, v, 43, 0.050) + 0.00010 * waves(u, v * 9, 44, 0.030))
    P, e = np.stack(sheet(a, t), -1), 5e-5
    N = np.cross(np.stack(sheet(a + e, t), -1) - P, np.stack(sheet(a, t + e), -1) - P)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    z, top, nr, across, along = yarns(u + 1e-7, v + 1e-7)                   # (on the border of two yarns: always the same one)
    end = END + (np.floor((v + 1e-7) / PITCH) + 0.5) * PITCH                 # the stripe ends on whole yarns
    red = np.max([np.abs(end - at) < half for at, half in mt.STRIPES], axis=0)
    pack = lambda *x: np.stack([np.asarray(k, np.float32) for k in x], 1)                                       # noqa: E731
    return dict(P=(P + N * z[:, None]).astype(np.float32), N=N.astype(np.float32), F=F, cloth=pack(u, END + v, red * np.where(top, 0.62, 0.97)),
                yarn=pack(top, 1.0 + z / (2 * RISE + ROUND), _table(nr, 5, 0.0, 1.0)), place=pack(across, along, _table(nr, 6, 0.0, 9.0)))


# ---------------------------------------------------------------- Blender: cloth, fibres, wool

def cloth(g, at):
    import bpy
    F, me = g["F"], bpy.data.meshes.new("wool_close")
    me.vertices.add(len(g["P"]))
    me.vertices.foreach_set("co", _world(g["P"], at).astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    for k in ("cloth", "yarn", "place"):
        me.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", g[k].ravel())
    me.update(calc_edges=True)
    me.materials.append(wool())
    return _link(bpy.data.objects.new("wool_close", me))


def fibres(g, at, per_mm2=1.2, seed=5):
    """The nap: loose fibres lying on the yarns, most of them flat; none under the phone or outside the frame."""
    import bpy
    P, N, r = g["P"], g["N"], np.random.RandomState(seed)
    f = g["F"][r.randint(0, len(g["F"]), int(len(g["F"]) * (PITCH / STEPS * 1000) ** 2 * per_mm2)), 0]
    f = f[(phone_distance(P[f, 0], P[f, 1]) > 0.0006) & (N[f, 2] > -0.2) & in_view(P[f])]
    root, nn, n = P[f] - N[f] * 0.00005, N[f], len(f)
    t = r.normal(size=(n, 3))
    t -= (t * nn).sum(1, keepdims=True) * nn
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    t2, ln = np.cross(nn, t), r.gamma(3.0, 0.00085, (n, 1)) + 0.0010
    up, curl = np.abs(r.normal(0.10, 0.16, (n, 1))), r.normal(0, 0.55, (n, 1))
    pts = np.stack([root, root + (t + nn * (up * 1.6 + 0.10)) * ln * 0.34, root + (t * 0.95 + nn * up * 1.5 + t2 * curl * 0.5) * ln * 0.70,
                    root + (t * 0.85 + nn * up + t2 * curl) * ln], 1)
    cu = bpy.data.hair_curves.new("wool_close_fibres")
    cu.add_curves([4] * n)
    cu.attributes["position"].data.foreach_set("vector", _world(pts, at).astype(np.float32).ravel())
    rad = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")
    rad.data.foreach_set("value", (np.repeat(r.uniform(0.000016, 0.000032, n), 4) * np.tile([1.0, 0.95, 0.8, 0.4], n)).astype(np.float32))
    cu.attributes.new("red", "FLOAT", "CURVE").data.foreach_set("value", (g["cloth"][f, 2] > 0.9).astype(np.float32))
    cu.materials.append(mt.M["wool fibre"])
    return _link(bpy.data.objects.new("wool_close_fibres", cu))


def wool(name="wool close", rgb=(0.500, 0.262, 0.058)):
    """basement_room_mats.wool() for modelled yarns: the same colours; the yarn, its twist and the stripe come from the mesh."""
    m, nt, b = mt._new(name)
    att = lambda k: mt._xyz(nt, mt._n(nt, "ShaderNodeAttribute", attribute_name=k).outputs["Vector"])           # noqa: E731
    (u, end, red), (_top, hgt, dye), (across, along, nr) = att("cloth"), att("yarn"), att("place")
    uv = mt._comb(nt, mt._add(nt, u, 0.90), end, 0.0)
    c = lambda s: tuple(x * s for x in rgb)                                                             # noqa: E731
    # round the yarn (-0.5 to 0.5): its two plies lie along it as a slow screw, its fibres at the same slant, drawn out long
    turn = mt._mul(nt, mt._math(nt, "ARCSINE", mt._math(nt, "MINIMUM", mt._math(nt, "MAXIMUM", mt._mul(nt, across, 1.75), -0.98), 0.98)), 1 / math.pi)
    loose = mt._mul(nt, mt._noise(nt, mt._comb(nt, mt._mul(nt, along, 0.5), nr, 0.0), 1.0, 1.0), 0.35)
    ply = mt._add(nt, mt._add(nt, mt._mul(nt, along, 1 / 2.7), mt._mul(nt, nr, 3.1)), mt._math(nt, "SUBTRACT", loose, turn))
    ply = mt._mul(nt, mt._math(nt, "ABSOLUTE", mt._math(nt, "SUBTRACT", mt._math(nt, "FRACT", mt._mul(nt, ply, 2.0)), 0.5)), 2.0)
    ply = mt._mul(nt, mt._maprange(nt, ply, 0.40, 1.0, 0.0, 1.0, smooth=True), mt._maprange(nt, mt._noise(nt, mt._comb(nt, mt._mul(nt, along, 0.4), mt._add(nt, nr, 2.0), 0.0), 1.0, 1.0), 0.2, 0.8, 0.55, 1.09))
    slant = mt._add(nt, mt._mul(nt, turn, 1.6), mt._mul(nt, along, 0.36))
    strand = mt._noise(nt, mt._comb(nt, slant, mt._mul(nt, along, 0.20), nr), 6.0, 3.0, 0.62)
    hair = mt._noise(nt, mt._comb(nt, mt._add(nt, slant, mt._mul(nt, mt._math(nt, "SINE", mt._add(nt, mt._mul(nt, along, 1.7), nr)), 0.10)), mt._mul(nt, along, 0.13), mt._add(nt, nr, 4.0)), 13.0, 2.0, 0.70)
    col = mt._mix(nt, dye, c(0.82), c(1.18))
    col = mt._mix(nt, mt._maprange(nt, hgt, 0.50, 0.84, 0.62, 0.0), col, c(0.40))
    col = mt._mix(nt, mt._mul(nt, ply, 0.30), col, c(0.45))
    col = mt._mix(nt, mt._maprange(nt, strand, 0.30, 0.50, 0.45, 0.0), col, c(0.52))
    col = mt._mix(nt, mt._maprange(nt, strand, 0.52, 0.70, 0.0, 0.42), col, c(1.42))
    col = mt._mix(nt, mt._maprange(nt, hair, 0.36, 0.50, 0.55, 0.0), col, c(0.42))
    col = mt._mix(nt, mt._maprange(nt, hair, 0.53, 0.66, 0.0, 0.50), col, c(1.60))
    col = mt._mix(nt, mt._maprange(nt, mt._noise(nt, uv, 5.0, 5.0, 0.6), 0.35, 0.7, 0.0, 0.32), col, c(0.62))
    col = mt._mix(nt, mt._maprange(nt, mt._noise(nt, uv, 2.6, 5.0, 0.6, offset=(3.0, 1.0, 0.0)), 0.48, 0.70, 0.0, 0.40), col, (0.560, 0.370, 0.140))
    col = mt._mix(nt, red, col, mt._mix(nt, 1.0, col, tuple(q / w for q, w in zip(mt.RED, rgb)), blend="MULTIPLY"))
    mt._link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    mt._spec(b, 0.15)
    b.inputs["Sheen Weight"].default_value = 0.30
    b.inputs["Sheen Roughness"].default_value = 0.55
    mt._link(nt, mt._mix(nt, red, (0.95, 0.74, 0.40), (0.85, 0.36, 0.28)), b.inputs["Sheen Tint"])
    mt._bump(nt, b, mt._add(nt, strand, mt._math(nt, "SUBTRACT", mt._mul(nt, hair, 0.55), mt._mul(nt, ply, 0.28))), 1.0, 0.00020)
    mt.cheap_bounce(m, (0.380, 0.192, 0.045))
    return m


# ---------------------------------------------------------------- lamps, the glass's reflection, the switch

def _link(ob):
    import bpy
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _place(ob, at, loc, aim):
    from mathutils import Vector
    p, q = Vector(_world(loc, at)), Vector(_world(aim, at))
    ob.location, ob.rotation_mode = p, "QUATERNION"
    ob.rotation_quaternion = (q - p).normalized().to_track_quat("-Z", "Y")
    return ob


def build(at, set_objects, light, linked, glow_rgb, key_rgb):
    """The close set-up round a display centred over the world's (x, y) `at`. `light` and `linked` are the stage's own helpers."""
    import bpy
    from mathutils import Matrix, Vector
    g = grid()
    OBJ["cloth"], OBJ["fibres"] = cloth(g, at), fibres(g, at)
    # under the sheet, where the rest of the folded stack lies: nothing is seen of it, but no light may pass there
    x, y = _world((0.0, 0.03, 0.0), at)[:2]
    OBJ["stack"] = mt_box("wool_close_stack", (0.62, 0.32, 0.066), (x, y, 0.035), mt.M["wool"])
    slab = [o for o in bpy.data.objects if o.name in ("floor", "grit")]
    band = [o for o in set_objects["phone"] if o.name != "screen_phone"]
    # the window's light, low across the wool from the upper left as in the camera `phone`, but on the blanket and the phone only
    k = _place(light("close_key", "SPOT", (0, 0, 0), key_rgb, spot_size=math.radians(33), spot_blend=0.85, shadow_soft_size=0.05), at, (-0.846, 0.961, 0.82), (-0.03, -0.02, 0.05))
    linked(k, "receiver", "close wool and phone", [OBJ["cloth"], OBJ["fibres"], *set_objects["phone"]])
    # a weak pool of the window's blue-green on the slab behind the blanket
    s = _place(light("close_slab", "AREA", (0, 0, 0), glow_rgb, shape="RECTANGLE", size=0.9, size_y=0.3), at, (-0.45, 0.95, 1.10), (0.0, 0.50, 0.0))
    linked(s, "receiver", "close slab", slab)
    # a strip over our shoulder for the phone's metal band alone: the fine line along its near edges
    e = _place(light("close_edge", "AREA", (0, 0, 0), glow_rgb, shape="RECTANGLE", size=0.80, size_y=0.10), at, (-0.25, -0.40, 0.95), (0.0, 0.0, 0.09))
    linked(e, "receiver", "close band", band)
    s.visible_glossy = False
    OBJ["lamps"] = {"key": (k, 180.0), "slab": (s, 6.0), "edge": (e, 0.8)}
    # what the black glass mirrors: the window's two panes, on a card across the mirrored line of sight, short of the wall
    d = math.radians(DOWN)
    me = bpy.data.meshes.new("close_card")
    me.from_pydata([(-0.42, -0.42, 0), (0.42, -0.42, 0), (0.42, 0.42, 0), (-0.42, 0.42, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(mt.reflection_card("close glass card", pane=8.0, base=1.1, at=(0.050, -0.060), turn=-20.0, half=(0.048, 0.070)))
    c = _link(bpy.data.objects.new("close_card", me))
    # the card's own axes (the material's): x to the picture's left, y up the card (which the glass shows as the picture's bottom)
    ax, ay = Vector(_dir((-1.0, 0.0, 0.0))), Vector(_dir((0.0, -math.sin(d), math.cos(d))))
    M = Matrix((ax, ay, ax.cross(ay))).transposed().to_4x4()
    M.translation = Vector(_world((0.0, 0.90 * math.cos(d), DISPLAY_Z + 0.90 * math.sin(d)), at))
    c.matrix_world = M
    for q in ("camera", "diffuse", "transmission", "volume_scatter", "shadow"):
        setattr(c, f"visible_{q}", False)
    OBJ["card"] = c


def _dir(v):
    return (-v[0], -v[1], v[2])


def mt_box(name, size, loc, m):
    import setkit as sk
    return sk.box(name, size, loc, m)


def show(on):
    """The close set-up in the picture, or away with it (what the display throws on the wool is the stage's own halo)."""
    if not OBJ:
        return
    for k in ("cloth", "fibres", "stack", "card"):
        OBJ[k].hide_render = not on
    for o, w in OBJ["lamps"].values():
        o.data.energy, o.hide_render = w if on else 0.0, not on
