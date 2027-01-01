"""Stage: a quiet English cul-de-sac a few nights before Christmas: mild, wet, everything damp, nobody about. One invented
house with a short drive; on the drive a small pale-blue hatchback, empty, its lights off. It is Maria's: a soft gold glow
lies in its misted window glass, from somewhere that is not that house. Nothing else here is ever gold. Close behind it
his hired car, small, dark red, never sharp, never gold: it stood there before she came.

There is no number, no street name, no sign; no make of car, no real street. The plates are British, yellow behind and white
in front, with road film and seven smears on them: nothing to read at any size.

One build, every hour. A camera names the state it is meant for; STATE=<name> in the environment takes another:
    cold        the night, her windows almost clear (she has just come)
    mist        the same night hours later: breath-grey windows, thick along their lower edge
    blue        mist, and a patrol car's light going round the brick
    lit         blue, and every window of the house lit
    evening     an earlier evening: four windows down the row with the same moving light
    afternoon   grey, damp, the drive empty
    morning     Christmas Eve, colder and dry: a low gold sun, the drive empty behind plain tape, flowers on the low wall

What can move without a new render: each light group is its own layer (see drive_night_light; LAYERS_DIR keeps them):
    tv, tv0..tv3    flickering windows            xmas         the garlands
    head0..head5    headlights along their swing   blue0..blue5 the patrol light, a sixth of a turn each
And with one: the dials her_mist and run (mist covering her windscreen, drops coming down), MIST=, RUN= in the environment.

SPOTS says who stands where in which shot; stand(camera) puts the empties guest_spot, officer_a_spot, officer_b_spot there,
at floor height, turned the way the person faces (-y of the empty is the person's front).

    DN_SKIP=street,plants,far (for quick looks), LAYERS_DIR (keep the layers), DN_BOUNCES

How a night picture of this street is lit (the title picture is the measure: graded mean 43, 4 % under 12, lit brick 29, her
car's side 34, the gold found at once at 480 pixels):
    1. One street lamp in front, in the picture or just out of it: groups lamp (the street) and brick (the same lamp on the
       house alone). It makes the wet pavement, the mist and the outlines, and leaves what faces the camera dark.
    2. A second lamp of the same kind behind the camera, to the left, out of every frame: second_lamp(). It is four lights in one
       place, each falling on one family of things and each its own group: near_wall, near_car, near_glass, near_floor. The
       road, the pavement and the mist are left out, so the lamp in front keeps them.
    3. All groups are rendered once and kept (LAYERS_DIR); GAINS mixes them, TRIM holds what one camera needs. Another mix costs
       seconds: drive_night_mix.py. A part of the picture can be rendered again by itself: PASSES, laid over by the same tool.
    Aim: the brick 25 to 32 and falling off towards the far top corner, her car's side 33 to 38, under 10 % of the picture below 12
    (Rec.709 luma of the graded picture); the gold is the warmest thing there, and it is gone before the edge of its pane.
    GHOST=her makes the picture behind her car (its shadow stays), for a camera that moves past it: final_title_mist_back.
    OVER=1.15 takes the picture that much wider to both sides with the same size of things in it (give --res and --deliver as much
    wider too), for a camera that moves sideways: its middle is the picture as it always was. drive_night_title.py films from it.
    LEASH (GB, 5.5) stops this job before it takes a neighbour's memory; DEPTH_ONLY=<dir> writes only a picture's depth.
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", "..", "noir-kit"), os.path.join(HERE, ".."), HERE):
    sys.path.insert(0, p)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import drive_night_breath as br  # noqa: E402
import drive_night_car as cars  # noqa: E402
import drive_night_depth as dp  # noqa: E402
import drive_night_geo as g  # noqa: E402
import drive_night_hours as hr  # noqa: E402
import drive_night_house as hs  # noqa: E402
import drive_night_light as lt  # noqa: E402
import drive_night_mats as mt  # noqa: E402
import drive_night_plants as pl  # noqa: E402
import drive_night_street as st  # noqa: E402
from drive_night_nodes import emitter  # noqa: E402

EXPOSURE = 0.0
SKIP = set(filter(None, os.environ.get("DN_SKIP", "").split(",")))
ONLY = tuple(filter(None, os.environ.get("ONLY", "").split(",")))                          # a pass of a few light groups, to be mixed into kept layers
PASSES = [(tuple(filter(None, q.split("#")[0].split("@")[0].split(","))), tuple(float(v) for v in q.split("#")[0].split("@")[1].split(",")) if "@" in q else None, q.split("#")[1] if "#" in q else None)
          for q in filter(None, os.environ.get("PASSES", "").split(";"))]
GHOST = tuple(filter(None, os.environ.get("GHOST", "").split(",")))                        # cars the camera looks through (her, red)
OVER = float(os.environ.get("OVER", 1))
GOLD = (1.0, 0.62, 0.26)                                    # on the blue-grey of breath it reads as the lamp in her kitchen
COLD = (0.74, 0.87, 1.0)
HER_AT, RED_AT = (-0.60, -3.90), (1.75, -2.95)


def view(loc, az, el, lens, shift=0.0, fstop=4.0, focus=None, **kw):
    """Stand at loc, look `az` degrees right of north and `el` up."""
    a, e = math.radians(az), math.radians(el)
    aim = (loc[0] + 10 * math.sin(a) * math.cos(e), loc[1] + 10 * math.cos(a) * math.cos(e), loc[2] + 10 * math.sin(e))
    return dict(loc=loc, aim=aim, lens=lens, shift_y=shift, fstop=fstop, focus=focus, **kw)


# The gold: the mirror image of one lit house window, upright, lying in the breath on her glass and leaning with it: in one
# window of her car, going on weakly in the pane beside it. It falls on her window glass alone, never on paint. Each image: its
# middle on the glass (the car's frame), the way the pane faces, its half width and height on the glass (metres), its strength.
# A camera names the set that carries it (gold=...).
SIDE_N, REAR_N, SCREEN_N = (0.04, 0.958, 0.286), (-0.850, 0.0, 0.527), (0.507, 0.0, 0.862)
GLOW = {
    "side": [((-0.735, 0.668, 1.165), SIDE_N, (0.122, 0.112), 1.0),                          # the rear door's window
             ((-1.593, 0.330, 1.190), REAR_N, (0.130, 0.110), 0.026)],                       # weakly, in the rear window
    "rear": [((-1.593, 0.150, 1.200), REAR_N, (0.125, 0.125), 1.0)],
    "front": [((0.619, 0.170, 1.180), SCREEN_N, (0.150, 0.165), 1.0)],
}
CAMERAS = {
    "title": view((-5.10, -10.30, 0.55), 50.0, 0.0, 35, 0.090, 4.0, "her_focus", state="mist"),
    "arrive": view((0.30, -13.00, 1.30), -2.0, 0.0, 35, 0.070, 5.6, None, state="mist", gold=("rear",), hide=("her",), no_mirror=True),    # from across the road: his car on the drive, room for hers; she comes with drive_night_act.py
    "upstairs": view((-0.90, -10.80, 1.35), 9.6, 0.0, 33, 0.087, 5.6, None, state="mist", hide=("her",), no_mirror=True),          # she has not arrived yet: the same evening, a little nearer, his window in the middle
    "neighbours": view((4.20, -13.00, 1.55), 74.0, 0.0, 32, 0.060, 8.0, None, state="evening"),
    "grey": view((-6.40, -13.20, 1.50), 33.0, 0.0, 30, 0.060, 8.0, None, state="afternoon"),
    "car_sharp": view((-3.30, -8.60, 0.95), 29.0, 0.0, 60, 0.020, 2.0, "her_tail", state="mist"),
    "far_window": view((-3.75, -4.15, 1.66), 84.5, 0.0, 60, 0.075, 2.8, "far_focus", state="mist", gold=()),                # across her roof and down the road: between two dark houses, a third
    "glass": view((-1.95, -1.25, 1.50), 148.0, -6.0, 45, 0.0, 4.0, "her_screen", state="mist", gold=("front",)),
    "car_back": view((-1.15, -10.20, 0.95), 4.0, 0.0, 50, 0.020, 4.0, "her_tail", state="mist", gold=("rear",)),
    "glass_gold": view((-3.25, -6.75, 1.30), 38.0, 0.0, 50, 0.0, 3.2, "her_side", state="mist"),
    "step": view((-2.45, -4.90, 1.45), 6.0, 0.0, 40, 0.020, 4.0, "guest_spot", state="mist"),
    "officers": view((-4.60, -12.60, 1.50), 13.0, 0.0, 50, 0.040, 5.6, None, state="blue"),
    "officer_car": view((-2.90, -9.80, 1.25), 17.0, 0.0, 40, 0.030, 4.0, "her_tail", state="blue"),
    "every_window": view((-7.20, -15.20, 1.50), 32.0, 0.0, 26, 0.090, 8.0, None, state="lit"),
    "morning": view((1.35, -7.45, 1.30), 74.0, 0.0, 32, 0.050, 5.6, None, state="morning"),                       # past the end of the drive, which stays out of the picture: nobody has said when her car was taken away
    "flowers": view((2.30, -8.40, 0.85), 48.0, 0.0, 50, 0.0, 2.8, "flower_focus", state="morning"),
    # the first five, kept as spares
    "wide": view((-5.60, -14.20, 0.55), 39.0, 0.0, 27, 0.085, 5.6, "her_focus", state="mist"),
    "car": view((-2.45, -7.05, 1.60), 15.0, -3.0, 35, 0.0, 5.6, "her_focus", state="mist"),
    "door": view((-3.30, -7.60, 1.45), 11.5, 0.0, 40, 0.16, 5.6, None, state="cold"),
    "high": view((-10.5, -19.5, 5.2), 33.0, -12.0, 35, 0.0, 8.0, None, state="mist"),
    "far": view((-25.5, -52.0, 1.9), 29.0, 2.0, 45, 0.0, 8.0, None, state="mist"),
}
for c in CAMERAS.values():
    c.setdefault("gold", ("side",))
    c["final_res"] = (1280, 720)
# the same cameras under the names of design/SHOTPLAN.md, place by place: out/stages/drive_night/final_<camera>_<state>.png
PLAN = ("title mist", "upstairs mist", "arrive mist", "neighbours evening", "grey afternoon", "step mist", "car_sharp mist", "far_window mist", "glass mist grows", "car_back mist",
        "glass_gold mist", "glass_gold blue", "officers blue", "officer_car blue", "every_window blue", "morning low gold sun", "flowers low gold sun")
for q in PLAN:
    n, s = q.split(" ", 1)
    CAMERAS[q.replace(" ", "_")] = dict(CAMERAS[n], base=n, state={"blue": "lit" if n == "every_window" else "blue", "low gold sun": "morning", "mist grows": "mist"}.get(s, s))

CAMERAS["step_guest"] = dict(CAMERAS["step"], base="step", state="mist", who=(("guest", "step"),))          # 3.11a: the same step once more, with the guest on it
for n, who in (("officers", ("officer_a", "officer_b")), ("officer_car", ("officer_a",))):
    for q in (n, n + "_blue"):
        CAMERAS[q]["who"] = tuple((w, "stand") for w in who)                               # finished people of ../cast_link.py, each on their <who>_spot

# who stands where, in which shot: x, y and the way they face, in degrees right of north (towards the house)
SPOTS = {
    "step": dict(guest=(-1.98, -0.66, 0.0)),
    "officers": dict(officer_a=(-1.46, -1.55, 14.0), officer_b=(-2.58, -1.15, 24.0)),
    "officer_car": dict(officer_a=(-2.02, -5.15, 46.0)),
}

# things that only some hours or some shots need; each is built when a camera first asks for it
PATROL_AT = (2.9, -10.0, 8.0)
NEEDS = {"upstairs": ("side_lamp",), "arrive": ("side_lamp",), "far_window": ("far_gold",), "step": ("porch",), "morning": ("tape_street", "flowers"), "flowers": ("tape", "flowers")}


def _maker(name):
    be = st._back_edge
    if name == "patrol":
        return hr.patrol(_instance, SET["red"], *PATROL_AT)
    if name == "inside":
        return hr.inside()
    if name == "side_lamp":
        return side_lamp()
    if name == "porch":
        return hr.porch()
    if name == "headlights":
        return hr.headlights()
    if name == "far_gold":
        return hr.far_window(72.3, -1.0, -78.0)
    if name == "tape":
        a, b = (-4.55, be(-4.55) + 0.14), (3.10, be(3.1) + 0.14)
        za, zb = float(st.ground(*a)) + 0.62, float(st.ground(*b)) + 0.44
        return hr.tape([((*a, za + 0.10), (*b, zb + 0.16), 0.11), ((*a, za - 0.16), (*b, zb - 0.02), 0.15)])
    if name == "tape_street":                                                              # the same tape where it goes on along the footway to the lamp post
        a, b = (-0.45, -6.38), (8.23, be(8.3) - 0.14)
        za, zb = float(st.ground(*a)), float(st.ground(*b))
        return hr.tape([((*a, za + 1.00), (*b, zb + 1.16), 0.13), ((*a, za + 0.70), (*b, zb + 0.84), 0.20)], seed=6)
    if name == "flowers":
        x, y = 4.10, be(4.1) + 0.14
        z = float(st.ground(x, y)) + FLOWER_Z
        bpy.data.objects["flower_focus"].location = (x + 0.08, y, z + 0.15)
        return hr.flowers(x, y, z, 0.05)
    raise KeyError(name)


FLOWER_Z = 0.458                                           # the top of the bricks on edge that cap the low wall
NEAR = ("near_wall", "near_car", "near_glass", "near_floor")
NIGHT = ("lamp", "brick", "street", "sky", "gold", "tail", "shine", "home", "tv", "xmas") + NEAR
BLUE = tuple(f"blue{i}" for i in range(6))
STATES = {
    "cold": dict(sky="night", groups=NIGHT, her_mist=0.22, red_mist=0.80, wet=1.0),
    "mist": dict(sky="night", groups=NIGHT, her_mist=0.60, red_mist=0.85, wet=1.0),
    "blue": dict(sky="night", groups=NIGHT + BLUE, her_mist=0.64, red_mist=0.88, wet=1.0, show=("patrol",)),
    "lit": dict(sky="night", groups=NIGHT + BLUE + ("inside0", "inside1", "inside2", "inside3"), her_mist=0.64, red_mist=0.88, wet=1.0, show=("patrol", "inside")),
    "evening": dict(sky="evening", groups=("lamp", "brick", "street", "sky", "home", "xmas", "tv0", "tv1", "tv2", "tv3", "near_wall", "near_floor"), her_mist=0.3, red_mist=0.6, wet=1.0, hide=("her", "red")),
    "afternoon": dict(sky="grey", groups=("sky", "xmas"), her_mist=0.0, red_mist=0.0, wet=0.45, hide=("her", "red")),
    "morning": dict(sky="morning", groups=("sky", "sun"), her_mist=0.0, red_mist=0.0, wet=0.0, hide=("her", "red")),
}
ALSO = {"upstairs": ("side", "side_car"), "arrive": ("side", "side_car"), "step": ("porch",), "far_window": ("far",)}
ALIAS = {"frost": "mist", "day": "afternoon"}

# strengths of the light groups in the mix (linear); a state, then a camera, may have its own
GAINS = dict(tail=0.10, gold=1.6, near_wall=2.7, near_car=0.98, near_glass=0.25, near_floor=0.45)
STATE_GAINS = {
    "blue": {f"blue{i}": k for i, k in enumerate((1.0, 0.25, 0.0, 0.0, 0.0, 0.25))},
    "lit": {f"blue{i}": k for i, k in enumerate((0.6, 1.0, 0.25, 0.0, 0.0, 0.0))},
}
EVENING_OF = dict(near_wall=0.5, near_car=0.10, near_glass=0.04, side=4.0, side_car=3.0)                 # the evening she came (1.08a, 1.08b): the lamp from the left carries it; her car stays dark
TRIM = {"upstairs": EVENING_OF, "arrive": EVENING_OF, "flowers": dict(sky=3.0)}                                                         # the wall lies in the shade of the houses, the sun only in the windows across

SET = {}


# ---------------------------------------------------------------- pieces
def _instance(c, paint, x, y, heading, tag):
    """Another car from the same body, in another colour."""
    class Again:
        pass
    a = Again()
    a.s, a.root, a.parts = c.s, g.empty(tag), []
    own = {c.M["paint"], c.M["paint_low"]}
    kids = {c.root: a.root}
    for o in c.parts:
        q = o.copy()
        g.link(q)
        q.parent = kids.get(o.parent, a.root)
        kids[o] = q
        for slot in q.material_slots:
            if slot.material in own:
                slot.link = "OBJECT"
                slot.material = paint
        a.parts.append(q)
    cars.place(a, x, y, heading, st.ground)
    return a


def family(root):
    """Everything that hangs on this empty."""
    def under(o):
        while o is not None:
            if o == root:
                return True
            o = o.parent
        return False
    return [o for o in bpy.data.objects if o.type == "MESH" and under(o)]


def garland(pts, colours, r=0.040, strength=60.0, name="garland", step=0.24, seed=3):
    """Little coloured bulbs along a line, each group of five its five colours."""
    rs = np.random.RandomState(seed)
    P = g.spline(pts, 30, False)
    d = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))))
    q = np.arange(0.05, d[-1], step)
    C = np.stack([np.interp(q, d, P[:, i]) for i in range(3)], 1) + rs.normal(0, 0.012, (len(q), 3))
    B = g.Parts(seed)
    for i, c in enumerate(C):
        B.rod(c - (0, 0, r), c + (0, 0, r), r * 0.72, r * 0.5, i % len(colours), 8)
    o = B.obj(name, [emitter(f"{name}_{i}", c, strength) for i, c in enumerate(colours)])
    o.visible_diffuse = o.visible_shadow = False
    lt.group("xmas", o)
    g.tube(name + "_flex", C + (0, 0, r), 0.004, mt.plastic("#17181B", 0.55, 0.80), res=1)
    return o


XMAS = ((1.0, 0.030, 0.040), (0.040, 0.80, 0.16), (0.050, 0.16, 1.0), (1.0, 0.10, 0.42), (0.16, 0.62, 1.0))


def build(cast=True):
    """Everything; the people of a shot come in with its camera (people())."""
    t0 = time.time()
    SET["cast"] = cast
    lt.leash(float(os.environ.get("LEASH", 5.5)))
    told = lambda s: print(f"  {s} {time.time() - t0:.0f} s, {lt.rss()[0]:.2f} GB", flush=True)
    # ---- the ground
    st.road(CAMERAS["wide"]["loc"])
    st.kerbs()
    st.footways(None)
    st.plots((-2.62, 2.78, -9.0, 0.0))
    st.drive(-2.62, 2.78, 0.0, (HER_AT, RED_AT))
    for s in st.GULLIES:
        st.gully(s)
    st.manhole(9.4, 0.15)
    told("ground")
    # ---- the two cars
    her = cars.car("her", cars.HERS, mt.car_mats("her", "#88A7C0", 0.50, 1.30))
    cars.place(her, *HER_AT, 90.0, st.ground)
    red = cars.car("red", cars.RED, mt.car_mats("red", "#370B0C", 0.20, 1.30))
    cars.place(red, *RED_AT, 270.6, st.ground)                                             # he backed in: it stands nose out, hers nose in, so nobody takes them for two of a kind
    for n, q in (("flower_focus", (4.1, -5.7, 0.7)), ("her_focus", (-1.25, -4.2, 1.15)), ("her_tail", (-1.05, -5.62, 0.95)), ("her_side", (-1.25, -3.85, 1.20)), ("her_screen", (-0.60, -3.25, 1.20)), ("far_focus", (72.0, -1.3, 5.2))):
        g.empty(n, q)
    for who in ("guest", "officer_a", "officer_b"):
        g.empty(who + "_spot", (-1.98, -0.66, 0.0))
    SET.update(her=her, red=red, parts=dict(her=her.parts, red=red.parts))
    told("cars")
    # ---- the house
    ours, _ = hs.pair("ours", (-3.0, 0.0, 0.18), 0, near=True, seed=2, kind="red", tile="brown", door=("#16382F", "#3A2A4A"))
    hs.fittings(ours, 11.6, 8.0, 5.10)
    hs.bins([(-3.46, -0.36, float(st.ground(-3.46, -0.4)) - 0.01, 4, "#1E3A2C", "#1E3A2C"), (-4.10, -0.30, float(st.ground(-4.1, -0.3)) - 0.01, -9, "#35383B", "#5B2E20")])
    st.gate(-4.42, 0.9)
    be = st._back_edge
    st.low_wall([(-4.55, -1.6), (-4.55, be(-4.55) + 0.14)], 0.42, "red", 5, pier=[((-4.55, be(-4.55) + 0.14), 0.66)])
    st.low_wall([(2.98, -0.12), (2.98, be(2.98) + 0.14)], 0.36, "red", 6)
    st.low_wall([(3.10, be(3.1) + 0.14), (6.05, be(6.05) + 0.14)], 0.36, "red", 7, pier=[((6.05, be(6.05) + 0.14), 0.58)])
    st.fence([(-4.55, -1.5), (-4.55, 9.0)], 1.75, seed=8)
    st.fence([(8.75, 1.2), (12.55, 1.6)], 1.75, seed=9)
    told("house")
    # ---- the lamp by the house, the others down the street
    c0, _ = st.lamp(8.3, be(8.3) - 0.14, (0.0, -1.0))
    face = g.lathe("lamp_face", [(0.001, 0.0), (0.105, 0.0)], emitter("lamp face", COLD, 220.0), 32, tuple(c0))
    face.visible_diffuse = face.visible_shadow = face.visible_volume_scatter = False
    l0 = g.spot("lamp_light", tuple(c0 - (0, 0, 0.03)), 2600, COLD, tuple(c0 - (0, 0, 2)), 166, 0.55, 0.11)
    lt.group("lamp", l0, face)
    SET["lantern"] = (l0, face)
    lb = g.spot("lamp_on_house", tuple(c0 - (0, 0, 0.03)), 2600 * 0.36, COLD, tuple(c0 - (0, 0, 2)), 166, 0.55, 0.11)     # the same lamp once more, on our house alone: its brick a third up
    g.only_on(lb, family(ours), "our house")
    lt.group("brick", lb)
    far_lamps = [(*st.at(-25.0, 4.42), (0.866, -0.5)), (35.5, be(20) - 0.10, (0.0, -1.0)), (*st.at(-52.0, -4.42), (-0.866, 0.5))]
    for i, (x, y, tw) in enumerate(far_lamps):
        c, _ = st.lamp(x, y, tw, number=i + 1)
        f = g.lathe("lamp_face", [(0.001, 0.0), (0.105, 0.0)], emitter("lamp face far", COLD, 160.0), 32, tuple(c))
        f.visible_diffuse = f.visible_shadow = f.visible_volume_scatter = False
        lt.group("street", g.spot("street_light", tuple(c - (0, 0, 0.03)), 1700, COLD, tuple(c - (0, 0, 2)), 166, 0.55, 0.11), f)
    if "street" not in SKIP:
        neighbours()
        told("neighbours")
        parked(red)
    if "plants" not in SKIP:
        planting()
        told("plants")
    if "far" not in SKIP:
        beyond()
    second_lamp(ours)
    # ---- gold: in the mist of her window glass, nowhere else
    bpy.context.view_layer.update()
    M = np.array(her.root.matrix_world)
    for pane, glows in GLOW.items():
        for c, n, half, k in glows:
            c, n = M[:3, :3] @ np.array(c) + M[:3, 3], M[:3, :3] @ np.array(n)
            o = hr.beam("gold_" + pane, tuple(c + n * 5.0), tuple(c), 16000 * k, GOLD, 40, hr.window(half, seed=c[0] * 3.7), 0.01)
            o.visible_glossy = False
            g.only_on(o, her.glass, "her glass")
            g.blocked_by(o, her.glass[:1], "no shade in the gold")
            o["pane"] = pane
            lt.group("gold", o)
    lt.group("shine", *[o for o in her.parts if o.type == "MESH" and any(q.material == her.M["paint"] for q in o.material_slots)])
    lt.group("tail", *[o for o in her.parts if "tail_lens" in o.name or "high_lamp" in o.name])
    SET["air"] = lt.fog((-62, -72, -0.6), (88, 84, 13.0), 0.0085)
    SET["lights"] = [o for o in bpy.data.objects if o.type == "LIGHT"]
    sk.render = render
    told("all")
    lt.weigh()


def second_lamp(ours):
    """The next lamp of the same kind, where the road comes up from the south-west: behind the title's camera, to its left.
    Each thing it lights is its own layer, so the brick, the car, its glass and the ground can be set against each other. The
    pavement and the road keep the light they had."""
    c, _ = st.lamp(*st.at(0.0, 4.42), (0.866, -0.5), number=7)
    f = g.lathe("lamp_face", [(0.001, 0.0), (0.105, 0.0)], emitter("lamp face near", COLD, 220.0), 32, tuple(c))
    f.visible_diffuse = f.visible_shadow = f.visible_volume_scatter = f.visible_glossy = False
    lt.group("street", f)
    her, red = SET["her"], SET["red"]
    glass = list(her.glass)                                                                # his car keeps out of it: a shape in the dark, nothing on it brighter than her gold
    cars_ = [o for o in her.parts if o.type == "MESH" and o not in glass]
    at_house = family(ours) + [o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] in ("gate", "fence", "bin", "bins", "hook", "meter") ]
    floor = [o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] in ("drive", "edging", "strip", "shrub_a", "shrub_b", "shrub_c")]
    for name, things, aim, cone in (("near_wall", at_house, (0.6, -1.6, -0.6), 50), ("near_car", cars_, (-1.43, -4.7, 0.5), 44), ("near_glass", glass, (-1.43, -4.7, 0.5), 44), ("near_floor", floor, (-1.6, -5.0, 0.0), 50)):
        o = g.spot(name + "_light", tuple(c - (0, 0, 0.03)), 2600, COLD, aim, cone, 1.0, 0.11)
        g.only_on(o, things, "lit by " + name)
        lt.group(name, o)
        SET[name] = o


WARM = (1.0, 0.74, 0.50)                                                                   # an old lamp, paler than her gold


def side_lamp():
    """A street lamp outside the picture on the left: its light lies slantwise over the brick, through a bare tree that is not in
    the picture either. His car gets a narrow edge of light of its own, so that one counts it at once."""
    pl.tree("tree_side", -5.9, -3.5, 7.2, 0.085, 12, pl.CHERRY)
    trees = [o for o in bpy.data.objects if o.name.split(".")[0].startswith("tree_side")]
    for o in trees:
        o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_transmission = False
    cars_ = set(family(SET["her"].root)) | set(SET["her"].parts) | set(SET["red"].parts)
    o = g.spot("side_lamp", (-12.0, -7.0, 5.6), 2600, WARM, (1.2, 0.0, 2.6), 62, 1.0, 0.06)
    o.visible_glossy = False                                                               # no point of it in a pane: that would be somebody
    g.only_on(o, [q for q in bpy.data.objects if q.type in ("MESH", "CURVE", "CURVES") and q not in cars_], "side lamp on")
    lt.group("side", o)
    x, y = RED_AT
    e = g.area("side_car_edge", (x - 0.3, -0.35, 4.3), (2.6, 0.16), 60, WARM, (x, y - 0.4, 1.2))
    g.only_on(e, [q for q in SET["red"].parts if q.type == "MESH" and q not in SET["red"].glass], "his car")
    g.blocked_by(e, SET["red"].parts[:0], "nothing in its way")
    m = g.area("side_car_mirrors", (x - 2.6, y - 5.0, 2.6), (1.2, 0.8), 26, WARM, (x, y - 0.9, 0.95))              # its wing mirrors, or they are two black lumps
    g.only_on(m, [q for q in SET["red"].parts if q.type == "MESH" and "mirror" in q.name], "his mirrors")
    lt.group("side_car", e, m)
    return trees + [o, e, m]


def neighbours():
    at = st.at
    rose, cream = mt.lit_curtain("#E88FA0", 1.5), mt.lit_curtain("#E6C9C0", 1.1, 22)
    tv = mt.lit_curtain("#8FB6FF", 1.2, 17, 0.9)
    four = {("n1", 0, "live"): "tv0", ("n1", 1, "live"): "tv1", ("n2", 1, "live"): "tv2", ("n3", 0, "live"): "tv3"}
    row = [
        ("n1", (12.7, 0.5), 0, dict(seed=21, kind="brown", tile="grey", profile="pan", door=("#5A1F24", "#20324A"), upper="#BDB8A9", canopy="tiled", lay=1, lit={(0, "live"): tv, (1, "live"): tv})),
        ("n2", (26.7, -0.2), 0, dict(seed=22, kind="red", tile="brown", door=("#2A3B5A", "#37503C"), lay=2, lit={(0, "live"): rose, (1, "live"): tv})),
        ("n3", (40.7, 0.4), 0, dict(seed=23, kind="plum", tile="red", profile="pan", door=("#22252A", "#5A1F24"), lay=0, lit={(0, "bed"): cream, (0, "live"): tv})),
        ("end", (57.5, -4.7), -90, dict(seed=24, kind="red", tile="brown", door=("#20324A", "#3A2A20"), upper="#C4BFAF", lit={(0, "live"): tv})),
        ("s1", (21.8, -21.3), 180, dict(seed=25, kind="buff", tile="brown", door=("#37503C", "#22252A"))),
        ("s2", (35.8, -21.0), 180, dict(seed=26, kind="red", tile="grey", profile="pan", door=("#5A1F24", "#2A3B5A"), upper="#BDB8A9")),
        ("s3", (49.8, -21.4), 180, dict(seed=27, kind="brown", tile="brown", door=("#2A3B5A", "#37503C"))),
        ("w1", at(-18.4, 10.3), 60, dict(seed=28, kind="red", tile="brown", door=("#22252A", "#20324A"))),
        ("w2", at(-32.2, 10.1), 60, dict(seed=29, kind="brown", tile="grey", profile="pan", door=("#2A3B5A", "#5A1F24"), upper="#C4BFAF", canopy="tiled")),
        ("w3", at(-46.0, 10.4), 60, dict(seed=30, kind="red", tile="brown", door=("#37503C", "#22252A"))),
        ("w4", at(-59.8, 10.1), 60, dict(seed=31, kind="plum", tile="red", profile="pan", door=("#20324A", "#37503C"))),
        ("e1", at(-7.4, -10.4), 240, dict(seed=32, kind="red", tile="grey", profile="pan", door=("#22252A", "#5A1F24"))),
        ("e2", at(-21.2, -10.2), 240, dict(seed=33, kind="buff", tile="brown", door=("#20324A", "#2A3B5A"), upper="#BDB8A9")),
        ("e3", at(-35.0, -10.5), 240, dict(seed=34, kind="red", tile="brown", door=("#37503C", "#22252A"))),
        ("e4", at(-48.8, -10.2), 240, dict(seed=35, kind="brown", tile="grey", profile="pan", door=("#5A1F24", "#20324A"))),
    ]
    for name, (x, y), hd, kw in row:
        root, lit = hs.pair(name, (x, y, 0.18), hd, **kw)
        for (k, nm), c in lit.items():
            c.lightgroup = four.get((name, k, nm), "tv" if name == "end" else "home")
    e = 5.10 + 0.18 + 0.02
    garland([(40.9, 0.4 - 0.37, e), (43.0, 0.4 - 0.37, e - 0.03), (46.3, 0.4 - 0.37, e)], XMAS, name="garland_eaves")
    garland([(41.15, 0.36, 0.5), (41.18, 0.36, 2.52), (41.72, 0.36, 2.62), (42.26, 0.36, 2.52), (42.30, 0.36, 0.5)], XMAS, name="garland_door", seed=5)
    garland([(57.1, -6.9, 1.1), (57.1, -7.9, 2.6), (57.1, -8.9, 1.1)], XMAS, name="garland_end", seed=8)
    # walls, hedges and wires between them
    be = st._back_edge(20.0)
    st.low_wall([(12.9, be + 0.14), (17.3, be + 0.14)], 0.42, "brown", 15, "slab")
    st.low_wall([(26.9, be + 0.14), (31.4, be + 0.14)], 0.42, "red", 16)
    k = st.pole(15.1, be - 0.12)
    k2 = st.pole(43.5, be - 0.10, seed=6)
    k3 = st.pole(*st.at(-14.0, 4.45), seed=7)
    st.wires([(k, (2.85, 4.10, 8.35), 0.55), (k, (8.60, 0.25, 5.10), 0.35), (k, (12.75, 0.4, 5.05), 0.25), (k, (24.2, 0.4, 5.05), 0.35), (k, (26.8, -0.3, 5.05), 0.5), (k, k2, 0.9),
              (k, (21.7, -21.0, 5.05), 0.5), (k2, (40.8, 0.3, 5.05), 0.2), (k2, (35.7, -20.8, 5.1), 0.4), (k3, tuple(st.at(-7.0, 10.3)) + (5.1,), 0.2), (k3, tuple(st.at(-20.0, 10.2)) + (5.1,), 0.2),
              (k3, tuple(st.at(-14.0, -10.3)) + (5.1,), 0.5), (k3, (-2.9, 0.2, 5.15), 0.45)])


def parked(red):
    """Cars that have stood since the afternoon, rained on."""
    p = {k: mt.car_paint(f"parked {k}", h, 0.25, 1.2) for k, h in (("blue", "#22355A"), ("grey", "#70757A"), ("green", "#2A4536"), ("silver", "#9A9FA3"))}
    be = st._back_edge(20.0)
    for i, (pt, x, y, hd) in enumerate((("blue", 18.6, -3.4, 90), ("silver", 24.0, be - 2.75, 180), ("green", 39.2, -3.2, 90), ("grey", 31.0, be - 7.05, 1.0), ("grey", *st.at(-26.5, 8.0), 150), ("blue", *st.at(-10.8, 7.9), 150),
                                       ("silver", *st.at(-18.5, -1.75), 60), ("green", *st.at(-36.0, 1.72), 240), ("blue", *st.at(-33.5, -8.0), -30))):
        _instance(red, p[pt], x, y, hd, f"parked{i}")


def planting():
    be = st._back_edge
    t = pl.tree("tree", 6.35, -3.7, 6.6, 0.082, 4, pl.CHERRY)
    b = pl.tree("birch", 11.3, -2.1, 8.6, 0.075, 9, pl.BIRCH)
    for i, (x, y, a, k, src) in enumerate(((23.0, 3.0, 1.0, 1.15, t), (38.6, 9.0, 2.0, 1.5, t), (-9.5, 7.0, 0.5, 1.55, t), (-15.0, 2.0, 2.2, 1.3, b), (4.5, 19.0, 0.3, 1.9, t), (16.5, 21.0, 4.0, 1.7, b), (30.0, 22.0, 5.0, 2.1, t),
                                          (52.0, 8.0, 3.0, 1.8, t), (56.0, -24.0, 1.4, 1.9, b), (40.0, -33.0, 2.6, 2.0, t), (20.0, -34.0, 0.9, 1.8, b), (64.0, 2.0, 3.3, 2.0, b))):
        pl.again(src, f"tree{i}", x, y, a, k)
    for i, (s, l, a, k) in enumerate(((-24.5, 19.0, 1.0, 1.7), (-38.0, 20.0, 2.0, 1.9), (-9.0, -20.0, 0.4, 1.8), (-29.5, -19.5, 4.4, 1.9), (-44.0, -19.0, 5.1, 2.0))):
        pl.again(t if i % 2 else b, f"treew{i}", *st.at(s, l), a, k)
    pl.hedge("hedge_twin", (8.98, be(9.0) + 0.45), (8.98, -0.5), 0.55, 1.20, 26000, 0.030, "privet", 3)
    pl.hedge("hedge_n1", (20.6, be(20) + 0.42), (24.4, be(20) + 0.42), 0.55, 1.05, 9000, 0.034, "privet", 4)
    pl.hedge("hedge_w1", tuple(st.at(-18.3, st.HALF + st.FOOT + 0.45)), tuple(st.at(-12.9, st.HALF + st.FOOT + 0.45)), 0.6, 1.25, 12000, 0.034, "privet", 5)
    pl.hedge("hedge_e1", tuple(st.at(-16.5, -(st.HALF + st.FOOT + 0.45))), tuple(st.at(-9.4, -(st.HALF + st.FOOT + 0.45))), 0.6, 1.15, 12000, 0.034, "privet", 6)
    pl.shrub("shrub_a", -3.98, -5.55, 0.40, 0.42, 0.50, 2600, 0.040, "laurel", 5)
    pl.shrub("shrub_b", -3.88, -4.30, 0.50, 0.46, 0.66, 3600, 0.030, "privet", 6)
    pl.shrub("shrub_c", -3.95, -2.75, 0.46, 0.50, 0.58, 3200, 0.042, "laurel", 7)
    pl.shrub("shrub_d", 4.2, -0.75, 0.55, 0.45, 0.72, 3600, 0.034, "laurel", 8)
    pl.shrub("shrub_e", 5.3, -0.70, 0.42, 0.40, 0.55, 2600, 0.030, "privet", 9)
    inside = lambda x, y: y > np.interp(x, [-4.5, -2.8, 2.9, 6.3], [be(q) + 0.28 for q in (-4.5, -2.8, 2.9, 6.3)])
    pl.grass("lawn_twin", pl.scatter(3.10, 6.05, -5.9, -0.10, 2600, 3, inside), 0.050, 3, 0.03)
    pl.grass("strip", pl.scatter(-4.42, -2.72, -7.9, -0.35, 2100, 4, inside), 0.060, 4, 0.07)
    pl.grass("lawn_n1", pl.scatter(12.9, 20.3, -5.7, 0.2, 800, 5), 0.060, 5, 0.03)
    pl.grass("lawn_gap", pl.scatter(9.4, 12.7, -5.7, 1.2, 1100, 6), 0.065, 6, 0.06)
    pl.grass("lawn_w1", pl.scatter(*_box(-19, -8, 4.9, 9.9), 500, 7, lambda x, y: _lat(x, y, 4.9, 9.9, -19, -8)), 0.065, 7, 0.05)
    rs = np.random.RandomState(8)
    spots = [(*st.at(s, l), 0.035, 46) for s, l in zip(rs.uniform(-6, 20, 34), np.full(34, st.HALF + st.FOOT + 0.02))] + [(*st.at(s, st.HALF + st.KERB), 0.018, 20) for s in rs.uniform(-5, 18, 22)]
    spots += [(x, y, 0.03, 34) for x, y in ((-2.70, -6.3), (-2.68, -5.1), (-2.66, -3.6), (2.86, -5.2), (2.88, -4.6), (-2.5, -0.06), (-0.6, -0.05), (0.9, -0.05), (2.3, -0.06), (0.12, -3.14), (0.12, -6.1), (8.24, -6.0), (8.38, -5.98))]
    pl.grass("weeds", pl.tufts(spots), 0.075, 9, 0.15)
    ch = [(*st.at(s, st.HALF - 0.12), 0.14, n) for s, n in ((-3.2, 9), (-1.0, 14), (1.3, 10), (2.6, 17), (4.4, 12), (7.2, 8), (10.8, 12), (13.4, 9), (16.0, 12))]
    st.leaves(ch + [(-2.3, -0.35, 0.22, 16), (-0.9, -0.25, 0.25, 12), (2.45, -0.35, 0.2, 10), (-2.3, -5.9, 0.35, 12), (4.9, -3.2, 0.9, 40), (6.3, -4.0, 1.0, 40), (-3.7, -3.9, 0.6, 24), (-4.6, -11.2, 0.6, 7), (-3.0, -11.9, 1.0, 9), (1.2, -9.3, 0.9, 10)])


def _box(s0, s1, l0, l1):
    q = np.array([st.at(s, l) for s in (s0, s1) for l in (l0, l1)])
    return q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()


def _lat(x, y, l0, l1, s0, s1):
    s, l = st.lane(x, y)
    return (l > l0) & (l < l1) & (s > s0) & (s < s1)


def beyond():
    """A low ridge behind the roofs, a few cold lights on it."""
    n = pl.N
    az = np.radians(np.linspace(-70, 150, 420))
    hh = 7 + 20 * n.fbm(az * 3.1 + 4, az * 0, 4) + 5 * n.fbm(az * 30, az * 0 + 2, 3)
    V, d = [], 330.0
    for a, h in zip(az, hh):
        V += [(d * math.sin(a), d * math.cos(a), -5.0), (d * math.sin(a), d * math.cos(a), h), ((d + 90) * math.sin(a), (d + 90) * math.cos(a), h * 1.25)]
    g.obj("ridge", g.mesh("ridge", V, g.grid_quads(420, 3), mats=mt.dark(0.010), shade=True))
    rs = np.random.RandomState(5)
    B = g.Parts(5)
    for a, k in zip(np.radians(rs.uniform(-20, 110, 34)), rs.uniform(0.25, 0.92, 34)):
        h = np.interp(a, az, hh) * k
        c = np.array(((d - 2) * math.sin(a), (d - 2) * math.cos(a), h))
        B.rod(c - (0, 0, 0.22), c + (0, 0, 0.22), 0.24, 0.24, 0, 6)
    o = B.obj("ridge_lights", emitter("ridge light", (0.62, 0.86, 1.0), 10.0))
    o.visible_diffuse = False
    lt.group("street", o)


# ---------------------------------------------------------------- the camera's own things
def state_of(n, state=None):
    s = os.environ.get("STATE") or state or CAMERAS[n].get("state", "mist")
    return ALIAS.get(s, s)


def stand(n):
    """Put the markers of the people of this shot where they stand."""
    for who in ("guest", "officer_a", "officer_b"):
        o = bpy.data.objects[who + "_spot"]
        p = SPOTS.get(n, {}).get(who)
        if p:
            x, y, face = p
            z = 0.33 if who == "guest" and n == "step" else float(st.ground(x, y))
            o.location, o.rotation_euler = (x, y, z), (0, 0, math.radians(180 - face))


def people(who):
    """These people stand on their marks, the others are not in the picture. Without the cast (--nocast) nobody comes."""
    have = SET.setdefault("people", {})
    for w, how in who if SET.get("cast") else ():
        if (w, how) not in have:
            import cast_link
            have[w, how] = cast_link.place(w, how, at=w + "_spot")
    for k, p in have.items():
        p.show(k in who)


def show(name, on):
    for o in SET["parts"].get(name, []):
        o.hide_render = o.hide_viewport = not on


def dress(n, state=None):
    """Turn the whole set to the hour of this camera (or of STATE)."""
    k = STATES[state_of(n, state)]
    want = (set(k.get("show", ())) | set(NEEDS.get(n, ())) | {"her", "red"}) - set(k.get("hide", ())) - set(CAMERAS[n].get("hide", ()))
    for name in want - set(SET["parts"]):
        SET["parts"][name] = _maker(name)
    for name in SET["parts"]:
        show(name, name in want)
    mt.turn(wet=k["wet"], her_mist=float(os.environ.get("MIST", k["her_mist"])), red_mist=k["red_mist"], run=float(os.environ.get("RUN", 0.0)))
    names = tuple(k["groups"]) + ALSO.get(n, ())
    if ONLY:
        names = tuple(q for q in names if q in ONLY)
    lt.use(names)
    bpy.context.scene.world = lt.sky_world(k["sky"]) if "sky" in names else lt.no_sky()
    for o in bpy.data.objects:                                                             # lamps of other hours are out
        if o.type == "LIGHT":
            o.hide_render = bool(o.lightgroup) and o.lightgroup not in names
    SET["air"].hide_render = k["sky"] in ("grey",) or bool(ONLY and not {"lamp", "street", "sky"} & set(ONLY))
    stand(n)


def clay_state(n, c):
    dress(CAMERAS.get(n, {}).get("base", n if n in CAMERAS else "title"), CAMERAS.get(n, {}).get("state"))


def prepare(res):
    """Set the scene for the camera that stands there."""
    sc = bpy.context.scene
    name = sc.camera.get("stage_camera", "title")
    cfg, cam = CAMERAS[name], sc.camera
    n = cfg.get("base", name)
    cam.data.sensor_width = 36 * OVER
    cam.data.shift_y = cfg.get("shift_y", 0.0) / OVER                                      # the shift is counted in widths
    cam.data.clip_end = 900.0
    dress(n, cfg.get("state"))
    bpy.context.view_layer.update()
    people(cfg.get("who", ()))
    for o in bpy.data.objects:
        if "pane" in o:
            o.hide_render = o["pane"] not in cfg["gold"] or "gold" not in lt.groups()
            o.visible_camera = "her" not in GHOST
    for tag in GHOST:                                                                      # what is behind a car, with its shadow still there: for a camera that moves past it
        for o in SET["parts"][tag]:
            o.visible_camera = False
    for o in bpy.data.objects:
        if o.name.split(".")[0] == "bin":                                                  # from the front their shadow on the fence sits there like an animal
            o.visible_shadow = n not in ("upstairs", "arrive")
        if o.name.startswith("ours_curtain0bed"):                                          # his window: nothing drawn, no light, the darkest of them all
            o.hide_render = n in ("upstairs", "arrive")
    for o in (SET["near_wall"], bpy.data.objects["lamp_on_house"]):                        # in the front door's glass its mirror was a face, in an upstairs pane a white stroke
        o.visible_glossy = not cfg.get("no_mirror", False)
    for o in SET["lantern"]:                                                               # seen in a dark pane, the lamp would be taken for somebody's light
        o.visible_glossy = not cfg.get("no_mirror", False)
    bpy.context.view_layer.update()
    star(cam)
    return n, state_of(n, cfg.get("state"))


def star(cam, along=(-0.55, -1.30)):
    """Put the lamp's reflection, one hard point, on the near edge of her roof: find a spot there that this camera sees, and
    turn the lamp's mirror direction to it."""
    her = SET["her"]
    if any(o.hide_render for o in her.parts[:1]):
        return
    from mathutils import Vector as V3
    M = her.root.matrix_world
    eye, dg, best = cam.matrix_world.translation, bpy.context.evaluated_depsgraph_get(), None
    near = (M.inverted() @ eye).y
    for o in her.parts:
        if o.type != "MESH" or o.lightgroup != "shine":
            continue
        N3 = o.matrix_world.to_3x3()
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            q = M.inverted() @ p
            n = (N3 @ v.normal).normalized()
            if q.z < 1.34 or not along[1] < q.x < along[0] or q.y * near < 0 or not 0.35 < n.z < 0.80 or n.dot(eye - p) < 0:
                continue
            score = abs(n.z - 0.55) + 0.25 * abs(q.x + 0.95)
            if best is None or score < best[0]:
                hit, at_, *_ = bpy.context.scene.ray_cast(dg, eye, (p - eye).normalized())
                if hit and (at_ - p).length < 0.03:
                    best = (score, p, n)
    if best is None:
        print("STAR: no place for it", flush=True)
        mt.turn(star_x=0.0, star_y=0.0, star_z=0.0)
        return
    d = (best[1] - eye).normalized()
    r = d - 2 * d.dot(best[2]) * best[2]
    mt.turn(star_x=r.x, star_y=r.y, star_z=r.z)
    print("STAR at", [round(q, 2) for q in best[1]], "towards", [round(q, 2) for q in r], flush=True)


def gains(text):
    """"sky:1.6,gold:0.8" as numbers."""
    return {a.split(":")[0]: float(a.split(":")[1]) for a in text.split(",") if ":" in a}


def deep(where, name):
    """The picture's depth as tools/dolly.py reads it: <name>.depth.npz and .depth.json."""
    dp.save(where, name, "drive_night", res=(int(round(3840 * OVER)) // 2 * 2, 2160), solid=("side glass", "rear glass", "windscreen", "pane"), hide=("garland",), more=dict(her=[list(q) for q in SET["her"].root.matrix_world]))


def some(path, spp, res, noise_threshold):
    """PASSES="gold,tail@0.1,0.3,0.5,0.6;lamp,sky@...": a few groups each (none named: all), inside a part of the picture
    (x0,y0,x1,y1 from its top left), kept as layers to be laid over a finished picture's (drive_night_mix.py,
    drive_night_move.py). "@box#0.2" takes that much mist on her windows, for a film of it growing."""
    global ONLY
    for small in ((True, False) if os.environ.get("PROOF") else (False,)):
        for i, (names, box, mist) in enumerate(PASSES):
            ONLY = names
            if mist is not None:
                os.environ["MIST"] = mist
            n, k = prepare(res)
            if small:
                lt.settings(8, (640, 360), 0.05, 6)
            else:
                lt.settings(spp, res, noise_threshold, int(os.environ.get("DN_BOUNCES", 7)))
            lt.layers((640, 360) if small else res, keep=("proof_" if small else "") + f"{os.environ.get('PASS_NAME', 'pass')}_{n}_{k}_{i}", box=box)
    ONLY = ()


def render(path, spp=64, res=(1920, 1080), exposure=0.0, noise_threshold=0.02, **_):
    """PROOF=1 first makes a small quick picture beside the real one; MIX="sky:1.6,gold:0.8" overrides the mix."""
    if os.environ.get("DEPTH_ONLY"):                                                       # the depth of a picture that is there already
        n, k = prepare(res)
        lt.settings(1, res)
        lt.write_png(path, np.zeros((8, 8, 3), np.float32))
        deep(os.environ["DEPTH_ONLY"], f"final_{n}_{k}" + ("_back" if GHOST else ""))
        return
    if PASSES:
        some(path, spp, res, noise_threshold)
        lt.write_png(path, np.zeros((8, 8, 3), np.float32))
        if os.environ.get("DEPTH"):
            n, k = prepare(res)
            deep(os.environ["DEPTH"], f"final_{n}_{k}" + ("_back" if GHOST else ""))
        return
    if os.environ.get("BREATH"):                                                           # her windows clear, then all breath, and the maps to go from one to the other
        for name, mist in (("clear", br.CLEAR), ("full", br.FULL)):
            os.environ["MIST"] = str(mist)
            n, k = prepare(res)
            lt.settings(spp, res, noise_threshold, int(os.environ.get("DN_BOUNCES", 7)))
            lt.layers(res, keep=f"breath_{n}_{name}", box=None if name == "clear" else br.box_of(SET["her"].glass))
        br.maps(os.path.join(os.environ["LAYERS_DIR"], f"breath_{n}_maps.npz"), SET["her"])
        lt.write_png(path, np.zeros((8, 8, 3), np.float32))
        del os.environ["MIST"]
        return
    n, k = prepare(res)
    mix = dict(GAINS, **STATE_GAINS.get(k, {}), **TRIM.get(n, {}))
    mix.update(gains(os.environ.get("MIX", "")))
    if os.environ.get("PROOF"):
        lt.settings(8, (640, 360), 0.05, 6)
        lt.develop(lt.layers((640, 360), keep=f"proof_{n}_{k}"), mix, os.path.splitext(path)[0] + "_proof.png", exposure)
    lt.settings(spp, res, noise_threshold, int(os.environ.get("DN_BOUNCES", 7)))
    L = lt.layers(res, keep=f"drive_night_{n}_{k}" + "".join("_" + q for q in ONLY) + ("_back" if GHOST else "") + ("_wide" if OVER != 1 else ""))
    lt.develop(L, mix, path, exposure)
    name = os.path.splitext(os.path.basename(path))[0]
    if name.startswith("final_") or os.environ.get("DEPTH"):
        deep(os.path.dirname(os.path.abspath(path)), name)
