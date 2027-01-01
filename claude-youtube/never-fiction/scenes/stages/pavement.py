"""Stage: an ordinary street of the Midlands at one in the morning, and once by day. Nobody is in it.

Brick terraces on our side, across the road a long privet hedge with a worn place at its foot, a street lamp, closed shops far off.
It has rained; the night is mild. No street in particular: no name, no number, no word on car, shop or wall.

Cameras: empty (the road, the lamp, the hedge), hedge (the worn place at its foot: nothing comes out of it), hedge_day (the same
picture in plain daylight), police (low over the wet road: a patrol car, its blue lights on the walls), kerb, light (only the blue on brick).
Places: student_spot on our kerb, officer_a_spot, officer_b_spot by the car.
Light groups: lamp hedge (the lantern by the hedge), lamp near, lamp far, lamp end, homes (two or three curtains with a light behind them), air (the
lamps' cones in the damp), sky, day sun; for the patrol car b1 .. b12 (the light
bar's modules, 0 = ahead of the car, every 30 degrees clockwise) and heads.
The beacon turns and the leaves move without a second render: hospital_bay_relight.py clip <layers> out.mp4 --program beacon; pavement_wind.py.
Written beside a final of `police`: _s1 .. _s4 (four moments of a turn), _off (the bar dark between two flashes).

    heavy <bpy python> -I scenes/shoot.py -- pavement hedge out/stages/pavement/prev.png --res 960x540 --spp 24
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy  # noqa: E402

import hospital_bay_layers as ll  # noqa: E402
import hospital_bay_relight as rl  # noqa: E402
import pavement_car as pc  # noqa: E402
import pavement_mats as mats  # noqa: E402
import pavement_set as ps  # noqa: E402
import setkit as sk  # noqa: E402
from hospital_bay_kit import holder, light, only, spot  # noqa: E402

GRADE = ll.GRADE
EXPOSURE = -2.0
SEAT = dict(loc=(-0.10, 3.60, ps.ZK), faces=(1.0, 0.0), feet=(0.42, 3.60, 0.01))     # sits on the kerb, looks over the road
CAR = dict(at=(1.10, 10.9), heading=-93.5)                                          # pulled in to our kerb, nose to us


def turn(a):
    """The bar's twelve modules when its beam looks along a (degrees clockwise from ahead)."""
    return rl.beacon(a)


STATES = {f"s{k + 1}": turn(a) for k, a in enumerate((20, 75, 160, 290))}
STATES["off"] = {f"b{k + 1}": 0.0 for k in range(12)}
MAIN = turn(48)
BAR = tuple(f"b{k + 1}" for k in range(12))
NIGHT = {"lamp near": 1.0, "lamp far": 1.0, "lamp end": 1.0, "lamp hedge": 1.0, "heads": 1.0, "sky": 1.0, "homes": 1.0, "air": 1.0}
AIR = dict(density=0.0022, haze=(0.050, 0.083, 0.120), reach=95.0, lamps={n: (x + 0.86 * s, y, ps.ZK + 6.6 + 0.24, w) for n, (x, y, s, w) in ps.LAMPS.items()}, colour=mats.LAMP)      # a damp night: each lamp has its cone


def look(c):
    """Before a camera's render: which cars stand in the street, night or day."""
    for o in bpy.data.objects:
        if o.get("only"):
            o.hide_render = o["only"] not in c.get("show", ())
    bpy.context.scene.world.node_tree.nodes["day"].outputs[0].default_value = float(c.get("day", 0))


EMPTY = dict(before=look, show=(), skip=BAR + ("heads", "day sun"), gains=dict(NIGHT), clip_end=400, air=AIR)
HEDGE = dict(loc=(3.15, 7.95, 1.02), aim=(7.70, 12.50, 1.02), lens=35, focus="gap mark", fstop=4.0, shift=(0.0, -0.010), clip_end=400, before=look)
POLICE = dict(before=look, show=("patrol", "parked"), skip=("day sun",), gains={**NIGHT, **MAIN}, states=STATES, clip_end=400)
CAMERAS = {
    "empty": dict(EMPTY, loc=(0.55, -1.60, 1.12), aim=(3.30, 12.00, 1.12), lens=27, focus="gap mark", fstop=5.6, shift=(0.0, 0.085), exposure=-1.85),
    "hedge": dict(HEDGE, exposure=-1.65, show=(), skip=BAR + ("heads", "day sun"), gains=dict(NIGHT), air=AIR),
    "hedge_day": dict(HEDGE, show=(), skip=BAR + ("heads", "homes", "lamp near", "lamp far", "lamp end", "lamp hedge"), exposure=-1.10, gains={"day sun": 1.5}, day=1),
    "police": dict(POLICE, loc=(2.60, 0.60, 0.74), aim=(-1.04, 10.60, 0.74), lens=28, focus="student_spot", fstop=5.6, shift=(0.0, 0.030)),
    "kerb": dict(POLICE, loc=(1.15, 1.70, 0.42), aim=(-0.73, 7.16, 0.30), lens=40, focus="student_spot", fstop=2.5),
    "light": dict(POLICE, loc=(0.90, 2.20, 1.45), aim=(ps.XL, 4.50, 1.86), lens=35, focus=None, fstop=5.6),
}


def build(cast=True):
    mats.build()
    pc.extra_mats()
    ps.build()
    p = pc.car("patrol", "estate", (0.480, 0.525, 0.530), checks=(0.735, 0.905, -2.02, 1.02), patrol=True, steer=0.10, lamps="heads")
    pc.place(p, *CAR["at"], CAR["heading"], ps.ground)
    only("patrol", p)
    for n, shape, rgb, x, y, h in (("parked a", "hatch", (0.020, 0.095, 0.110), 5.02, 22.6, -90.4), ("parked b", "estate", (0.230, 0.020, 0.030), 5.00, 28.6, -89.5), ("parked c", "hatch", (0.090, 0.105, 0.115), 0.95, 24.5, 90.6)):
        q = pc.car(n, shape, rgb)
        pc.place(q, x, y, h, ps.ground)
        only("parked", q)
    spot("student_spot", SEAT["loc"], SEAT["faces"])
    spot("officer_a_spot", (0.05, 7.9, ps.ZK), (-0.1, -1.0))
    spot("officer_b_spot", (-0.95, 8.6, ps.ZK), (0.55, -0.83))
    g = ps.hedge.GAP
    holder("gap mark", (ps.hedge.XH, g["y"], ps.ZH + 0.35))
    sun = light("day sun", "SUN", (0, 0, 20), 3.2, (0.97, 0.99, 1.00), radius=0.0, aim=(5.5, 6.0, 0.0))
    sun.data.angle = 0.60
    ll.group("day sun", sun)
    sk.render = ll.renderer(CAMERAS, EXPOSURE, GRADE, clip=(0.05, 400.0))
