"""Stage: an English emergency department, a little before four in the morning. Where a lie runs out.

One lamp is on, over an empty trolley behind a half-drawn curtain; the corridor beside it goes away into the dark with one tube
that cannot make up its mind. Nobody is here, nothing here can be read.

Cameras: wide (the curtain, the gap, the corridor), bay (the trolley through the gap), clock (c["time"]: 3.35, 3.42), chairs.
Light groups: bay (the lamp over the trolley), flicker (the unsteady tube), far (an old tube and the yard beyond), cool (the
desk behind us). States written beside a final: _dip (the tube drops out), _low (half way back).

    heavy <bpy python> -I scenes/shoot.py -- hospital_bay wide,bay out/stages/hospital_bay/prev.png --res 960x540 --spp 24
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy  # noqa: E402

import hospital_bay_layers as ll  # noqa: E402
import hospital_bay_mats as mats  # noqa: E402
import hospital_bay_props as props  # noqa: E402
import hospital_bay_set as hs  # noqa: E402
import setkit as sk  # noqa: E402

GRADE = ll.GRADE
EXPOSURE = -2.0
WHEN = float(os.environ.get("CLOCK", "3.35"))


def hands(c):
    hs.set_clock(c.get("time", WHEN), c.get("second"))


DIP = dict(dip=dict(flicker=0.04), low=dict(flicker=0.38))
CAMERAS = {
    "wide": dict(loc=(0.90, 0.0, 1.22), aim=(-1.4868, 5.9077, 1.22), lens=28, focus="trolley", fstop=4.0, shift=(0.0, -0.055), before=hands, states=DIP),
    "bay": dict(loc=(-0.10, 1.40, 1.30), aim=(-1.22, 6.0, 1.06), lens=35, focus="blanket place", fstop=2.5, before=hands, states=DIP),
    "clock": dict(loc=(-0.92, 4.95, 1.94), aim=(-1.13, 6.5, 2.115), lens=85, focus="clock", fstop=4.0, before=hands, time=3.35),
    "clock_342": dict(loc=(-0.92, 4.95, 1.94), aim=(-1.13, 6.5, 2.115), lens=85, focus="clock", fstop=4.0, before=hands, time=3.42, second=12),
    "chairs": dict(loc=(0.55, 1.05, 0.86), aim=(-1.72, 2.90, 0.56), lens=40, focus="chair b", fstop=2.8, before=hands, states=DIP),
}


def build(cast=True):
    mats.build()
    hs.build()
    props.build()
    sk.render = ll.renderer(CAMERAS, EXPOSURE, GRADE)
