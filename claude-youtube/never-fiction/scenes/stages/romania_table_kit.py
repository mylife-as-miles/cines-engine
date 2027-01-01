"""romania_table_kit: the parts the three home places share (romania_table, her_kitchen, suitcase_hall).

Meshes from numpy (lathes, sweeps, heightfields, lofts), shader helpers (copied from the last film's girl_room_mats so that these
places own their copy), the painter's pictures, and cloth that is really draped: `drape` runs Blender's cloth solver once and keeps
the settled points in out/stages/romania_table/cache, so a build after the first costs nothing. Metres, z up, floor at z = 0.
"""
import hashlib
import json
import math
import os
import subprocess

import bpy  # first
import numpy as np
from mathutils import Matrix, Vector

from romania_table_shape import fractal, noise, smooth  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "out", "stages", "romania_table"))
CACHE = os.path.join(OUT, "cache")
GFXPY = os.environ.get("GFXPY", "/root/venv-gfx/bin/python")
M = {}
GOLD, CANDLE, SNOW = (1.0, 0.76, 0.47), (1.0, 0.69, 0.37), (0.235, 0.450, 1.0)


# ---------------------------------------------------------------- meshes
def link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), turn=0.0, parent=None, tilt=(0.0, 0.0)):
    h = bpy.data.objects.new(name, None)
    h.location, h.rotation_euler = loc, (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(turn))
    return link(h, parent)


def mesh(name, V, F, m=None, smooth_=True, uv=None, parent=None, tone=None):
    """A mesh from points and faces (one int array per face size, or a list of tuples). `uv`: one pair per point. `tone`: one number
    per point, read in a shader through the attribute 'tone'."""
    V = np.asarray(V, np.float32).reshape(-1, 3)
    if isinstance(F, np.ndarray):
        F = [F]
    if F and not isinstance(F[0], np.ndarray):
        by = {}
        for f in F:
            by.setdefault(len(f), []).append(f)
        F = [np.array(v, np.int32) for v in by.values()]
    F = [np.asarray(f, np.int32) for f in F if len(f)]
    loops = np.concatenate([f.ravel() for f in F])
    sizes = np.concatenate([np.full(len(f), f.shape[1], np.int32) for f in F])
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    me.loops.add(len(loops))
    me.loops.foreach_set("vertex_index", loops)
    me.polygons.add(len(sizes))
    me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.full(len(sizes), bool(smooth_)))
    if uv is not None:
        lay = me.uv_layers.new(name="UVMap")
        lay.data.foreach_set("uv", np.asarray(uv, np.float32)[loops].ravel())
    if tone is not None:
        at = me.attributes.new("tone", "FLOAT", "POINT")
        at.data.foreach_set("value", np.asarray(tone, np.float32).ravel())
    if m is not None:
        me.materials.append(m)
    return link(bpy.data.objects.new(name, me), parent)


def copy(ob, name, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, parent=None):
    """Another one of the same mesh (no more memory)."""
    o = bpy.data.objects.new(name, ob.data)
    for mo in ob.modifiers:
        q = o.modifiers.new(mo.name, mo.type)
        for p in mo.bl_rna.properties:
            if not p.is_readonly and p.identifier not in ("name", "type"):
                try:
                    setattr(q, p.identifier, getattr(mo, p.identifier))
                except (AttributeError, TypeError):
                    pass
    o.location, o.rotation_euler = loc, rot
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return link(o, parent)


def grid_faces(nu, nv, wrap=False):
    """Quads of a grid of nv rows of nu points; `wrap` closes the rows."""
    i = np.arange(nu if wrap else nu - 1)
    j = np.arange(nv - 1)[:, None]
    a = j * nu + i
    b = j * nu + (i + 1) % nu
    return np.stack([a, b, b + nu, a + nu], -1).reshape(-1, 4).astype(np.int32)


def lathe_geo(P, n=96, jitter=None):
    """A profile [(r, z), ...] turned round z. r = 0 at an end closes it in a point. `jitter(a, z)` -> factor on r."""
    V, F4, F3 = [], [], []
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    last, count = None, 0
    for r, z in P:
        if r < 1e-7:
            V.append(np.array([[0.0, 0.0, z]]))
            ring = (count, 1)
        else:
            k = 1.0 if jitter is None else jitter(a, z)
            V.append(np.stack([r * k * np.cos(a), r * k * np.sin(a), np.full(n, z)], 1))
            ring = (count, n)
        count += ring[1]
        if last is not None:
            i, i1 = np.arange(n), (np.arange(n) + 1) % n
            if last[1] == n and ring[1] == n:
                F4.append(np.stack([last[0] + i, last[0] + i1, ring[0] + i1, ring[0] + i], 1))
            elif last[1] == n:
                F3.append(np.stack([last[0] + i, last[0] + i1, np.full(n, ring[0])], 1))
            elif ring[1] == n:
                F3.append(np.stack([np.full(n, last[0]), ring[0] + i1, ring[0] + i], 1))
        last = ring
    F = ([np.concatenate(F4)] if F4 else []) + ([np.concatenate(F3)] if F3 else [])
    q = np.asarray(P, float)
    if q[0, 0] < 1e-7 and q[-1, 0] < 1e-7 and np.sum((q[1:, 0] ** 2 + q[:-1, 0] ** 2) * np.diff(q[:, 1])) < 0:
        F = [f[:, ::-1] for f in F]                                 # a solid drawn from the inside out: its outside must be outside, or glass turns to chrome
    return np.concatenate(V), F


def lathe(name, P, m, n=96, parent=None, jitter=None, smooth_=True):
    V, F = lathe_geo(P, n, jitter)
    return mesh(name, V, F, m, smooth_, parent=parent)


def curve(P, n=8):
    """A smooth line through the points (Catmull-Rom), n steps a span. Any dimension."""
    P = np.asarray(P, float)
    w = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    k = np.linspace(0, len(P) - 1, (len(P) - 1) * n + 1)
    i = np.minimum(k.astype(int), len(P) - 2)
    t = (k - i)[:, None]
    a, b, c, d = w[i], w[i + 1], w[i + 2], w[i + 3]
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - 3 * c + d - a) * t ** 3)


def rrect(w, h, r, seg=4):
    """A rounded rectangle, counter-clockwise, about the middle."""
    r = min(r, w / 2 - 1e-5, h / 2 - 1e-5)
    out = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(seg + 1):
            t = math.radians(a + 90 * k / seg)
            out.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return np.array(out)


def ring(r, n=16):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.stack([r * np.cos(a), r * np.sin(a)], 1)


def sweep_geo(path, section, scale=None, up=(0, 0, 1), closed=False, caps=True):
    """A section (k, 2) or one per point (n, k, 2) carried along a path. The section's first axis lies across, its second toward `up`."""
    P = np.asarray(path, float)
    n = len(P)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    S = np.asarray(section, float)
    if S.ndim == 2:
        S = np.broadcast_to(S, (n,) + S.shape)
    if scale is not None:
        scale = np.asarray(scale, float)
        S = S * (scale[:, None, None] if scale.ndim == 1 else scale[:, None, :])
    k = S.shape[1]
    u = np.asarray(up, float)
    V = np.empty((n, k, 3))
    for i in range(n):
        side = np.cross(T[i], u)
        if np.linalg.norm(side) < 1e-6:
            side = np.cross(T[i], (1.0, 0.0, 0.0))
        side /= np.linalg.norm(side)
        v = np.cross(side, T[i])
        u = v                                                       # the frame is carried on, so it never flips
        V[i] = P[i] + S[i][:, :1] * side + S[i][:, 1:] * v
    F = [grid_faces(k, n + 1 if closed else n, wrap=True) % (n * k)]
    F[0] = F[0][:, ::-1]
    if caps and not closed:
        F.append(np.arange(k, dtype=np.int32)[None])
        F.append((np.arange(k, dtype=np.int32)[::-1] + (n - 1) * k)[None])
    return V.reshape(-1, 3), F


def sweep(name, path, section, m, scale=None, up=(0, 0, 1), closed=False, caps=True, parent=None):
    V, F = sweep_geo(path, section, scale, up, closed, caps)
    return mesh(name, V, F, m, True, parent=parent)


def tube(name, path, r, m, n=10, parent=None, closed=False):
    r = np.asarray(r, float)
    return sweep(name, path, ring(1.0, n), m, scale=np.full(len(path), r) if r.ndim == 0 else r, parent=parent, closed=closed)


def join(parts):
    """[(V, F), ...] -> one (V, F)."""
    V, by, n = [], {}, 0
    for v, f in parts:
        v = np.asarray(v, np.float32).reshape(-1, 3)
        V.append(v)
        for q in (f if isinstance(f, list) else [f]):
            q = np.asarray(q, np.int32)
            by.setdefault(q.shape[1], []).append(q + n)
        n += len(v)
    return np.concatenate(V), [np.concatenate(q) for q in by.values()]


def place(V, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    R = np.array(Matrix.Identity(3) if rot == (0, 0, 0) else (Matrix.Rotation(rot[2], 3, "Z") @ Matrix.Rotation(rot[1], 3, "Y") @ Matrix.Rotation(rot[0], 3, "X")))
    return (np.asarray(V, float) * np.asarray(scale)) @ R.T + np.asarray(loc, float)


def place_all(V, F, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    return place(V, loc, rot, scale), F


def block_geo(size, loc=(0, 0, 0), rot=(0, 0, 0)):
    sx, sy, sz = (s / 2 for s in size)
    V = np.array([(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)])
    F = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], np.int32)
    return place(V, loc, rot), [F]


def soften(ob, width=0.003, seg=3, angle=35):
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = width, seg, "ANGLE", math.radians(angle)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    ob.data.polygons.foreach_set("use_smooth", np.ones(len(ob.data.polygons), bool))
    return ob


def block(name, size, loc, m, bevel=0.003, rot=(0, 0, 0), parent=None, seg=3):
    """A box about `loc`; its own coordinates are centred (wood grain runs along its x unless the material says otherwise)."""
    V, F = block_geo(size)
    ob = mesh(name, V, F, m, False, parent=parent)
    ob.location, ob.rotation_euler = loc, rot
    return soften(ob, bevel, seg) if bevel else ob


def span(name, x, y, z, m, bevel=0.003, parent=None):
    """A box from its ranges."""
    c = [(q[0] + q[1]) / 2 for q in (x, y, z)]
    return block(name, [abs(q[1] - q[0]) for q in (x, y, z)], c, m, bevel, parent=parent)


def solid(ob, t, offset=-1.0):
    s = ob.modifiers.new("thick", "SOLIDIFY")
    s.thickness, s.offset = t, offset
    return ob


def subdiv(ob, levels=1):
    s = ob.modifiers.new("subdiv", "SUBSURF")
    s.levels = s.render_levels = levels
    return ob


def ball_geo(r=1.0, nu=48, nv=24):
    """A sphere as a lathe (points at both ends)."""
    t = np.linspace(-np.pi / 2, np.pi / 2, nv + 1)
    return lathe_geo([(0.0 if i in (0, nv) else r * math.cos(a), r * math.sin(a)) for i, a in enumerate(t)], nu)


# ---------------------------------------------------------------- pictures
def textures(names):
    """The painter's pictures by name -> path, painted now if they are missing or older than the painter."""
    folder = os.path.join(CACHE, "tex")
    src = [os.path.join(HERE, f) for f in ("romania_table_tex.py", "romania_table_shape.py")]
    mark = os.path.join(folder, "painted.json")
    done = json.load(open(mark)) if os.path.exists(mark) else {}
    code = open(src[0]).read()
    want = {}
    for n in names:                                                # each picture is repainted only when its own code changes
        a = code.find(f"\ndef {n}(")
        b = code.find("\ndef ", a + 5)
        want[n] = hashlib.sha1((code[a:b] + open(src[1]).read()).encode()).hexdigest()[:12]
    todo = [n for n in names if done.get(n) != want[n]]
    if todo:
        print("TEX painting", *todo, flush=True)
        subprocess.run([GFXPY, "-I", src[0], folder, *todo], check=True)
        done.update({n: want[n] for n in todo})
        json.dump(done, open(mark, "w"))
    return folder


def picture(name, data=False):
    """One of the painter's pictures as a Blender image."""
    key = name + ("|d" if data else "")
    im = bpy.data.images.get(key)
    if im is None:
        im = bpy.data.images.load(os.path.join(CACHE, "tex", name + ".png"))
        im.name = key
        im.colorspace_settings.name = "Non-Color" if data else "sRGB"
        im.alpha_mode = "CHANNEL_PACKED"
    return im


# ---------------------------------------------------------------- shader helpers
def new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]


def node(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k in n.inputs:
            n.inputs[k].default_value = v
        else:
            setattr(n, k, v)
    return n


def put(nt, v, sock):
    """A number, a colour or a socket into a socket."""
    if isinstance(v, (int, float)):
        if sock.type in ("RGBA", "VECTOR"):
            sock.default_value = (v,) * len(sock.default_value)
        else:
            sock.default_value = v
    elif isinstance(v, (tuple, list)):
        sock.default_value = (*v[:3], 1.0) if sock.type == "RGBA" else v
    else:
        nt.links.new(v, sock)


def math_(nt, op, a, b=0.0, clamp=False, c=None):
    n = node(nt, "ShaderNodeMath", operation=op)
    n.use_clamp = clamp
    put(nt, a, n.inputs[0])
    put(nt, b, n.inputs[1])
    if c is not None:
        put(nt, c, n.inputs[2])
    return n.outputs[0]


def add(nt, a, b):
    return math_(nt, "ADD", a, b)


def mul(nt, a, b):
    return math_(nt, "MULTIPLY", a, b)


def sub(nt, a, b):
    return math_(nt, "SUBTRACT", a, b)


def ramp(nt, v, a, b, c=0.0, d=1.0, soft=False):
    n = node(nt, "ShaderNodeMapRange")
    if soft:
        n.interpolation_type = "SMOOTHSTEP"
    for k, q in (("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
        put(nt, q, n.inputs[k])
    put(nt, v, n.inputs["Value"])
    return [o for o in n.outputs if o.enabled][0]


def mix(nt, f, a, b, blend="MIX"):
    n = node(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    fs = [i for i in n.inputs if i.name == "Factor" and i.type == "VALUE"][0]
    sa = [i for i in n.inputs if i.name == "A" and i.type == "RGBA"][0]
    sb = [i for i in n.inputs if i.name == "B" and i.type == "RGBA"][0]
    put(nt, f, fs)
    put(nt, a, sa)
    put(nt, b, sb)
    return [o for o in n.outputs if o.type == "RGBA"][0]


def obj(nt):
    return node(nt, "ShaderNodeTexCoord").outputs["Object"]


def gen(nt):
    return node(nt, "ShaderNodeTexCoord").outputs["Generated"]


def uvs(nt):
    return node(nt, "ShaderNodeTexCoord").outputs["UV"]


def world_pos(nt):
    return node(nt, "ShaderNodeNewGeometry").outputs["Position"]


def rand(nt):
    """A number of its own for every object (0..1)."""
    return node(nt, "ShaderNodeObjectInfo").outputs["Random"]


def tone(nt):
    n = node(nt, "ShaderNodeAttribute")
    n.attribute_name = "tone"
    return n.outputs["Fac"]


def xyz(nt, v):
    s = node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(v, s.inputs[0])
    return s.outputs[0], s.outputs[1], s.outputs[2]


def vec(nt, x=0.0, y=0.0, z=0.0):
    c = node(nt, "ShaderNodeCombineXYZ")
    for q, s in zip((x, y, z), c.inputs):
        put(nt, q, s)
    return c.outputs[0]


def moved(nt, v, scale=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0)):
    mp = node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    put(nt, loc, mp.inputs["Location"])
    mp.inputs["Rotation"].default_value = rot
    nt.links.new(v, mp.inputs["Vector"])
    return mp.outputs[0]


def nz(nt, v, scale, detail=2.0, rough=0.5, stretch=None, offset=None):
    """Noise, about 0.25 .. 0.75. `offset` may be a socket (a value of each object's own)."""
    n = node(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = scale, detail, rough
    if stretch or offset is not None:
        mp = node(nt, "ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch or (1, 1, 1)
        if offset is not None:
            if isinstance(offset, (tuple, list)):
                mp.inputs["Location"].default_value = offset
            else:
                nt.links.new(vec(nt, mul(nt, offset, 17.0), mul(nt, offset, 31.0), mul(nt, offset, 5.0)), mp.inputs["Location"])
        nt.links.new(v, mp.inputs["Vector"])
        v = mp.outputs[0]
    nt.links.new(v, n.inputs["Vector"])
    return n.outputs[0]


def cells(nt, v, scale, feature="F1", jitter=1.0):
    n = node(nt, "ShaderNodeTexVoronoi", feature=feature)
    n.inputs["Scale"].default_value = scale
    n.inputs["Randomness"].default_value = jitter
    nt.links.new(v, n.inputs["Vector"])
    return n.outputs["Distance"]


def bump(nt, b, h, strength, distance, under=None, sock="Normal"):
    n = node(nt, "ShaderNodeBump")
    n.inputs["Strength"].default_value, n.inputs["Distance"].default_value = strength, distance
    put(nt, h, n.inputs["Height"])
    if under is not None:
        nt.links.new(under, n.inputs["Normal"])
    if b is not None:
        nt.links.new(n.outputs[0], b.inputs[sock])
    return n.outputs[0]


def image(nt, name, v, data=False, extend="REPEAT"):
    """A picture node read at the vector `v` (0..1 across the picture). Returns (colour, alpha)."""
    t = node(nt, "ShaderNodeTexImage")
    t.image, t.extension, t.interpolation = picture(name, data), extend, "Cubic" if data else "Linear"
    nt.links.new(v, t.inputs["Vector"])
    return t.outputs["Color"], t.outputs["Alpha"]


def facing(nt, blend=0.5):
    n = node(nt, "ShaderNodeLayerWeight")
    n.inputs["Blend"].default_value = blend
    return n.outputs["Facing"]


def up_facing(nt):
    return xyz(nt, node(nt, "ShaderNodeNewGeometry").outputs["Normal"])[2]


def ao(nt, distance=0.05, samples=4):
    n = node(nt, "ShaderNodeAmbientOcclusion", samples=samples)
    n.inputs["Distance"].default_value = distance
    return n.outputs["AO"]


def shade(nt, c, k):
    """A colour times a number."""
    return mix(nt, 1.0, c, vec(nt, k, k, k), "MULTIPLY")


def set_(b, **kw):
    for k, v in kw.items():
        b.inputs[{"rough": "Roughness", "metal": "Metallic", "spec": "Specular IOR Level", "coat": "Coat Weight", "coat_rough": "Coat Roughness",
                  "sheen": "Sheen Weight", "sheen_rough": "Sheen Roughness", "sss": "Subsurface Weight", "sss_scale": "Subsurface Scale", "ior": "IOR",
                  "glass": "Transmission Weight", "aniso": "Anisotropic", "glow": "Emission Strength"}[k]].default_value = v


def glow_mat(name, rgb, strength, sampled=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    e = node(nt, "ShaderNodeEmission")
    put(nt, rgb, e.inputs["Color"])
    put(nt, strength, e.inputs["Strength"])
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "AUTO" if sampled else "NONE"
    return m


def light(name, kind, loc, rgb, watts, aim=None, **kw):
    li = bpy.data.lights.new(name, kind)
    li.color, li.energy = rgb, watts
    for k, v in kw.items():
        setattr(li, k, v)
    o = link(bpy.data.objects.new(name, li))
    o.location = loc
    if aim is not None:
        o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def glow_round_lights(threshold=1.3, strength=0.35, size=0.45):
    """What a lens does to a flame: a faint halo round whatever is brighter than the cloth can be."""
    sc = bpy.context.scene
    tree = bpy.data.node_groups.new("halo", "CompositorNodeTree")
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl, gl, out = tree.nodes.new("CompositorNodeRLayers"), tree.nodes.new("CompositorNodeGlare"), tree.nodes.new("NodeGroupOutput")
    rl.scene = sc
    tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
    tree.links.new(gl.outputs[0], out.inputs["Image"])
    for s, v in (("Type", "Fog Glow"), ("Quality", "High"), ("Threshold", threshold), ("Strength", strength), ("Size", size), ("Saturation", 1.0)):
        gl.inputs[s].default_value = v
    sc.compositing_node_group = tree
    sc.render.use_compositing = True


# ---------------------------------------------------------------- one set, many pictures
def shown(tag, state):
    """Is a thing marked `tag` there in `state`? Both are words; one word in common is enough, a word with a minus keeps it away."""
    tag, state = set(tag.split()), set(state.split())
    return bool(tag & state) and not any("-" + s in tag for s in state)


def only(tag, fn):
    """Run a builder and mark what it makes: it is there only for cameras whose `state` shares a word with `tag` ("night dusk -reach")."""
    import romania_table_layers as la
    was, n = set(bpy.data.objects), len(la.MOVING)
    r = fn()
    for o in set(bpy.data.objects) - was:
        o["only"] = tag
    for it in la.MOVING[n:]:
        it["only"] = it["only"] or tag
    return r


def carried(R, fn):
    """Run a builder, then carry everything it made by the matrix R: a door swung open, a road brought to stand before another house."""
    was = set(bpy.data.objects)
    r = fn()
    for o in set(bpy.data.objects) - was:
        if o.parent is None:
            o.matrix_basis = R @ o.matrix_basis
    return r


def spot(who, at, facing, name=None):
    """A place kept free for a person: feet at `at` (z = the floor; for one who sits the floor under the seat), looking along `facing`
    degrees from +y, counter-clockwise. The cast stand on z = 0 and look along -y, so this empty's turn is what their holder takes."""
    n = name or f"{who}_spot"
    o = bpy.data.objects.get(n) or empty(n)
    o.location, o.rotation_euler = at, (0, 0, math.radians(facing + 180))
    o["who"], o["facing"] = who, float(facing)
    return o


def by_camera(cameras, prepare):
    """Before each camera's picture: show what belongs to its state, take away what its `hide` names (from its eye only, the light stays as
    it was) and what its `gone` names altogether, put the markers <who>_spot where its `spots` say {who: ((x, y, z), facing)}, then prepare(name, camera)."""
    import setkit as sk
    inner = sk.render

    def render(path, *a, **kw):
        n = bpy.context.scene.camera.get("stage_camera") or next(iter(cameras))
        c = cameras[n]
        for o in bpy.data.objects:
            if o.get("gone"):
                o.hide_render, o["gone"] = False, False
            if o.get("only"):
                o.hide_render = not shown(o["only"], c.get("state", ""))
            if c.get("gone") and o.name.startswith(tuple(c["gone"])) and not o.hide_render:      # not there at all in this picture, its shadow neither
                o.hide_render, o["gone"] = True, True
            if o.get("unseen"):
                o.visible_camera, o["unseen"] = True, False
            if c.get("hide") and o.name.startswith(tuple(c["hide"])):
                o.visible_camera, o["unseen"] = False, True
        for who, (at, facing) in c.get("spots", {}).items():
            spot(who, at, facing)
            if os.environ.get("STANDIN"):
                stand_in(who, at, facing, c.get("pose", {}).get(who, ""))
        if c.get("cast") and not os.environ.get("STANDIN"):
            import home_people
            home_people.come(n, c)
        prepare(n, c)
        import romania_table_layers as la
        moved = []
        for words, by in c.get("shift", {}).items():               # {"begins begins": (dx, dy, dz)}: a thing stands a little elsewhere for this camera
            for o in [o for o in bpy.data.objects if o.parent is None and o.name.startswith(tuple(words.split()))]:
                moved.append((o, o.location.copy()))
                o.location = [p + q for p, q in zip(o.location, by)]
            for it in [it for it in la.MOVING if it["name"].startswith(tuple(words.split())) and "at" in it]:
                moved.append((it, it["at"]))
                it["at"] = tuple(p + q for p, q in zip(it["at"], by))
        bpy.context.view_layer.update()
        try:
            return inner(path, *a, **kw)
        finally:
            for o, was in moved:
                if isinstance(o, dict):
                    o["at"] = was
                else:
                    o.location = was
            for o in [o for o in bpy.data.objects if o.name.startswith("standin_")]:
                bpy.data.objects.remove(o)
    for n, c in cameras.items():                                   # every place is also marked for good: <who>_spot.<camera>
        for who, (at, facing) in c.get("spots", {}).items():
            spot(who, at, facing, f"{who}_spot.{n}")
    sk.render = render


WEAR = {"maria": ((0.420, 0.270, 0.130), (0.012, 0.010, 0.010), 1.67), "partner": ((0.090, 0.120, 0.165), (0.030, 0.020, 0.014), 1.79), "father": ((0.150, 0.085, 0.060), (0.300, 0.290, 0.270), 1.74), "friend": ((0.420, 0.300, 0.190), (0.060, 0.030, 0.016), 1.66)}


def stand_in(who, at, facing, pose=""):
    """A dressmaker's dummy in the person's colours, for framing and light only (STANDIN=1): a coat or a jumper, trousers, a head of hair seen
    from behind. Never in a picture that leaves this folder."""
    wool, hair, tall = WEAR[who]
    s = tall / 1.78
    g = spot(who, at, facing, f"standin_{who}")
    mats = []
    for q, rgb, r in (("wool", wool, 0.9), ("hair", hair, 0.45), ("legs", (0.060, 0.062, 0.070), 0.9)):
        m = bpy.data.materials.get(f"standin {who} {q}")
        if m is None:
            m, nt, b = new(f"standin {who} {q}")
            b.inputs["Base Color"].default_value = (*rgb, 1)
            set_(b, rough=r, spec=0.25)
        mats.append(m)
    sit = "sit" in pose
    zb = 0.46 if sit else 0.90
    body = [(zb - 0.02, 0.345, 0.235), (zb + 0.10, 0.350, 0.230), (zb + 0.28, 0.385, 0.235), (zb + 0.42, 0.430, 0.225), (zb + 0.52, 0.400, 0.185), (zb + 0.560, 0.200, 0.140), (zb + 0.600, 0.120, 0.125)]
    if who == "maria" and not sit:
        body = [(0.36, 0.470, 0.400), (0.62, 0.430, 0.340), (0.95, 0.360, 0.260)] + body[2:]
    P = np.array([(0, 0.02 * ((z - zb) > 0.4), z) for z, _, _ in body])
    sec = np.stack([rrect(w, d, 0.49 * min(w, d), 6) for _, w, d in body])
    sweep("standin_body", P, sec, mats[0], up=(0, 1, 0), parent=g)
    top = zb + 0.735
    for r, m, dy in (((0.084, 0.104, 0.120), mats[1], 0.0),):
        o = mesh("standin_head", *ball_geo(1.0, 32, 20), m, parent=g)
        o.location, o.scale = (0, dy - 0.01, top), r
    if who in ("maria", "friend"):                                 # long hair down the back
        H = np.array([(0, 0.060, top + 0.03), (0, 0.095, top - 0.12), (0, 0.120, top - 0.30), (0, 0.125, top - 0.44)])
        sweep("standin_hair", H, np.stack([rrect(w, 0.05, 0.02, 4) for w in (0.16, 0.20, 0.21, 0.16)]), mats[1], up=(0, 1, 0), parent=g)
    for sd in (-1, 1):
        a = [(sd * 0.205, 0.0, zb + 0.49), (sd * 0.245, 0.02, zb + 0.22), (sd * 0.225, -0.08, zb - 0.03)]
        if "phone" in pose and sd == -1:                           # their right hand, at the ear
            a = [(sd * 0.205, 0.0, zb + 0.49), (sd * 0.270, -0.10, zb + 0.30), (sd * 0.105, -0.03, top - 0.03)]
        if "reach" in pose and sd == -1:
            a = [(sd * 0.205, 0.0, zb + 0.49), (sd * 0.240, -0.20, zb + 0.34), (sd * 0.150, -0.46, zb + 0.32)]
        tube("standin_arm", curve(a, 8), np.linspace(0.056, 0.036, 17), mats[0], 14, parent=g)
        if sit:
            leg = [(sd * 0.095, 0.0, 0.50), (sd * 0.115, -0.42, 0.50), (sd * 0.115, -0.44, 0.06)]
        else:
            leg = [(sd * 0.085, 0.0, zb), (sd * 0.095, -0.01, 0.48), (sd * 0.105, 0.02, 0.05)]
        tube("standin_leg", curve(leg, 8), np.linspace(0.085, 0.058, 17), mats[2], 14, parent=g)
        block("standin_shoe", (0.095, 0.26, 0.07), (leg[-1][0], leg[-1][1] - 0.06, 0.035), mats[2], 0.03, parent=g)
    if not sit:
        g.scale = (s, s, s)
    return g


# ---------------------------------------------------------------- cloth
def drape(key, V, F, colliders, frames=60, pins=None, pin_to=None, cloth=None, collide=None, sew=None, gravity=(0, 0, -9.81), wind=None, rest=None, quiet=False, keep_every=None):
    """Let a cloth fall or hang until it is still, with Blender's own solver, and return its points. The result is kept by a hash of
    everything that goes in, so the same cloth is never draped twice.

    V, F       the cloth flat or folded, as it is before it falls; `colliders` [(V, F, thickness, friction)]
    pins       indices held in place; `pin_to` (their last places): they are drawn there over the first half of the frames
    cloth      settings by name (mass, tension_stiffness, bending_stiffness, air_damping ...); `collide` likewise
    """
    V = np.asarray(V, np.float64)
    F = [np.asarray(f, np.int32) for f in (F if isinstance(F, list) else [F])]
    h = hashlib.sha1(repr((key, frames, sorted((cloth or {}).items()), sorted((collide or {}).items()), gravity, wind)).encode())
    for a in [V, *F] + [q for c in colliders for q in (np.asarray(c[0]), *(c[1] if isinstance(c[1], list) else [c[1]]), np.array(c[2:], float))] + [np.asarray(q) for q in (pins, pin_to, sew, rest) if q is not None]:
        h.update(np.ascontiguousarray(a).tobytes())
    if rest is not None:
        h.update(b"starts where it was put")
    path = os.path.join(CACHE, f"drape_{key}_{h.hexdigest()[:12]}.npy")
    if os.path.exists(path):
        return np.load(path)
    import time
    t0 = time.time()
    sc = bpy.context.scene
    was, g0, span0 = sc.frame_current, tuple(sc.gravity), (sc.frame_start, sc.frame_end)
    sc.gravity = gravity
    sc.frame_start, sc.frame_end = 1, frames
    hidden = [o for o in sc.objects if o.modifiers]                  # nothing else is worth working out at every frame
    shown = [(m, m.show_viewport) for o in hidden for m in o.modifiers]
    for m, _ in shown:
        m.show_viewport = False
    made = []
    coll = bpy.data.collections.new("drape_" + key)
    sc.collection.children.link(coll)
    try:
        for i, c in enumerate(colliders):
            o = mesh(f"drape_body_{i}", c[0], c[1], smooth_=False)
            made.append(o)
            coll.objects.link(o)
            o.modifiers.new("c", "COLLISION")
            o.collision.thickness_outer, o.collision.cloth_friction = c[2], c[3]
            o.collision.thickness_inner = max(0.02, c[2])
            o.collision.damping = 0.6
        faces = list(F)
        ob = mesh("drape_cloth", V, faces)
        made.append(ob)
        if sew is not None:                                         # loose edges that the solver pulls shut
            me = ob.data
            n0 = len(me.edges)
            me.edges.add(len(sew))
            ev = np.empty(len(me.edges) * 2, np.int32)
            me.edges.foreach_get("vertices", ev)
            ev[2 * n0:] = np.asarray(sew, np.int32).ravel()
            me.edges.foreach_set("vertices", ev)
            me.update()
        if pins is not None:
            vg = ob.vertex_groups.new(name="pin")
            vg.add([int(i) for i in pins], 1.0, "REPLACE")
            if pin_to is not None:
                ob.shape_key_add(name="Basis")
                k = ob.shape_key_add(name="to")
                q = V.copy()
                q[np.asarray(pins)] = pin_to
                k.data.foreach_set("co", q.astype(np.float32).ravel())
                k.value = 0.0
                k.keyframe_insert("value", frame=1)
                k.value = 1.0
                k.keyframe_insert("value", frame=max(2, frames // 2))
        md = ob.modifiers.new("cloth", "CLOTH")
        st = md.settings
        st.quality, st.mass, st.air_damping = 8, 0.25, 1.0
        st.tension_stiffness = st.compression_stiffness = 15.0
        st.shear_stiffness, st.bending_stiffness = 5.0, 0.5
        for a, v in (cloth or {}).items():
            setattr(st, a, v)
        if pins is not None:
            st.vertex_group_mass = "pin"
            st.pin_stiffness = 1.0
        if sew is not None:
            st.use_sewing_springs = True
        if rest is not None:
            if ob.data.shape_keys is None:
                ob.shape_key_add(name="Basis")
            k = ob.shape_key_add(name="rest")
            k.data.foreach_set("co", np.asarray(rest, np.float32).ravel())
            k.value = 0.0                                          # a new key starts at 1 in Blender 5: the cloth would begin flat at the origin
            st.rest_shape_key = k
        cs = md.collision_settings
        cs.use_collision, cs.distance_min, cs.collision_quality = True, 0.002, 3
        for a, v in (collide or {}).items():
            setattr(cs, a, v)
        cs.collection = coll
        md.point_cache.frame_start, md.point_cache.frame_end = 1, frames
        if wind:
            w = bpy.data.objects.new("drape_wind", None)
            link(w)
            made.append(w)
            w.field.type, w.field.strength, w.field.noise = "TURBULENCE", wind, 1.0
        kept = []
        co = np.empty(len(V) * 3, np.float32)
        for f in range(1, frames + 1):
            sc.frame_set(f)
            if f == frames or (keep_every and f % keep_every == 0):
                e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
                me = e.to_mesh()
                me.vertices.foreach_get("co", co)
                e.to_mesh_clear()
                kept.append(co.reshape(-1, 3).copy())
        out = kept[-1] if not keep_every else np.stack(kept)
    finally:
        for o in made:
            d = o.data
            bpy.data.objects.remove(o)
            if d is not None and d.users == 0 and isinstance(d, bpy.types.Mesh):
                bpy.data.meshes.remove(d)
        bpy.data.collections.remove(coll)
        for m, s in shown:
            m.show_viewport = s
        sc.gravity = g0
        sc.frame_start, sc.frame_end = span0
        sc.frame_set(was)
    os.makedirs(CACHE, exist_ok=True)
    for old in os.listdir(CACHE):                                    # earlier versions of this cloth are of no use now
        if old.startswith(f"drape_{key}_") and len(old) == len(f"drape_{key}_") + 16:
            os.remove(os.path.join(CACHE, old))
    np.save(path, out)
    if not quiet:
        print(f"DRAPE {key}: {len(V)} points, {frames} frames, {time.time() - t0:.0f} s", flush=True)
    return out


def sheet(w, h, step, loc=(0, 0, 0), shake=0.0, seed=1):
    """A flat cloth: (points, faces, uv in metres, nu, nv), about its middle."""
    nu, nv = int(round(w / step)) + 1, int(round(h / step)) + 1
    u, v = np.meshgrid(np.linspace(0, w, nu), np.linspace(0, h, nv))
    z = shake * fractal(u / 0.18, v / 0.18, seed, 2) if shake else np.zeros_like(u)
    V = np.stack([u - w / 2 + loc[0], v - h / 2 + loc[1], z + loc[2]], -1).reshape(-1, 3)
    return V, grid_faces(nu, nv), np.stack([u, v], -1).reshape(-1, 2), nu, nv


def ribbon(name, path, across, w, m, parent=None, nu=7, t=0.0012, v0=0.0):
    """A strip `w` wide along a path, its weave in flat metres (u across, v along). `across`: one direction, or one for every point."""
    P = np.asarray(path, float)
    A = np.broadcast_to(np.asarray(across, float), P.shape)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    A = A - (A * T).sum(1, keepdims=True) * T
    A = A / (np.linalg.norm(A, axis=1, keepdims=True) + 1e-12)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) + v0
    u = np.linspace(0, 1, nu)
    V = P[:, None] + A[:, None] * ((u - 0.5) * w)[None, :, None]
    ob = mesh(name, V.reshape(-1, 3), grid_faces(nu, len(P)), m, uv=np.stack([np.tile(u * w, (len(P), 1)), np.repeat(s[:, None], nu, 1)], -1).reshape(-1, 2), parent=parent)
    return solid(ob, t, 0.0)


# ---------------------------------------------------------------- garments cut from flat pieces
def chain(P, step, closed=True):
    """Points along a polyline, evenly spaced, its corners kept; and for every point the segment it lies on (-1 at a corner)."""
    P = np.asarray(P, float)
    Q = np.concatenate([P, P[:1]]) if closed else P
    out, seg = [], []
    for i, (a, b) in enumerate(zip(Q[:-1], Q[1:])):
        n = max(1, int(round(np.linalg.norm(b - a) / step)))
        for j in range(n):
            out.append(a + (b - a) * j / n)
            seg.append(i if j else -1)
    if not closed:
        out.append(Q[-1])
        seg.append(-1)
    return np.array(out), np.array(seg)


def panel(outline, step, seed=1):
    """A flat piece of cloth cut along a closed outline, counter-clockwise: points (the edge first), triangles, the edge's segments."""
    from mathutils.geometry import delaunay_2d_cdt
    E, seg = chain(outline, step)
    n = len(E)
    rs = np.random.default_rng(seed)
    lo, hi = E.min(0), E.max(0)
    ys = np.arange(lo[1], hi[1], step * 0.866)
    xs = np.arange(lo[0], hi[0], step)
    G = np.array([(x + (j % 2) * step / 2, y) for j, y in enumerate(ys) for x in xs]) + rs.uniform(-0.1, 0.1, (len(xs) * len(ys), 2)) * step
    x, y = G.T
    inside = np.zeros(len(G), bool)
    for (x0, y0), (x1, y1) in zip(E, np.roll(E, -1, 0)):
        inside ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0)
    d = np.min(np.linalg.norm(G[:, None] - E[None], axis=2), axis=1)
    A = np.concatenate([E, G[inside & (d > step * 0.62)]])
    v, _, f, ov, _, _ = delaunay_2d_cdt([Vector(p) for p in A], [(i, (i + 1) % n) for i in range(n)], [list(range(n))], 1, 1e-6)
    back = np.full(len(A), -1)
    for new, src in enumerate(ov):
        for s in src:
            back[s] = new
    order = np.concatenate([back[:n], [i for i in range(len(v)) if i not in set(back[:n].tolist())]]).astype(int)
    rank = np.empty(len(v), int)
    rank[order] = np.arange(len(v))
    F = rank[np.array([tuple(t) for t in f])]
    V = np.array(v)[order]
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    flip = ((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]) < 0
    F[flip] = F[flip][:, ::-1]
    return V, F.astype(np.int32), seg


def sewn(outline, open_, step, seed=1):
    """A garment of two like pieces, front and back, sewn together all round except along the segments `open_` (hem, neck, cuffs).
    Returns U (pattern x, y), L (+1 front, -1 back, 0 on a seam), F, and the edge points of the front and of the back."""
    V, F, seg = panel(outline, step, seed)
    n, e = len(V), len(seg)
    free = np.ones(n, bool)
    free[:e] = np.isin(seg, list(open_))
    for i in range(e):                                             # a corner between two open edges is open too
        if seg[i] < 0 and seg[i - 1] in open_ and seg[(i + 1) % e] in open_:
            free[i] = True
    at = np.arange(n)
    m = np.where(free, np.cumsum(free) - 1 + n, at)
    U = np.concatenate([V, V[free]])
    L = np.concatenate([np.where(free, 1.0, 0.0), np.full(free.sum(), -1.0)])
    return U, L, np.concatenate([F, m[F][:, ::-1]]).astype(np.int32), at[:e], m[:e]
