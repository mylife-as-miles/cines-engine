"""Stage: an English emergency department, a little before four in the morning. Where a lie runs out.

One lamp is on, over an empty trolley behind a half-drawn curtain; the corridor beside it goes away into the dark with one tube
that cannot make up its mind. Nobody is here, nothing here can be read.

Cameras: wide (the curtain, the gap, the corridor), bay (the trolley through the gap), clock and clock_342 (close on the clock;
c["time"]: 3.35 is 3:35), chairs, shade (wide, with a seated shape between lamp and curtain: only its shadow on the cloth).
To put your own shape there: place it at hospital_bay_props.SHADE, switch off its visible_camera, visible_glossy and visible_diffuse.
Light groups: bay (the lamp over the trolley), exam (an examination lamp pushed aside behind the curtain), flicker (the near,
unsteady tube), tubes (the two beyond it), night (blue night lamps low in the walls), hall (a dimmed panel over the chairs and a desk
behind us), yard (the window at the far end). States written beside a final: _dip (the tube drops out), _low (half way back).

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
    """Before a camera's render: the clock, the shape behind the curtain, things that camera should not see."""
    hs.set_clock(c.get("time", WHEN), c.get("second"))
    props.shade(c.get("shade") == "sit")
    for o in bpy.data.objects:
        if o.get("hid"):
            o.visible_camera, o["hid"] = True, False
        if c.get("hide") and o.name.startswith(c["hide"]):
            o.visible_camera, o["hid"] = False, True


DIP = dict(dip=dict(flicker=0.04), low=dict(flicker=0.38))
CAMERAS = {
    "wide": dict(loc=(0.90, 0.0, 1.22), aim=(-1.4868, 5.9077, 1.22), lens=28, focus="trolley", fstop=4.0, shift=(0.0, -0.055), before=hands, states=DIP),
    "bay": dict(loc=(-0.10, 1.40, 1.30), aim=(-1.53, 6.0, 1.06), lens=35, focus="blanket place", fstop=2.5, before=hands, states=DIP, hide=("shell", "leg", "foot", "brace")),
    "clock": dict(loc=(-0.92, 4.95, 1.94), aim=(-1.13, 6.5, 2.115), lens=85, focus="clock", fstop=4.0, before=hands, time=3.35, hide=("iv ",)),
    "clock_342": dict(loc=(-0.92, 4.95, 1.94), aim=(-1.13, 6.5, 2.115), lens=85, focus="clock", fstop=4.0, before=hands, time=3.42, second=12, hide=("iv ",)),
    "chairs": dict(loc=(0.55, 1.05, 0.86), aim=(-1.72, 2.90, 0.56), lens=40, focus="chair b", fstop=2.8, before=hands, states=DIP),
}


CAMERAS["shade"] = dict(CAMERAS["wide"], shade="sit")


def build(cast=True):
    mats.build()
    hs.build()
    props.build()
    sk.render = ll.renderer(CAMERAS, EXPOSURE, GRADE)
