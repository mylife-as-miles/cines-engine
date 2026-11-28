"""Falling rain for a moving camera at the prison gate (M6).

The stage's rain (prison_exterior.make_rain) is still geometry placed in one camera's view: under a move it would
hang frozen in the air. This is the same rain, falling: the same streak shape (a tapered ribbon a fraction of a
pixel wide, its length the stage's 'short shutter'), the same material (transparent plus an emission read from the
'drop radiance' attribute, so a streak shows only where a lamp lights it), the same gain, clamp and sky-lit floor,
and the same density rule (even per volume near the lens, thinning beyond 11 m, denser where the light is). What
changes:
- each drop falls along the stage's fall line (a light wind) at 6.5-9 m/s from 14 m down to whatever it lands on
  (the road, the coping, a roof), and starts again at the top: its position is a pure function of scene time in a
  Geometry Nodes tree, so any frame renders on its own (no cache) on any box;
- its radiance is worked out per frame from where it is now, by the stage's own lamp model (prison_exterior
  .irradiance: inverse square with a 3 m floor, the spot cone's smoothstep edge) written as nodes, so a drop
  brightens as it falls into a cone and fades as it leaves it;
- which columns of air carry drops is chosen once, by the most light anywhere down the column (time-invariant), so
  the lit cones stay full of rain whatever the frame;
- the streak's length stands for the shutter, so the rain object carries no motion blur of its own (a drop that
  wraps from the ground to the top would otherwise smear across the frame).
"""
import math

import bpy
import numpy as np
from mathutils import Matrix

Z_TOP = 14.0
RES_X = 1280               # the stage sizes its streaks to about a pixel at 1280 wide; the same physical width here


def _cam_frame(loc, aim):
    loc, aim = np.array(loc, float), np.array(aim, float)
    f = aim - loc
    f /= np.linalg.norm(f)
    r = np.cross(f, (0.0, 0.0, 1.0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return loc, f, r, u


def lamp_list(st, skip_groups=("yard", "yardglow")):
    """The lamps the stage's irradiance() counts: spots and the spill points (base power, as the stage uses)."""
    out = []
    for L in st.LIGHTS:
        spill = L["name"].startswith(("mast_spill", "gate_spill"))
        if (L["kind"] != "spot" and not spill) or L["group"] in skip_groups:
            continue
        out.append(dict(name=L["name"], kind=L["kind"], loc=np.array(L["loc"], float),
                        dir=np.array(L["dir"], float), half=L["half"], blend=L["blend"],
                        power=L["power"] * (0.30 if spill else 1.0)))
    return out


def irradiance(P, lamps):
    """prison_exterior.irradiance for points P (N x 3) over the given lamps."""
    E = np.zeros(len(P))
    for L in lamps:
        v = P - L["loc"]
        d2 = np.maximum((v * v).sum(1), 0.25)
        e = L["power"] / (4 * math.pi * np.maximum(d2, 9.0))
        if L["kind"] == "spot":
            ca = (v @ L["dir"]) / np.sqrt(d2)
            ch = math.cos(L["half"])
            t = np.clip((ca - ch) / max(L["blend"] * (1 - ch), 1e-4), 0.0, 1.0)
            e = e * t * t * (3 - 2 * t)
        E += e
    return E


def column_floor(st, x, y):
    """The height a drop falling at (x, y) lands on: the road, or the top of a solid (the wall's coping, a roof)."""
    z = np.zeros(len(x))
    for (x0, x1, y0, y1, z0, z1) in st.SOLIDS:
        inside = (x > x0) & (x < x1) & (y > y0) & (y < y1)
        z = np.where(inside, np.maximum(z, z1), z)
    z = np.where(x > st.WALL_T, np.maximum(z, st.COPE_TOP), z)        # nothing low in the yards shows
    return z


def build(st, mt, cams, lens, cfg, fall, seed=5, d_min=4.5, d_max=75.0, d_knee=11.0, e_min=0.8, speed=(6.5, 9.0),
          name="rain_fall"):
    """Falling rain in the views of the camera path `cams` [(loc, aim), ...] (lens in mm). `cfg` is the stage's
    RAIN entry for the camera (cover, gain, wpx, length, max_radiance, ambient_density, ambient_radiance)."""
    rs = np.random.RandomState(seed)
    lamps = lamp_list(st)
    mid_loc, mid_aim = cams[len(cams) // 2]
    loc, f, r, u = _cam_frame(mid_loc, mid_aim)
    # plan wedge round the views (all cameras of the path look the same way; widened 15 %)
    half = math.atan(18.0 / lens) * 1.15
    yaw = math.atan2(f[1], f[0])
    N = 2_400_000
    # distance in plan: uniform per area out to the knee, then thinning as 1/d^2 per area (the stage's rule)
    d = np.sqrt(rs.uniform(d_min ** 2, d_max ** 2, N))
    keep = rs.rand(N) < np.minimum(1.0, (d_knee / d) ** 2)
    ang = yaw + rs.uniform(-half, half, N)
    x0 = loc[0] + d * np.cos(ang)
    y0 = loc[1] + d * np.sin(ang)
    x0, y0, d = x0[keep], y0[keep], d[keep]
    zf = column_floor(st, x0, y0)
    ok = zf < Z_TOP - 1.0
    x0, y0, d, zf = x0[ok], y0[ok], d[ok], zf[ok]
    # the most light anywhere down the column decides how likely it is to carry a drop
    zs = np.linspace(0.35, Z_TOP - 0.5, 20)
    Emax = np.zeros(len(x0))
    for z in zs:
        P = np.c_[x0, y0, np.full(len(x0), z)]
        E = irradiance(P, lamps)
        E = np.where(z > zf, E, 0.0)
        Emax = np.maximum(Emax, E)
    lit = np.where(Emax > e_min, np.clip(Emax / 12.0, 0.0, 1.0) ** 0.7, 0.0)
    amb = cfg.get("ambient_density", 0.0)
    take = rs.rand(len(lit)) < amb + (1.0 - amb) * lit
    x0, y0, d, zf = x0[take], y0[take], d[take], zf[take]
    n_all = len(x0)
    order = rs.permutation(n_all)
    x0, y0, d, zf = x0[order], y0[order], d[order], zf[order]
    # each drop: fall line with a little scatter, speed, phase, streak length and width
    fl = np.array(fall, float)[None, :] + rs.normal(0.0, 0.012, (n_all, 3))
    fl /= np.linalg.norm(fl, axis=1)[:, None]
    v = rs.uniform(speed[0], speed[1], n_all)
    phase = rs.rand(n_all)
    length = rs.uniform(cfg["length"][0], cfg["length"][1], n_all)
    wpx = rs.uniform(cfg["wpx"][0], cfg["wpx"][1], n_all)
    width = np.maximum(0.001, wpx * d * 36.0 / (lens * RES_X))
    gain = rs.uniform(0.5, 1.5, n_all)
    Lc = (Z_TOP - zf) / -fl[:, 2]
    # how many: the stage's coverage of the frame by streaks, counted at the middle of the move in the middle view
    S = np.c_[x0, y0, np.full(n_all, Z_TOP)]
    P = S + fl * (phase * Lc)[:, None]
    rel = P - loc
    depth = rel @ f
    sx = (rel @ r) / np.maximum(depth, 1e-3) * lens / 36.0
    sy = (rel @ u) / np.maximum(depth, 1e-3) * lens / 36.0
    in_view = (depth > d_min) & (np.abs(sx) < 0.5) & (np.abs(sy) < 0.5 * 9 / 16 + 0.15)
    px = length * lens * RES_X / (36.0 * np.maximum(depth, 1e-3)) * wpx
    E_now = irradiance(P, lamps)
    seen = in_view & (E_now > e_min)
    # the stage keeps a drop with probability ambient + (1 - ambient) * lit(E) and counts all it keeps: count the
    # drops in view the same way (lit ones in full, the rest at the ambient rate)
    weight = np.where(seen, 1.0, amb)
    cum = np.cumsum(np.where(in_view, px * weight, 0.0))
    target = cfg["cover"] * RES_X * RES_X * 9 / 16
    n = int(np.searchsorted(cum, target)) + 1
    n = min(n, n_all)
    sl = slice(0, n)
    print(f"RAIN {name}: {n} drops of {n_all} candidates ({int(in_view[sl].sum())} in the middle view, "
          f"{int(seen[sl].sum())} of them lit); lamps {[L['name'] for L in lamps]}", flush=True)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in S[sl]], [], [])
    def attr(nm, typ, vals):
        a = me.attributes.new(nm, typ, "POINT")
        a.data.foreach_set("vector" if typ == "FLOAT_VECTOR" else "value", np.ascontiguousarray(vals, np.float32).ravel())
    attr("fall", "FLOAT_VECTOR", fl[sl])
    attr("speed", "FLOAT", v[sl])
    attr("phase", "FLOAT", phase[sl])
    attr("path", "FLOAT", Lc[sl])
    attr("gain", "FLOAT", gain[sl])
    # the streak's frame: long axis along its fall, its face turned to the middle camera
    a_ax = np.cross(fl[sl], f[None, :])
    a_ax /= np.linalg.norm(a_ax, axis=1)[:, None]
    n_ax = np.cross(a_ax, fl[sl])
    eul = []
    for ax, fy, nz in zip(a_ax, fl[sl], n_ax):
        eul.append(tuple(Matrix((ax, fy, nz)).transposed().to_euler("XYZ")))
    attr("turn", "FLOAT_VECTOR", np.array(eul))
    attr("size", "FLOAT_VECTOR", np.c_[width[sl], length[sl], np.ones(n)])
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new("fall", "NODES").node_group = _nodes(name, lamps, cfg, mt.M["rain"])
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    ob.visible_volume_scatter = ob.visible_transmission = False
    ob.cycles.use_motion_blur = False
    return ob


def _nodes(name, lamps, cfg, mat):
    ng = bpy.data.node_groups.new(name + " fall", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links.new
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")

    def named(nm, typ="FLOAT"):
        n = N.new("GeometryNodeInputNamedAttribute")
        n.data_type = typ
        n.inputs["Name"].default_value = nm
        return n.outputs["Attribute"]

    def m(op, a, b=None, c=None):
        n = N.new("ShaderNodeMath")
        n.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                L(x, n.inputs[i])
        return n.outputs[0]

    def vm(op, a, b=None, out=0):
        n = N.new("ShaderNodeVectorMath")
        n.operation = op
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (tuple, list)):
                n.inputs[i].default_value = x
            elif isinstance(x, (int, float)):
                n.inputs["Scale"].default_value = x
            else:
                L(x, n.inputs[i] if op != "SCALE" or i == 0 else n.inputs["Scale"])
        return n.outputs[out]

    t = N.new("GeometryNodeInputSceneTime").outputs["Seconds"]
    path = named("path")
    # s = path * fract(phase + speed * t / path): how far down its fall line the drop is now
    s = m("MULTIPLY", path, m("FRACT", m("ADD", named("phase"), m("DIVIDE", m("MULTIPLY", named("speed"), t), path))))
    off = vm("SCALE", named("fall", "FLOAT_VECTOR"), s)
    setp = N.new("GeometryNodeSetPosition")
    L(gi.outputs[0], setp.inputs["Geometry"])
    L(off, setp.inputs["Offset"])
    pos = N.new("GeometryNodeInputPosition").outputs[0]
    # the stage's lamp model at the drop's new place
    E = None
    for lp in lamps:
        v = vm("SUBTRACT", pos, tuple(lp["loc"]))
        d2 = m("MAXIMUM", vm("DOT_PRODUCT", v, v, out=1), 0.25)
        e = m("DIVIDE", lp["power"] / (4 * math.pi), m("MAXIMUM", d2, 9.0))
        if lp["kind"] == "spot":
            ca = m("DIVIDE", vm("DOT_PRODUCT", v, tuple(lp["dir"]), out=1), m("SQRT", d2))
            ch = math.cos(lp["half"])
            tt = m("MULTIPLY", m("SUBTRACT", ca, ch), 1.0 / max(lp["blend"] * (1 - ch), 1e-4))
            tt = m("MINIMUM", m("MAXIMUM", tt, 0.0), 1.0)
            sm = m("MULTIPLY", m("MULTIPLY", tt, tt), m("SUBTRACT", 3.0, m("MULTIPLY", tt, 2.0)))
            e = m("MULTIPLY", e, sm)
        E = e if E is None else m("ADD", E, e)
    rad = m("MINIMUM", m("ADD", cfg.get("ambient_radiance", 0.0),
                         m("MULTIPLY", m("MULTIPLY", E, named("gain")), cfg["gain"] * 0.40)), cfg["max_radiance"])
    store = N.new("GeometryNodeStoreNamedAttribute")
    store.data_type = "FLOAT"
    store.domain = "POINT"
    store.inputs["Name"].default_value = "drop radiance"
    L(setp.outputs[0], store.inputs["Geometry"])
    L(rad, store.inputs["Value"])
    # one tapered ribbon per drop (a six-point streak like the stage's), scaled to its width and length, turned to
    # its fall: a hexagon with its points up and down, made 1 x 1
    circ = N.new("GeometryNodeMeshCircle")
    circ.fill_type = "NGON"
    circ.inputs["Vertices"].default_value = 6
    circ.inputs["Radius"].default_value = 0.5
    xf = N.new("GeometryNodeTransform")
    xf.inputs["Rotation"].default_value = (0.0, 0.0, math.pi / 2)
    xf.inputs["Scale"].default_value = (1.0 / math.cos(math.pi / 6), 1.0, 1.0)
    L(circ.outputs[0], xf.inputs["Geometry"])
    inst = N.new("GeometryNodeInstanceOnPoints")
    L(store.outputs[0], inst.inputs["Points"])
    L(xf.outputs[0], inst.inputs["Instance"])
    e2r = N.new("FunctionNodeEulerToRotation")
    L(named("turn", "FLOAT_VECTOR"), e2r.inputs[0])
    L(e2r.outputs[0], inst.inputs["Rotation"])
    L(named("size", "FLOAT_VECTOR"), inst.inputs["Scale"])
    real = N.new("GeometryNodeRealizeInstances")
    L(inst.outputs[0], real.inputs[0])
    sm_ = N.new("GeometryNodeSetMaterial")
    sm_.inputs["Material"].default_value = mat
    L(real.outputs[0], sm_.inputs["Geometry"])
    L(sm_.outputs[0], go.inputs[0])
    return ng
