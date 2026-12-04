"""Stage: an anonymous house in a small high-desert town in eastern Oregon (Ch 03 "A House in Oregon",
Ch 08's last line "That afternoon, officers went to Huntington, Oregon", Ch 09 "The Rescue").

A single-storey frame house on a flat dry lot beside a county road: low-pitched roof, small porch on a concrete
stoop, raised cast foundation with ONE small basement window at ground level. Gravel shoulders, low T-post and wire
fences, wooden utility poles with sagging lines, a few far-apart houses, low bare hills under a big cold sky, one
cold streetlamp on the pole down the road. Nothing identifies it: no number, no name, no sign, no text, and it is
not a copy of any real house. No people in this stage, ever (`cast` is ignored).

Dial (environment): TIME=night (default) | afternoon
  night      the house dark; a cold low moon from the south-east grazes the siding; the streetlamp's pool on the
             road; the ONLY warm light is a faint amber glow behind the dusty basement window (the phone inside,
             never seen: the film's signal colour, used nowhere else here). A dark vehicle stands unlit beside it.
  afternoon  1 November, the rescue: flat overcast daylight, no moon, no streetlamp, no amber. Two generic marked
             patrol cars (no insignia, blank plates) on the road in front with their light bars lit cold white and
             blue (never red), the front door standing open, NO people.

Cameras (beat):
  wide      ch03 establishing from across the road: low behind the south verge, dry grass and the wire fence in the
            foreground, the house small at right of centre under a big dark sky; the upper half is clean sky for a
            place-and-date super
  approach  ch03 closer three-quarter from the road side: porch, closed door, the basement window at ground level
  window    ch03 low and close on the basement window: the amber glow behind dusty glass, dry grass blades in front
  door      ch03 the front door, closed, porch light off, straight and still (the script's "closed door")
  high      ch03 high oblique: the lot isolated in the dark, its single amber point
  street    ch08 last line / ch09 (TIME=afternoon): down the road to the house, two patrol cars, the open door
            (deliver as final_street_afternoon.png)

    TIME=afternoon <bpy python> -I scenes/shoot.py -- house_exterior street out/.../final_street_afternoon.png ...

Set: house_exterior_set.py; vehicles: house_exterior_cars.py; materials and the world sky: house_exterior_mats.py.
A wrapper on setkit.render sets each camera's lens shift and far clip; a render_pre handler builds the world sky
for TIME and tightens Cycles' adaptive threshold.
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
import house_exterior_mats as mt  # noqa: E402
import house_exterior_set as st  # noqa: E402
import house_exterior_cars as cars  # noqa: E402

TIME = os.environ.get("TIME", "night").strip().lower()
if TIME not in ("night", "afternoon"):
    raise ValueError(f"house_exterior: TIME must be night or afternoon, not {TIME!r}")

EXPOSURE = -1.1 if TIME == "night" else -1.2

CAMERAS = {
    "wide": dict(loc=(-15.5, -7.9, 1.15), aim=(8.5, 16.0, 1.15), lens=26, shift_y=0.1, focus="wall_front_0", fstop=5.6,
                 beat="ch03"),
    "approach": dict(loc=(9.0, 3.6, 1.3), aim=(0.6, 12.4, 0.95), lens=30, shift_y=0.06, focus="door_leaf", fstop=5.6,
                     beat="ch03"),
    "window": dict(loc=(3.55, 10.7, 0.22), aim=(3.0, 12.05, 0.3), lens=50, shift_y=0.0, focus="bwin_glass", fstop=2.8,
                   beat="ch03"),
    "door": dict(loc=(-2.0, 6.0, 1.6), aim=(-2.0, 12.0, 1.6), lens=40, shift_y=0.02, focus="door_leaf", fstop=5.6,
                 beat="ch03"),
    "high": dict(loc=(-27.0, -24.0, 22.0), aim=(3.0, 13.5, 0.5), lens=40, shift_y=0.0, focus=None, fstop=8.0,
                 beat="ch03"),
    "street": dict(loc=(-26.0, -5.8, 1.25), aim=(2.0, 9.0, 1.25), lens=35, shift_y=0.1, focus="door_leaf", fstop=8.0,
                   beat="ch08-ch09", time="afternoon"),
}

PATROL_A = (-4.8, 2.35, 0.035, 192.0)      # on the house side, stopped against the flow, nose toward the street camera
PATROL_B = (4.6, -1.6, 0.035, 14.0)        # beyond it in the far lane, angled in toward the drive
_STATE = {}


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


def apply_camera(name):
    cfg = CAMERAS.get(name, {})
    sc = bpy.context.scene
    cam = sc.camera
    if cam is not None:
        cam.data.clip_start, cam.data.clip_end = 0.03, 6000.0
        cam.data.shift_y = cfg.get("shift_y", 0.0)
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
    print(f"HOUSE camera {name} ({TIME}): shift {cfg.get('shift_y', 0.0)}", flush=True)


def _pre(scene, *_):
    scene.cycles.adaptive_threshold = 0.015
    if scene.world is not None and not scene.world.get("house_sky"):
        mt.build_world(scene.world, TIME)
        scene.world["house_sky"] = True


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


def moon():
    """A low cold moon from the south-east: grazes the front siding, rims the roof, throws long soft shadows."""
    li = bpy.data.lights.new("moon", "SUN")
    li.energy, li.color, li.angle = 1.6, (0.72, 0.8, 1.0), math.radians(0.6)
    ob = bpy.data.objects.new("moon", li)
    bpy.context.scene.collection.objects.link(ob)
    d = Vector((0.78, -0.42, 0.46)).normalized()          # toward the moon
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    return ob


def afternoon():
    # the rescue: lamps off, no amber, the door open, two patrol cars in front
    for o in st.OBJ.get("amber", []):
        o.hide_render = True
    lamp = st.OBJ.get("streetlamp")
    if lamp:
        lamp.hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith("pole_21_lamplens"):
            o.active_material = st.M["lens_off"]
    for o in bpy.data.objects:
        if o.name.startswith(("far_lamp", "far_yardlight", "far_b_win", "far_d_win")):
            o.hide_render = True
    st.OBJ["door_hinge"].rotation_euler.z = math.radians(72)
    cars.vehicle("patrol_a", "patrol", PATROL_A[:3], PATROL_A[3], st.M, paint="car_white")
    cars.vehicle("patrol_b", "patrol", PATROL_B[:3], PATROL_B[3], st.M, paint="car_white")


def build(cast=True):
    """`cast` is ignored: this stage has no people."""
    st.build(TIME)
    if TIME == "night":
        moon()
    else:
        afternoon()
    install_hook()
    print(f"HOUSE stage built: TIME={TIME}", flush=True)


def frame_metadata(cam, scene, res):
    return None
