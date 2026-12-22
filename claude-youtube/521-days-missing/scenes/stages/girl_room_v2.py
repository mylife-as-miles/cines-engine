"""girl_room's V2 parts: what the packed room at dawn needs, and the surfaces the first round lacked.

  veneer / dusty_top / panel_glass    plain-sawn oak with cathedral figure and open pores; a dark stand top under a film
                                      of dust with a clean rectangle in it; the wall screen's dead glass
  open_closet()                       a real closet behind the bifold doors: a rod of empty hangers, a shelf; its right-hand
                                      pair of doors folds open per state (set_closet)
  dresser()                           a three-drawer chest on the left wall, its middle drawer half open and half empty
                                      in the packed state (set_drawer)
  console_corner()                    the low stand under the dark wall screen on the wall by the door: dust, the clean
                                      rectangle where a console stood, an HDMI cable and a power cable lying loose

No brand, no logo, no word on anything. Built at real sizes in the room's frame (see girl_room_set).
"""
import math
import random

import bpy  # noqa: F401
from mathutils import Matrix, Vector

import girl_room_mats as mt
import girl_room_set as st

M = mt.M
DRESSER = dict(y0=2.10, y1=2.82, d=0.41, h=0.80)
TV = dict(cx=1.14, w=1.12, h=0.645, z0=0.70)          # the wall screen on the near wall (y = 0)
LOW = dict(x0=0.46, x1=1.82, d=0.40, h=0.43)          # the low stand under it
CLEAN = dict(cx=1.20, cy=0.205, w=0.275, d=0.262)     # where the console stood on it (world x, y)
FOLD = 68.0                                           # how far the open pair of closet doors is folded (deg)
DRAWER_OUT = 0.25


# ---------------------------------------------------------------- materials
def veneer(name, light=(0.33, 0.245, 0.165), dark=(0.135, 0.088, 0.055), rough=0.34, leaf=0.19, seed=0.0):
    """Plain-sawn oak veneer under a satin lacquer, grain along local X: growth rings cut near their crown, so each
    leaf carries a cathedral figure (nested arches running along the board), open pores as short dark dashes gathered
    in each ring's early wood, fine fibre between them; the lacquer sinks into the pores and is rubbed duller toward
    the front edge."""
    m, nt, b = mt._new(name)
    o = mt._obj(nt)
    x, y, z = mt._xyz(nt, o)
    n_ = mt._math
    k = n_(nt, "FLOOR", n_(nt, "DIVIDE", n_(nt, "ADD", y, leaf * 0.32), leaf))
    yl = n_(nt, "SUBTRACT", n_(nt, "SUBTRACT", y, n_(nt, "MULTIPLY", k, leaf)), leaf * 0.18)

    def vec(ax, ay, az=0.0):
        c = mt._n(nt, "ShaderNodeCombineXYZ")
        for s, v in zip("XYZ", (ax, ay, az)):
            if isinstance(v, float):
                c.inputs[s].default_value = v
            else:
                mt._link(nt, v, c.inputs[s])
        return c.outputs[0]
    kk = n_(nt, "ADD", n_(nt, "MULTIPLY", k, 5.31), 1.7 + seed)
    slow = mt._noise(nt, vec(n_(nt, "MULTIPLY", x, 1.5), kk), 1.0, 2.0, 0.5)
    warp = mt._noise(nt, vec(n_(nt, "MULTIPLY", x, 3.0), n_(nt, "MULTIPLY", y, 9.0), kk), 1.0, 3.0, 0.5)
    ys = n_(nt, "ADD", yl, n_(nt, "MULTIPLY", n_(nt, "SUBTRACT", warp, 0.5), 0.022))
    z0 = mt._maprange(nt, slow, 0.25, 0.75, 0.004, 0.085)
    r = n_(nt, "SQRT", n_(nt, "ADD", n_(nt, "MULTIPLY", ys, ys), n_(nt, "MULTIPLY", z0, z0)))
    ring = n_(nt, "FRACT", n_(nt, "DIVIDE", r, 0.0062))                    # 6 mm a year
    late = n_(nt, "POWER", ring, 2.6)                                       # slow into the dark late wood, a sharp end
    early = mt._maprange(nt, ring, 0.0, 0.42, 1.0, 0.0)
    fibre = mt._noise(nt, o, 1.0, 3.0, 0.6, mapping=(9.0, 420.0, 420.0))
    pore = mt._noise(nt, o, 1.0, 1.0, 0.5, mapping=(55.0, 1500.0, 1500.0))
    pore = n_(nt, "MULTIPLY", mt._maprange(nt, pore, 0.56, 0.64, 0.0, 1.0), mt._maprange(nt, early, 0.0, 1.0, 0.18, 1.0))
    broad = mt._noise(nt, vec(n_(nt, "MULTIPLY", x, 2.0), n_(nt, "MULTIPLY", y, 14.0), kk), 1.0, 3.0, 0.55)
    col = mt._mix(nt, mt._maprange(nt, broad, 0.3, 0.7, 0.0, 0.45), light, dark)
    col = mt._mix(nt, n_(nt, "MULTIPLY", late, 0.62), col, dark)
    col = mt._mix(nt, mt._maprange(nt, fibre, 0.35, 0.7, 0.0, 0.28), col, tuple(c * 0.75 for c in dark))
    col = mt._mix(nt, n_(nt, "MULTIPLY", pore, 0.75), col, tuple(c * 0.35 for c in dark))
    mt._link(nt, col, b.inputs["Base Color"])
    rub = mt._noise(nt, o, 7.0, 4.0, 0.62)
    rr = mt._maprange(nt, rub, 0.3, 0.7, rough - 0.07, rough + 0.09)
    rr = n_(nt, "ADD", rr, n_(nt, "MULTIPLY", mt._maprange(nt, y, -0.27, -0.10, 1.0, 0.0), 0.08))
    rr = n_(nt, "ADD", rr, n_(nt, "MULTIPLY", pore, 0.25), clamp=True)
    mt._link(nt, rr, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    b.inputs["Coat Weight"].default_value = 0.18
    b.inputs["Coat Roughness"].default_value = 0.24
    h = n_(nt, "ADD", n_(nt, "MULTIPLY", pore, -1.0), n_(nt, "MULTIPLY", late, 0.25))
    h = n_(nt, "ADD", h, n_(nt, "MULTIPLY", fibre, 0.12))
    mt._bump(nt, b, h, 0.35, 0.00018)
    return mt._remember(name, m)


def dusty_top(name, clean, feet=0.024):
    """The low stand's top (object space, metres from its centre): a dark walnut stain under months of dust. `clean`
    = (cx, cy, w, d): the rectangle where something stood for a year: crisp edges a millimetre soft, a little dust drawn
    in over its front where it was pulled out, four small round marks where its feet were, and two finger drags beside
    it. Dust: a felted film, thicker toward the wall, single motes and short fibres."""
    m, nt, b = mt._new(name)
    o = mt._obj(nt)
    x, y, z = mt._xyz(nt, o)
    f = mt._math
    cx, cy, w, d = clean
    grain = mt._noise(nt, o, 1.0, 5.0, 0.6, mapping=(3.0, 90.0, 90.0))
    pore = mt._maprange(nt, mt._noise(nt, o, 1.0, 1.0, 0.5, mapping=(50.0, 1300.0, 1300.0)), 0.58, 0.66, 0.0, 1.0)
    wood = mt._mix(nt, mt._maprange(nt, grain, 0.32, 0.68, 0.0, 1.0), (0.108, 0.057, 0.034), (0.042, 0.022, 0.014))
    wood = mt._mix(nt, f(nt, "MULTIPLY", pore, 0.6), wood, (0.016, 0.008, 0.005))
    # signed distance to the rectangle (negative inside), its edge wavering by half a millimetre
    wob = f(nt, "MULTIPLY", f(nt, "SUBTRACT", mt._noise(nt, o, 130.0, 2.0, 0.5), 0.5), 0.0016)
    qx = f(nt, "SUBTRACT", f(nt, "ABSOLUTE", f(nt, "SUBTRACT", x, cx)), w / 2 - 0.010)
    qy = f(nt, "SUBTRACT", f(nt, "ABSOLUTE", f(nt, "SUBTRACT", y, cy)), d / 2 - 0.010)
    ox, oy = f(nt, "MAXIMUM", qx, 0.0), f(nt, "MAXIMUM", qy, 0.0)
    sd = f(nt, "SQRT", f(nt, "ADD", f(nt, "MULTIPLY", ox, ox), f(nt, "MULTIPLY", oy, oy)))
    sd = f(nt, "ADD", f(nt, "ADD", sd, f(nt, "MINIMUM", f(nt, "MAXIMUM", qx, qy), 0.0)), f(nt, "SUBTRACT", wob, 0.010))
    outside = mt._maprange(nt, sd, -0.0008, 0.0012, 0.0, 1.0)
    ridge = mt._math(nt, "MULTIPLY", outside, mt._maprange(nt, sd, 0.0, 0.006, 1.0, 0.0))      # dust banked at its edge
    # the front edge of the rectangle: dragged dust where it slid out (toward the room, +y here)
    drag = mt._noise(nt, o, 1.0, 3.0, 0.6, mapping=(95.0, 5.0, 5.0))
    slid = f(nt, "MULTIPLY", mt._maprange(nt, y, cy + d / 2 - 0.05, cy + d / 2 + 0.02, 0.0, 1.0),
             mt._maprange(nt, f(nt, "ABSOLUTE", f(nt, "SUBTRACT", x, cx)), w / 2 - 0.004, w / 2 + 0.002, 1.0, 0.0))
    film = mt._maprange(nt, mt._noise(nt, o, 9.0, 5.0, 0.65), 0.28, 0.72, 0.62, 1.0)
    film = f(nt, "MULTIPLY", film, mt._maprange(nt, y, -0.2, 0.2, 1.05, 0.86))
    streak = mt._maprange(nt, drag, 0.38, 0.6, 0.15, 0.85)
    dust = f(nt, "MULTIPLY", film, outside)
    dust = mt._mix(nt, slid, dust, f(nt, "MULTIPLY", streak, 0.55), data_type="FLOAT")
    # two finger drags in the dust beside it, pulled toward the room
    fingers = None
    for (fx, fy, ln, wd) in ((cx - w / 2 - 0.040, cy + 0.055, 0.075, 0.0068), (cx - w / 2 - 0.063, cy + 0.062, 0.058, 0.0062)):
        g = f(nt, "MULTIPLY", mt._maprange(nt, f(nt, "ABSOLUTE", f(nt, "SUBTRACT", x, fx)), wd * 0.75, wd * 1.1, 1.0, 0.0),
              mt._maprange(nt, f(nt, "ABSOLUTE", f(nt, "SUBTRACT", y, fy)), ln * 0.75, ln, 1.0, 0.0))
        fingers = g if fingers is None else f(nt, "MAXIMUM", fingers, g)
    dust = f(nt, "MULTIPLY", dust, f(nt, "SUBTRACT", 1.0, f(nt, "MULTIPLY", fingers, 0.72)))
    motes = mt._n(nt, "ShaderNodeTexVoronoi", feature="F1")
    motes.inputs["Scale"].default_value = 420.0
    mt._link(nt, o, motes.inputs["Vector"])
    mr, _, _ = mt._xyz(nt, motes.outputs["Color"])
    mote = f(nt, "MULTIPLY", f(nt, "LESS_THAN", mt._out(motes, "Distance"), 0.24), f(nt, "LESS_THAN", mr, 0.22))
    mote = f(nt, "MULTIPLY", mote, f(nt, "ADD", 0.10, f(nt, "MULTIPLY", dust, 0.9), clamp=True))
    felt = mt._maprange(nt, mt._noise(nt, o, 700.0, 3.0, 0.7), 0.3, 0.7, 0.7, 1.15)
    cover = f(nt, "MULTIPLY", f(nt, "MULTIPLY", dust, 0.60), felt)
    cover = f(nt, "ADD", cover, f(nt, "MULTIPLY", ridge, 0.16), clamp=True)
    col = mt._mix(nt, cover, wood, (0.48, 0.41, 0.34))
    # the feet: four round marks, the finish a shade paler and dull
    feet_m = None
    for sx in (-1, 1):
        for sy in (-1, 1):
            dx = f(nt, "SUBTRACT", x, cx + sx * (w / 2 - feet))
            dy = f(nt, "SUBTRACT", y, cy + sy * (d / 2 - feet))
            rad = f(nt, "SQRT", f(nt, "ADD", f(nt, "MULTIPLY", dx, dx), f(nt, "MULTIPLY", dy, dy)))
            ring = mt._band(nt, rad, 0.0045, 0.0085, 0.0007)
            feet_m = ring if feet_m is None else f(nt, "MAXIMUM", feet_m, ring)
    col = mt._mix(nt, f(nt, "MULTIPLY", feet_m, 0.35), col, (0.27, 0.21, 0.17))
    col = mt._mix(nt, f(nt, "MULTIPLY", mote, 0.8), col, (0.64, 0.56, 0.47))
    mt._link(nt, col, b.inputs["Base Color"])
    r = mt._maprange(nt, grain, 0.3, 0.7, 0.26, 0.36)
    r = mt._mix(nt, f(nt, "MULTIPLY", dust, 1.0, clamp=True), r, 0.86, data_type="FLOAT")
    r = f(nt, "ADD", r, f(nt, "MULTIPLY", feet_m, 0.2), clamp=True)
    mt._link(nt, r, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.45
    h = f(nt, "ADD", f(nt, "MULTIPLY", dust, 0.8), f(nt, "MULTIPLY", mote, 1.0))
    h = f(nt, "ADD", h, f(nt, "MULTIPLY", f(nt, "MULTIPLY", felt, dust), 0.5))
    h = f(nt, "ADD", h, f(nt, "MULTIPLY", pore, -0.25))
    mt._bump(nt, b, h, 0.5, 0.0005)
    return mt._remember(name, m)


def panel_glass(name):
    """A switched-off screen: near-black glass with a faint film of dust and the wipe marks of a cloth."""
    m, nt, b = mt._new(name)
    o = mt._obj(nt)
    wipe = mt._maprange(nt, mt._noise(nt, o, 1.0, 4.0, 0.6, mapping=(2.0, 9.0, 9.0)), 0.4, 0.7, 0.0, 1.0)
    b.inputs["Base Color"].default_value = (0.006, 0.0065, 0.0075, 1)
    mt._link(nt, mt._maprange(nt, wipe, 0.0, 1.0, 0.10, 0.22), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    return mt._remember(name, m)


def view(name, sky, cloud, far, near, trees, mist, ground, shrubs, strength=1.0):
    """The view through the window as an emitting backdrop (its own X and Z, so it can be slid up and down for a camera that
    looks from higher up): `sky` = five colours from the hills upward, thin flat `cloud` lit from under the horizon, a far
    range and a nearer one, each paler at its foot where the air lies, a round-topped tree line, a veil of mist over open
    ground, and the garden's shrubs, closest and softest. Every edge is soft: the view is out of focus. From the room's eye
    lines the horizon is at z 1.3 and the pane shows about z -3 to 10."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    f = mt._math
    x, _, z = mt._xyz(nt, mt._obj(nt))

    def field(sx, sz, seed, detail=2.0):
        v = mt._n(nt, "ShaderNodeCombineXYZ")
        mt._link(nt, f(nt, "MULTIPLY", x, sx), v.inputs["X"])
        mt._link(nt, f(nt, "MULTIPLY", z, sz), v.inputs["Z"])
        v.inputs["Y"].default_value = seed
        return mt._noise(nt, v.outputs[0], 1.0, detail, 0.55)

    def layer(col, crest, soft, top, foot, depth):
        """Everything under `crest` takes a colour that runs from `top` at the crest to `foot`, `depth` metres below."""
        d = f(nt, "SUBTRACT", crest, z)
        body = mt._mix(nt, mt._maprange(nt, d, 0.0, depth, 0.0, 1.0), top, foot)
        return mt._mix(nt, mt._maprange(nt, d, -soft, soft, 0.0, 1.0), col, body)

    def blend(a, b, t):
        return tuple((1 - t) * p + t * q for p, q in zip(a, b))
    col = mt._mix(nt, mt._maprange(nt, z, 2.6, 4.6, 0.0, 1.0), sky[0], sky[1])
    for (z0, z1), c in zip(((4.2, 6.6), (6.2, 9.2), (8.8, 14.0)), sky[2:]):
        col = mt._mix(nt, mt._maprange(nt, z, z0, z1, 0.0, 1.0), col, c)
    bank = mt._maprange(nt, field(0.050, 0.62, 5.0, 4.0), 0.50, 0.68, 0.0, 0.80)
    wisp = mt._maprange(nt, field(0.16, 1.70, 9.0, 3.0), 0.54, 0.72, 0.0, 0.45)
    clouds = f(nt, "MULTIPLY", f(nt, "MAXIMUM", bank, wisp), mt._maprange(nt, z, 3.4, 5.6, 0.25, 1.0))
    lit = mt._mix(nt, mt._maprange(nt, z, 4.0, 11.0, 0.0, 1.0), cloud, blend(cloud, sky[3], 0.6))
    col = mt._mix(nt, clouds, col, lit)
    col = layer(col, f(nt, "ADD", 2.0, f(nt, "MULTIPLY", field(0.10, 0.0, 3.0, 2.5), 3.2)), 0.10, far, blend(far, sky[0], 0.42), 2.2)
    col = layer(col, f(nt, "ADD", 1.85, f(nt, "MULTIPLY", field(0.09, 0.0, 11.0), 1.8)), 0.12, near, blend(near, far, 0.40), 1.6)
    crowns = f(nt, "ADD", f(nt, "MULTIPLY", field(0.22, 0.0, 21.0, 1.0), 1.5), f(nt, "MULTIPLY", field(1.1, 0.0, 31.0, 1.5), 0.75))
    col = layer(col, f(nt, "ADD", 1.05, crowns), 0.22, trees, blend(trees, mist, 0.20), 1.2)
    edge = f(nt, "ADD", 1.25, f(nt, "MULTIPLY", field(0.12, 0.0, 41.0, 1.0), 0.35))
    col = layer(col, edge, 0.35, mist, ground, 2.0)
    bushes = f(nt, "ADD", f(nt, "MULTIPLY", field(0.17, 0.0, 51.0, 1.0), 3.0), f(nt, "MULTIPLY", field(0.62, 0.0, 61.0, 1.0), 0.8))
    col = layer(col, f(nt, "ADD", -2.7, bushes), 0.50, shrubs, blend(shrubs, (0.0, 0.0, 0.0), 0.45), 2.4)
    em = mt._n(nt, "ShaderNodeEmission")
    mt._link(nt, col, em.inputs["Color"])
    em.inputs["Strength"].default_value = strength
    mt._link(nt, em.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    return mt._remember(name, m)


def materials():
    view("dusk", sky=((0.98, 0.40, 0.33), (0.86, 0.30, 0.40), (0.50, 0.215, 0.50), (0.235, 0.155, 0.485), (0.085, 0.085, 0.330)),
         cloud=(1.00, 0.36, 0.40), far=(0.250, 0.135, 0.330), near=(0.105, 0.075, 0.215), trees=(0.026, 0.036, 0.070),
         mist=(0.300, 0.165, 0.270), ground=(0.050, 0.080, 0.070), shrubs=(0.026, 0.056, 0.044))
    view("dawn", sky=((1.00, 0.52, 0.22), (1.00, 0.46, 0.30), (0.74, 0.42, 0.50), (0.27, 0.36, 0.74), (0.10, 0.21, 0.62)),
         cloud=(1.00, 0.46, 0.33), far=(0.250, 0.225, 0.480), near=(0.115, 0.160, 0.310), trees=(0.030, 0.085, 0.060),
         mist=(0.640, 0.370, 0.260), ground=(0.105, 0.200, 0.055), shrubs=(0.032, 0.100, 0.028))
    veneer("desk_top", light=(0.56, 0.330, 0.140), dark=(0.265, 0.125, 0.045))          # honey oak
    veneer("stand_oak", light=(0.200, 0.116, 0.066), dark=(0.078, 0.042, 0.026), rough=0.42, seed=3.0)
    dusty_top("dusty_top", (CLEAN["cx"] - (LOW["x0"] + LOW["x1"]) / 2, CLEAN["cy"] - (0.012 + LOW["d"] / 2), CLEAN["w"], CLEAN["d"]))
    panel_glass("panel_glass")
    mt.plastic("panel_frame", (0.018, 0.018, 0.030), rough=0.42)
    mt.plastic("lead_black", (0.022, 0.034, 0.085), rough=0.5)
    mt.plastic("lead_grey", (0.46, 0.40, 0.31), rough=0.5)
    mt.metal("plug_steel", (0.60, 0.56, 0.48), rough=0.25, brushed=False)
    mt.plastic("port_dark", (0.004, 0.004, 0.005), rough=0.6)
    mt.metal("hanger_hook", (0.72, 0.55, 0.30), rough=0.28)


# ---------------------------------------------------------------- the closet
def open_closet():
    """The closet as a real recess behind the bifold doors: side walls, back, a shelf over a rod of empty hangers, two
    folded things left on the shelf. The right-hand pair (away from the door) folds open (set_closet)."""
    c = st.CLOSET
    w, tm, dm = M["wall"], M["trim"], M["door"]
    y0, y1, hh = c["y0"], c["y1"], c["h"]
    dp = 0.62
    t = st.WALL_T
    st.span("closet_back", (-dp - 0.05, -dp), (y0 - 0.12, y1 + 0.12), (0.0, st.R["h"]), w)
    st.span("closet_sideA", (-dp, -t), (y0 - 0.12, y0 - 0.02), (0.0, st.R["h"]), w)
    st.span("closet_sideB", (-dp, -t), (y1 + 0.02, y1 + 0.12), (0.0, st.R["h"]), w)
    st.span("closet_jambA", (-t, 0.0), (y0 - 0.02, y0), (0.0, hh + 0.02), tm, bevel=0.002)
    st.span("closet_jambB", (-t, 0.0), (y1, y1 + 0.02), (0.0, hh + 0.02), tm, bevel=0.002)
    st.span("closet_jambT", (-t, 0.0), (y0, y1), (hh, hh + 0.02), tm, bevel=0.002)
    st.span("closet_shelf", (-dp, -dp + 0.36), (y0 - 0.02, y1 + 0.02), (1.76, 1.782), tm, bevel=0.003)
    st.span("closet_cleat", (-dp, -dp + 0.02), (y0 - 0.02, y1 + 0.02), (1.67, 1.76), tm, bevel=0.002)
    rx, rz = -0.31, 1.69
    st.cyl("closet_rod", 0.016, y1 - y0 + 0.04, (rx, (y0 + y1) / 2, rz), M["nickel"], rot=(math.radians(90), 0, 0), verts=28)
    cw, ct = 0.073, 0.016
    st.span("closet_casL", (0.0, ct), (y0 - cw, y0), (0.0, hh + cw), tm, bevel=0.004)
    st.span("closet_casR", (0.0, ct), (y1, y1 + cw), (0.0, hh + cw), tm, bevel=0.004)
    st.span("closet_casT", (0.0, ct), (y0 - cw, y1 + cw), (hh, hh + cw), tm, bevel=0.004)
    pw = (y1 - y0) / 4
    # each panel on its own holder at the edge it turns about: 0, 1 fixed shut; 3 turns on the far jamb, 2 folds on 3
    for i in range(4):
        edge = y0 + (i + 1) * pw
        h = st.holder(f"closet_leaf{i}", (0.0, edge, 0.0))
        ya, yb = -pw + 0.002, -0.002
        st.span(f"closet_panel{i}", (0.004, 0.032), (ya, yb), (0.012, hh - 0.004), dm, bevel=0.003, parent=h)
        s = 0.075
        for face, (xa, xb) in (("f", (0.032, 0.036)), ("b", (0.000, 0.004))):
            for nm, (za, zb) in (("top", (hh - 0.004 - s, hh - 0.004)), ("mid", (0.95, 1.08)), ("bot", (0.012, 0.162))):
                st.span(f"closet_p{i}{face}_{nm}", (xa, xb), (ya + s, yb - s), (za, zb), dm, bevel=0.0015, parent=h)
            for sd, yy in (("a", ya), ("b", yb - s)):
                st.span(f"closet_p{i}{face}_st{sd}", (xa, xb), (yy, yy + s), (0.012, hh - 0.004), dm, bevel=0.0015, parent=h)
    for i, (leaf, yy) in enumerate(((1, -0.035), (2, -pw + 0.035))):
        k = st.lathe(f"closet_knob{i}", [(0.0, 0.0), (0.008, 0.0), (0.007, 0.012), (0.012, 0.02), (0.012, 0.026), (0.0, 0.028)],
                     (0.036, yy, 1.0), M["nickel"], segs=24, parent=bpy.data.objects[f"closet_leaf{leaf}"])
        k.rotation_euler = (0, math.radians(90), 0)
    # the hangers, pushed about: gaps where clothes were taken from between them
    rnd = random.Random(5)
    for i, yy in enumerate((0.60, 0.68, 0.95, 1.235, 1.285, 1.335, 1.425, 1.475, 1.585, 1.70, 1.745, 1.86)):
        hanger(f"hanger{i}", (rx, yy, rz + 0.016), rnd.uniform(-13, 13), "hanger" if i % 3 else "hanger_b", rnd.uniform(-2.5, 2.5))
    folded("closet_left0", (-0.45, 1.50, 1.782), (0.27, 0.34, 0.07), "folded_c", 3.0)
    folded("closet_left1", (-0.45, 1.505, 1.850), (0.26, 0.32, 0.05), "folded_b", -4.0)


def hanger(name, at, yaw, mat, sway):
    """A plain moulded hanger on the rod (its plane across the rod): a steel hook, sloping shoulders with a soft drop at
    each end, a trouser bar. `at` is the top of the rod under the hook."""
    h = st.holder(name, at, yaw)
    h.rotation_euler = (0.0, math.radians(sway), math.radians(yaw))
    r = 0.017
    hook = []
    for k in range(15):
        a = math.radians(-35 + 235 * k / 14)
        hook.append((r * math.cos(a), 0.0, r * math.sin(a) - r + 0.0022))
    hook += [(-0.012, 0.0, -0.034), (0.0, 0.0, -0.046), (0.0, 0.0, -0.066)]
    st.tube(name + "_hook", hook, 0.0019, M["hanger_hook"], res=3, parent=h)
    w = 0.205
    arm = [(-w, 0, -0.158), (-w * 0.96, 0, -0.146), (-w * 0.55, 0, -0.100), (-0.03, 0, -0.066), (0, 0, -0.062),
           (0.03, 0, -0.066), (w * 0.55, 0, -0.100), (w * 0.96, 0, -0.146), (w, 0, -0.158)]
    st.tube(name + "_arm", arm, 0.0052, M[mat], res=3, parent=h)
    st.tube(name + "_bar", [(-w, 0, -0.158), (-w * 0.97, 0, -0.171), (-w * 0.9, 0, -0.175), (0, 0, -0.176), (w * 0.9, 0, -0.175),
                            (w * 0.97, 0, -0.171), (w, 0, -0.158)], 0.0040, M[mat], res=3, parent=h)
    return h


def folded(name, at, size, mat, turn, layers=3):
    """A folded garment: `layers` soft slabs, each a rounded sheet a little out of line with the one below."""
    rnd = random.Random(sum(map(ord, name)))
    x, y, z = at
    w, d, hgt = size
    t = hgt / layers
    out = []
    for i in range(layers):
        ob = st.box(f"{name}_{i}", (w * rnd.uniform(0.95, 1.0), d * rnd.uniform(0.95, 1.0), t * 0.99),
                    (x + rnd.uniform(-0.004, 0.004), y + rnd.uniform(-0.004, 0.004), z + t * (i + 0.5)), M[mat],
                    rot=(0, 0, math.radians(turn + rnd.uniform(-1.5, 1.5))))
        rounded(ob, t * 0.47, 0.010, seed=rnd.randrange(100))
        out.append(ob)
    return out


def rounded(ob, bevel, wobble, scale=0.11, seed=0):
    """A box made soft: rounded edges, a fine mesh, a slow uneven swell (cloth folded, not cut)."""
    for md in list(ob.modifiers):
        ob.modifiers.remove(md)
    bv = ob.modifiers.new("round", "BEVEL")
    bv.width, bv.segments = bevel, 4
    rm = ob.modifiers.new("mesh", "REMESH")
    rm.mode, rm.voxel_size, rm.use_smooth_shade = "VOXEL", max(0.004, bevel * 0.55), True
    tx = bpy.data.textures.get("soft_clouds") or bpy.data.textures.new("soft_clouds", "CLOUDS")
    tx.noise_scale = scale
    dp = ob.modifiers.new("swell", "DISPLACE")
    dp.texture, dp.strength, dp.mid_level, dp.texture_coords = tx, wobble, 0.5, "GLOBAL"
    sm = ob.modifiers.new("smooth", "SMOOTH")
    sm.iterations = 3
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def set_closet(open_):
    """Fold the right-hand pair of doors (panels 2 and 3) open by FOLD, or shut it."""
    c = st.CLOSET
    pw = (c["y1"] - c["y0"]) / 4
    a = math.radians(FOLD) if open_ else 0.0
    l3, l2 = bpy.data.objects["closet_leaf3"], bpy.data.objects["closet_leaf2"]
    l3.location = (0.0, c["y1"], 0.0)
    l3.rotation_euler = (0, 0, a)
    l2.location = (pw * math.sin(a), c["y1"] - pw * math.cos(a), 0.0)
    l2.rotation_euler = (0, 0, -a)


# ---------------------------------------------------------------- the dresser
def dresser():
    """A plain three-drawer chest on the left wall, painted like the desk's frame, an oak top: a dish and a folded cloth
    on it. The middle drawer slides (set_drawer): one short stack left at its far end, the rest bare board."""
    y0, y1, d, h = DRESSER["y0"], DRESSER["y1"], DRESSER["d"], DRESSER["h"]
    dw = M["desk_white"]
    xb = 0.016                                      # clear of the baseboard
    st.span("dresser_top", (xb - 0.004, xb + d + 0.012), (y0 - 0.010, y1 + 0.010), (h - 0.022, h), dw, bevel=0.004)
    st.span("dresser_sideA", (xb, xb + d - 0.02), (y0, y0 + 0.018), (0.075, h - 0.022), dw, bevel=0.002)
    st.span("dresser_sideB", (xb, xb + d - 0.02), (y1 - 0.018, y1), (0.075, h - 0.022), dw, bevel=0.002)
    st.span("dresser_back", (xb, xb + 0.008), (y0, y1), (0.075, h - 0.022), dw)
    st.span("dresser_bottom", (xb, xb + d - 0.02), (y0, y1), (0.075, 0.095), dw, bevel=0.002)
    for i, (fx, fy) in enumerate(((xb + 0.04, y0 + 0.05), (xb + d - 0.06, y0 + 0.05), (xb + 0.04, y1 - 0.05), (xb + d - 0.06, y1 - 0.05))):
        st.cyl(f"dresser_foot{i}", 0.017, 0.076, (fx, fy, 0.038), dw, verts=20, r2=0.021)
    fh = (h - 0.022 - 0.095 - 0.004) / 3
    ya, yb = y0 + 0.021, y1 - 0.021
    for i in range(3):
        z0 = 0.097 + i * fh
        z1 = z0 + fh - 0.004
        st.span(f"dresser_rail{i}", (xb, xb + d - 0.024), (y0 + 0.018, y1 - 0.018), (z0 - 0.003, z0 - 0.0005), dw)
        hd = st.holder(f"dresser_drawer{i}", (0.0, 0.0, 0.0))
        xf = xb + d - 0.021
        st.span(f"dresser_front{i}", (xf, xf + 0.019), (ya, yb), (z0, z1), dw, bevel=0.003, parent=hd)
        bx = M["drawer_box"]
        zt = z1 - 0.028
        st.span(f"dresser_boxA{i}", (xb + 0.02, xf), (ya + 0.012, ya + 0.024), (z0 + 0.012, zt), bx, bevel=0.0015, parent=hd)
        st.span(f"dresser_boxB{i}", (xb + 0.02, xf), (yb - 0.024, yb - 0.012), (z0 + 0.012, zt), bx, bevel=0.0015, parent=hd)
        st.span(f"dresser_boxR{i}", (xb + 0.02, xb + 0.032), (ya + 0.024, yb - 0.024), (z0 + 0.012, zt), bx, bevel=0.0015, parent=hd)
        st.span(f"dresser_boxF{i}", (xb + 0.02, xf), (ya + 0.024, yb - 0.024), (z0 + 0.012, z0 + 0.019), bx, parent=hd)
        for s in (-1, 1):
            k = st.lathe(f"dresser_knob{i}{s}", [(0.0, 0.0), (0.008, 0.0), (0.007, 0.011), (0.013, 0.019), (0.013, 0.025), (0.0, 0.027)],
                         (xf + 0.019, (ya + yb) / 2 + s * 0.18, (z0 + z1) / 2), M["nickel"], segs=28, parent=hd)
            k.rotation_euler = (0, math.radians(90), 0)
        if i == 1:
            zz = z0 + 0.019
            for nm, (px, py), size, mm, tr in (("a", (xf - 0.135, yb - 0.155), (0.235, 0.21, 0.052), "folded_a", 2.0),
                                               ("b", (xf - 0.135, yb - 0.152), (0.225, 0.20, 0.046), "folded_b", -2.0),
                                               ("c", (xf - 0.140, yb - 0.158), (0.215, 0.195, 0.044), "folded_a", 1.0)):
                for o in folded(f"dresser_fold_{nm}", (px, py, zz), size, mm, tr, layers=2):
                    o.parent = hd
                zz += size[2]
    book_top = h
    st.lathe("dresser_dish", [(0.0, 0.0), (0.035, 0.0), (0.05, 0.006), (0.062, 0.020), (0.0645, 0.022), (0.062, 0.022), (0.048, 0.010),
                              (0.0, 0.006)], (xb + 0.17, y1 - 0.17, book_top), M["ceramic"], segs=48)
    folded("dresser_cloth", (xb + 0.20, y0 + 0.22, h), (0.24, 0.30, 0.045), "folded_c", 4.0)


def set_drawer(open_):
    bpy.data.objects["dresser_drawer1"].location.x = DRAWER_OUT if open_ else 0.0


# ---------------------------------------------------------------- the low stand and the wall screen
def console_corner():
    """The low stand under the wall screen, on the wall left of the door. On its top a film of dust, the clean rectangle,
    an HDMI cable down from behind the screen with its plug lying in the rectangle and a two-core power cable beside
    it. No console, no controller."""
    x0, x1, d, h = LOW["x0"], LOW["x1"], LOW["d"], LOW["h"]
    ya, yb = 0.012, 0.012 + d
    ok = M["stand_oak"]
    st.span("low_top", (x0, x1), (ya, yb), (h - 0.026, h), M["dusty_top"], bevel=0.0022)
    st.span("low_sideA", (x0 + 0.004, x0 + 0.026), (ya, yb - 0.008), (0.06, h - 0.026), ok, bevel=0.002)
    st.span("low_sideB", (x1 - 0.026, x1 - 0.004), (ya, yb - 0.008), (0.06, h - 0.026), ok, bevel=0.002)
    st.span("low_bottom", (x0 + 0.004, x1 - 0.004), (ya, yb - 0.008), (0.06, 0.080), ok, bevel=0.002)
    st.span("low_back", (x0 + 0.026, x1 - 0.026), (ya, ya + 0.006), (0.08, h - 0.026), ok)
    xm = x0 + (x1 - x0) * 0.36
    st.span("low_div", (xm - 0.010, xm + 0.010), (ya, yb - 0.012), (0.08, h - 0.026), ok, bevel=0.0015)
    # a door on the left bay; the long right bay open, a shelf in it, bare
    st.span("low_door", (x0 + 0.028, xm - 0.012), (yb - 0.026, yb - 0.008), (0.083, h - 0.029), ok, bevel=0.002)
    st.span("low_shelf", (xm + 0.010, x1 - 0.026), (ya + 0.006, yb - 0.03), (0.225, 0.243), ok, bevel=0.0015)
    for i, (fx, fy) in enumerate(((x0 + 0.06, ya + 0.05), (x1 - 0.06, ya + 0.05), (x0 + 0.06, yb - 0.06), (x1 - 0.06, yb - 0.06))):
        st.cyl(f"low_foot{i}", 0.014, 0.061, (fx, fy, 0.0305), M["lead_black"], verts=20, r2=0.018)
    # the wall screen: a thin dark panel on a bracket, 32 mm off the wall
    cx, w, ph, z0 = TV["cx"], TV["w"], TV["h"], TV["z0"]
    st.span("panel_mount", (cx - 0.2, cx + 0.2), (0.0, 0.034), (z0 + 0.18, z0 + 0.46), M["panel_frame"], bevel=0.003)
    st.span("panel_body", (cx - w / 2, cx + w / 2), (0.032, 0.066), (z0, z0 + ph), M["panel_frame"], bevel=0.004)
    st.span("panel_face", (cx - w / 2 + 0.007, cx + w / 2 - 0.007), (0.0655, 0.0668), (z0 + 0.016, z0 + ph - 0.007), M["panel_glass"],
            bevel=0.0006)
    z = h
    # the HDMI cable: down the wall, over the back edge, a slack loop on the top, its plug lying in the clean place
    r = 0.0031
    px, py, a = CLEAN["cx"] + 0.030, CLEAN["cy"] + 0.045, math.radians(152)
    tail = Vector((px, py, 0.0)) - Vector((math.cos(a), math.sin(a), 0.0)) * 0.052
    back = Vector((math.cos(a), math.sin(a), 0.0))
    pts = [(1.36, 0.040, 0.86), (1.362, 0.036, 0.66), (1.37, 0.030, 0.50), (1.385, 0.045, z + 0.012), (1.42, 0.10, z + r),
           (1.50, 0.185, z + r), (1.52, 0.270, z + r), (1.445, 0.322, z + r), (1.345, 0.300, z + r),
           tuple(tail - back * 0.045 + Vector((0, 0, z + 0.0052))), tuple(tail + Vector((0, 0, z + 0.0056)))]
    st.tube("hdmi_lead", pts, r, M["lead_black"], res=5)
    _plug("hdmi", (tail.x, tail.y, z), math.degrees(a))
    # the power lead: from the outlet side, along the back, a loose bend, its two-hole end on the dust beside the place
    r2 = 0.0024
    q = Vector((CLEAN["cx"] - 0.232, CLEAN["cy"] + 0.018, 0.0))
    b2 = math.radians(24)
    bk = Vector((math.cos(b2), math.sin(b2), 0.0))
    tail2 = q - bk * 0.034
    pts = [(0.70, 0.020, 0.20), (0.70, 0.018, 0.36), (0.705, 0.024, z + 0.006), (0.735, 0.085, z + r2), (0.80, 0.215, z + r2),
           (0.742, 0.300, z + r2), (0.668, 0.262, z + r2), (0.705, 0.175, z + r2 * 2.6), (0.80, 0.150, z + r2 * 1.4),
           tuple(tail2 - bk * 0.05 + Vector((0, 0, z + 0.0046))), tuple(tail2 + Vector((0, 0, z + 0.0060)))]
    for s in (-1, 1):                               # a flat two-core lead: two cores side by side
        st.tube(f"power_lead{s}", _offset(pts, s * r2 * 0.92), r2, M["lead_grey"], res=4)
    _figure8("power", (tail2.x, tail2.y, z), math.degrees(b2))


def _offset(pts, d):
    """The path shifted sideways by d in plan."""
    v = [Vector(p) for p in pts]
    out = []
    for i, p in enumerate(v):
        t = v[min(i + 1, len(v) - 1)] - v[max(i - 1, 0)]
        t.z = 0.0
        s = Vector((-t.y, t.x, 0.0)).normalized() if t.length > 1e-6 else Vector((0, 1, 0))
        out.append(tuple(p + s * d))
    return out


def _plug(name, at, turn):
    """A generic HDMI plug lying flat, pointing along +X at turn 0: strain relief, a moulded grip with ribs, the steel
    shell with its slanted lower corners and dark mouth."""
    h = st.holder(name + "_plug", at, turn)
    st.cyl(name + "_relief", 0.0040, 0.016, (0.006, 0, 0.0056), M["lead_black"], rot=(0, math.radians(90), 0), verts=24, r2=0.0050, parent=h)
    st.span(name + "_grip", (0.012, 0.043), (-0.0102, 0.0102), (0.0002, 0.0108), M["lead_black"], bevel=0.0022, parent=h, seg=4)
    for i in range(4):
        st.span(f"{name}_rib{i}", (0.018 + i * 0.0042, 0.0195 + i * 0.0042), (-0.0084, 0.0084), (0.0106, 0.0113), M["lead_black"], bevel=0.0003, parent=h)
    import bmesh
    prof = [(-0.0070, 0.0078), (0.0070, 0.0078), (0.0070, 0.0052), (0.0054, 0.0034), (-0.0054, 0.0034), (-0.0070, 0.0052)]
    bm = bmesh.new()
    f0 = [bm.verts.new((0.043, y, z)) for y, z in prof]
    f1 = [bm.verts.new((0.0555, y, z)) for y, z in prof]
    k = len(prof)
    for i in range(k):
        bm.faces.new((f0[i], f0[(i + 1) % k], f1[(i + 1) % k], f1[i]))
    end = bm.faces.new(f1)
    ins = bmesh.ops.inset_region(bm, faces=[end], thickness=0.0006, depth=0.0)
    ret = bmesh.ops.extrude_face_region(bm, geom=[end])
    bmesh.ops.translate(bm, vec=(-0.008, 0, 0), verts=[v for v in ret["geom"] if isinstance(v, bmesh.types.BMVert)])
    for fc in list(bm.faces):
        if fc is end:
            bm.faces.remove(fc)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    del ins
    sh = st.link_bm(name + "_shell", bm, M["plug_steel"])
    sh.parent = h
    st.span(name + "_tongue", (0.047, 0.0540), (-0.0048, 0.0048), (0.0052, 0.0060), M["port_dark"], parent=h)
    return h


def _figure8(name, at, turn):
    """A generic two-hole power end lying flat, pointing along +X: two rounded lobes, two dark holes in its face."""
    h = st.holder(name + "_end", at, turn)
    st.cyl(name + "_relief", 0.0036, 0.014, (0.004, 0, 0.0060), M["lead_grey"], rot=(0, math.radians(90), 0), verts=24, r2=0.0055, parent=h)
    for s in (-1, 1):
        c = st.cyl(f"{name}_lobe{s}", 0.0060, 0.026, (0.022, s * 0.0043, 0.0060), M["lead_grey"], rot=(0, math.radians(90), 0), verts=36,
                   bevel=0.0012, parent=h)
        c.data.materials[0] = M["lead_grey"]
        st.cyl(f"{name}_hole{s}", 0.0021, 0.004, (0.0336, s * 0.0043, 0.0060), M["port_dark"], rot=(0, math.radians(90), 0), verts=20, parent=h)
    return h


# ---------------------------------------------------------------- the made bed
def rumple(ob, big=0.018, small=0.006):
    """Cloth that has been slept under and pulled straight: slow uneven swells and small creases over the simulated
    drape (before the throw is dropped on it, so the throw lies on them)."""
    ob.modifiers.new("rumple mesh", "SUBSURF").levels = 1
    ob.modifiers["rumple mesh"].render_levels = 1
    for nm, sc, k, basis in (("rumple_big", 0.20, big, "BLENDER_ORIGINAL"), ("rumple_small", 0.055, small, "BLENDER_ORIGINAL")):
        tx = bpy.data.textures.get(nm) or bpy.data.textures.new(nm, "CLOUDS")
        tx.noise_scale, tx.noise_basis = sc, basis
        dp = ob.modifiers.new(nm, "DISPLACE")
        dp.texture, dp.strength, dp.mid_level, dp.texture_coords, dp.direction = tx, k, 0.5, "GLOBAL", "NORMAL"
    return ob
