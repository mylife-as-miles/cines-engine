"""Stage: an anonymous house in a small high-desert town in eastern Oregon (Ch 03 "A House in Oregon",
Ch 08's last line, Ch 09 "The Rescue"; also cut into chapters 01, 02, 04, 05 and 06 by the shot plan).

A single-storey frame house, pale yellow clapboard with cream trim and a rust-red door, on a dry red-brown lot on a
low rise beside a county road: red-brown shingles, small porch on a concrete stoop, raised foundation in an old
sage-green coat flaking to ochre concrete, with ONE small basement window at ground level. Blue-black asphalt with
cinder shoulders, a rutted dirt drive, low T-post and wire fences, wooden utility poles with sagging lines, a few
far-apart neighbours of different kinds (a mint mobile home, a barn-red metal shed, a dusty-rose hip-roofed house),
gold bunchgrass, rust-red cheatgrass, silver-green sagebrush and flowering rabbitbrush, three hazed layers of
red-brown hills, one streetlamp on the pole down the road. Nothing identifies it: no number, no name, no sign, no
text, and it is not a copy of any real house. No people in this stage, ever (`cast` is ignored).

Two times, two lights of two colours each (design/COLOR_V2.md):
    night      a teal-blue night with stars and thin moonlit cloud; a low moon behind the camera's left shoulder is
               the key, so the yellow house, the door and the grass keep their pigment, with a cool edge on the
               ridge, the wires and the grass tips; the shade is deep teal; the streetlamp lays a pale-gold pool on
               the road and the verge and touches the house front (its next lamp along the road stands just outside
               the wide frame and lights the near verge); a dark vehicle stands unlit at the end of the drive.
    afternoon  1 November, the rescue: a deep blue sky with white cloud, a low warm sun from the same side as the
               moon (so the porch shadow of the door frame falls in the same place in both), blue shade, the front
               door standing open on an empty hall with the sun on its boards. The drive is empty, nobody is there.
The basement window's deep orange (the film's signal) is lit in the AMBER=1 night frames and nowhere else.

One build serves every state: each camera name carries its own.
    wide_amber0, wide_amber1, road_far_amber0, window_amber0, window_amber1, ...   <camera>_amber<0|1>, night
    door_night                                                                      night, no amber
    wide_afternoon, door_afternoon                                                  the rescue
so one job renders the film's eight plates, and a camera's states register to the pixel (the seed is fixed):

    <bpy python> -I scenes/shoot.py -- house_exterior wide_amber0,wide_amber1,door_night out/.../color.png ...

A bare camera name takes its state from the environment: TIME=night (default) | afternoon, AMBER=1 (default) | 0.
Two shots carry a word as solid letters standing in the place (house_exterior_word.py): THE ARTICLES in the grass of the
verge before the wide lens, OCTOBER 2026 on the ledge over the basement window. WORD=on (default off) with a bare name,
or the camera names wide_amber0_word and window_amber1_word, stand them there; nothing else changes, so the edit can
wipe from the plate to its word.

CARS=1 (afternoon only) puts two generic vehicles on the road; the shot plan forbids patrol cars at the house, so
render CARS=0, the default.

Cameras (beat):
  wide      ch03 (03-01) / ch09 (09-01, afternoon): establishing from across the road, low behind the south verge,
            dry grass and the wire fence in the foreground, the house small under a big sky; the upper part
            is open sky for the place-and-date super
  approach  ch03 (03-03): closer three-quarter from the drive side: porch, closed door, the basement window at
            ground level
  window    ch01 / ch03 / ch04 / ch05 / ch06: low and close on the basement window in its 0.14 m reveal, the
            skirt board and siding above for scale, dusty glass, soft grass blades in front (the small lit screen and
            its glow behind it with AMBER=1)
  door      ch01 / ch02 / ch03 / ch09: the front door, closed, porch light off, straight and still; in the afternoon
            the same frame with the door standing open (the hero match cut 09-02 -> 09-03)
  high      ch01 / ch03 / ch05 / ch08: high oblique, the lot isolated in the dark (its one orange point with AMBER=1)
  road_far  ch02 / ch03 / ch05: 135 mm from far down the valley, the house a small pale point a third of the way in,
            three hazed layers of hills, sky two thirds of the frame (house_exterior_far.py)

Set: house_exterior_set.py; valley, hill layers and the long-lens view: house_exterior_far.py; vehicles:
house_exterior_cars.py; materials, air and the skies' colours: house_exterior_mats.py; the sky itself:
house_exterior_sky.py. A wrapper on setkit.render sets each camera's state, lens shift and far clip; a render_pre
handler builds the world sky.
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
WORD = os.environ.get("WORD", "off").strip().lower() in ("on", "1")

EXPOSURE = 0.0                  # every light, sky and pigment is set for an exposure of 0

SHOTS = {
    "wide": dict(loc=(-20.5, -12.2, 1.1), aim=(1.9, 7.75, 1.1), lens=24, shift_y=0.12, focus="wall_front_0", fstop=5.6,
                 beat="ch03 03-01 establishing; ch09 09-01 (afternoon)"),
    # aimed 3.5 degrees left of round 1, so the frame's right edge no longer cuts the dark side foundation
    "approach": dict(loc=(9.0, 3.6, 1.3), aim=(0.08, 11.87, 0.95), lens=30, shift_y=0.06, focus="door_leaf", fstop=5.6,
                     beat="ch03 03-03"),
    "window": dict(loc=(3.6, 9.55, 0.2), aim=(2.95, 12.0, 0.2), lens=50, shift_y=0.143, focus="bwin_glass", fstop=2.8,
                   beat="ch01 01-14, ch03 03-05, ch04 split plates, ch05 05-07, ch06 06-13"),
    "door": dict(loc=(-2.0, 6.0, 1.25), aim=(-2.0, 12.0, 1.25), lens=40, shift_y=0.093, focus="door_leaf", fstop=5.6,
                 beat="ch01 01-22, ch02 02-11, ch03 03-04, ch09 09-02 night / 09-03 afternoon match cut"),
    "high": dict(loc=(-27.0, -24.0, 22.0), aim=(3.0, 13.5, 0.5), lens=40, shift_y=0.0, focus=None, fstop=8.0,
                 beat="ch01 01-13, ch03 03-07, ch05 05-04 / 05-08, ch08 08-15"),
    "road_far": dict(far.road_far_camera(), beat="ch02 02-17, ch03 03-08, ch05 05-12 (and 05-01 fallback)"),
}
# a camera name's ending is its state: (time, the window's light on)
STATES = {"_amber0": ("night", False), "_amber1": ("night", True), "_night": ("night", False),
          "_afternoon": ("afternoon", False)}
CAMERAS = dict(SHOTS)
CAMERAS.update({n + suffix: cfg for n, cfg in SHOTS.items() for suffix in STATES})
CAMERAS.update({n + "_word": CAMERAS[n] for n in ("wide_amber0", "window_amber1")})       # the same plate with its word

PATROL_A = (-4.8, 2.35, 0.035, 192.0)      # CARS=1 only (not used by the shot plan)
PATROL_B = (4.6, -1.6, 0.035, 14.0)


SUN_W, SUN_RGB, SUN_ANGLE = 6.4, (1.0, 0.705, 0.405), 0.9           # W/m2, colour, degrees
MOON_W, MOON_RGB, MOON_ANGLE = 2.30, (0.65, 0.81, 1.0), 1.4
# the valley floor sees the low moon at a graze: more of it and a little paler there, so the ground keeps its colours
MOON_TRIM = {"road_far": (1.5, (0.80, 0.90, 1.0))}
# the streetlamp on the house front: less of its gold at the basement window, where the amber is the only warm thing
LAMP_TRIM = {"window": 0.5}
SCREEN = 5.0
# the wide and far cameras see the basement window as a few pixels: its light is raised there so the one orange point
# reads on a phone (the near cameras see it as built)
AMBER_TRIM = {"road_far": 6.0, "high": 2.0, "wide": 6.0}


def state_of(name):
    """(shot, time, amber, word) of a camera name; a bare name takes the environment's TIME, AMBER and WORD."""
    word = WORD
    if name and name.endswith("_word"):
        name, word = name[:-len("_word")], True
    for suffix, (time, amber) in STATES.items():
        if name and name.endswith(suffix):
            return name[:-len(suffix)], time, amber, word
    return name, TIME, AMBER, word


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


def face_camera(card, radius):
    """Turn a halo card (unit disc in XY) to the camera, just in front of its lamp."""
    cam = bpy.context.scene.camera
    if cam is None:
        return
    at = card.get("at") or tuple(card.location)
    card["at"] = at
    d = (cam.location - Vector(at)).normalized()
    card.location = Vector(at) + d * 0.35
    card.rotation_mode = "QUATERNION"
    card.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    card.scale = (radius, radius, radius)


def set_state(shot, time, amber, word=False):
    """Night or afternoon, the window lit or dark, the shot's word standing or not: lights, lamp, door, vehicle, air,
    letters. The sky follows in _pre."""
    day = time == "afternoon"
    mt.set_time(time, far.FAR_DIST if shot == "road_far" else 900.0)
    for nm, on in (("sun", day), ("moon", not day), ("door_portal", day), ("hall_daylight", day)):
        bpy.data.objects[nm].hide_render = not on
    k, rgb = MOON_TRIM.get(shot, (1.0, MOON_RGB))
    moon = bpy.data.objects["moon"].data
    moon.energy, moon.color = MOON_W * k, rgb
    for key, here in (("lamp_east", True), ("lamp_west", shot == "wide" and not day)):      # the west lamp: the wide's own
        lamp = st.OBJ[key]
        for o in lamp["parts"]:
            o.hide_render = not here
        for o in lamp["lights"]:
            o.hide_render = day or not here
            if o.name.endswith("_house"):
                o.data.energy = o["base_energy"] * LAMP_TRIM.get(shot, 1.0)
        lamp["halo"].hide_render = day or not here
        lamp["glass"].active_material = st.M["lens_off" if day else "streetlens"]
        face_camera(lamp["halo"], 2.4 if shot == "road_far" else 1.15)
    for o in bpy.data.objects:
        if o.name.startswith("line_") or o.name.startswith("service_drop"):
            o.data.materials[0] = st.M["line" if day else "line_moon"]
        elif o.name.startswith("nb_mobile_"):
            o.hide_render = shot != "road_far"
    st.OBJ["door_hinge"].rotation_euler.z = math.radians(72.0) if day else 0.0
    car = st.OBJ["car"]
    for o in [car] + list(car.children_recursive):
        if not o.get("cutter"):
            o.hide_render = day
    trim = AMBER_TRIM.get(shot, 1.0)
    for o in st.OBJ["amber"]:
        o.hide_render = not amber
        o.data.energy = o["base_energy"] * trim
    for n in st.M["phone_screen"].node_tree.nodes:
        if n.type == "EMISSION":
            n.inputs["Strength"].default_value = SCREEN * trim if amber else 0.0
    for key, letters in st.OBJ["word"].items():
        st.word.show(letters, word and key == shot)
    STATE.update(shot=shot, time=time)


STATE = {"shot": None, "time": TIME}


def apply_camera(name):
    shot, time, amber, word = state_of(name)
    cfg = SHOTS.get(shot, {})
    sc = bpy.context.scene
    cam = sc.camera
    if cam is not None:
        cam.data.clip_start, cam.data.clip_end = (0.5 if shot == "road_far" else 0.03), 30000.0
        cam.data.shift_y = cfg.get("shift_y", 0.0)
        STATE["star_r"] = 1.7 * 36.0 / cam.data.lens / 1920.0       # a star is about this many pixels at full size
    set_state(shot, time, amber, word)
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
    print(f"HOUSE camera {name} ({time}, amber {int(amber)}, word {int(word)}): shift {cfg.get('shift_y', 0.0)}", flush=True)


def _pre(scene, *_):
    if scene.world is not None and not scene.world.get("house_sky"):
        mt.build_world(scene.world, STATE["time"], STATE["shot"], STATE.get("star_r", 0.0007))
        scene.world["house_sky"] = True


def install_hook():
    hs = bpy.app.handlers.render_pre
    for h in [h for h in hs if getattr(h, "__name__", "") == "_pre"]:
        hs.remove(h)
    hs.append(_pre)
    orig = getattr(sk.render, "_orig", sk.render)

    def render(*args, **kw):
        apply_camera(which_camera())
        kw.setdefault("noise_threshold", 0.015)
        return orig(*args, **kw)
    render._orig = orig
    sk.render = render


def _sun(name, energy, colour, angle, toward):
    li = bpy.data.lights.new(name, "SUN")
    li.energy, li.color, li.angle = energy, colour, math.radians(angle)
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(toward).normalized())
    return ob


def day_in_the_hall():
    """The open door in the afternoon: a portal in the opening (so Cycles samples the sky through it) and one soft
    blue area light just inside the head, aimed down and in: the sky's share of the light on the hall's boards. The
    sun itself comes in on the right-hand wall. Area lights emit along -Z: +90 degrees about X aims +Y (inward)."""
    x0, x1, z0, z1 = st.DOOR
    pli = bpy.data.lights.new("door_portal", "AREA")
    pli.shape, pli.size, pli.size_y = "RECTANGLE", x1 - x0, z1 - z0
    pli.cycles.is_portal = True
    po = bpy.data.objects.new("door_portal", pli)
    bpy.context.scene.collection.objects.link(po)
    po.location = ((x0 + x1) / 2, st.HY0 + st.WALL_T + 0.01, (z0 + z1) / 2)
    po.rotation_euler = (math.radians(90), 0.0, 0.0)
    day = sk.area_light("hall_daylight", ((x0 + x1) / 2, st.HY0 + 0.3, z1 + 0.08), (0.8, 0.3), 5.0,
                        colour=(0.62, 0.80, 1.0))
    day.rotation_euler = (math.radians(30), 0.0, 0.0)
    day.visible_camera = False


def build(cast=True):
    """`cast` is ignored: this stage has no people."""
    st.build()
    for o in st.OBJ["amber"]:
        o["base_energy"] = o.data.energy
    _sun("sun", SUN_W, SUN_RGB, SUN_ANGLE, mt.SUN_DIR)
    _sun("moon", MOON_W, MOON_RGB, MOON_ANGLE, mt.MOON_DIR)
    day_in_the_hall()
    if CARS:
        cars.vehicle("patrol_a", "patrol", PATROL_A[:3], PATROL_A[3], st.M, paint="car_white")
        cars.vehicle("patrol_b", "patrol", PATROL_B[:3], PATROL_B[3], st.M, paint="car_white")
    set_state(None, TIME, AMBER)
    install_hook()
    print(f"HOUSE stage built: TIME={TIME} AMBER={int(AMBER)} CARS={int(CARS)} (bare camera names)", flush=True)


def frame_metadata(cam, scene, res):
    return None
