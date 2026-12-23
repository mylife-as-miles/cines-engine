"""Stage: the whole valley from the air at nightfall, the picture behind the film's title (v2-01-11). The town, the river and
the range are lake_town's (lake_town_aerial.py, lake_town_set.py), seen from farther back and higher on a wide lens, looking
west to the canyon mouth. The town is invented: no street plan or landmark of a real place, no person, no sign, no mark, no
quadcopter. Hundreds of small pale-gold lamps and windows, and one light in the signal's orange in the middle of them.

One render, every light in a light group of its own, so that a whole nightfall is a sum of layers (tools/title_valley.py mixes
them, paints the moving sky behind the alpha and puts the lamps' cores in):
  top    the dusk sky's even light (the world)          west   the afterglow over the range (a shell far out)
  moon   the moon, from behind the camera's left        t0..t7 lamps, porch lamps and lit windows, dealt by chance
  sig    the one orange light

    LAYERS_OUT=<layers.npz> <bpy python> -I scenes/shoot.py -- lake_town_title valley <preview.png> --res 2112x1188 --spp 64 --nograde

Writes the layers (half floats, scene linear, with alpha, depth and height) and beside them <layers>.json: the camera and every
lamp's place, group and strength. Seeds are fixed.
"""
import json
import math
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import lake_town_geo as g  # noqa: E402
import lake_town_mats as mt  # noqa: E402
import lake_town_set as st  # noqa: E402
import lake_town_cars as cars  # noqa: E402
import lake_town_aerial as ae  # noqa: E402
import light_layers as ll  # noqa: E402

M = mt.M
EYE = (412.0, -34.0, 120.0)
LENS = 18.0
HORIZON = 0.515                             # where the level lens has its horizon, from the frame's top
SIGNAL = (0.500, 0.642)                     # where the orange light should stand in the frame
SIGNAL_COLOUR = (1.0, 0.30, 0.03)
SHIFT = (HORIZON - 0.5) * 9 / 16
TOWN = 8                                    # how many groups the town's lights are dealt into
CAMERAS = {"valley": dict(loc=EYE, aim=(EYE[0] - 50.0, EYE[1], EYE[2]), lens=LENS, focus=None, clip_end=30000.0, exposure=-0.2, beat="v2-01-11")}
LIGHTS = []                                 # what the mixing program draws: kind, group, place, facing, strength, tone


def seen(x, y, pad=40.0):
    f, r = EYE[0] - x, y - EYE[1]
    return f > 150 and abs(r) < f * 1.05 + pad


def widen():
    """The aerial set laid out for this camera: more blocks north and south, its edges broken by pasture."""
    ae.EYE, ae.AZ, ae.PITCH, ae.LENS = EYE, 270.0, 0.0, LENS
    ae.FWD, ae.RIGHT, ae.UP = np.array((-1.0, 0.0, 0.0)), np.array((0.0, 1.0, 0.0)), np.array((0.0, 0.0, 1.0))
    ae.J0, ae.J1 = -11, 11
    ae.seen, ae.quadcopter = seen, lambda: None
    for at in ((-7, -9), (-6, 9), (-7, 10), (-5, -10), (-7, 8), (-6, -8), (-4, 10), (-3, -11), (-5, 9), (-7, -11), (-7, -10), (-6, -10), (-6, 11), (-7, 11), (-5, 11), (-4, -11), (-6, 7), (-7, -8)):
        ae.SPECIAL[at] = "pasture"
    rs, plant = np.random.RandomState(5), st.plant

    def thinner(name, t, x, y, s=1.0, r=0.0, z=0.0):
        """Fewer trees than the low dawn view wants, and none on a crossing: lamps are seen between them."""
        u, v = (x - st.SX) / st.BX, (y - st.SY) / st.BY
        if math.hypot((u - round(u)) * st.BX, (v - round(v)) * st.BY) < 12.0 or rs.uniform() < 0.34:
            return
        plant(name, t, x, y, s, r, z)
    st.plant = thinner


def shape_range():
    """The range as the title needs it: its height is kept beside the canyon and let down toward the frame's edges, so that the
    gap in the middle leads the eye and the sky above it stays free; the last snow only in the highest gullies."""
    me = bpy.data.objects["range"].data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    k = 1.0 - 0.28 * st.smooth((np.abs(co[:, 1]) - 1500.0) / 2400.0)
    co[:, 2] = np.where(co[:, 2] > 0, co[:, 2] * k, co[:, 2])
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    for n in M["range"].node_tree.nodes:
        if n.type == "MAP_RANGE" and abs(n.inputs[1].default_value - 640.0) < 1:
            n.inputs[1].default_value, n.inputs[2].default_value = 760.0, 1230.0


def window_paint():
    """A lit room behind glass: pale gold, each window a little stronger or weaker; a few are the blue of a screen."""
    m = bpy.data.materials.new("lit windows of the valley")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    t = mt.tone(nt)
    em = mt._n(nt, "ShaderNodeEmission")
    col = mt._mix(nt, mt._math(nt, "GREATER_THAN", t, 0.945), mt.ROOM, (0.42, 0.62, 1.0))
    mt._link(nt, col, em.inputs["Color"])
    mt._link(nt, mt._maprange(nt, t, 0.0, 0.94, 0.35, 1.5), em.inputs["Strength"])
    mt._link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m["emitter"] = True
    return m


def windows_of(me):
    """The window boxes of a house design: (8 corners, middle, outward normal) in the mesh's own space."""
    n = len(me.polygons)
    mi = np.empty(n, np.int32)
    me.polygons.foreach_get("material_index", mi)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(float)
    at, out = np.nonzero(mi == 3)[0], []
    for q in at.reshape(-1, 6):
        P = co[sorted({v for f in q for v in me.polygons[int(f)].vertices})]
        a, b = P.min(0), P.max(0)
        c, e = (a + b) / 2, b - a
        nrm = np.array((0.0, -1.0, 0.0)) if e[1] < e[0] else np.array((math.copysign(1.0, c[0]), 0.0, 0.0))
        out.append((a, b, c, nrm))
    return out


_BOX = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


def _corners(a, b, grow=0.02):
    a, b = a - grow, b + grow
    return np.array([(x, y, z) for z in (a[2], b[2]) for x, y in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))])


def lamp(name, kind, at, power, colour, group, strength, spot=None):
    ob = g.light(name, "SPOT" if spot else "POINT", at, power, colour, group, size=0.12, spot=spot, blend=0.75)
    ll.group(group, ob)
    LIGHTS.append(dict(kind=kind, group=group, at=[round(float(v), 3) for v in at], facing=None, strength=round(float(strength), 3), tone=0.0))
    return ob


def houses():
    return [o for o in bpy.data.objects if o.name.startswith("ah") and o.type == "MESH"]


def sight(origin, to, short=0.4):
    """What stands first between two points: an object or None."""
    d = Vector(to) - Vector(origin)
    ok, _, _, _, ob, _ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector(origin), d.normalized(), distance=d.length - short)
    return ob if ok else None


def place_signal(wins):
    """The orange light: the lit side window of a house near SIGNAL that the camera sees whole once a tree or two are gone."""
    k = LENS / 36 * 16 / 9                                         # frame heights per unit of slope
    dist = EYE[2] / ((SIGNAL[1] - HORIZON) / k)
    aim = np.array((EYE[0] - dist, EYE[1] + (SIGNAL[0] - 0.5) * 36 / LENS * dist))
    best = []
    for o in houses():
        if math.hypot(o.location.x - aim[0], o.location.y - aim[1]) > 75:
            continue
        mw = np.array(o.matrix_world)
        for a, b, c, nrm in wins[o.data.name]:
            p, d = mw[:3, :3] @ c + mw[:3, 3], mw[:3, :3] @ nrm
            d /= np.linalg.norm(d)
            if d[0] > 0.75:
                best.append((math.hypot(p[0] - aim[0], (p[1] - aim[1]) * 0.8), p, d, o, (a, b)))
    best.sort(key=lambda q: q[0])
    trees = [o for o in bpy.data.objects if o.name.startswith("at") and o.name[-2:] in ("_w", "_l")]
    for _, p, d, o, box in best:
        gone, eye = [], (EYE[0], float(p[1]), EYE[2])              # the camera stands square to the light: it is in the frame's middle
        for t in trees:                                            # the sight line's last stretch is kept open
            f, r = t.location.x - p[0], t.location.y - p[1]
            if -3 < f < 120 and abs(r) < 6.5:
                gone.append(t)
        for t in gone:
            t.hide_viewport = t.hide_render = True
        bpy.context.view_layer.update()
        ok = True
        for off in ((0, 0), (1.0, 0.3), (-1.0, 0.3), (0, 0.9)):
            for _ in range(12):
                hit = sight(eye, p + d * 0.5 + np.array((0, off[0], off[1])))
                if hit is None:
                    break
                if not hit.name.startswith("at"):
                    ok = False
                    break
                hit.hide_viewport = hit.hide_render = True
                gone.append(hit)
                bpy.context.view_layer.update()
            if not ok:
                break
        if ok:
            print(f"TITLE signal: {o.name} at {np.round(p, 1)}, facing {np.round(d, 2)}, {len(gone)} tree parts gone", flush=True)
            CAMERAS["valley"].update(loc=eye, aim=(eye[0] - 50.0, eye[1], eye[2]))
            return p, d, o, box
        for t in gone:
            t.hide_viewport = t.hide_render = False
    raise RuntimeError("no window for the orange light")


def town_lights(wins, p, home):
    """Street lamps at most crossings and here and there between them, porch lamps, lit windows in some houses, a few yard lights
    out in the fields; none round the orange light (44 m to its sides, 115 m before and behind
    it), so that its place is dark when it is out."""
    rs = np.random.RandomState(2107)

    def clear(x, y, r=1.0):
        return math.hypot((x - p[0]) / 115.0, (y - p[1]) / 44.0) > r

    def deal():
        return f"t{rs.randint(TOWN)}"
    n = dict(street=0, porch=0, window=0, yard=0)
    for o in [o for o in bpy.data.objects if o.name.startswith("alamp")]:
        x, y = o.location.x, o.location.y
        bpy.data.objects.remove(o)
        if clear(x, y) and rs.uniform() < 0.86:
            s = rs.uniform(0.75, 1.2)
            lamp(f"street{n['street']}", "street", (x, y, 8.0), 1500 * s, mt.STREET, deal(), s, spot=155)
            n["street"] += 1
    for i in range(ae.I0, ae.I1 + 1):
        for j in range(ae.J0, ae.J1 + 2):
            a, b = st.SX + (i + rs.uniform(0.44, 0.56)) * st.BX, st.SY + j * st.BY + 5.2 * rs.choice([-1, 1])
            x, y = (float(v) for v in ae.warp(a, b))
            if rs.uniform() < 0.52 and seen(x, y, 0) and clear(x, y) and ae.SPECIAL.get((i, j)) != "pasture":
                s = rs.uniform(0.7, 1.1)
                lamp(f"street{n['street']}", "street", (x, y, 7.6), 1300 * s, mt.STREET, deal(), s, spot=155)
                n["street"] += 1
    V, F, T = [[] for _ in range(TOWN)], [[] for _ in range(TOWN)], [[] for _ in range(TOWN)]
    for o in houses():
        if not clear(o.location.x, o.location.y, 1.05):
            continue
        mw = np.array(o.matrix_world)
        if rs.uniform() < 0.16:                                    # the porch lamp
            k = int("".join(c for c in o.data.name.split(".")[0] if c.isdigit()) or 0) % 5
            w = (11.0, 9.4, 12.5, 10.2, 8.8)[k]
            q = mw[:3, :3] @ np.array((-w / 2 + w * (0.34, 0.5, 0.62, 0.3, 0.5)[k] + 0.78, -0.45, 2.17)) + mw[:3, 3]
            s = rs.uniform(0.6, 1.1)
            lamp(f"porch{n['porch']}", "porch", q, 95 * s, mt.PORCH, deal(), 0.5 * s)
            n["porch"] += 1
        if rs.uniform() < 0.46:
            ws = wins[o.data.name]
            for q in rs.choice(len(ws), min(len(ws), rs.choice([1, 2, 2, 3, 4])), replace=False):
                a, b, c, nrm = ws[q]
                k, t = rs.randint(TOWN), float(rs.uniform(0, 1) ** 1.1)
                P = _corners(a, b) @ mw[:3, :3].T + mw[:3, 3]
                m = len(V[k]) * 8
                V[k].append(P)
                F[k] += [[m + v for v in f] for f in _BOX]
                T[k] += [t] * 8
                d = mw[:3, :3] @ nrm
                LIGHTS.append(dict(kind="window", group=f"t{k}", at=[round(float(v), 3) for v in mw[:3, :3] @ c + mw[:3, 3]], facing=[round(float(v), 3) for v in d / np.linalg.norm(d)],
                                   strength=round(float((b - a).max() * (0.35 + 1.15 * min(t, 0.94) / 0.94)), 3), tone=round(t, 3)))
                n["window"] += 1
    paint = window_paint()
    for k in range(TOWN):
        ob = g.obj(f"lit_windows{k}", g.fast_mesh(f"lit_windows{k}", np.concatenate(V[k]), F[k], paint, tone=T[k]))
        ll.group(f"t{k}", ob)
    while n["yard"] < 22:                                          # farms and yards on the valley's floor, past the blocks
        x, y = rs.uniform(-880, -60), rs.choice([-1, 1]) * rs.uniform(880, 1500)
        if n["yard"] > 14:
            x, y = rs.uniform(-1000, -800), rs.uniform(-620, 640)
        if seen(x, y, -30):
            s = rs.uniform(0.6, 1.1)
            lamp(f"yard{n['yard']}", "yard", (x, y, 6.5), 1300 * s, mt.STREET, deal(), s, spot=160)
            n["yard"] += 1
    print("TITLE lights:", n, flush=True)


def shell():
    """The afterglow: a shell far out that shines from low in the west, seen by the ground and the river, not by the camera."""
    m = bpy.data.materials.new("afterglow")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    geo = mt._n(nt, "ShaderNodeNewGeometry")
    dx, dy, dz = mt._xyz(nt, geo.outputs["Incoming"])              # points back to the ground: minus the direction
    to = mt._math(nt, "MULTIPLY", mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", dx, 0.985), mt._math(nt, "MULTIPLY", dz, -0.17)), 1.0)
    k = mt._math(nt, "POWER", mt._math(nt, "MAXIMUM", to, 0.0), 7.0)
    em = mt._n(nt, "ShaderNodeEmission")
    mt._link(nt, k, em.inputs["Strength"])
    add = mt._n(nt, "ShaderNodeAddShader")                         # clear: the dusk sky behind it shines through
    mt._link(nt, em.outputs[0], add.inputs[0])
    mt._link(nt, mt._n(nt, "ShaderNodeBsdfTransparent").outputs[0], add.inputs[1])
    mt._link(nt, add.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m["emitter"] = True
    m.cycles.emission_sampling = "NONE"
    a, b = np.meshgrid(np.linspace(0, 2 * math.pi, 65), np.linspace(-0.05, math.pi / 2, 20))
    R = 26000.0
    V = np.stack([R * np.cos(b) * np.cos(a), R * np.cos(b) * np.sin(a), R * np.sin(b)], -1).reshape(-1, 3)
    j, i = np.meshgrid(np.arange(19), np.arange(64), indexing="ij")
    q = (j * 65 + i).ravel()
    ob = g.obj("afterglow", g.fast_mesh("afterglow", V, np.stack([q, q + 1, q + 66, q + 65], 1), m))
    ob.visible_shadow = ob.visible_camera = False
    return ob


def _pre(scene, *_):
    """The world of each render: the dusk sky's even light, a little stronger overhead, never seen by the camera itself."""
    w = scene.world
    w.use_nodes = True
    nt = w.node_tree
    for n in [n for n in nt.nodes if n.type != "OUTPUT_WORLD"]:
        nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    z = mt._xyz(nt, mt._n(nt, "ShaderNodeTexCoord").outputs["Generated"])[2]
    bg = mt._n(nt, "ShaderNodeBackground")
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    mt._link(nt, mt._maprange(nt, z, 0.0, 0.8, 0.20, 0.32), bg.inputs["Strength"])
    mt._link(nt, bg.outputs[0], out.inputs["Surface"])
    w.lightgroup = "top"
    w.cycles_visibility.camera = False


def render_layers(render, *args, **kw):
    """light_layers.render_layers with the alpha, the depth and the height above the ground beside the light groups."""
    sc, vl = bpy.context.scene, bpy.context.view_layer
    names, extra = ll.groups(), ("Alpha", "Depth", "Position")
    sc.render.engine, sc.render.film_transparent = "CYCLES", True
    vl.cycles.denoising_store_passes = True
    vl.use_pass_z = vl.use_pass_position = True
    tmp = tempfile.mkdtemp(prefix="valley_")
    tree = bpy.data.node_groups.new("light layers", "CompositorNodeTree")
    try:
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = tree.nodes.new("CompositorNodeRLayers")
        rl.scene = sc
        out = tree.nodes.new("NodeGroupOutput")
        tree.links.new(rl.outputs["Image"], out.inputs["Image"])
        wr = tree.nodes.new("CompositorNodeOutputFile")
        f = wr.format
        f.media_type, f.file_format, f.color_mode, f.color_depth, f.exr_codec = "IMAGE", "OPEN_EXR", "RGB", "32", "ZIP"
        wr.file_output_items.clear()
        wr.directory, wr.file_name = tmp, "g_"
        so = {s.name: s for s in rl.outputs}
        for n in names:
            dn = tree.nodes.new("CompositorNodeDenoise")
            for k, v in (("HDR", True), ("Prefilter", "Accurate"), ("Quality", "High")):
                if k in dn.inputs:
                    dn.inputs[k].default_value = v
            tree.links.new(so[f"Combined_{n}"], dn.inputs["Image"])
            tree.links.new(so["Denoising Albedo"], dn.inputs["Albedo"])
            tree.links.new(so["Denoising Normal"], dn.inputs["Normal"])
            tree.links.new(dn.outputs[0], wr.inputs[wr.file_output_items.new("RGBA", "L_" + n).name])
        for n in extra:
            tree.links.new(so[n], wr.inputs[wr.file_output_items.new("RGBA", "P_" + n).name])
        sc.compositing_node_group, sc.render.use_compositing = tree, True
        t0 = time.time()
        render(os.path.join(tmp, "plate.png"), *args, **kw)
        res = (sc.render.resolution_x, sc.render.resolution_y)
        files = {os.path.basename(p): p for p in (os.path.join(d, x) for d, _, fs in os.walk(tmp) for x in fs) if p.endswith(".exr")}
        L = {}
        for n in ["L_" + n for n in names] + ["P_" + n for n in extra]:
            hit = [p for b, p in files.items() if n in b]
            if len(hit) != 1:
                raise RuntimeError(f"layer {n}: {hit} of {sorted(files)}")
            L[n[2:]] = np.nan_to_num(ll._exr_to_array(hit[0], res), posinf=6e4)
        print(f"TITLE {len(names)} groups at {res[0]}x{res[1]} in {time.time() - t0:.0f} s: " + ", ".join(f"{n} {L[n].mean():.4f}" for n in names), flush=True)
    finally:
        sc.compositing_node_group = None
        bpy.data.node_groups.remove(tree)
        shutil.rmtree(tmp, ignore_errors=True)
    keep = {n: np.minimum(np.maximum(L[n], 0.0), 6e4).astype(np.float16) for n in names}
    keep["alpha"] = np.clip(L["Alpha"][..., 0], 0, 1).astype(np.float16)
    keep["depth"] = np.minimum(L["Depth"][..., 0], 3e4).astype(np.float16)
    keep["height"] = np.clip(L["Position"][..., 2], -20, 3e3).astype(np.float16)
    return keep


def install():
    hs = bpy.app.handlers.render_pre
    for h in [h for h in hs if getattr(h, "__name__", "") == "_pre"]:
        hs.remove(h)
    hs.append(_pre)
    orig = getattr(sk.render, "_orig", sk.render)

    def render(path, *args, **kw):
        cam = bpy.context.scene.camera
        cam.data.shift_y = SHIFT
        keep = render_layers(orig, *args, **kw)
        out = os.environ.get("LAYERS_OUT") or os.path.splitext(path)[0] + ".layers.npz"
        with open(out + ".part", "wb") as s:
            np.savez_compressed(s, **keep)
        os.replace(out + ".part", out)
        h, w = keep["alpha"].shape
        n = 65                                                     # Blender's AgX as a table, for the program that mixes the layers
        a = np.exp2(np.linspace(0, 1, n) * 19 - 12) - 2.0 ** -12
        cube = np.stack(np.meshgrid(a, a, a, indexing="ij"), -1).reshape(n * n, n, 3).astype(np.float32)
        np.save(os.path.splitext(out)[0] + ".agx.npy", ll.view(cube, 0.0).reshape(n, n, n, 3).astype(np.float32))
        with open(os.path.splitext(out)[0] + ".json", "w") as s:
            json.dump(dict(eye=list(CAMERAS["valley"]["loc"]), lens=LENS, shift=SHIFT, horizon=HORIZON, size=[w, h], groups=ll.groups(), signal=SIGNAL_AT, lights=LIGHTS), s)
        gains = {"top": (0.35, 0.45, 0.8), "west": (0.5, 0.3, 0.42), "moon": (0.10, 0.13, 0.2), "sig": SIGNAL_COLOUR, **{f"t{k}": 1.0 for k in range(TOWN)}}
        ll.develop({n: keep[n].astype(np.float32) for n in ll.groups()}, gains, 0.6, path, cold_bloom=((3, 0.05), (20, 0.03)))
    render._orig = orig
    sk.render = render


SIGNAL_AT = {}


def build(cast=True):
    """`cast` is ignored: nobody is in this picture."""
    g.LIGHTS.clear()
    g.HALOS.clear()
    LIGHTS.clear()
    widen()
    mt.materials("night")
    with g.into("range"):
        st.build_range(erode=True)
        shape_range()
    ae.build(cars)
    bpy.context.view_layer.update()
    wins = {}
    for o in houses():
        if o.data.name not in wins:
            wins[o.data.name] = windows_of(o.data)
    p, d, home, (a, b) = place_signal(wins)
    with g.into("title_lights"):
        mw = np.array(home.matrix_world)
        me = g.fast_mesh("signal_window", _corners(a, b, 0.03) @ mw[:3, :3].T + mw[:3, 3], _BOX, mt.emit("signal window", (1.0, 1.0, 1.0), 6.0, sampling="NONE"))
        ll.group("sig", g.obj("signal_window", me))
        at = p + d * 2.4 + np.array((0, 0, 0.9))
        ll.group("sig", g.light("signal", "POINT", at, 2600.0, (1.0, 1.0, 1.0), "sig", size=0.3))
        SIGNAL_AT.update(at=[round(float(v), 3) for v in p + d * 0.2], facing=[round(float(v), 3) for v in d])
        town_lights(wins, p, home)
        ll.group("moon", g.light("moon", "SUN", (0, 0, 60), 0.9, (1.0, 1.0, 1.0), "moon", rot=(math.radians(90 - 36), 0.0, math.radians(180 - 148)), size=1.5))
        ll.group("west", shell())
    ll.group("top")
    install()
    print(f"TITLE stage built: {len(bpy.data.objects)} objects, {len(LIGHTS)} lights in the list", flush=True)
