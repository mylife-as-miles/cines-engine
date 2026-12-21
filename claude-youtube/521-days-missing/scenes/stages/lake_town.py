"""Stage: Garden City, Utah - a small resort town on the west shore of a very wide, pale lake, long low hills across
the water (Ch 02 "The Night She Didn't Come Home", Ch 04's split frame, Ch 12 "Day 521"; the film's last image).

The town is generic (no real business, no real house, nothing copied): the shore road along the beach, the main
street climbing west from the T junction up the bench, a few low buildings with BLANK lit signs, wooden poles with
sagging lines, LED street lamps, a row of parked cars as dark shapes (lamps off), a dock, sage and dry grass. On the
cross street up the bench, the family house: two storeys, a full-width porch, the porch lamp ON (cold white, never
amber), the porch empty. One upstairs window lit, its sheer curtains still. Across the lake the east range, long and
low, hazed into the sky; a few cold lights at its shore. No people in this stage, ever (`cast` is ignored).

Dials (environment):
  TIME=dusk (default) | night | dawn
    dusk   deep blue hour: the sun gone behind the range at the town's back, the sky over the lake a deep cold blue,
           lamps, signs and the porch light on
    night  clear mountain night: near-black sky, faint stars, the lake black, the range barely there against a
           faint band of sky; every lamp the same
    dawn   the film's last image: first light, sky cold overhead and at the edges, pale gold low behind the range
           (the only warm sky in the film; no sun disc, no flare); the road empty and wet; the porch light still on

Cameras (beat):
  lake        wide across the water to the range from the bank above the shore road: a strip of bank, road, beach and
              the dock in the foreground, the T junction's lamps and the shack's blank sign in the left third, clean
              sky above for the date-and-place super (02-02 dusk, 02-23 night hero, 12-01 / 12-10 night, 12-11 to
              12-13 dawn). Night and dawn frames register to the pixel (the match cut).
  street      low on the empty main street looking down it to the lake, lamps receding, the range at its end
              (02-03, 02-22)
  porch       the house from the cross street: the porch lamp on, empty steps, a dark window below the lit one, a
              thin band of lake and range past the house's back corner (02-04 / 02-05 dusk, 02-21 / 03-17 / 04-09 /
              12-05 night)
  window      closer, up at the lit upstairs window, its curtains still (02 dusk)
  Aliases (the same camera, for naming finals): lake_dusk, lake_night, lake_dawn, dawn_lake = lake;
  porch_dusk, porch_night, porch_dawn = porch.

    TIME=night <bpy python> -I scenes/shoot.py -- lake_town lake_night,porch_night out/stages/lake_town/final.png ...

Set: lake_town_set.py (ground, lake, far range, roads, poles, town, dressing); the family house:
lake_town_house.py; cars: lake_town_cars.py; materials, the sky and the aerial haze: lake_town_mats.py. A wrapper
on setkit.render sets each camera's lens shift and far clip; a render_pre handler builds the world sky for TIME and
tightens Cycles' adaptive threshold. The seed is fixed, so TIME pairs of one camera register.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import lake_town_mats as mt  # noqa: E402
import lake_town_set as st  # noqa: E402
import lake_town_house as house  # noqa: E402
import lake_town_cars as cars  # noqa: E402

TIME = os.environ.get("TIME", "dusk").strip().lower()
if TIME not in ("dusk", "night", "dawn"):
    raise ValueError(f"lake_town: TIME must be dusk, night or dawn, not {TIME!r}")

EXPOSURE = {"dusk": -1.15, "night": -1.0, "dawn": -1.5}[TIME]

LAKE_AZ = 46.0
LAKE = dict(loc=(-49.6, -60.0, 7.25), aim=(-49.6 + 1000 * math.sin(math.radians(LAKE_AZ)), -60.0 + 1000 * math.cos(math.radians(LAKE_AZ)), 0.0),
            lens=28, shift_y=0.045, focus=None, fstop=8.0, clip_end=90000.0,
            beat="02-02 dusk (super GARDEN CITY, UTAH / MAY 29, 2025); 02-23 night hero; 12-01 / 12-10 night; "
                 "12-11 / 12-12 / 12-13 dawn (match cut from night, FOUND SAFE rises, end hold)")
STREET = dict(loc=(-440.0, -2.4, 0.0), aim=(0.0, -0.4, 0.0), lens=45, shift_y=0.05, focus=None, fstop=5.6,
              clip_end=90000.0, beat="02-03 dusk; 02-22 dusk insert (crop: the last lamps, the lake beyond)")
PORCH = dict(loc=(-297.6, 139.2, 0.0), aim=(-283.3, 148.5, 0.0), lens=32, shift_y=0.06, focus="door_leaf", fstop=8.0,
             clip_end=90000.0, beat="02-04 / 02-05 dusk (02-05 crop on the lamp); 02-21, 03-17, 04-09 plate, 12-05 night")
WINDOW = dict(loc=(-295.4, 144.3, 0.0), aim=(-284.0, 147.4, 0.0), lens=85, shift_y=0.0, focus="win_lit_curt_panel1",
              fstop=5.6, clip_end=90000.0, beat="ch02 dusk: the lit upstairs window, curtains still")

CAMERAS = {"lake": LAKE, "street": STREET, "porch": PORCH, "window": WINDOW}
for _t in ("dusk", "night", "dawn"):
    CAMERAS[f"lake_{_t}"] = LAKE
    CAMERAS[f"porch_{_t}"] = PORCH
CAMERAS["dawn_lake"] = LAKE

# per camera, per TIME: light trims (multipliers on the built powers) - kept to the minimum
TRIM = {
    "dawn": {"street": 1.0, "sign": 0.8, "window": 0.8, "room": 0.85, "motel": 1.0, "porch": 1.0},
}


def _place_heights():
    """Camera heights from the ground under them (set after the ground exists)."""
    gz = st.ground_z
    lx, ly = LAKE["loc"][:2]
    LAKE["loc"] = (lx, ly, gz(lx, ly) + 1.65)
    LAKE["aim"] = (LAKE["aim"][0], LAKE["aim"][1], LAKE["loc"][2])        # level: the horizon placed by the shift
    sx, sy = STREET["loc"][:2]
    zs = st.flat_z(sx, sy) + 0.09
    STREET["loc"] = (sx, sy, zs + 0.62)
    STREET["aim"] = (STREET["aim"][0], STREET["aim"][1], zs + 0.62 - 9.0)
    px, py = PORCH["loc"][:2]
    zp = st.flat_z(px, py) + 0.06
    PORCH["loc"] = (px, py, zp + 1.55)
    PORCH["aim"] = (PORCH["aim"][0], PORCH["aim"][1], house.H["FF"] + 1.75)
    wx, wy = WINDOW["loc"][:2]
    zw = st.flat_z(wx, wy) + 0.06
    WINDOW["loc"] = (wx, wy, zw + 1.6)
    WINDOW["aim"] = (WINDOW["aim"][0], WINDOW["aim"][1], house.H["lit_window"][2] - 0.6)   # the porch roof's lit edge below


def which_camera():
    cam = bpy.context.scene.camera
    if cam is None:
        return None
    n = cam.get("stage_camera")
    if n in CAMERAS:
        return n
    for n, c in CAMERAS.items():
        if (cam.location - Vector(c["loc"])).length < 1e-3:
            return n
    return None


def _base(name):
    if name is None:
        return None
    for b in ("lake", "porch"):
        if name == b or name.startswith(b + "_") or name == "dawn_" + b:
            return b
    return name


def apply_camera(name):
    cfg = CAMERAS.get(name, {})
    sc = bpy.context.scene
    cam = sc.camera
    if cam is not None:
        cam.data.clip_start, cam.data.clip_end = 0.04, 90000.0
        cam.data.shift_y = cfg.get("shift_y", 0.0)
    trim = TRIM.get(TIME, {})
    for li in st.LIGHTS:
        li["ob"].data.energy = li["power"] * trim.get(li["group"], 1.0)
    sc.cycles.seed = 0
    sc.cycles.use_animated_seed = False
    sc.cycles.sample_clamp_indirect = 3.0
    sc.cycles.blur_glossy = 0.5
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.transparent_max_bounces = 16
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH"),
                 ("denoising_input_passes", "RGB_ALBEDO_NORMAL")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    print(f"LAKE_TOWN camera {name} ({_base(name)}, {TIME}): shift {cfg.get('shift_y', 0.0)}", flush=True)


def _pre(scene, *_):
    scene.cycles.adaptive_threshold = 0.015
    if scene.world is not None and not scene.world.get("lake_sky"):
        mt.build_world(scene.world, TIME)
        scene.world["lake_sky"] = True


def install_hook():
    hs = bpy.app.handlers.render_pre
    for h in [h for h in hs if getattr(h, "__name__", "") == "_pre"]:
        hs.remove(h)
    hs.append(_pre)
    orig = getattr(sk.render, "_orig", sk.render)

    def render(*args, **kw):
        apply_camera(which_camera())
        return orig(*args, **kw)
    render._orig = orig
    sk.render = render


def _car_ground(x, y):
    """The surface a parked car's wheel stands on: the main street's shoulder, or a gravel lot (3 cm proud)."""
    if abs(y) < 9.7 and x < -34.0:
        return st.flat_z(x, y) - 0.01
    return st.ground_z(x, y) + 0.03


def build(cast=True):
    """`cast` is ignored: this stage has no people."""
    mt.materials(TIME)
    st.build()
    house.build()
    cars.build(_car_ground)
    mt.haze_all(TIME)
    _place_heights()
    install_hook()
    print(f"LAKE_TOWN stage built: TIME={TIME}, {len(st.LIGHTS)} lights", flush=True)


def frame_metadata(cam, scene, res):
    return None
