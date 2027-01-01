"""What somebody holds or has on them besides clothes: a plain phone, a clean dressing round a hand. Blender, numpy only.

Everything is placed by the posed hand itself (its joints and its skin), so it sits where the hand is in every posture.
cast_spec.json, in a pose: "holds": {"right": "phone"}, "dressing": "left". No brand, no wound, nothing printed.
"""
import bpy
import numpy as np

unit = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-12)            # noqa: E731


def skin_of(body):
    """The posed skin in world axes, and the joint that leads each point."""
    dg = bpy.context.evaluated_depsgraph_get()
    off = [m for m in body.modifiers if m.type == "MASK" and m.show_viewport]
    for m in off:                                                  # all of it, in its own order
        m.show_viewport = False
    dg.update()
    e = body.evaluated_get(dg)
    me = e.to_mesh()
    P = np.empty(3 * len(me.vertices), np.float32)
    me.vertices.foreach_get("co", P)
    P = P.reshape(-1, 3).astype(float) @ np.array(body.matrix_world.to_3x3()).T + np.array(body.matrix_world.translation)
    e.to_mesh_clear()
    for m in off:
        m.show_viewport = True
    names = [g.name for g in body.vertex_groups]
    lead = [names[max(v.groups, key=lambda g: g.weight).group] if len(v.groups) else "" for v in body.data.vertices]
    return P, np.array(lead)


def hand_frame(rig, sd):
    """Wrist, and three directions of a hand: along to the middle knuckle, across to the index side, out of the palm."""
    at = lambda n: np.array(rig.matrix_world @ rig.pose.bones[f"{n}_{sd}"].head)      # noqa: E731
    w, m = at("hand"), at("middle_01")
    a = unit(m - w)
    c = at("index_01") - at("pinky_01")
    c = unit(c - a * (c @ a))
    p = np.cross(a, c) if sd == "l" else np.cross(c, a)            # the side the fingers close to (measured on all eight people)
    return w, a, c, p, float(np.linalg.norm(m - w))


def material(name, rgb, rough, **k):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    for n, v in k.items():
        b.inputs[n.replace("_", " ")].default_value = v
    return m


def add(name, V, F, mats, which=None, smooth=True, uv=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    for m in mats:
        me.materials.append(m)
    if which is not None:
        me.polygons.foreach_set("material_index", np.asarray(which, np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(F), smooth))
    if uv is not None:
        lay = me.uv_layers.new(name="cloth")
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", idx)
        lay.uv.foreach_set("vector", np.asarray(uv, np.float32)[idx].ravel())
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


# ------------------------------------------------------------------------------------------------ the phone
SIZE = (0.0715, 0.1475, 0.0079)


def slab(size=SIZE, r=0.0095, edge=0.0016, n=9):
    """A rounded slab, its screen up (+z), long side along y. Returns points, faces and which faces are the screen."""
    w, h, t = size
    a = np.linspace(0, np.pi / 2, n)
    q = np.concatenate([np.stack([cx + r * np.cos(a + k * np.pi / 2), cy + r * np.sin(a + k * np.pi / 2)], 1) for k, (cx, cy) in
                        enumerate([(w / 2 - r, h / 2 - r), (-w / 2 + r, h / 2 - r), (-w / 2 + r, -h / 2 + r), (w / 2 - r, -h / 2 + r)])])
    k = len(q)
    c = 1 - edge * np.array([2 / w, 2 / h])
    f = lambda s: q * (1 - s * (1 - c))                            # noqa: E731
    rings = [(f(1), -t / 2), (f(0.35), -t / 2 + edge * 0.35), (q, -t / 2 + edge), (q, t / 2 - edge), (f(0.35), t / 2 - edge * 0.35), (f(1), t / 2), (f(2.1), t / 2), (f(2.1), t / 2 - 0.0001)]
    V = np.vstack([np.c_[p, np.full(k, z)] for p, z in rings])
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rings) - 1) for j in range(k)]
    which = [0] * len(F)
    F += [tuple(range(k))[::-1], tuple(range((len(rings) - 1) * k, len(rings) * k))]
    return V, F, which + [0, 1]


def phone(name, M, glow=0.0):
    """A plain dark phone with the 4 x 4 matrix M. glow: how strongly its screen shines (W per m2); off in the cast's own files."""
    V, F, which = slab()
    case = material("phone case", (0.012, 0.013, 0.015), 0.38)
    glass = material("phone screen", (0.004, 0.0045, 0.005), 0.08)
    b = glass.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (0.66, 0.82, 1.0, 1)
    b.inputs["Emission Strength"].default_value = glow
    o = add(name, V, F, [case, glass], which)
    o.data.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    from mathutils import Matrix
    o.matrix_world = Matrix(M)
    return o


def in_hand(rig, sd, how="read"):
    """Where a phone lies in a hand: read, or held to the ear."""
    w, a, c, p, L = hand_frame(rig, sd)
    lean = np.radians(28 if how == "read" else 62)                 # its top between the index side and the fingertips
    up = unit(c * np.cos(lean) + a * np.sin(lean))
    z = unit(p)
    x = np.cross(up, z)
    at = w + a * L * 1.02 + c * 0.012 + p * 0.027
    if how != "read":                                              # flat fingers behind it, its upper end at their tips
        up = unit(up + 0.10 * p)
        z = unit(p - up * (p @ up))
        x, at = np.cross(up, z), w + a * L * 1.02 + c * 0.006 + p * 0.0265
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, up, z, at
    return M


def between(rig):
    """A phone held in both hands: between the two palms, its screen to the face."""
    f = {sd: hand_frame(rig, sd) for sd in "lr"}
    grip = {sd: w + a * L * 1.02 + c * 0.008 - p * 0.016 for sd, (w, a, c, p, L) in f.items()}
    x = unit(grip["l"] - grip["r"])
    at = (grip["l"] + grip["r"]) / 2
    eyes = np.array(rig.matrix_world @ rig.pose.bones["head"].head) + [0, 0, 0.05]
    z = unit(eyes - at)
    z = unit(z - x * (z @ x))
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, at + z * 0.006
    return M


# ------------------------------------------------------------------------------------------------ the torch
def torch(name, rig, sd):
    """A plain black torch in a closed hand, its head past the index finger; and its beam, off until somebody gives it power."""
    w, a, c, p, L = hand_frame(rig, sd)
    at, z = w + a * L * 0.86 + p * 0.026, unit(c + 0.10 * a)        # across the palm, under the curled fingers
    x = unit(np.cross(z, p))
    y = np.cross(z, x)
    prof = [(-0.082, 0.0), (-0.082, 0.0112), (-0.080, 0.0128), (-0.060, 0.0130), (-0.058, 0.0122), (0.040, 0.0122), (0.044, 0.0132), (0.060, 0.0168), (0.088, 0.0172), (0.090, 0.0160), (0.0895, 0.0140), (0.084, 0.0138), (0.084, 0.0)]
    n = 40
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V = np.vstack([at + z * h + r * (np.cos(t)[:, None] * x + np.sin(t)[:, None] * y) for h, r in prof])
    F, which = [], []
    for i in range(len(prof) - 1):
        for j in range(n):
            F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
            which.append(int(i == len(prof) - 2))
    glass = material("torch glass", (0.6, 0.62, 0.62), 0.12)
    b = glass.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (1.0, 0.97, 0.90, 1), 0.0
    o = add(name, V, F, [material("torch", (0.011, 0.011, 0.012), 0.42), glass], which)
    from mathutils import Matrix
    lamp = bpy.data.lights.new(f"{name}_beam", "SPOT")
    lamp.energy, lamp.spot_size, lamp.spot_blend, lamp.shadow_soft_size, lamp.color = 0.0, np.radians(34), 0.7, 0.012, (1.0, 0.96, 0.88)
    q = bpy.data.objects.new(lamp.name, lamp)
    bpy.context.scene.collection.objects.link(q)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = y, x, -z, at + z * 0.093           # a lamp shines along its own -z
    q.matrix_world = Matrix(M)
    return [o, q]


# ------------------------------------------------------------------------------------------------ the dressing
def reach(Q, n):
    """Distance from the origin to the convex outline of flat points, in n directions."""
    u = np.stack([np.cos(t := np.linspace(0, 2 * np.pi, n, endpoint=False)), np.sin(t)], 1)
    h = (Q @ u.T).max(0)                                           # how far the points reach in every direction
    c = u @ u.T
    return np.where(c > 0.05, h[None] / np.maximum(c, 0.05), np.inf).min(1)


def dressing(rig, body, sd, wide=0.050, layer=0.00075, seed=4):
    """A gauze bandage wound round palm and wrist in a figure of eight, the fingers free from their middle joints on."""
    P, lead = skin_of(body)
    w, a, c, p, L = hand_frame(rig, sd)
    p = -p
    near = np.linalg.norm(P - w, axis=1) < 0.20
    own = np.array([n.endswith(f"_{sd}") and (n.startswith(("hand", "lowerarm", "wrist")) or "metacarpal" in n or any(
        n.startswith(f"{f}_01") for f in ("index", "middle", "ring", "pinky"))) for n in lead])
    ball = np.array([n.startswith("thumb_01") and n.endswith(f"_{sd}") for n in lead])
    Q = P[near & (own | ball)] - w
    thumb = ball[near & (own | ball)]
    s, y, z = Q @ a, Q @ c, Q @ p
    S = np.arange(-0.050, L + 0.034, 0.004)
    n = 120
    R = []
    mid = np.array([np.median(y[np.abs(s) < 0.04]), np.median(z[np.abs(s) < 0.04])])
    for v in S:                                                    # the hand's girth, station by station; gauze bridges its hollows
        m = (np.abs(s - v) < 0.008) & ~(thumb & (v > 0.032))
        R.append(reach(np.c_[y[m], z[m]] - mid, n) if m.sum() > 12 else R[-1])
    R = np.array(R)
    for _ in range(3):
        R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
        R = (np.roll(R, 1, 1) + 2 * R + np.roll(R, -1, 1)) / 4
    # the way of the strip: where its middle is along the hand, turn by turn
    k = L / 0.095
    way = [(0, -0.012), (1.2, -0.004), (1.75, 0.040 * k), (2.25, 0.084 * k), (3.3, 0.088 * k), (3.85, 0.046 * k), (4.4, 0.006), (5.0, 0.004), (5.55, 0.046 * k), (6.1, 0.072 * k),
           (7.1, 0.074 * k), (7.7, 0.038 * k), (8.25, -0.002), (9.35, -0.006)]
    t = np.linspace(0, way[-1][0], int(way[-1][0] * 96))
    sc = np.interp(t, *np.array(way).T)
    for _ in range(14):
        sc[1:-1] = (sc[:-2] + 2 * sc[1:-1] + sc[2:]) / 4
    th = (t * 2 * np.pi + (0.6 if sd == "l" else 2.4)) * (1 if sd == "l" else -1)
    rng = np.random.default_rng(seed)
    ph = rng.random((7, 2)) * 6.28
    H = np.zeros((len(S), n))                                      # how thick the bandage already is
    look = lambda F_, x, q: _bilinear(F_, (x - S[0]) / 0.004, q / (2 * np.pi) * n)      # noqa: E731
    cross = np.linspace(-0.5, 0.5, 11)
    r0 = look(R, sc, th)
    ds, dt = np.gradient(sc), np.gradient(th) * r0
    size = np.hypot(ds, dt)
    run = np.cumsum(size)
    V, uv = [], []
    for i in range(len(t)):
        x = np.clip(sc[i] + cross * wide * dt[i] / size[i] * np.sign(dt[i]), S[0], S[-1])
        q = th[i] - cross * wide * ds[i] / size[i] / r0[i] * np.sign(dt[i])
        pull = sum(np.sin(cross * (26 + 9 * j) + run[i] * (38 + 17 * j) * (0.2 if j < 4 else 1) + ph[j, 0]) / (j + 2) for j in range(7)) * 0.00032      # drawn into small folds along its length
        ends = np.clip(np.minimum(x - (sc.min() - wide / 2), sc.max() + wide / 2 - x) / 0.012, 0, 1)      # both ends close round the hand
        r = look(R, x, q) + look(H, x, q) * ends * ends * (3 - 2 * ends) + 0.0006 + pull + 0.0005 * (np.abs(cross) > 0.42)
        V.append(w[None] + a * x[:, None] + c * (mid[0] + r * np.cos(q))[:, None] + p * (mid[1] + r * np.sin(q))[:, None])
        uv.append(np.c_[np.full(11, run[i]), cross * wide])
        if i > 60:                                                 # what was laid a good half turn ago now lies beneath
            j = i - 60
            x = np.linspace(-0.5, 0.5, 21) * wide
            xs = np.clip(sc[j] + x * dt[j] / size[j] * np.sign(dt[j]), S[0], S[-1])
            qs = th[j] - x * ds[j] / size[j] / r0[j] * np.sign(dt[j])
            np.maximum.at(H, (np.round((xs - S[0]) / 0.004).astype(int), np.round(qs / (2 * np.pi) * n).astype(int) % n), 0)
            _lay(H, xs, qs, S, n, layer, t[j])
    m, V, uv = len(cross), np.vstack(V), np.vstack(uv)
    F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(t) - 1) for j in range(m - 1)]
    o = add(f"dressing_{sd}", V, F, [gauze()], uv=uv)
    md = o.modifiers.new("thick", "SOLIDIFY")
    md.thickness, md.offset = 0.0008, 0.0
    sb = o.modifiers.new("soft", "SUBSURF")
    sb.levels = sb.render_levels = 1
    return o


_LAID = {}


def _lay(H, xs, qs, S, n, layer, turn_):
    """Count a strip once per turn on every cell it covers."""
    i, j = np.round((xs - S[0]) / 0.004).astype(int), np.round(qs / (2 * np.pi) * n).astype(int) % n
    key = (id(H), int(turn_ * 2) // 2)
    done = _LAID.setdefault(key, np.zeros_like(H, bool))
    new = ~done[i, j]
    H[i[new], j[new]] += layer
    done[i, j] = True


def _bilinear(F_, x, q):
    """A value between the cells: rows end, columns go round."""
    x = np.clip(x, 0, F_.shape[0] - 1.001)
    i, j = np.floor(x).astype(int), np.floor(q).astype(int)
    f, g, n = x - i, q - j, F_.shape[1]
    return ((1 - f) * ((1 - g) * F_[i, j % n] + g * F_[i, (j + 1) % n]) + f * ((1 - g) * F_[i + 1, j % n] + g * F_[i + 1, (j + 1) % n]))


def gauze():
    """Clean white cotton gauze: a fine open weave, a little soft unevenness."""
    m = bpy.data.materials.get("gauze")
    if m:
        return m
    m = material("gauze", (0.80, 0.79, 0.755), 0.95)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0.15
    b.inputs["Subsurface Weight"].default_value = 0.10
    b.inputs["Subsurface Radius"].default_value = (0.0012, 0.0011, 0.0010)
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "cloth"
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs[0], sp.inputs[0])

    def math(op, *v):
        q = nt.nodes.new("ShaderNodeMath")
        q.operation = op
        for i, x in enumerate(v):
            if hasattr(x, "is_output"):
                nt.links.new(x, q.inputs[i])
            else:
                q.inputs[i].default_value = x
        return q.outputs[0]
    f = 2 * np.pi / 0.0011
    weave = math("MAXIMUM", math("ABSOLUTE", math("SINE", math("MULTIPLY", sp.outputs[0], f / 2))), math("ABSOLUTE", math("SINE", math("MULTIPLY", sp.outputs[1], f / 2))))
    ns = nt.nodes.new("ShaderNodeTexNoise")
    nt.links.new(uv.outputs[0], ns.inputs["Vector"])
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 420, 3
    h = math("ADD", math("MULTIPLY", weave, 0.00016), math("MULTIPLY", ns.outputs[0], 0.00030))
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bp.inputs["Distance"].default_value = 1.0
    nt.links.new(h, bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def give(cid, pose, spec, holder, rig, body):
    """Everything a pose of cast_spec.json puts in or on somebody's hands."""
    out = []
    for side, what in spec.get("holds", {}).items():
        if what == "torch":
            out += torch(f"{cid}_torch", rig, side[0])
            continue
        out.append(phone(f"{cid}_phone", between(rig) if side == "both" else in_hand(rig, side[0], "ear" if what == "phone at the ear" else "read")))
    if spec.get("dressing"):
        out.append(dressing(rig, body, spec["dressing"][0]))
        out[-1].name = f"{cid}_dressing"
    bpy.context.view_layer.update()
    for o in out:
        m = o.matrix_world.copy()
        o.parent = holder
        o.matrix_parent_inverse = holder.matrix_world.inverted()
        o.matrix_world = m
    return out
