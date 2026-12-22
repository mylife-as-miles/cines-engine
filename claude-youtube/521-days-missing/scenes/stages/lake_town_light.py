"""lake_town: the porch camera on a late August evening and at first light in late May, with a light that moves (v2-04-01,
v2-04-04). Nobody, no car, no window lit; hot, dry and tired in August, cool and damp in May.

One render for each season. Every light has a light group of its own (light_layers.py): two skies, five or six places of the
sun, the porch lamp, the haze. The states of the time-lapse are mixed from these layers, so all of them register to the pixel:
out.png -> out_s00.png, out_s01.png ... at 1920 x 1080, ungraded; the edit blends from each to the next. out.png itself is one of
them (it goes through shoot.py's grade as every final does).

    year_aug   12 states: the sun goes down behind the trees across the street, its line of shadow climbs from the lawn over the
               porch to the gable; the light goes from gold through a dull rose to blue; in the last three the porch lamp is on
    year_may   10 states: grey-blue, the porch lamp still on; then the first sun on the chimney, down the gable, to her window

The sun's places are close together and its edge is as soft as the step between them, so a blend reads as one creeping edge.
LAYERS_DIR=<dir> keeps the layers there: a new balance (STATES) then needs no render, see `redevelop`.
"""
import math
import os
import subprocess

import bpy
import numpy as np

import lake_town_geo as g
import lake_town_house as h
import lake_town_mats as mt
import lake_town_set as st
import lake_town_year as yr
import light_layers as ll

M = mt.M
Buf = g.Buf

SUNS = {                      # azimuth and height of each place of the sun, degrees
    "aug": ((229.0, 10.6), (232.5, 8.2), (236.0, 6.3), (239.5, 4.7), (243.0, 3.3), (246.0, 2.2)),
    "may": ((112.0, 3.2), (113.3, 4.3), (114.6, 5.3), (116.0, 6.3), (117.4, 7.3)),
}
SIZE = {"aug": 1.5, "may": 1.2}
EDGE = {"aug": (240.0, 60.0, 9.0), "may": (115.0, 40.0, 9.5)}           # what the sun goes behind: azimuth, distance, height
SUN_W = 5.0                                                           # built white; colour and strength are in STATES
mt.HAZE["aug"] = dict(k=0.90, d0=8.0, dd=1500.0, rho=1 / 240.0, H=14.0, tint=(1.0, 1.0, 1.0))
mt.HAZE["may"] = dict(k=0.92, d0=8.0, dd=2200.0, rho=1 / 80.0, H=2.6, tint=(1.0, 1.0, 1.0))


# ---------------------------------------------------------------- the two skies of a season
def _sky(nt, d, low, mid, top, side, glow, cloud, reach=(0.30, 0.62), glow_h=0.36, bands=(0.50, 0.74), veil=0.12):
    """low, mid, top: its colours from the horizon up; glow: added low down toward the azimuth `side`; cloud: added in thin high
    streaks that are lit from below, stronger on that side."""
    dx, dy, dz = mt._xyz(nt, d)
    up = mt._math(nt, "MAXIMUM", dz, 0.0)
    col = mt._mix(nt, mt._maprange(nt, up, reach[0], reach[1], 0.0, 1.0, smooth=True), mid, top)
    col = mt._mix(nt, mt._math(nt, "POWER", mt._maprange(nt, up, 0.0, reach[0], 1.0, 0.0), 1.4), col, low)
    a = math.radians(side)
    to = mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", dx, math.sin(a)), mt._math(nt, "MULTIPLY", dy, math.cos(a)))
    near = mt._maprange(nt, to, -0.15, 1.0, 0.0, 1.0, smooth=True)
    col = yr._add(nt, col, glow, mt._math(nt, "MULTIPLY", near, mt._math(nt, "POWER", mt._maprange(nt, up, 0.0, glow_h, 1.0, 0.0), 1.6)))
    # cloud: a thin flat layer overhead, seen in perspective, drawn out along one wind
    inv = mt._math(nt, "DIVIDE", 1.0, mt._math(nt, "ADD", up, 0.10))
    c = mt._n(nt, "ShaderNodeCombineXYZ")
    mt._link(nt, mt._math(nt, "MULTIPLY", dx, inv), c.inputs[0])
    mt._link(nt, mt._math(nt, "MULTIPLY", dy, inv), c.inputs[1])
    f = mt._noise(nt, c.outputs[0], 0.95, 7.0, 0.60, mapping=(0.42, 1.55, 1.0))
    k = mt._math(nt, "MULTIPLY", mt._maprange(nt, f, bands[0], bands[1], 0.0, 1.0, smooth=True), mt._maprange(nt, up, 0.015, 0.12, 0.0, 1.0, smooth=True))
    k = mt._math(nt, "MULTIPLY", k, mt._math(nt, "ADD", 0.30, mt._math(nt, "MULTIPLY", near, 0.70)))
    col = yr._add(nt, col, cloud, k)
    return yr._times(nt, col, mt._maprange(nt, mt._noise(nt, d, 1.6, 4.0, 0.5, mapping=(1.0, 1.0, 5.0)), 0.3, 0.7, 1.0 - veil, 1.0 + veil, smooth=True))


SKY = {
    "aug": (dict(low=(0.600, 0.470, 0.430), mid=(0.300, 0.330, 0.480), top=(0.130, 0.175, 0.370), side=280.0, glow=(0.620, 0.260, 0.070), cloud=(0.620, 0.300, 0.215)),
            dict(low=(0.105, 0.074, 0.135), mid=(0.038, 0.050, 0.135), top=(0.0130, 0.0195, 0.070), side=280.0, glow=(0.150, 0.040, 0.030), cloud=(0.030, 0.016, 0.030))),
    "may": (dict(low=(0.200, 0.245, 0.380), mid=(0.098, 0.138, 0.275), top=(0.042, 0.064, 0.160), side=72.0, glow=(0.110, 0.080, 0.060), cloud=(0.030, 0.034, 0.050)),
            dict(low=(0.560, 0.520, 0.560), mid=(0.270, 0.350, 0.580), top=(0.125, 0.195, 0.440), side=72.0, glow=(0.420, 0.240, 0.130), cloud=(0.230, 0.150, 0.130))),
}
AIR_SIDE = {"aug": 280.0, "may": 72.0}
GIVE = 1.8                    # how much more the skies give to surfaces than they show


def _group(name, fun):
    ng = bpy.data.node_groups.new(name, "ShaderNodeTree")
    ng.interface.new_socket(name="Dir", in_out="INPUT", socket_type="NodeSocketVector")
    ng.interface.new_socket(name="Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    gi, go = ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")
    n = mt._n(ng, "ShaderNodeVectorMath", operation="NORMALIZE")
    mt._link(ng, gi.outputs["Dir"], n.inputs[0])
    mt._link(ng, fun(ng, n.outputs[0]), go.inputs["Color"])
    return ng


def _air(season):
    """The haze's own brightness by direction, white: its colour is in STATES."""
    def fun(nt, d):
        dx, dy, _ = mt._xyz(nt, d)
        a = math.radians(AIR_SIDE[season])
        to = mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", dx, math.sin(a)), mt._math(nt, "MULTIPLY", dy, math.cos(a)))
        return yr._times(nt, mt._mix(nt, 0.0, (1, 1, 1), (1, 1, 1)), mt._maprange(nt, to, -1.0, 1.0, 0.80, 1.30))
    return _group(f"air {season}", fun)


GROUPS = {}


def world(w, season):
    """The first sky (group sky_a). Called for the world of each render."""
    w.use_nodes = True
    nt = w.node_tree
    for n in [n for n in nt.nodes if n.type != "OUTPUT_WORLD"]:
        nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    gn = mt._n(nt, "ShaderNodeGroup")
    gn.node_tree = GROUPS["a"]
    mt._link(nt, mt._n(nt, "ShaderNodeTexCoord").outputs["Generated"], gn.inputs["Dir"])
    lit = mt._n(nt, "ShaderNodeLightPath").outputs["Is Diffuse Ray"]
    bg = mt._n(nt, "ShaderNodeBackground")
    mt._link(nt, gn.outputs["Color"], bg.inputs["Color"])
    mt._link(nt, mt._math(nt, "ADD", 1.0, mt._math(nt, "MULTIPLY", lit, GIVE - 1.0)), bg.inputs["Strength"])
    mt._link(nt, bg.outputs[0], out.inputs["Surface"])
    w.lightgroup = "sky_a"


def dome():
    """The second sky (group sky_b): a clear shell far out that shines on top of the first."""
    m = bpy.data.materials.new("second sky")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    geo = mt._n(nt, "ShaderNodeNewGeometry")
    neg = mt._n(nt, "ShaderNodeVectorMath", operation="SCALE")
    neg.inputs["Scale"].default_value = -1.0
    mt._link(nt, geo.outputs["Incoming"], neg.inputs[0])
    gn = mt._n(nt, "ShaderNodeGroup")
    gn.node_tree = GROUPS["b"]
    mt._link(nt, neg.outputs[0], gn.inputs["Dir"])
    lit = mt._n(nt, "ShaderNodeLightPath").outputs["Is Diffuse Ray"]
    em = mt._n(nt, "ShaderNodeEmission")
    mt._link(nt, gn.outputs["Color"], em.inputs["Color"])
    mt._link(nt, mt._math(nt, "ADD", 1.0, mt._math(nt, "MULTIPLY", lit, GIVE - 1.0)), em.inputs["Strength"])
    add = mt._n(nt, "ShaderNodeAddShader")
    mt._link(nt, em.outputs[0], add.inputs[0])
    mt._link(nt, mt._n(nt, "ShaderNodeBsdfTransparent").outputs[0], add.inputs[1])
    mt._link(nt, add.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m["emitter"] = True
    m.cycles.emission_sampling = "NONE"
    a, b = np.meshgrid(np.linspace(0, 2 * math.pi, 65), np.linspace(-0.30, math.pi / 2, 24))
    R = 26000.0
    V = np.stack([R * np.cos(b) * np.cos(a), R * np.cos(b) * np.sin(a), R * np.sin(b)], -1).reshape(-1, 3)
    j, i = np.meshgrid(np.arange(23), np.arange(64), indexing="ij")
    k = (j * 65 + i).ravel()
    ob = g.obj("second_sky", g.fast_mesh("second_sky", V, np.stack([k, k + 1, k + 66, k + 65], 1), m))
    ob.visible_shadow = False
    return ob


# ---------------------------------------------------------------- the season's ground and leaves
def patchy(m, tones, scale, lo, hi, seed=0.0):
    """Lay a second pigment (from tones[0] to tones[1]) over a plant material in patches of the ground, `scale` per metre."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    src = b.inputs["Base Color"].links[0].from_socket
    old = [(l.to_node, l.to_socket) for l in nt.links if l.from_node == src.node and l.from_socket == src]
    o = mt._n(nt, "ShaderNodeVectorMath", operation="ADD")
    mt._link(nt, mt._world(nt), o.inputs[0])
    o.inputs[1].default_value = (seed, seed * 0.7, 0.0)
    k = mt._maprange(nt, mt._noise(nt, o.outputs[0], scale, 5.0, 0.62), lo, hi, 0.0, 1.0, smooth=True)
    col = mt._mix(nt, k, src, mt._mix(nt, mt.tone(nt), *tones))
    for node, sock in old:
        mt._link(nt, col, sock)
    return m


def materials(season):
    mt.materials("dawn")
    L = mt.lin
    if season == "aug":
        straw = (L("#A48C4C"), L("#DEC888"))
        M["blade"] = patchy(mt.foliage("lawn blades", L("#6E7338"), L("#B3AE66"), spec=0.25, rough=0.6, trans=0.40), straw, 0.42, 0.36, 0.52, 3.0)
        M["soil"] = mt.soil("lawn soil", a=L("#66562F"), c=L("#94804E"))
        M["leaf"] = mt.foliage("tree leaves", L("#2E3F1E"), L("#76803A"), spec=0.3, rough=0.6, trans=0.3, a2=L("#4E4A20"), c2=L("#978B45"))
        M["leaf_shrub"] = mt.foliage("shrub leaves", L("#25382A"), L("#64794C"), spec=0.3, rough=0.6, trans=0.2)
        for k in ("bloom", "bloom_white", "bloom_blue"):                                  # nobody has watered them
            M[k] = mt.foliage(f"dry {k}", L("#5C4632"), L("#9C7F5C"), spec=0.15, rough=0.8, trans=0.2)
        M["walk"], M["kerb"] = mt.slab("walk concrete", wet=0.05), mt.slab("kerb concrete", base=mt.P("kerb"), wet=0.05)
    else:
        M["blade"] = mt.foliage("lawn blades", L("#3A6E3A"), L("#9CC064"), spec=0.6, rough=0.36, trans=0.38)
        M["leaf"] = mt.foliage("tree leaves", L("#31551F"), L("#8DAE50"), spec=0.4, rough=0.45, trans=0.4)
        for k in ("bloom", "bloom_white", "bloom_blue"):                                  # not yet in flower: green buds
            M[k] = mt.foliage(f"buds {k}", L("#4C6A3A"), L("#9DB07C"), spec=0.3, rough=0.6, trans=0.3)
        M["blossom"] = mt.foliage("blossom", L("#C9A7AE"), L("#F2E6E2"), spec=0.2, rough=0.6, trans=0.35, back=0.9)
        M["walk"] = mt.slab("walk concrete", wet=0.8)
    # the lantern's pane: pale frosted glass by day, its shine in the lamp's own group
    m, nt, b = mt._new("porch lamp glass")
    b.inputs["Base Color"].default_value = (0.62, 0.58, 0.50, 1)
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Emission Color"].default_value = (*mt.PORCH, 1)
    b.inputs["Emission Strength"].default_value = 9.0
    m["emitter"] = True
    m.cycles.emission_sampling = "NONE"
    M["porch_glass"] = m


def in_flower(kit):
    """May: the bare half of the yard tree at the frame's right carries blossom; a few petals have come down."""
    x, y = 16.6, 9.5
    ob = next(o for o in bpy.data.collections["trees"].objects if o.data.name == kit[0][1][2].name and math.hypot(o.location.x - x, o.location.y - y) < 0.1)
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    Q = co.reshape(-1, 4, 3).astype(float)
    c = Q.mean(1)
    rs = np.random.RandomState(61)
    thick = yr.nz(c[:, 0] + 0.7 * c[:, 2], c[:, 1] - 0.4 * c[:, 2], 62, 0.8, 3)
    leaf = rs.uniform(size=len(Q)) < 0.34
    young = c[leaf][:, None] + (Q[leaf] - c[leaf][:, None]) * 0.62
    fl = np.nonzero((rs.uniform(size=len(Q)) < np.clip(0.80 + 1.3 * thick, 0.15, 1.0)) & ~leaf)[0]
    n = 5
    P = np.repeat(c[fl], n, 0) + rs.normal(0, 0.038, (len(fl) * n, 3))
    D = g._unit(rs.normal(0, 1, (len(P), 3)) + np.array((0, 0, 0.3)))
    k = np.arange(len(young))[:, None] * 4 + np.arange(4)
    yo = g.obj("may_leaves", g.fast_mesh("may_leaves", young.reshape(-1, 3), k, M["leaf"], tone=np.repeat(rs.uniform(0, 1, len(young)), 4)))
    bl = g.obj("may_blossom", g.leaves_obj("may_blossom", P, D, rs.uniform(0.034, 0.060, len(P)), M["blossom"], 63, droop=0.1))
    for o in (yo, bl):
        o.matrix_world = ob.matrix_world.copy()
        o.location, o.rotation_euler, o.scale = ob.location, ob.rotation_euler, ob.scale
    ob.hide_render = True
    x, y = rs.uniform(4.0, 19.0, 420), rs.uniform(-9.0, 3.0, 420)
    keep = [(a, b, float(st.gz(a, b)) + (0.052 if st.on_lawn(a, b) else 0.020)) for a, b in zip(x, y) if (st.on_lawn(a, b) or yr.walk_d(np.array([a]), np.array([b]))[0] < 0.55) and rs.uniform() < 0.25 + 0.75 * (a - 4) / 15]
    P = np.array(keep)
    D = g._unit(np.column_stack([rs.normal(0, 1, len(P)), rs.normal(0, 1, len(P)), rs.uniform(0, 0.3, len(P))]))
    g.obj("may_petals", g.leaves_obj("may_petals", P, D, rs.uniform(0.018, 0.030, len(P)), M["blossom"], 64, droop=0.05))


# ---------------------------------------------------------------- the sun and what it goes behind
def suns(season, lt):
    az, dist, top = EDGE[season]
    a = math.radians(az)
    u, v = np.array((math.sin(a), math.cos(a))), np.array((math.cos(a), -math.sin(a)))
    c = np.array((4.0, 0.0)) + u * dist
    # an uneven edge of crowns and roofs, seen only by the sun
    s = np.arange(-95.0, 95.0, 0.5)
    z = top + 0.95 * yr.nz(s, 0 * s, 71 if season == "aug" else 72, 7.0, 4) * 1.6
    lo = np.stack([c[0] + v[0] * s, c[1] + v[1] * s, 0 * s - 3.0], 1)
    hi = lo.copy()
    hi[:, 2] = z
    n = len(s)
    k = np.arange(n - 1)
    ob = g.obj("trees_across", g.fast_mesh("trees_across", np.concatenate([lo, hi]), np.stack([k, k + 1, n + k + 1, n + k], 1), M["bark"]))
    for q in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        setattr(ob, q, False)
    # houses and trees that would stand between it and this house are left out of the sun's way
    corners = np.array([(-7.0, 0.0), (10.8, 0.0), (10.8, 8.6), (-7.0, 8.6), (0.0, -3.2), (10.8, -3.2)]) @ v
    col = bpy.data.collections.new("not in the sun's way")
    for name in ("homes", "trees"):
        for o in bpy.data.collections[name].objects:
            p = np.array((o.location.x, o.location.y))
            if o.type == "MESH" and p @ u > 9.0 and corners.min() - 7.0 < p @ v < corners.max() + 3.0:
                col.objects.link(o)
    for o in bpy.data.collections["range"].objects:
        if o.type == "MESH":
            col.objects.link(o)
    # a board out of sight keeps the porch lamp off the rafters' ends, which would shine like a string of little lights
    b = Buf(60)
    b.box((-0.7, -2.665, 2.70), (11.1, -2.655, 2.96))
    o = b.obj("rafter_shade", M["fence"])
    for q in ("visible_camera", "visible_glossy", "visible_diffuse", "visible_transmission"):
        setattr(o, q, False)
    col.objects.link(o)
    for k in col.collection_objects:
        k.light_linking.link_state = "EXCLUDE"
    print(f"LAKE_TOWN light: {len(col.objects)} things out of the sun's way", flush=True)
    for k, (z_, alt) in enumerate(SUNS[season]):
        li = g.light(f"sun{k}", "SUN", (0, 0, 60), SUN_W, (1.0, 1.0, 1.0), "sun", rot=lt.sun_rot(z_, alt), size=SIZE[season])
        li.light_linking.blocker_collection = col


# ---------------------------------------------------------------- building
def build(season, names, lt):
    """names: the cameras asked for (one season); lt: the stage module."""
    materials(season)
    a, b = SKY[season]
    GROUPS.update(a=_group(f"sky {season} a", lambda nt, d: _sky(nt, d, **a)), b=_group(f"sky {season} b", lambda nt, d: _sky(nt, d, **b)))
    h.build()
    with g.into("near"):
        st.build_near()
    with g.into("streets"):
        st.build_streets(-2, 0, -1, 0)
        g.obj("valley", g.fast_mesh("valley", [(-1000, -5000, -0.172), (900, -5000, -0.172), (900, 5000, -0.172), (-1000, 5000, -0.172)], [(0, 1, 2, 3)], M["field"]))
    with g.into("homes"):
        designs = {k: st.cottage(k, dim=False) for k in range(9)}
    with g.into("trees"):
        kit = st.tree_kit()
    st.build_homes(designs, kit)
    with g.into("house"):
        yr.eave_lip()
    with g.into("range"):
        st.build_range(erode=True)
    with g.into("year"):
        if season == "may":
            in_flower(kit)
        dome()
    with g.into("sky_lights"):
        suns(season, lt)
    mt.SKY["group"], mt.SKY["time"] = _air(season), season
    mt.haze_all(season)
    # every light in a group of its own
    ll.group("sky_a")
    ll.group("air", *[o for o in bpy.data.objects if o.type == "MESH"])
    ll.group("sky_b", bpy.data.objects["second_sky"])
    ll.group("lamp", *[o for o in bpy.data.objects if o.name.startswith(("porch_lamp", "porch_halo", "porch_lantern_glass"))])
    for k in range(len(SUNS[season])):
        ll.group(f"sun{k}", bpy.data.objects[f"sun{k}"])
    lt.install_hook()
    print(f"LAKE_TOWN light: {season} built for {sorted(names)}, {len(bpy.data.objects)} objects, groups {ll.groups()}", flush=True)


# ---------------------------------------------------------------- the states
def _key(t, keys):
    """Keys [(t, value or (r, g, b)), ...] -> the value at t."""
    T = [k[0] for k in keys]
    V = np.array([np.broadcast_to(np.asarray(k[1], float), (3,)) for k in keys])
    return np.array([np.interp(t, T, V[:, i]) for i in range(3)])


# t runs over the states. sun: which place it is at (-1 not yet, n past the last); the colours are scene linear multipliers
STATES = {
    "aug": dict(n=12, main=4,
                place=[(0, 0.0), (7, 5.0), (8, 5.55), (9, 6.0), (11, 6.0)],
                sun=[(0, (0.74, 0.475, 0.270)), (4, (0.72, 0.385, 0.215)), (8, (0.58, 0.250, 0.150))],
                sky_a=[(0, (0.84, 0.82, 0.82)), (3, (0.70, 0.64, 0.66)), (6, (0.42, 0.34, 0.38)), (9, (0.10, 0.07, 0.085)), (10, 0.0)],
                sky_b=[(0, 0.10), (3, 0.40), (6, 0.80), (9, 1.0), (11, 0.86)],
                lamp=[(0, 0.0), (8, 0.0), (9, 1.0), (11, 1.0)],
                air=((0.66, 0.44, 0.290), (0.105, 0.078, 0.140))),
    "may": dict(n=10, main=8,
                place=[(0, -1.0), (1, -0.7), (9, 4.0)],
                sun=[(0, (0.55, 0.36, 0.26)), (5, (0.80, 0.54, 0.375)), (9, (1.05, 0.765, 0.545))],
                sky_a=[(0, 0.70), (4, 0.62), (9, 0.30)],
                sky_b=[(0, 0.0), (4, 0.20), (9, 0.62)],
                lamp=[(0, 0.80), (4, 0.62), (9, 0.36)],
                air=((0.230, 0.275, 0.410), (0.500, 0.500, 0.600))),
}


def gains(season, t):
    s, n = STATES[season], len(SUNS[season])
    A, B = _key(t, s["sky_a"]), _key(t, s["sky_b"])
    p, c = float(_key(t, s["place"])[0]), _key(t, s["sun"])
    G = dict(sky_a=A, sky_b=B, lamp=_key(t, s["lamp"]), air=A * np.array(s["air"][0]) + B * np.array(s["air"][1]))
    for k in range(n):
        G[f"sun{k}"] = c * max(0.0, 1.0 - abs(p - k))
    return G


def develop(season, layers, path, exposure, deliver=None):
    """All states of the season as <path>_sNN.png, the main one as <path> too (at the layers' own size)."""
    s = STATES[season]
    for t in range(s["n"]):
        out = path.replace(".png", f"_s{t:02d}.png")
        d = ll.develop(layers, gains(season, t), exposure, out, cold_bloom=((10, 0.05), (45, 0.04)))
        if t == s["main"]:
            ll.write_png(path, d)
        if deliver and layers["air"].shape[1] < deliver[0]:
            big = out.replace(".png", ".big.png")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out, "-vf", f"scale={deliver[0]}:{deliver[1]}:flags=lanczos,unsharp=5:5:0.35:5:5:0", big], check=True)
            os.replace(big, out)


def film(season, render, path, *args, exposure=-0.2, **kw):
    layers = ll.render_layers(render, *args, exposure=exposure, keep=f"lake_town_year_{season}_{args[1][0] if len(args) > 1 else 0}", **kw)
    final = os.path.basename(path).startswith(("color", "final"))
    develop(season, layers, path, exposure, deliver=(1920, 1080) if final else None)


def redevelop(season, npz, path, exposure=-0.2, deliver=None):
    """The states again from kept layers, no render."""
    with np.load(npz) as z:
        develop(season, {n: z[n].astype(np.float32) for n in z.files}, path, exposure, deliver)
