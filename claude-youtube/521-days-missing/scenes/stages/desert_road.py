"""Stage: the road between the two states, and the response (Ch 02 last line 02.08 "The vehicle continued toward
Oregon"; Ch 08 last line 08.09 "That afternoon, officers went to Huntington, Oregon"; Ch 09 The Rescue, 09.03 the
separate traffic stop).

A dead-straight two-lane highway across the high desert of eastern Oregon: blue-black worn chip seal (aggregate,
newer-seal patches, dark wheel tracks, tar snakes) with a yellow centre line and cream edge lines, red-brown gravel
shoulders, delineator posts with blank reflectors, a barbed-wire right-of-way fence on green steel T-posts, a wooden
pole line, ochre soil under silver-green sagebrush, gold bunchgrass and rabbitbrush in old-gold flower to the far
rims, three bands of red-brown hills going violet with distance, a huge sky. Vehicles are generic (no make, no badge,
no insignia, no livery, blank plates): a bottle-green utility vehicle, a cream patrol sedan and a deep-blue patrol
utility. Their light bars are dark: red lenses over the driver's end, blue over the other, unlit. No signal orange in
this stage, no text, no people (`cast` is ignored).

Dial (environment): TIME = night | afternoon | stop. Unset, each camera renders in its own time (below). Set, every
camera renders at that time (for registered pairs: the camera, lens and seed stay fixed; only the light and the
vehicles change).
  night      a blue night, stars, a low moon ahead-left raking the road, violet hills; one dark vehicle well ahead going
             away: a pair of red tail lamps with their glow running back along the road, its headlights on the road
             beyond it ('the vehicle continued toward Oregon')
  afternoon  a low warm sun over the left verge and blue shade, the sky blue into gold; two patrol vehicles (a sedan
             and a utility) driving toward the horizon
  stop       the same afternoon elsewhere on the road: the dark vehicle pulled onto the gravel shoulder, a patrol sedan
             stopped behind it (offset toward the road, the usual stop position), doors closed, nobody

The stop carries a word as solid letters standing across the shoulder and the near lane (house_exterior_word.py):
ONTARIO, OREGON. WORD=on (default off) with the camera stop, or the camera name stop_word, stands it there; nothing
else changes, so the edit can wipe from the plate to its word.

Cameras (beat):
  night_away    ch02 02.08 (TIME=night): low on the centre line, 50 mm; the red tail lamps near the vanishing
                point, the far hills violet against the horizon
  day_response  ch01 01.05 flash-forward, ch08 08.09 (TIME=afternoon): low behind the two patrol vehicles heading for
                the horizon, back-lit; the shot plan crops the rear car's light bar from this plate (01-21)
  day_side      ch08-09 (TIME=afternoon): 85 mm at f/2.8 from 54 m out in the sagebrush; the two vehicles (sedan
                leading, utility behind) pass behind the T-posts of the near fence 32 m off, the sage tops soft across
                their wheels, the hills a thin band above them
  stop          ch09 09.03 (TIME=stop): from the opposite gravel shoulder, 40 mm at eye height; the lanes lead to the
                pair on the right third, horizon on the upper third
  stop_bar      ch09 09.03 (TIME=stop): close on the patrol car's light bar (upper third) and its windscreen; nobody

    <bpy python> -I scenes/shoot.py -- desert_road <cam|a,b|all> out.png [--res 1280x720 --spp 64]

Files: desert_road_set.py (terrain, road, fence, delineators, pole line, hills, sage and grass by geometry nodes),
desert_road_cars.py (the vehicles, lamps and light bar), desert_road_mats.py (materials, the aerial perspective,
the per-time dials), house_exterior_sky.py (the sky). A wrapper on setkit.render sets each camera's time,
vehicles, lamps, air, sky, sun or moon, soil and road albedo, lens shift and a light glare on the lamps before it
renders.
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import desert_road_mats as mt  # noqa: E402
import desert_road_set as st  # noqa: E402
import desert_road_cars as cars  # noqa: E402
import house_exterior_word as word  # noqa: E402

TIMES = ("night", "afternoon", "stop")
_ENV_TIME = os.environ.get("TIME", "").strip().lower() or None
if _ENV_TIME is not None and _ENV_TIME not in TIMES:
    raise ValueError(f"desert_road: TIME must be one of {TIMES}, not {_ENV_TIME!r}")

EXPOSURE = 0.0                  # every light, sky and pigment is set for an exposure of 0
EXPOSURE_BY_TIME = {"night": 0.0, "afternoon": 0.0, "stop": 0.0}


def _gz(x, y):
    return float(st.terrain_z(x, y))


# vehicle placements (x, y, heading degrees); the road runs up +Y, the right lane is centred on x = 1.85
NIGHT_CAR = (1.85, 175.0, 90.0)
PATROL_RESPONSE = ((1.82, 26.0, 90.4), (1.95, 76.0, 89.6))
PATROL_SIDE = ((1.85, 323.0, 90.3), (1.9, 311.5, 89.7))
STOP_PATROL = (4.42, 520.0, 93.5)
STOP_SUV = (5.02, 530.0, 90.6)

CAMERAS = {
    "night_away": dict(loc=(0.06, 0.0, 0.42), aim=(0.6, 450.0, 0.42), lens=50, shift_y=0.07, focus=None, fstop=5.6,
                       clip_end=40000.0, time="night", beat="ch02 02.08", exposure=EXPOSURE_BY_TIME["night"]),
    "day_response": dict(loc=(-1.05, 0.0, 0.62), aim=(-0.2, 400.0, 0.62), lens=40, shift_y=0.08, focus=None, fstop=8.0,
                         clip_end=40000.0, time="afternoon", beat="ch01 01.05 / ch08 08.09",
                         exposure=EXPOSURE_BY_TIME["afternoon"]),
    "day_side": dict(loc=(-52.0, 303.0, _gz(-52.0, 303.0) + 1.6), aim=(1.87, 318.0, 0.85), lens=85, shift_y=-0.04,
                     focus="patrol_a", fstop=2.8, clip_end=40000.0, time="afternoon", beat="ch08 08.09 / ch09 09.01",
                     exposure=EXPOSURE_BY_TIME["afternoon"]),
    "stop": dict(loc=(-5.3, 496.0, _gz(-5.3, 496.0) + 1.55), aim=(-5.3 + 100.0 * math.sin(math.radians(8.0)),
                 496.0 + 100.0 * math.cos(math.radians(8.0)), _gz(-5.3, 496.0) + 1.55), lens=40, shift_y=-0.09,
                 focus=None, fstop=8.0, clip_end=40000.0, time="stop", beat="ch09 09.03",
                 exposure=EXPOSURE_BY_TIME["stop"]),
    "stop_bar": dict(loc=(2.3, 526.6, 1.95), aim=(4.4, 519.75, 1.62), lens=85, shift_y=-0.112, focus="patrol_s_barlens",
                     fstop=2.8, clip_end=40000.0, time="stop", beat="ch09 09.03", exposure=EXPOSURE_BY_TIME["stop"]),
}

WORD = os.environ.get("WORD", "off").strip().lower() in ("on", "1")
CAMERAS["stop_word"] = dict(CAMERAS["stop"])          # the same plate with its word standing on the road

V = {}           # the vehicles: night_car, patrol_a, patrol_b, patrol_s, suv_s
OBJ = {}


# ---------------------------------------------------------------- per-camera state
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


def effective_time(name):
    return _ENV_TIME or CAMERAS.get(name, {}).get("time", "night")


BAR_DARK = None                 # the film never lights a bar; cars.set_lamps takes dict(red, blue, white, ...) to light one
ALBEDO_BY_TIME = {"night": dict(asphalt=1.0, ground=1.0, gravel=1.0, litter=1.0),
                  "afternoon": dict(asphalt=1.0, ground=1.0, gravel=1.0, litter=1.0)}
ALBEDO_BY_TIME["stop"] = ALBEDO_BY_TIME["afternoon"]


def set_vehicles(name, t):
    own = CAMERAS.get(name, {}).get("time") == t
    for h in V.values():
        cars.show(h, False)
    st.set_glints(None, 0.0)
    if t == "night":
        x, y, hd = NIGHT_CAR
        car = V["night_car"]
        cars.show(car, True)
        cars.place(car, x, y, hd, st.terrain_z)
        cars.set_lamps(car, head=30.0, tail=7.0, beam=60000.0, tailglow=260.0)
        st.set_glints(None, 0.0)          # glints ahead would cluster at the vanishing point beside the lamps
    elif t == "afternoon":
        placing = PATROL_SIDE if (own and name == "day_side") else PATROL_RESPONSE
        for key, (x, y, hd) in zip(("patrol_a", "patrol_b"), placing):
            h = V[key]
            cars.show(h, True)
            cars.place(h, x, y, hd, st.terrain_z)
            cars.set_lamps(h, head=6.0, tail=0.0, beam=0.0, tailglow=0.0, bar=BAR_DARK)
    elif t == "stop":
        for key, (x, y, hd) in (("patrol_s", STOP_PATROL), ("suv_s", STOP_SUV)):
            h = V[key]
            cars.show(h, True)
            cars.place(h, x, y, hd, st.terrain_z)
        cars.set_lamps(V["patrol_s"], head=0.0, tail=0.0, beam=0.0, tailglow=0.0, bar=BAR_DARK)
        cars.set_lamps(V["suv_s"], head=0.0, tail=0.0, beam=0.0, tailglow=0.0)


# the close plate of the light bar looks back along the road: its sun stands a little further round, on the car's front
SUN_BY_CAMERA = {"stop_bar": (-0.74, 0.67)}


def set_light(t, name=None):
    moon, sun = OBJ["moon"], OBJ["sun"]
    moon.hide_render = t != "night"
    sun.hide_render = t == "night"
    d = mt.STOP_SUN_DIR if t == "stop" else mt.SUN_DIR
    if name in SUN_BY_CAMERA:
        d = mt._toward(*SUN_BY_CAMERA[name], 16.0)
    sun.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(d))
    mt.set_albedo(**ALBEDO_BY_TIME[t])
    mt.M["_sheen"].outputs[0].default_value = 0.30 if t == "night" else 0.0


def apply_camera(name):
    t = effective_time(name)
    cfg = CAMERAS.get(name, {})
    sc = bpy.context.scene
    set_vehicles(name, t)
    set_light(t, name)
    mt.set_air(**mt.AIR_BY_TIME[t])
    word.show(OBJ["word"], name == "stop_word" or (WORD and name == "stop"))
    cam = sc.camera
    if cam is not None:
        cam.data.clip_start = 0.05
        cam.data.clip_end = cfg.get("clip_end", 40000.0)
        cam.data.shift_y = cfg.get("shift_y", 0.0)
    print(f"DESERT camera {name}: time {t}", flush=True)
    return t


def _glare(sc, t):
    """A light glare on the lamps only (threshold well above the sky), in the compositor."""
    try:
        tree = bpy.data.node_groups.get("desert glare")
        if tree is None:
            tree = bpy.data.node_groups.new("desert glare", "CompositorNodeTree")
            tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            rl = tree.nodes.new("CompositorNodeRLayers")
            rl.scene = sc
            gl = tree.nodes.new("CompositorNodeGlare")
            gl.name = "glare"
            out = tree.nodes.new("NodeGroupOutput")
            tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
            tree.links.new(gl.outputs[0], out.inputs["Image"])
        gl = tree.nodes["glare"]
        gl.inputs["Type"].default_value = "Fog Glow"
        gl.inputs["Quality"].default_value = "High"
        gl.inputs["Threshold"].default_value = 0.9 if t == "night" else 14.0
        gl.inputs["Strength"].default_value = 0.9 if t == "night" else 0.2
        gl.inputs["Size"].default_value = 0.35 if t == "night" else 0.5
        gl.inputs["Saturation"].default_value = 1.0
        sc.compositing_node_group = tree
        sc.render.use_compositing = True
    except Exception as e:  # never let a glare problem stop a render
        print(f"DESERT glare skipped: {e!r}", flush=True)


def render(out, samples=64, res=(1920, 1080), exposure=-0.2, world=0.0, noise_threshold=0.03):
    """setkit.render with this stage's per-camera state, sky and glare."""
    name = which_camera()
    t = apply_camera(name)
    if t != CAMERAS.get(name, {}).get("time"):
        exposure = EXPOSURE_BY_TIME[t]
    sc = bpy.context.scene
    w = bpy.data.worlds.new(f"sky {t}")
    lens = sc.camera.data.lens if sc.camera else 40.0
    mt.build_world(w, t, star_r=1.7 * 36.0 / lens / 1920.0)
    sc.world = w
    w.cycles_visibility.scatter = False
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = min(noise_threshold, 0.02)
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.volume_bounces = 0
    sc.cycles.transparent_max_bounces = 24
    sc.cycles.sample_clamp_indirect = 3.0
    sc.cycles.blur_glossy = 0.5
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH"),
                 ("denoising_input_passes", "RGB_ALBEDO_NORMAL")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    looks = [l.identifier for l in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items]
    sc.view_settings.look = "AgX - Base Contrast" if "AgX - Base Contrast" in looks else "None"
    sc.view_settings.exposure = exposure
    _glare(sc, t)
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = out
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {res[0]}x{res[1]} {samples} samples ({name}, {t}): {time.time() - t0:.1f} s", flush=True)


# ---------------------------------------------------------------- lights that belong to the place
def _sun(name, d, energy, colour, angle_deg):
    li = bpy.data.lights.new(name, "SUN")
    li.energy, li.color, li.angle = energy, colour, math.radians(angle_deg)
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(d))
    ob.visible_camera = False
    return ob


def build(cast=True):
    """`cast` is ignored: this stage has no people."""
    t0 = time.time()
    mt.materials()
    barb_windows = [(-1, 430.0, 560.0), (-1, 285.0, 330.0)]
    st.build(barb_windows)
    V["night_car"] = cars.vehicle("night_car", "suv")
    V["patrol_a"] = cars.vehicle("patrol_a", "patrol")
    V["patrol_b"] = cars.vehicle("patrol_b", "patrol_suv")
    V["patrol_s"] = cars.vehicle("patrol_s", "patrol")
    V["suv_s"] = cars.vehicle("suv_s", "suv")
    OBJ["word"] = word.build("word_ontario", *st.WORD_ONTARIO, lambda x, y: max(
        float(st.terrain_z(x, y)), float(st.road_z(x)) if abs(x) <= st.ROAD_HW else -9.0), seed=3)
    OBJ["moon"] = _sun("moon", mt.MOON_DIR, 1.75, (0.80, 0.89, 1.0), 1.2)
    OBJ["sun"] = _sun("sun", mt.SUN_DIR, 6.8, (1.0, 0.635, 0.315), 0.9)
    # the default state, for anything that renders without the wrapper
    set_vehicles(None, _ENV_TIME or "night")
    set_light(_ENV_TIME or "night")
    sk.render = render
    print(f"DESERT stage built in {time.time() - t0:.1f} s: TIME={_ENV_TIME or 'per camera'}, "
          f"{len(bpy.data.objects)} objects", flush=True)


def frame_metadata(cam, scene, res):
    return None
