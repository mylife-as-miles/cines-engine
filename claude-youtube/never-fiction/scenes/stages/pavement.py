"""Stage: a kerb at one in the morning. Brick terraces, closed shops far off, wet ground, a patrol car standing with its blue lights on.

An ordinary street of the Midlands that is no street in particular: no name, no number, no word on car, shop or wall. It has rained.
Nobody is here. The place for one is the kerb: SEAT, hips on the granite, feet in the gutter, looking across the road.

Cameras: wide (low over the wet road: the kerb, the terrace, the car and the shops), kerb (the empty place, near), light (only the
blue passing over brick).
Light groups: b1 .. b12 (the light bar's modules, 0 = ahead of the car, every 30 degrees clockwise), heads (the car's side lamps and
dipped beams), lamp near (an LED lantern behind the camera), lamp far, lamp end (the lit one half way, the one by the shops), sky.
The beacon turns without a second render: hospital_bay_relight.py clip <layers> out.mp4 --program beacon. Written beside a final:
_s1 .. _s4 (four moments of a turn), _off (the bar dark between two flashes).

    heavy <bpy python> -I scenes/shoot.py -- pavement wide out/stages/pavement/prev.png --res 960x540 --spp 24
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
NIGHT = {"lamp near": 1.0, "lamp far": 1.0, "lamp end": 1.0, "heads": 1.0, "sky": 1.0}
CAMERAS = {
    "wide": dict(loc=(2.60, 0.60, 0.74), aim=(-1.04, 10.60, 0.74), lens=28, focus="seat mark", fstop=5.6, shift=(0.0, 0.030), gains={**NIGHT, **MAIN}, states=STATES, clip_end=400),
    "kerb": dict(loc=(1.15, 1.70, 0.42), aim=(-0.73, 7.16, 0.30), lens=40, focus="seat mark", fstop=2.5, gains={**NIGHT, **MAIN}, states=STATES, clip_end=400),
    "light": dict(loc=(0.90, 2.20, 1.45), aim=(ps.XL, 4.50, 1.86), lens=35, focus=None, fstop=5.6, gains={**NIGHT, **MAIN}, states=STATES, clip_end=400),
}


def build(cast=True):
    mats.build()
    pc.extra_mats()
    ps.build()
    p = pc.car("patrol", "estate", (0.480, 0.525, 0.530), checks=(0.735, 0.905, -2.02, 1.02), patrol=True, steer=0.10, lamps="heads")
    pc.place(p, *CAR["at"], CAR["heading"], ps.ground)
    for n, shape, rgb, x, y, h in (("parked a", "hatch", (0.020, 0.095, 0.110), 5.02, 22.6, -90.4), ("parked b", "estate", (0.230, 0.020, 0.030), 5.00, 28.6, -89.5), ("parked c", "hatch", (0.090, 0.105, 0.115), 0.95, 24.5, 90.6)):
        q = pc.car(n, shape, rgb)
        pc.place(q, x, y, h, ps.ground)
    e = bpy.data.objects.new("seat mark", None)
    e.location = SEAT["loc"]
    bpy.context.scene.collection.objects.link(e)
    sk.render = ll.renderer(CAMERAS, EXPOSURE, GRADE, clip=(0.05, 400.0))
