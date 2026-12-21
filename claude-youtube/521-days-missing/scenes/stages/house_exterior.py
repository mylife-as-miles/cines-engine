"""Stage: an anonymous house in a small high-desert town in eastern Oregon (Ch 03 "A House in Oregon",
Ch 08's last line, Ch 09 "The Rescue"; also cut into chapters 01, 02, 04, 05 and 06 by the shot plan).

A single-storey frame house on a dry lot on a low rise beside a county road: low-pitched shingle roof, small
porch on a concrete stoop, raised board-formed concrete foundation with ONE small basement window at ground level.
Uneven ground, ragged asphalt with gravel shoulders, a rutted dirt drive, low T-post and wire fences, wooden
utility poles with sagging lines, a few far-apart neighbours of different kinds (a mobile home, a metal shed, a
hip-roofed house), bunchgrass and sagebrush, three hazed layers of low bare hills under a big cold sky, one cold
streetlamp on the pole down the road. Nothing identifies it: no number, no name, no sign, no text, and it is not a
copy of any real house. No people in this stage, ever (`cast` is ignored).

Dials (environment):
  TIME=night (default) | afternoon
    night      the house dark; a soft cold moon behind the house (north-north-east, 34 degrees up) rims the roof
               and throws the front into its own shadow; the streetlamp lays a fading pool on the road and a weak
               cold spill across the lot; the sky fills at 60 % of its visible brightness; a dark vehicle stands
               unlit at the end of the drive.
    afternoon  1 November, the rescue: flat overcast daylight, no moon, no streetlamp, no amber, the front door
               standing open on an empty hall (overcast light falls off along its board floor), NO people. The
               drive is empty (he was stopped on the road elsewhere).
  AMBER=1 (default) | 0   night only: 1 lights the phone in the basement, a small amber screen propped on a
               shelf 1.1 m behind the dusty glass, with one weak amber light at it and a tiny amber spill inside the
               glass onto the sill and grass (the film's signal colour, used nowhere else here); 0 leaves the
               screen dark and the lights off. Nothing else changes, so an AMBER=0 and an AMBER=1 frame of one
               camera register to the pixel.
  CARS=0 (default) | 1    afternoon only: 1 puts two generic patrol cars on the road. The shot plan forbids patrol
               cars at the house: render CARS=0 only.

Cameras (beat):
  wide      ch03 (03-01) / ch09 (09-01, afternoon): establishing from across the road, low behind the south verge,
            dry grass and the wire fence in the foreground, the house small under a big dark sky; the upper part
            is clean sky for the place-and-date super
  approach  ch03 (03-03): closer three-quarter from the drive side: porch, closed door, the basement window at
            ground level
  window    ch01 / ch03 / ch04 / ch05 / ch06: low and close on the basement window in its 0.14 m reveal, the
            skirt board and siding above for scale, dusty glass with a faint cold sky in it, soft grass blades in
            front (the amber screen and its glow behind it with AMBER=1)
  door      ch01 / ch02 / ch03 / ch09: the front door, closed, porch light off, straight and still; with
            TIME=afternoon the same frame with the door standing open (the hero match cut 09-02 -> 09-03)
  high      ch01 / ch03 / ch05 / ch08: high oblique, the lot isolated in the dark (its one amber point with AMBER=1)
  road_far  ch02 / ch03 / ch05: 135 mm from far down the valley, the house a dark speck a third of the way in, three
            hazed layers of hills, sky two thirds of the frame (house_exterior_far.py)

    TIME=night AMBER=0 <bpy python> -I scenes/shoot.py -- house_exterior wide,approach out/.../final.png ...

Set: house_exterior_set.py; valley, hill layers and the long-lens view: house_exterior_far.py; vehicles:
house_exterior_cars.py; materials and the world sky: house_exterior_mats.py. A wrapper on setkit.render sets each
camera's lens shift and far clip; a render_pre handler builds the world sky for TIME and tightens Cycles' adaptive
threshold. The seed is fixed, so dial pairs register.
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
import house_exterior_far as far  # noqa: E402

TIME = os.environ.get("TIME", "night").strip().lower()
if TIME not in ("night", "afternoon"):
    raise ValueError(f"house_exterior: TIME must be night or afternoon, not {TIME!r}")
AMBER = os.environ.get("AMBER", "1").strip() == "1" and TIME == "night"
CARS = os.environ.get("CARS", "0").strip() == "1" and TIME == "afternoon"

EXPOSURE = -1.1 if TIME == "night" else -1.2
NIGHT = TIME == "night"

CAMERAS = {
    "wide": dict(loc=(-20.5, -12.2, 1.1), aim=(1.9, 7.75, 1.1), lens=24, shift_y=0.12, focus="wall_front_0", fstop=5.6,
                 beat="ch03 03-01 establishing; ch09 09-01 (afternoon)"),
    # aimed 3.5 degrees left of round 1, so the frame's right edge no longer cuts the dark side foundation
    "approach": dict(loc=(9.0, 3.6, 1.3), aim=(0.08, 11.87, 0.95), lens=30, shift_y=0.06, focus="door_leaf", fstop=5.6,
                     beat="ch03 03-03"),
    "window": dict(loc=(3.6, 9.55, 0.2), aim=(2.95, 12.0, 0.2), lens=50, shift_y=0.143, focus="bwin_glass", fstop=2.8,
                   exposure=-0.2 if NIGHT else -1.2,
                   beat="ch01 01-14, ch03 03-05, ch04 split plates, ch05 05-07, ch06 06-13"),
    "door": dict(loc=(-2.0, 6.0, 1.25), aim=(-2.0, 12.0, 1.25), lens=40, shift_y=0.093, focus="door_leaf", fstop=5.6,
                 exposure=0.1 if NIGHT else -1.2,
                 beat="ch01 01-22, ch02 02-11, ch03 03-04, ch09 09-02 night / 09-03 afternoon match cut"),
    "high": dict(loc=(-27.0, -24.0, 22.0), aim=(3.0, 13.5, 0.5), lens=40, shift_y=0.0, focus=None, fstop=8.0,
                 exposure=-0.4 if NIGHT else -1.2, beat="ch01 01-13, ch03 03-07, ch05 05-04 / 05-08, ch08 08-15"),
    "road_far": dict(far.road_far_camera(), beat="ch02 02-17, ch03 03-08, ch05 05-12 (and 05-01 fallback)"),
}

PATROL_A = (-4.8, 2.35, 0.035, 192.0)      # CARS=1 only (not used by the shot plan)
PATROL_B = (4.6, -1.6, 0.035, 14.0)


MOON = 0.9
MOON_TRIM = {}
# the far cameras see the window as a few pixels: the amber lights and the screen are raised there so the one point
# survives the grade's desaturation (the near cameras see them as built)
AMBER_TRIM = {"road_far": 18.0, "high": 3.0}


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
        cam.data.clip_start, cam.data.clip_end = (0.5 if name == "road_far" else 0.03), 30000.0
        cam.data.shift_y = cfg.get("shift_y", 0.0)
    trim = AMBER_TRIM.get(name, 1.0)
    for o in st.OBJ.get("amber", []):
        o.data.energy = o["base_energy"] * trim
    scr = st.M.get("phone_screen")
    if scr is not None:
        for n in scr.node_tree.nodes:
            if n.type == "EMISSION":
                n.inputs["Strength"].default_value = (SCREEN * trim) if AMBER else 0.0
    moon_ob = bpy.data.objects.get("moon")
    if moon_ob is not None:
        moon_ob.data.energy = MOON * MOON_TRIM.get(name, 1.0)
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
    print(f"HOUSE camera {name} ({TIME}, amber {int(AMBER)}): shift {cfg.get('shift_y', 0.0)}", flush=True)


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


SCREEN = 1.2


def moon():
    """A soft cold moon behind the house (north-north-east, 34 degrees up, 2 degrees wide): rims the roof, the
    fence tops and the grass, and leaves the front in its own soft shadow for the streetlamp's spill to grade."""
    li = bpy.data.lights.new("moon", "SUN")
    li.energy, li.color, li.angle = MOON, (0.72, 0.8, 1.0), math.radians(2.0)
    ob = bpy.data.objects.new("moon", li)
    bpy.context.scene.collection.objects.link(ob)
    d = Vector((0.2146, 0.8008, 0.5592)).normalized()     # toward the moon
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    return ob


def lamps_off():
    """Daylight: the streetlamp is off (its lens dark, its pool and spill removed)."""
    for key in ("streetlamp", "streetlamp_spill"):
        ob = st.OBJ.get(key)
        if ob:
            ob.hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith("pole_21_lamplens"):
            o.active_material = st.M["lens_off"]


def afternoon():
    # the rescue: lamps off, no amber, the door standing open, the pad empty, nobody
    lamps_off()
    st.OBJ["door_hinge"].rotation_euler.z = math.radians(72)
    # the overcast comes in through the open door and falls off along the hall's board floor to the dark doorway
    # at its end: a portal in the door opening (so Cycles samples the sky through it) and one soft cold area light
    # just inside the head, aimed down and in. Area lights emit along -Z: +90 deg about X aims +Y (into the house).
    x0, x1, z0, z1 = st.DOOR
    pli = bpy.data.lights.new("door_portal", "AREA")
    pli.shape, pli.size, pli.size_y = "RECTANGLE", x1 - x0, z1 - z0
    pli.cycles.is_portal = True
    po = bpy.data.objects.new("door_portal", pli)
    bpy.context.scene.collection.objects.link(po)
    po.location = ((x0 + x1) / 2, st.HY0 + st.WALL_T + 0.01, (z0 + z1) / 2)
    po.rotation_euler = (math.radians(90), 0.0, 0.0)
    day = sk.area_light("hall_daylight", ((x0 + x1) / 2, st.HY0 + 0.3, z1 + 0.08), (0.8, 0.3), 4.0,
                        colour=(0.86, 0.9, 1.0))
    day.rotation_euler = (math.radians(30), 0.0, 0.0)
    day.visible_camera = False
    car = st.OBJ.get("car")
    if car is not None:
        for o in [car] + list(car.children_recursive):
            o.hide_render = True
    if CARS:
        cars.vehicle("patrol_a", "patrol", PATROL_A[:3], PATROL_A[3], st.M, paint="car_white")
        cars.vehicle("patrol_b", "patrol", PATROL_B[:3], PATROL_B[3], st.M, paint="car_white")


def build(cast=True):
    """`cast` is ignored: this stage has no people."""
    st.build(TIME)
    for o in st.OBJ.get("amber", []):
        o["base_energy"] = o.data.energy
    if TIME == "night":
        moon()
        if not AMBER:
            for o in st.OBJ.get("amber", []):
                o.hide_render = True
        apply_camera(None)
    else:
        for o in st.OBJ.get("amber", []):
            o.hide_render = True
        afternoon()
    install_hook()
    print(f"HOUSE stage built: TIME={TIME} AMBER={int(AMBER)} CARS={int(CARS)}", flush=True)


def frame_metadata(cam, scene, res):
    return None
