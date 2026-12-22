"""lake_town: the drive before sunrise (v2-02-09, v2-02-10). The driveway camera, the same for both pictures: pale grey-blue
first light from the whole sky, no sun, the porch lamp still on, dew on the concrete, the jacket in the cold light; and at the
side street's kerb (car1) a plain white patrol car, pulled up across from its lane toward the house, its headlights still on:
a light bar, a push bumper, a dark green band, no lettering, no star, no number.

    driveway_dawn_car0         the street empty
    driveway_dawn_car1         the patrol car, its beacons off
    driveway_dawn_car1_red     the same picture to the pixel with the red half of the bar lit
    driveway_dawn_car1_blue    ... with the blue half lit
The edit blends from the plain one to red and to blue, so the beacons can turn slowly over the road, the door and the jacket.
"""
import math
import os

import bpy
import numpy as np

import lake_town_geo as g
import lake_town_house as h
import lake_town_mats as mt
import lake_town_set as st
import lake_town_year as yr
import light_layers as ll

M = mt.M
Buf, Frame = g.Buf, g.Frame
PATROL_AT = (-11.05, -1.15, -91.5)            # x, y, heading: nose to the south, along the kerb beside the house
RED, BLUE = (1.0, 0.012, 0.030), (0.020, 0.10, 1.0)
HEAD = (1.0, 0.90, 0.76)
LAMPS = {}                                    # what beacons() switches


# ---------------------------------------------------------------- light and air
def sky_first(nt, d):
    """A quarter of an hour before the sun: pale grey-blue, a little paler and greyer low down and toward the north-east."""
    dx, dy, dz = mt._xyz(nt, d)
    up = mt._math(nt, "MAXIMUM", dz, 0.0)
    col = mt._mix(nt, mt._maprange(nt, up, 0.10, 0.75, 0.0, 1.0, smooth=True), (0.300, 0.375, 0.880), (0.130, 0.165, 0.440))
    col = mt._mix(nt, mt._math(nt, "POWER", mt._maprange(nt, up, 0.0, 0.20, 1.0, 0.0), 1.3), col, (0.520, 0.560, 1.060))
    a = math.radians(62.0)
    east = mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", dx, math.sin(a)), mt._math(nt, "MULTIPLY", dy, math.cos(a)))
    near = mt._math(nt, "MULTIPLY", mt._maprange(nt, east, 0.1, 1.0, 0.0, 1.0, smooth=True), mt._maprange(nt, up, 0.0, 0.45, 1.0, 0.0, smooth=True))
    col = yr._add(nt, col, (0.34, 0.27, 0.20), near)
    # a high, even veil: long soft bands, no shapes
    st_ = mt._noise(nt, d, 1.7, 6.0, 0.55, mapping=(1.0, 1.0, 8.0))
    return yr._times(nt, col, mt._maprange(nt, st_, 0.32, 0.68, 0.84, 1.14, smooth=True))


yr.SKYFUN["first"] = sky_first
yr.FILL["first"] = (0.030, 0.045, 0.080)
yr.GAIN["first"] = 1.55
mt.HAZE["first"] = dict(k=0.92, d0=16.0, dd=2600.0, rho=1 / 260.0, H=7.0, tint=(0.80, 0.90, 1.0))


# ---------------------------------------------------------------- dew
def wet(m, rough=0.45, dark=0.72, sheen=0.55):
    """Dew on what is there: darker, and a film that mirrors the sky, whole in the low spots and broken elsewhere."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    o = mt._world(nt)
    film = mt._maprange(nt, mt._noise(nt, o, 0.62, 6.0, 0.62), 0.40, 0.60, 0.25, 1.0, smooth=True)
    li = b.inputs["Base Color"].links
    if li:
        src = li[0].from_socket
        mt._link(nt, yr._times(nt, src, mt._maprange(nt, film, 0.0, 1.0, 1.0, dark)), b.inputs["Base Color"])
    li = b.inputs["Roughness"].links
    r = li[0].from_socket if li else b.inputs["Roughness"].default_value
    mt._link(nt, mt._math(nt, "MULTIPLY", r, mt._maprange(nt, film, 0.0, 1.0, 0.85, rough)), b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.0
    mt._link(nt, mt._math(nt, "MULTIPLY", film, sheen), b.inputs["Coat Weight"])
    mt._link(nt, mt._maprange(nt, mt._noise(nt, o, 7.0, 4.0, 0.6), 0.3, 0.7, 0.10, 0.30), b.inputs["Coat Roughness"])
    return m


def frieze(name, cx, half, y, z_eave, slope, drop, mat):
    """A board under a gable's edge, over the stepped ends of the siding."""
    zp = z_eave + slope * half
    b = Buf(311)
    c = math.hypot(1, slope)
    for sx in (-1, 1):
        P = []
        for d in (0.0, 0.026):
            for x, z in ((cx + sx * (half + 0.01), z_eave), (cx, zp), (cx, zp - drop * c), (cx + sx * (half + 0.01), z_eave - drop * c)):
                P.append((x, y - d, z))
        b.add(P, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 0, 0.5)
    return b.obj(name, mat, bevel=0.004)


# ---------------------------------------------------------------- the patrol car
def _switch(name, rgb, base, rough=0.12):
    """A coloured lens that can be lit: plain plastic when off. -> material (LAMPS[name] holds its strength socket)"""
    m, nt, b = mt._new(name)
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = 0.0
    m.cycles.emission_sampling = "NONE"
    LAMPS[name] = b.inputs["Emission Strength"]
    return m


def patrol(cars):
    s = cars.SPEC["suv"]
    ho = cars.vehicle("suv", "suv", mt.car_paint("patrol paint", (0.60, 0.63, 0.66), s))
    zr = s["gh"]["zr"] + s["gh"]["crown"]
    L2 = s["L"] / 2
    new = []

    def add(b, name, m, **k):
        o = b.obj(name, m, **k)
        o.parent = ho
        new.append(o)
        return o
    # the band along its sides: paint, no words
    M["patrol_band"] = mt.pbr("patrol band", (0.012, 0.050, 0.034), rough=(0.25, 0.35), nscale=3.0, cvar=0.05, coat=0.8)
    xs = np.linspace(-2.36, 2.20, 60)
    for sy in (-1, 1):
        V, F = [], []
        for k, x in enumerate(xs):
            lift = 0.10 * max(0.0, (x + 0.4) / 2.6) ** 1.6
            for z in (0.915, 0.950, 0.985, 1.020):
                V.append((x, sy * (cars.side_y(s, x, z) + 0.0035), z + 0.0 * lift))
            if k:
                for j in range(3):
                    a = (k - 1) * 4 + j
                    F.append((a, a + 4, a + 5, a + 1) if sy < 0 else (a, a + 1, a + 5, a + 4))
        o = g.obj(f"patrol_band{sy}", g.fast_mesh(f"patrol_band{sy}", V, F, M["patrol_band"], smooth=True))
        o.parent = ho
        new.append(o)
    # the bar: two feet, a dark tray, six lenses, a clear middle
    x = -0.26
    b = Buf(321)
    for sy in (-1, 1):
        b.box((x - 0.06, sy * 0.60 - 0.03, zr - 0.05), (x + 0.06, sy * 0.60 + 0.03, zr + 0.055))
    b.box((x - 0.16, -0.665, zr + 0.045), (x + 0.16, 0.665, zr + 0.078))
    add(b, "patrol_bar_tray", M["black_trim"], bevel=0.008)
    M["bar_red"] = _switch("bar red", RED, (0.16, 0.004, 0.007))
    M["bar_blue"] = _switch("bar blue", BLUE, (0.004, 0.012, 0.16))
    M["bar_clear"] = mt.pbr("bar clear", (0.30, 0.31, 0.33), rough=(0.08, 0.14), nscale=20.0, coat=0.6)
    for k, (a, c, m) in enumerate(((0.10, 0.285, "bar_red"), (0.290, 0.475, "bar_red"), (0.480, 0.655, "bar_red"),
                                   (-0.285, -0.10, "bar_blue"), (-0.475, -0.290, "bar_blue"), (-0.655, -0.480, "bar_blue"), (-0.095, 0.095, "bar_clear"))):
        b = Buf(322 + k)
        b.box((x - 0.150, a, zr + 0.079), (x + 0.150, c, zr + 0.158))
        add(b, f"patrol_bar_lens{k}", M[m], bevel=0.014, segs=3)
    # the push bumper
    b = Buf(340)
    for sy in (-1, 1):
        b.box((L2 + 0.10, sy * 0.37 - 0.035, 0.44), (L2 + 0.17, sy * 0.37 + 0.035, 1.07))
        b.box((L2 - 0.12, sy * 0.37 - 0.03, 0.56), (L2 + 0.12, sy * 0.37 + 0.03, 0.62))
    for z in (0.62, 0.93):
        b.box((L2 + 0.095, -0.47, z), (L2 + 0.165, 0.47, z + 0.06))
    for sy in (-1, 1):                                            # its wings round the lamps
        b.beam((L2 + 0.12, sy * 0.40, 0.65), (L2 - 0.10, sy * 0.93, 0.68), 0.05, 0.05)
    add(b, "patrol_push", M["black_trim"], bevel=0.010)
    # the spot lamp at the driver's pillar, a whip on the roof
    b = Buf(341)
    b.cyl((0.80, 0.985, 1.28), (0.95, 0.985, 1.28), 0.070, n=24)
    b.cyl((0.84, 0.985, 1.28), (0.80, 0.90, 1.20), 0.012, n=8)
    b.cyl((-1.9, -0.45, zr - 0.03), (-1.93, -0.45, zr + 0.62), 0.004, n=6)
    add(b, "patrol_fittings", M["black_trim"])
    cars.place(ho, *PATROL_AT, lambda a, c: -0.135)
    bpy.context.view_layer.update()
    W = ho.matrix_world
    from mathutils import Vector
    # headlights: on, dipped
    M["head_on"] = mt.emit("head lamp on", (1.0, 0.93, 0.82), 9.0, sampling="NONE")
    M["halo_head"] = mt.halo("head halo", HEAD, 0.42, 5.0)
    a = math.radians(PATROL_AT[2])
    for sy in (-1, 1):
        o = bpy.data.objects.get(f"suv_head{sy}")
        if o is not None:
            o.data.materials.clear()
            o.data.materials.append(M["head_on"])
        p = W @ Vector((L2 + 0.05, sy * s["head"]["y"], s["head"]["z"]))
        rot = Vector((math.cos(a + math.radians(-2.0 * sy * 0)), math.sin(a), -math.tan(math.radians(3.2)))).to_track_quat("-Z", "Y").to_euler()
        g.light(f"patrol_beam{sy}", "SPOT", tuple(p), 520.0, HEAD, "head", rot=tuple(rot), size=0.06, spot=62, blend=0.75, falloff=5.0)
        g.halo(f"patrol_head_halo{sy}", tuple(p), 0.42, M["halo_head"])
    # beacons
    for key, y0, col in (("red", 0.40, RED), ("blue", -0.40, BLUE)):
        p = W @ Vector((x, y0, zr + 0.19))
        g.light(f"beacon_{key}", "POINT", tuple(p), 1500.0, col, f"beacon_{key}", size=0.09, falloff=6.0)
        M[f"halo_{key}"] = mt.halo(f"halo {key}", col, 0.9, 4.0)
        g.halo(f"beacon_halo_{key}", tuple(p), 0.62, M[f"halo_{key}"])
    return ho


def beacons(asked_for):
    """Both halves of the bar burn in the render, each in its own light group; `film` keeps the one that the camera's name asks
    for. Called by lake_town.apply_camera. -> light trims"""
    for k in ("red", "blue"):
        if f"bar {k}" in LAMPS:
            LAMPS[f"bar {k}"].default_value = 14.0
    return {}


def layer_groups():
    """Everything in the group base, the two halves of the bar in groups of their own."""
    ll.group("base", *[o for o in bpy.data.objects if o.type in ("MESH", "LIGHT")])
    for k in ("red", "blue"):
        own = [o for o in bpy.data.objects if o.name in (f"beacon_{k}", f"beacon_halo_{k}") or (o.type == "MESH" and [m.name for m in o.data.materials if m] == [f"bar {k}"])]
        if own:
            ll.group(f"beacon_{k}", *own)


def film(render, path, *args, asked="", exposure=-0.4, **kw):
    """One render with the car and one without: ..._car1 (bar dark), ..._car1_red and ..._car1_blue are mixed from the same layers, so
    they match to the pixel (LAYERS_DIR keeps the layers from one of them to the next)."""
    car = "car1" if "_car1" in asked else "car0"
    here = os.path.dirname(os.path.abspath(__file__))
    src = [os.path.join(here, f"lake_town{n}.py") for n in ("", "_first", "_year", "_geo", "_mats", "_set", "_house", "_cars", "_yard", "_jacket")]

    def shot():
        return ll.render_layers(render, *args, exposure=exposure, **kw)
    # without LAYERS_DIR every call renders: depth.py asks for the same picture from more than one place
    layers = ll.plate(f"lake_town_driveway_{car}_{args[1][0]}", src, shot, args, car) if os.environ.get("LAYERS_DIR") else shot()
    gains = {n: 1.0 if n == "base" else float(asked.endswith(n[6:])) for n in layers}
    ll.develop(layers, gains, exposure, path, cold_bloom=((10, 0.05), (45, 0.04)))


# ---------------------------------------------------------------- building
def build(names, lt, cars, yard, car):
    mt.materials("dawn")
    yr.sky_group("first")
    LAMPS.clear()
    # the same grass, trees and paint without the sun in them: duller, a grey bloom of dew on the blades
    M["blade"] = mt.foliage("lawn blades", mt.lin("#2A4430"), mt.lin("#7F9270"), spec=0.7, rough=0.34, trans=0.20)
    M["soil"] = mt.soil("lawn soil", a=mt.lin("#23281C"), c=mt.lin("#3B4030"))       # the bare rim along the paving: earth, not green
    M["blade_dry"] = mt.foliage("dry stems", mt.lin("#4E4430"), mt.lin("#8C7D5C"), spec=0.3, rough=0.6, trans=0.2)
    M["drive"] = wet(mt.slab("drive concrete", base=mt.dim(mt.P("drive"), 0.86), wet=0.85, stains=((-3.55, -1.7, 0.42, 0.75), (-3.1, -2.5, 0.16, 0.6), (-4.4, -5.9, 0.12, 0.5)),
                             tracks=(-4.95, -3.45, -1.85)))
    M["walk"] = wet(mt.slab("walk concrete", wet=0.8))
    M["kerb"] = wet(mt.slab("kerb concrete", base=mt.P("kerb"), wet=0.8))
    M["asphalt"] = mt.asphalt("asphalt street", wet=1.0)
    h.build()
    with g.into("near"):
        st.build_near()
    with g.into("streets"):
        st.build_streets(-2, 0, -1, 0)
        g.obj("valley", g.fast_mesh("valley", [(-1000, -5000, -0.172), (900, -5000, -0.172), (900, 5000, -0.172), (-1000, 5000, -0.172)], [(0, 1, 2, 3)], M["field"]))
    with g.into("near"):                                          # dark felt in the drive's long joint, whose wet edges caught the lamp
        m = mt.pbr("joint felt", (0.018, 0.018, 0.020), rough=(0.85, 0.95), nscale=30.0)
        for k, (ya, za, yb, zb) in enumerate(((-13.22, -0.118, -11.61, 0.012), (-10.2, 0.014, 0.92, 0.118))):
            g.obj(f"joint_felt{k}", g.fast_mesh(f"joint_felt{k}", [(-3.462, ya, za - 0.006), (-3.438, ya, za - 0.006), (-3.438, yb, zb - 0.006), (-3.462, yb, zb - 0.006)], [(0, 1, 2, 3)], m))
    designs = {}
    with g.into("homes"):
        for k in range(9):
            designs[k] = st.cottage(k, dim=False)
    with g.into("trees"):
        kit = st.tree_kit()
    st.build_homes(designs, kit)
    with g.into("house"):
        yr.eave_lip()
        frieze("garage_frieze", -3.35, 3.35, 0.9 - 0.012, 2.78, 0.52, 0.165, M["trim_x"])
    with g.into("range"):
        st.build_range(erode=True)
    yard.build(cars, False)                                       # the jacket
    if car:
        with g.into("suv"):
            patrol(cars)
    with g.into("sky_lights"):
        g.light("first_glow", "SUN", (0, 0, 60), 0.22, (0.80, 0.88, 1.0), "moon", rot=lt.sun_rot(66.0, 30.0), size=60.0)
    mt.haze_all("first")
    layer_groups()
    lt.install_hook()
    print(f"LAKE_TOWN first light: built for {sorted(names)}, patrol car {bool(car)}, {len(bpy.data.objects)} objects", flush=True)
