"""Bring one character's finished clothes (finish.py's parts) into Blender: meshes, fabric materials, hidden skin.

    import dress
    objs = dress.dress(cid, pose, holder, body, ["trousers", "top", "coat"])

Materials are named "<cid> <key>" (jacket, trousers, shirt, tie, ...) so sheet.py's stone look finds them. Weave,
seams and stitch lines are bumps drawn in metres on the cloth itself, so they keep their true size in any shot.
"""
import json
import os

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"]
OUT = os.environ.get("CAST_OUT", "/home/user/cast/out")

# weave: (kind, threads' spacing in metres, bump depth in metres); slub: slow unevenness of the cloth (size, depth)
FABRIC = {
    "suit": dict(weave=("twill", 0.00075, 0.00012), slub=(0.004, 0.00006), rough=0.82, sheen=0.25, stitch=None, fleck=0.10, seam=0.0009),
    "shirt": dict(weave=("plain", 0.00050, 0.00005), slub=(0.012, 0.00005), rough=0.72, sheen=0.05, stitch=0.0055, fleck=0.02, seam=0.0006),
    "cotton": dict(weave=("twill", 0.00090, 0.00013), slub=(0.006, 0.00008), rough=0.85, sheen=0.1, stitch=0.006, fleck=0.07, seam=0.0010),
    "work": dict(weave=("twill", 0.00105, 0.00016), slub=(0.006, 0.00010), rough=0.87, sheen=0.1, stitch=0.0230, fleck=0.09, seam=0.0015, worn=1.5),
    "scrubs": dict(weave=("plain", 0.00060, 0.00012), slub=(0.0045, 0.00020), rough=0.90, sheen=0.12, stitch=0.0220, stitch2=0.0165, fleck=0.07, seam=0.0009, melange=0.06,
                   crumple=(0.050, 0.0014), press=(0.235, 0.290, 0.00030)),
    "jersey": dict(weave=("knit", 0.0011, 0.00012), slub=(0.010, 0.00006), rough=0.88, sheen=0.15, stitch=0.016, fleck=0.04, seam=0.0007),
    "sweat": dict(weave=("knit", 0.0015, 0.00013), slub=(0.007, 0.00012), rough=0.93, sheen=0.28, stitch=0.021, fleck=0.05, seam=0.0015, melange=0.07, rib=(0.0036, 0.00085)),
    "knit": dict(weave=("knit", 0.0030, 0.00060), slub=(0.015, 0.00020), rough=0.92, sheen=0.35, stitch=None, fleck=0.10, seam=0.0012),
    "rib": dict(weave=("rib", 0.0034, 0.00090), slub=(0.015, 0.00015), rough=0.92, sheen=0.35, stitch=None, fleck=0.08, seam=0.0008),
    "coat": dict(weave=None, slub=None, rough=0.90, sheen=0.80, stitch=0.008, fleck=0.0, seam=0.0010, nap=True),
    "scarf": dict(weave=("open", 0.0026, 0.00110), slub=(0.006, 0.00030), rough=0.95, sheen=0.45, stitch=None, fleck=0.10, seam=0.0),
    "scarf_yarn": dict(weave=None, slub=None, rough=0.95, sheen=0.45, stitch=None, fleck=0.0, seam=0.0),
    "flannel": dict(weave=("twill", 0.00085, 0.00010), slub=(0.005, 0.00007), rough=0.90, sheen=0.35, stitch=None, fleck=0.16, seam=0.0010, melange=0.16),
    "denim": dict(weave=("twill", 0.00100, 0.00014), slub=(0.004, 0.00008), rough=0.86, sheen=0.06, stitch=0.0065, fleck=0.12, seam=0.0016, melange=0.10),
    "shell": dict(weave=("plain", 0.0008, 0.00007), slub=(0.016, 0.00030), rough=0.76, sheen=0.0, stitch=0.0060, fleck=0.02, seam=0.0009),
    "padded": dict(weave=("plain", 0.00060, 0.00004), slub=(0.009, 0.00016), rough=0.64, sheen=0.0, stitch=None, fleck=0.02, seam=0.0012),
    "tape": dict(weave=("plain", 0.0010, 0.00003), slub=None, rough=0.50, sheen=0.0, stitch=0.0020, fleck=0.0, seam=0.0, metal=0.35),
    "silk": dict(weave=("twill", 0.00070, 0.00010), slub=(0.02, 0.00004), rough=0.48, sheen=0.15, stitch=None, fleck=0.03, seam=0.0005),
    "leather": dict(weave=("grain", 0.0016, 0.00012), slub=(0.02, 0.0001), rough=0.45, sheen=0.0, stitch=0.0035, fleck=0.04, seam=0.0006),
    "button": dict(weave=None, slub=None, rough=0.32, sheen=0.0, stitch=None, fleck=0.0, seam=0.0),
    "metal": dict(weave=None, slub=None, rough=0.35, sheen=0.0, stitch=None, fleck=0.0, seam=0.0, metal=1.0),
}
FIXED = {"button": "#17181b", "hole": "#050505", "shirt button": "#d9d8d2", "metal": "#8c8c8a", "belt": "#141312", "socks": "#15161a", "tape": "#b4b8ba"}


def srgb(h):
    c = np.array([int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4))


def tone(cid, key):
    b = SPEC[cid]["blender"]
    if key in b and "tone" in b[key]:
        return b[key]["tone"]
    if key in ("jacket", "trousers") and "suit" in b:
        return b["suit"]["tone"]
    if key == "shirt" and "uniform" in b:
        return b["uniform"]["tone"]
    if key == "tie":
        return b["shirt"]["tie"]
    return FIXED[key]


def fabric(name, colour, kind, melange=None):
    m = bpy.data.materials.get(name)
    if m:
        return m
    f = dict(FABRIC[kind], melange=melange) if melange else FABRIC[kind]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    rgb = srgb(colour)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = f["rough"]
    b.inputs["Metallic"].default_value = f.get("metal", 0.0)
    b.inputs["Specular IOR Level"].default_value = 0.18 if f.get("nap") else 0.3
    if f["sheen"]:
        b.inputs["Sheen Weight"].default_value = f["sheen"]
        b.inputs["Sheen Roughness"].default_value = 0.45
        b.inputs["Sheen Tint"].default_value = (*(0.5 + 0.5 * c for c in rgb), 1)

    def math(op, *a, clamp=False):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation, n.use_clamp = op, clamp
        for i, v in enumerate(a):
            if hasattr(v, "is_output"):
                nt.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[0]

    def attr(n):
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = n
        return a
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "cloth"
    xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs[0], xyz.inputs[0])
    u, v = xyz.outputs[0], xyz.outputs[1]
    h = None

    def mix_(a, b_, f_):
        return math("ADD", math("MULTIPLY", a, math("SUBTRACT", 1.0, f_)), math("MULTIPLY", b_, f_))

    def add(x):
        nonlocal h
        h = x if h is None else math("ADD", h, x)
    if f["weave"]:
        kind_, p, depth = f["weave"]
        w = 2 * np.pi / p
        s = lambda q, k=1.0, o=0.0: math("SINE", math("MULTIPLY_ADD", q, w * k, o))  # noqa: E731
        if kind_ == "twill":
            t = s(math("ADD", u, v), 0.7)
            t = math("ADD", t, math("MULTIPLY", s(math("SUBTRACT", v, u), 1.4), 0.35))
        elif kind_ == "plain":
            t = math("MULTIPLY", s(u), s(v))
        elif kind_ == "open":                                   # thick soft yarns over and under, small gaps between them
            wu, wv = math("ABSOLUTE", s(u, 0.5)), math("ABSOLUTE", s(v, 0.5))
            over = math("SIGN", math("MULTIPLY", s(u, 0.5, np.pi / 2), s(v, 0.5, np.pi / 2)))
            t = math("ADD", math("MAXIMUM", wu, wv), math("MULTIPLY", over, math("MULTIPLY", math("SUBTRACT", wu, wv), 0.55)))
            gap = math("MAXIMUM", wu, wv)
            nt.links.new(math("SUBTRACT", 1.0, math("MULTIPLY", math("LESS_THAN", gap, 0.36), 0.85)), b.inputs["Alpha"])
        elif kind_ == "knit":                                   # columns of V stitches
            c = math("ABSOLUTE", s(u, 0.5))
            t = math("ADD", math("MULTIPLY", c, 1.1), math("MULTIPLY", math("SINE", math("MULTIPLY_ADD", v, w * 1.25, math("MULTIPLY", c, 2.2))), 0.7))
        elif kind_ == "rib":
            t = math("MULTIPLY", s(u, 0.5), 1.0)
        else:
            n = nt.nodes.new("ShaderNodeTexNoise")
            nt.links.new(uv.outputs[0], n.inputs["Vector"])
            n.inputs["Scale"].default_value = 1 / p
            n.inputs["Detail"].default_value = 3
            t = math("MULTIPLY_ADD", n.outputs[0], 4.0, -2.0)
        if kind_ == "knit":                                     # the ribbed bands: columns only, deeper
            rp, rd = f.get("rib", (p / 0.8, 1.7 * depth))
            t = mix_(t, math("MULTIPLY", math("SINE", math("MULTIPLY", u, 2 * np.pi / rp)), rd / depth), attr("trim").outputs["Fac"])
        add(math("MULTIPLY", t, depth / 2))
    if f["slub"]:
        n = nt.nodes.new("ShaderNodeTexNoise")
        nt.links.new(uv.outputs[0], n.inputs["Vector"])
        n.inputs["Scale"].default_value = 1 / f["slub"][0]
        n.inputs["Detail"].default_value = 2
        add(math("MULTIPLY", n.outputs[0], f["slub"][1] * 3))
        if f["fleck"]:                                          # yarns are never quite one colour
            n2 = nt.nodes.new("ShaderNodeTexNoise")
            nt.links.new(uv.outputs[0], n2.inputs["Vector"])
            n2.inputs["Scale"].default_value = 900
            n2.inputs["Detail"].default_value = 2
            r = nt.nodes.new("ShaderNodeHueSaturation")
            r.inputs["Color"].default_value = (*rgb, 1)
            nt.links.new(math("MULTIPLY_ADD", n2.outputs[0], f["fleck"] * 4, 1 - f["fleck"] * 2), r.inputs["Value"])
            nt.links.new(r.outputs[0], b.inputs["Base Color"])
    if f.get("worn"):                                            # rubbed paler where the hem drags over the heel
        n4 = nt.nodes.new("ShaderNodeTexNoise")
        n4.inputs["Scale"].default_value, n4.inputs["Detail"].default_value = 70.0, 4.0
        rub = math("EXPONENT", math("MULTIPLY", math("POWER", math("DIVIDE", attr("edge").outputs["Fac"], 0.0065), 2), -1))
        r4 = nt.nodes.new("ShaderNodeHueSaturation")
        src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
        if src is None:
            r4.inputs["Color"].default_value = (*rgb, 1)
        else:
            nt.links.new(src, r4.inputs["Color"])
        nt.links.new(math("ADD", 1.0, math("MULTIPLY", math("MULTIPLY", rub, n4.outputs[0]), f["worn"])), r4.inputs["Value"])
        nt.links.new(r4.outputs[0], b.inputs["Base Color"])
    if f.get("melange"):                                         # light and dark fibres spun together
        n3 = nt.nodes.new("ShaderNodeTexNoise")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / 0.0011, 1 / 0.0060, 1)
        nt.links.new(uv.outputs[0], mp.inputs["Vector"])
        nt.links.new(mp.outputs[0], n3.inputs["Vector"])
        n3.inputs["Detail"].default_value = 2
        r = nt.nodes.new("ShaderNodeHueSaturation")
        src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
        if src:
            nt.links.new(src, r.inputs["Color"])
        else:
            r.inputs["Color"].default_value = (*rgb, 1)
        nt.links.new(math("MULTIPLY_ADD", n3.outputs[0], f["melange"] * 4, 1 - f["melange"] * 2), r.inputs["Value"])
        nt.links.new(r.outputs[0], b.inputs["Base Color"])
    if f.get("nap"):                                             # milled wool, brushed one way: short fibres lying along it
        def noise(sx, sy, detail=2.0, turn=0.0, rough=0.5):
            n = nt.nodes.new("ShaderNodeTexNoise")
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.vector_type = "TEXTURE"
            mp.inputs["Scale"].default_value = (sx, sy, 1)
            mp.inputs["Rotation"].default_value = (0, 0, np.radians(turn))
            nt.links.new(uv.outputs[0], mp.inputs["Vector"])
            nt.links.new(mp.outputs[0], n.inputs["Vector"])
            n.inputs["Scale"].default_value = 1.0
            n.inputs["Detail"].default_value = detail
            n.inputs["Roughness"].default_value = rough
            return n.outputs[0]
        fine, cross = noise(0.00055, 0.0065), noise(0.00070, 0.0050, turn=23)
        felt, patches = noise(0.0045, 0.0070), noise(0.055, 0.085, 3.0)
        c = lambda v, k: math("MULTIPLY", math("SUBTRACT", v, 0.5), k)          # noqa: E731
        shade = math("ADD", math("ADD", c(fine, 1.5), c(cross, 1.1)), math("ADD", c(felt, 0.45), c(patches, 0.55)))
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        e = ramp.color_ramp.elements
        e[0].position, e[1].position = 0.0, 1.0
        lo = tuple(v * k for v, k in zip(rgb, (0.66, 0.60, 0.55)))
        hi = tuple(min(1.0, v * k) for v, k in zip(rgb, (1.42, 1.48, 1.55)))
        e[0].color, e[1].color = (*lo, 1), (*hi, 1)
        mid = ramp.color_ramp.elements.new(0.5)
        mid.color = (*rgb, 1)
        nt.links.new(math("ADD", math("MULTIPLY", shade, 0.5), 0.5, clamp=True), ramp.inputs["Fac"])
        # fibres standing up catch the light where the cloth turns away from us, and along its edges
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        rim = math("MULTIPLY", math("POWER", lw.outputs["Facing"], 2.6), 0.50)
        brim = math("MULTIPLY", math("EXPONENT", math("MULTIPLY", math("POWER", math("DIVIDE", attr("edge").outputs["Fac"], 0.0045), 2), -1)), 0.22)
        mx = nt.nodes.new("ShaderNodeMixRGB")
        mx.inputs[2].default_value = (*(min(1.0, v * k) for v, k in zip(rgb, (1.65, 1.80, 2.05))), 1)
        nt.links.new(math("ADD", rim, brim, clamp=True), mx.inputs[0])
        nt.links.new(ramp.outputs[0], mx.inputs[1])
        nt.links.new(mx.outputs[0], b.inputs["Base Color"])
        add(math("ADD", math("MULTIPLY", fine, 0.00030), math("MULTIPLY", cross, 0.00022)))
        add(math("MULTIPLY", felt, 0.00055))
        b.inputs["Sheen Roughness"].default_value = 0.52
    if f.get("crumple"):                                         # washed and worn cotton: small creases, many where the body bends, hardly any elsewhere
        size, deep = f["crumple"]
        bent = attr("crease").outputs["Fac"]
        for k, (sc, part) in enumerate(((size, 1.0), (size * 0.46, 0.40))):
            n5 = nt.nodes.new("ShaderNodeTexNoise")
            m5 = nt.nodes.new("ShaderNodeMapping")
            m5.inputs["Scale"].default_value = (1 / sc * 0.62, 1 / sc, 1)
            m5.inputs["Rotation"].default_value = (0, 0, 0.5 + 0.9 * k)
            nt.links.new(uv.outputs[0], m5.inputs["Vector"])
            nt.links.new(m5.outputs[0], n5.inputs["Vector"])
            n5.inputs["Scale"].default_value, n5.inputs["Detail"].default_value, n5.inputs["Distortion"].default_value = 1.0, 1.0, 0.7
            fold = math("POWER", math("SUBTRACT", 1.0, math("MINIMUM", 1.0, math("ABSOLUTE", math("MULTIPLY_ADD", n5.outputs[0], 5.0, -2.5)))), 1.7)
            add(math("MULTIPLY", fold, math("MULTIPLY", math("MULTIPLY_ADD", bent, 1.0, 0.16 if k == 0 else 0.05), deep * part)))
    if f.get("press"):                                           # lay folded in its packet: a faint line every hand and a half
        pu, pv, deep = f["press"]
        n6 = nt.nodes.new("ShaderNodeTexNoise")
        nt.links.new(uv.outputs[0], n6.inputs["Vector"])
        n6.inputs["Scale"].default_value = 9.0
        for q, p, o in ((u, pu, 0.13), (v, pv, 0.31)):
            off = math("MULTIPLY", math("ABSOLUTE", math("SUBTRACT", math("FRACT", math("ADD", math("DIVIDE", q, p), o)), 0.5)), p)
            add(math("MULTIPLY", math("EXPONENT", math("DIVIDE", off, -0.0026)), math("MULTIPLY", n6.outputs[0], deep * 2)))
    if f["seam"]:
        d = attr("seam").outputs["Fac"]
        g = math("EXPONENT", math("MULTIPLY", math("POWER", math("DIVIDE", d, 0.0012), 2), -1))
        add(math("MULTIPLY", g, -f["seam"]))
        # the seam allowance pressed open underneath lifts the cloth a hair on both sides
        g2 = math("SMOOTH_MIN", math("DIVIDE", d, 0.009), 1.0, 0.3)
        add(math("MULTIPLY", g2, -0.00025))
    if f["stitch"]:
        for a in ("edge",) if kind not in ("cotton", "work") else ("edge", "seam"):
            d = attr(a).outputs["Fac"]
            g = math("EXPONENT", math("MULTIPLY", math("POWER", math("DIVIDE", math("SUBTRACT", d, f["stitch"]), 0.0007), 2), -1))
            if "rib" in f:                                         # a ribbed band has no hem to stitch
                g = math("MULTIPLY", g, math("SUBTRACT", 1.0, attr("trim").outputs["Fac"]))
            dash = math("GREATER_THAN", math("SINE", math("MULTIPLY", math("ADD", u, math("MULTIPLY", v, 0.93)), 2 * np.pi / 0.0032)), -0.45)
            add(math("MULTIPLY", g, math("MULTIPLY_ADD", dash, 0.0007, -0.0005)))
            if f.get("stitch2"):                                   # a hem stitched twice
                g = math("EXPONENT", math("MULTIPLY", math("POWER", math("DIVIDE", math("SUBTRACT", d, f["stitch2"]), 0.0007), 2), -1))
                add(math("MULTIPLY", g, math("MULTIPLY_ADD", dash, 0.0007, -0.0005)))
    if h is not None:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = 1.0
        bump.inputs["Strength"].default_value = 1.0
        nt.links.new(h, bump.inputs["Height"])
        nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def bends(P, J):
    """Where a body bends and cloth creases: under the arms, before the elbows, behind the knees, under the seat; 0 to 1 for every point."""
    at = {k: np.array(v) for k, v in J.items()}
    w = np.zeros(len(P))
    for sd in "lr":
        S, E, H, K = (at[f"{k}_{sd}"] for k in ("upperarm", "lowerarm", "thigh", "calf"))
        mid = (at["spine_03"] * [1, 1, 0] + [0, 0, S[2]]) if "spine_03" in at else S * [0, 1, 1]
        for c, r, k in ((S + (mid - S) * 0.16 + [0, 0.02, -0.085], 0.075, 1.0), (S + (E - S) * 0.62, 0.065, 0.55), (K + [0, 0.045, 0.0], 0.070, 1.0),
                        (H + [0, 0.085, -0.075], 0.060, 0.55), (S * [1, 1, 0] * 0.72 + [0, 0, H[2] + 0.21], 0.075, 0.5)):
            w = np.maximum(w, k * np.exp(-(np.linalg.norm(P - c, axis=1) / r) ** 2))
    return w


def mesh_object(name, P, T, uv, seam, edge, trim, material):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", P.astype(np.float32).ravel())
    me.loops.add(3 * len(T))
    me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel())
    me.polygons.add(len(T))
    me.polygons.foreach_set("loop_start", np.arange(0, 3 * len(T), 3, dtype=np.int32))
    me.update(calc_edges=True)
    lay = me.uv_layers.new(name="cloth")
    lay.uv.foreach_set("vector", uv.astype(np.float32).ravel())
    for k, v in (("seam", seam), ("edge", edge), ("trim", trim)):
        a = me.attributes.new(k, "FLOAT", "CORNER")
        a.data.foreach_set("value", v.astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(T), bool))
    me.validate()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def dress(cid, pose, holder=None, body=None, wear=(), name=None):
    """Our own garments on one person: every part of finish.py's outfit as an object; skin under them is hidden.
    name: which finished outfit (finish.py --as), when it is not the pose's own."""
    d = np.load(os.path.join(OUT, "cloth", f"{cid}-{name or pose}-parts.npz"))
    objs = []
    for s in ("parts", "scarf-parts"):
        if s == "scarf-parts" and "scarf" not in wear:
            continue
        q = d if s == "parts" else np.load(os.path.join(OUT, "cloth", f"{cid}-{name or pose}-{s}.npz"))
        for i, p in enumerate(json.loads(str(q["index"]))):
            g = lambda k: q[f"{i}_{k}"]  # noqa: E731, B023
            m = fabric(f"{cid} {p['key']}" + ("" if p["kind"] not in ("button", "metal", "leather", "scarf_yarn") else f" {p['kind']}"), tone(cid, p["key"]), p["kind"],
                       SPEC[cid]["blender"].get(p["key"], {}).get("melange"))
            objs.append(mesh_object(f"{cid}_{p['name']}", g("P"), g("T"), g("uv"), g("seam"), g("edge"), g("trim"), m))
            if FABRIC[p["kind"]].get("crumple"):
                J = json.loads(str(np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}.npz"))["joints"]))
                a = objs[-1].data.attributes.new("crease", "FLOAT", "POINT")
                a.data.foreach_set("value", bends(g("P").astype(float), J).astype(np.float32))
    if body is not None:
        hid = np.flatnonzero(d["hidden"])
        assert len(d["hidden"]) == len(body.data.vertices), (len(d["hidden"]), len(body.data.vertices))
        vg = body.vertex_groups.new(name="under_clothes")
        vg.add(hid.tolist(), 1.0, "REPLACE")
        mk = body.modifiers.new("Hide under clothes", "MASK")
        mk.vertex_group, mk.invert_vertex_group = vg.name, True
    if holder is not None:
        bpy.context.view_layer.update()
        for o in objs:
            o.parent = holder
            o.matrix_parent_inverse = holder.matrix_world.inverted()
            o.location.z += holder.get("raised", 0.0)
    return objs
