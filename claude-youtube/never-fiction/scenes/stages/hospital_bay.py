"""Stage: an English emergency department, a little before four in the morning. Where a lie runs out.

One lamp is on, over a trolley behind a half-drawn curtain; the corridor beside it goes away into the dark with one tube that cannot
make up its mind. Nobody is here, nothing here can be read.

Cameras: him (through the gap: his back on the trolley, the phone on the cloth, the clock over him), him_far (the same from further
away), nurse (from behind her, the curtain in her hand), clock and clock_342 (c["time"]: 3.35 is 3:35), corridor_police, wide, bay, chairs,
shade (a seated shape behind the curtain, only its shadow on the cloth). him_size: `him` with a stand-in, to see how big he will be.
Places for people are empties: student_spot, phone_spot, nurse_spot, officer_a_spot, officer_b_spot. Their -Y looks where the person looks:
give a figure of the cast the empty's location and rotation as they are.
A camera's own things: curtain (x of its free edge; hospital_bay_set.draw), show (rail_up, rail_down, monitor, figure), time, hide, shade.
Light groups: bay (the lamp over the trolley), phone (on him), glow (the phone on the curtain), exam (an examination lamp pushed aside
behind the curtain), tubes (the corridor's tubes), dim (those between, at a third), flicker (the unsteady one, 11 m away), exit (the green sign
over the end doors), night (blue lamps low in the walls: off in all the film's pictures), hall (a dimmed
panel over the chairs and a desk behind us), yard (the window at the far end). States written beside a final: _dip, _low (the tube).

    heavy <bpy python> -I scenes/shoot.py -- hospital_bay him,nurse out/stages/hospital_bay/prev.png --res 960x540 --spp 24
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
from hospital_bay_kit import person  # noqa: E402

GRADE = ll.GRADE
EXPOSURE = -2.0
WHEN = float(os.environ.get("CLOCK", "3.35"))


def hands(c):
    """Before a camera's render: the clock, the shape behind the curtain, things that camera should not see."""
    hs.set_clock(c.get("time", WHEN), c.get("second"))
    hs.draw(c.get("curtain", -1.175))
    held = bpy.data.objects.get("curtain held")                                                 # the same curtain, in her hand
    if held:
        held.hide_render = "nurse" not in c.get("show", ())
        bpy.data.objects["curtain"].hide_render = not held.hide_render
    props.shade(c.get("shade") == "sit")
    for o in bpy.data.objects:
        if o.get("only"):
            o.hide_render = o["only"] not in c.get("show", ("rail_up", "monitor"))
    for o in bpy.data.objects:
        if o.get("hid"):
            o.visible_camera, o["hid"] = True, False
        if (c.get("hide") and o.name.startswith(c["hide"])) or o.get("only") in c.get("unseen", ()):     # still there for the light, not for us
            o.visible_camera, o["hid"] = False, True
        if o.type in ("MESH", "CURVES"):
            o.pass_index = 0 if not c.get("deep") else 2 if o.get("only") == "nurse" else 1 if o.name in ("curtain", "curtain held") else 0


DIP = dict(dip=dict(flicker=0.04), low=dict(flicker=0.38))
QUIET = dict(phone=0.0, glow=0.0, night=0.0)                                                   # the cameras from before he sat there
HIM = dict(focus="student_spot", fstop=3.2, before=hands, states=DIP, curtain=-0.93, show=("rail_down", "student"), skip=("night",), gains=dict(exam=0.25, glow=0.5, night=0.0, fill=0.10, bed=0.4, side=0.62, edge=0.6, phone=(0.22, 0.50, 0.62), screen=(0.27, 0.31, 0.33)))
# the clock, full frame: always the same size in the same place, so that another clock can take over in the cut
CX, CZ, CK = hs.CLOCK["x"], hs.CLOCK["z"], hs.CLOCK["size"] / 0.40
CLOSE = dict(loc=(CX + 0.266 * CK, hs.YK - 1.922 * CK, CZ - 0.247 * CK), aim=(CX, hs.YK, CZ), lens=85, focus="clock", fstop=4.0, before=hands, gains=QUIET)
CAMERAS = {
    "him": dict(HIM, loc=(0.55, 0.15, 1.22), aim=(0.55 - 2.773, 10.15, 1.22), lens=50, fstop=4.0, shift=(0.0, 0.021), curtain=-1.11, exposure=-2.3),     # curtain, bay, a strip of the corridor with its end
    "him_far": dict(HIM, loc=(2.10, -1.98, 1.22), aim=(-0.98, 6.0, 1.22), lens=33, curtain=-1.08, shift=(0.0, -0.050)),
    "nurse": dict(HIM, loc=(0.95, -0.10, 1.34), aim=(-1.515, 6.0, 1.34), lens=35, shift=(0.0, -0.070), show=("rail_down", "student", "nurse")),
    "clock": dict(CLOSE, time=3.35),
    "clock_342": dict(CLOSE, time=3.42, second=12),
    "corridor_police": dict(loc=(2.12, 0.90, 1.18), aim=(1.02, 9.0, 1.18), lens=32, focus="officer_a_spot", fstop=3.2, before=hands, states=DIP, shift=(0.0, -0.020), gains=QUIET),
    "wide": dict(loc=(0.90, 0.0, 1.22), aim=(-1.4868, 5.9077, 1.22), lens=28, focus="trolley", fstop=4.0, shift=(0.0, -0.055), before=hands, states=DIP, gains=QUIET),
    "bay": dict(loc=(-0.10, 1.40, 1.30), aim=(-1.53, 6.0, 1.06), lens=35, focus="blanket place", fstop=2.5, before=hands, states=DIP, hide=("shell", "leg", "foot", "brace"), gains=QUIET),
    "chairs": dict(loc=(0.55, 1.05, 0.86), aim=(-1.72, 2.90, 0.56), lens=40, focus="chair b", fstop=2.8, before=hands, states=DIP, gains=QUIET),
}
CAMERAS["him_size"] = dict(CAMERAS["him"], show=("rail_down", "figure"))
# three plates of the nurse's picture, so that the cloth in her hand can swing and settle (hospital_bay_swing.py): as it is, without her, without her
# and the cloth. They are gone for the camera only: the light and the shadows stay those of the picture
CAMERAS["nurse"]["deep"] = True
CAMERAS["nurse_cloth"] = dict(CAMERAS["nurse"], unseen=("nurse",), part=(0.0, 0.52, 0.0, 1.0))
CAMERAS["nurse_bare"] = dict(CAMERAS["nurse_cloth"], hide=("curtain",), deep=False)
CAMERAS["shade"] = dict(CAMERAS["wide"], shade="sit")


def build(cast=True):
    mats.build()
    hs.build()
    props.build()
    him = person("student", "trolley", "student_spot", CAMERAS)
    if him:
        props.phone_light(him)
    nurse = person("nurse", "curtain", "nurse_spot", CAMERAS)
    if nurse:
        bpy.data.collections["curtain only"].objects.link(hs.hold(nurse, CAMERAS["nurse"]["curtain"]))
    sk.render = ll.renderer(CAMERAS, EXPOSURE, GRADE)
