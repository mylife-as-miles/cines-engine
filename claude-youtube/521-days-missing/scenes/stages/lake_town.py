"""Stage: a few quiet residential blocks of a small Utah town under the range, by night and at first light. Generic: no
real street, house or business, no sign, number, name or plate to read. No people in this stage, ever (`cast` is
ignored), no photograph, no poster, no writing. In full colour (design/COLOR_V2.md): blue-violet night with pale-gold lamps
and windows, peach-rose dawn with violet mountains; the film's signal orange is used nowhere here.

Dials (environment):
  TIME=night (default) | dawn     each camera has its own time (below); TIME must match for a final
  CAR=0 (default) | 1             driveway only: 1 stands the patrol car at the side street's kerb, frame left (the camera
                                  names driveway_dawn_car0 and driveway_dawn_car1 say it themselves)

Cameras (V2 beats):
  porch     night. The film's first frame: the family house from the lawn beside its front walk, the lantern by the shut
            door the only lamp on, nobody; plain sky over the ridge, lighter than the roof, for the 521 DAYS counter
            (centred, about y 80..450 of 1080, x 960 +- 350) (v2-01-01, v2-04-07)
  street    night. Low on the wet front street looking west to the range: porch lamps, one street lamp, parked cars;
            plain sky top left for the three-line chapter block (v2-02-01)
  window    night. The house from across the street on a longer lens: the one upstairs window lit, its curtains still,
            the porch lamp below (v2-02-02)
  driveway  before sunrise (its own light, whatever TIME says; lake_town_first.py). The drive running up to the shut garage
            door, the jacket on the wet concrete in the lower third, the porch at the right edge; driveway_dawn_car0 with the
            street empty, driveway_dawn_car1 with a plain patrol car, driveway_dawn_car1_red and _blue the same picture with
            one half of its bar lit: all match to the pixel (v2-02-09, v2-02-10). LAYERS_DIR=<dir>: one render for the three
  year_dec, year_dec_window, year_aug, year_may  the porch camera in December snow, late August and late May, and the lit window
            in December (lake_town_year.py, lake_town_light.py; v2-04-01, v2-04-04). One season for each run. year_aug and
            year_may are one render each and leave a row of pictures of a moving light: <out>_s00.png, _s01.png ...
  vigil     night. Candles in plain jars and flowers on and along a low brick wall (v2-04-05)
  drone     dawn. High over the roofs toward the canyon mouth, the river running down through the town with the sky in it,
            a small off-white quadcopter hovering in front (v2-02-11)
  porch_near  night. The door and its lamp from the path, close (v2-04-07)
  Aliases for naming finals: porch_night, street_night, window_night, driveway_dawn (_car0, _car1), vigil_night.
  drone_dawn, drone_only, drone_only_dark  the drone camera in parts, so that the town can slide past behind the drone: the
            town without the quadcopter; the quadcopter alone on a clear film (RGBA, straight alpha; the town still lights
            it), rendered in its part of the frame only; the same with the strobe off. For the last two: --res 1920x1080
            --nograde and no --deliver, which would drop the alpha.
  street_night_word  the street camera with the chapter's title standing on the wet road as solid letters: GOODNIGHT, and
            small before it MAY 29, 2025 and UTAH (lake_town_words.py). Nothing else changes, so the edit can wipe
            from the plain picture to this one.

    TIME=night <bpy python> -I scenes/shoot.py -- lake_town porch_night,street_night out/stages/lake_town/color.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080
    LAYERS_DIR=<dir> <bpy python> -I scenes/shoot.py -- lake_town driveway_dawn_car1,driveway_dawn_car1_red,driveway_dawn_car1_blue out/stages/lake_town/color.png ...

Files: lake_town_geo.py (mesh tools), lake_town_mats.py (materials, sky, haze), lake_town_house.py (the family house),
lake_town_set.py (the home lot, streets, neighbours, range), lake_town_yard.py (the jacket), lake_town_vigil.py,
lake_town_aerial.py (the town from the air, the quadcopter), lake_town_cars.py, lake_town_words.py. Only the sets that the asked cameras
see are built (shoot.py's camera argument), each in its own collection, shown per camera. A wrapper on setkit.render
sets each camera's lens shift and light trims; a render_pre handler builds the sky. Seed fixed: CAR pairs register.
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
import lake_town_geo as g  # noqa: E402
import lake_town_mats as mt  # noqa: E402
import lake_town_set as st  # noqa: E402
import lake_town_house as house  # noqa: E402
import lake_town_cars as cars  # noqa: E402
import lake_town_yard as yard  # noqa: E402
import lake_town_vigil as vigil  # noqa: E402
import lake_town_aerial as aerial  # noqa: E402

TIME = os.environ.get("TIME", "night").strip().lower()
CAR = os.environ.get("CAR", "0").strip()
if TIME not in ("night", "dawn"):
    raise ValueError(f"lake_town: TIME must be night or dawn, not {TIME!r}")
if CAR not in ("0", "1"):
    raise ValueError(f"lake_town: CAR must be 0 or 1, not {CAR!r}")

EXPOSURE = {"night": -1.15, "dawn": -1.55}[TIME]


def _cam(loc, az, lens, **kw):
    """A level camera: azimuth in degrees from north (y), clockwise; the horizon is placed by shift_y."""
    a = math.radians(az)
    pitch = kw.pop("pitch", 0.0)
    aim = (loc[0] + 50 * math.sin(a), loc[1] + 50 * math.cos(a), loc[2] + 50 * math.tan(math.radians(pitch)))
    return dict(loc=loc, aim=aim, lens=lens, focus=None, fstop=kw.pop("fstop", 2.8), clip_end=30000.0, **kw)


CAMERAS = {
    "porch": _cam((9.95, -13.4, 1.05), -17.5, 25, shift_y=0.185, exposure=-0.20, time="night", beat="v2-01-01"),
    # from the path, the door between the two middle piers: the lamp still lit a year on
    "porch_near": _cam((5.9, -8.2, 1.25), -6.26, 45, shift_y=0.045, exposure=-0.20, time="night", beat="v2-04-07"),
    "street": _cam((46.0, -18.6, 0.85), 286.0, 33, shift_y=0.125, exposure=-0.15, time="night", beat="v2-02-01"),
    "window": _cam((14.0, -19.5, 1.35), -27.5, 52, pitch=5.5, shift_y=0.055, focus_m=23.0, exposure=-0.30, time="night", beat="v2-02-02"),
    "driveway": _cam((-1.6, -13.6, 1.38), -13.0, 24, shift_y=-0.11, exposure=-0.40, time="first", beat="v2-02-09, v2-02-10"),
    "vigil": dict(vigil.CAMERA, exposure=-0.75, time="night", beat="v2-04-05"),
    "drone": dict(aerial.CAMERA, exposure=-0.45, time="dawn", beat="v2-02-11"),
}
# her house in three seasons (lake_town_year.py): the porch camera to the pixel, and her window alone; the name carries the season
CAMERAS.update({
    "year_dec_window": _cam((9.0, -14.0, 3.50), -18.43, 97, pitch=6.10, shift_y=0.0, focus_m=15.9, fstop=2.8, exposure=-0.20, time="dec", beat="v2-04-03"),
    "year_dec": dict(CAMERAS["porch"], time="dec", beat="v2-04-03"),
    "year_aug": dict(CAMERAS["porch"], time="aug", beat="v2-04-01"),
    "year_may": dict(CAMERAS["porch"], time="may", beat="v2-04-04"),
})
ALIAS = {"porch_night": "porch", "street_night": "street", "window_night": "window", "driveway_dawn": "driveway", "vigil_night": "vigil",
         "drone_dawn": "drone", "street_night_word": "street", "driveway_dawn_car0": "driveway", "driveway_dawn_car1": "driveway",
         "driveway_dawn_car1_red": "driveway", "driveway_dawn_car1_blue": "driveway",
         "drone_only": "drone", "drone_only_dark": "drone"}
for _a, _n in ALIAS.items():
    CAMERAS[_a] = CAMERAS[_n]

# what each camera sees (collections), and its light trims (multipliers on the built powers)
SHOW = {
    "porch": ("house", "near", "streets", "homes", "trees", "poles", "range", "sky_lights"),
    "porch_near": ("house", "near", "streets", "homes", "trees", "poles", "range", "sky_lights"),
    "street": ("house", "near", "streets", "homes", "home_lamps", "trees", "poles", "lamps", "parked", "range", "sky_lights"),
    "window": ("house", "near", "streets", "homes", "trees", "range", "sky_lights", "window_fg"),
    "driveway": ("house", "near", "streets", "homes", "trees", "range", "sky_lights", "driveway", "suv"),
    "vigil": ("vigil", "sky_lights"),
    "drone": ("aerial", "quad", "range", "sky_lights"),
    "year_dec_window": ("house", "snow", "sky_lights"),
    "year_dec": ("house", "snow", "near", "streets", "homes", "trees", "sky_lights"),
    "year_aug": ("house", "near", "streets", "homes", "trees", "range", "sky_lights", "year"),
    "year_may": ("house", "near", "streets", "homes", "trees", "range", "sky_lights", "year"),
}
YEAR = {n for n in SHOW if n.startswith("year_")} | {"driveway"}      # cameras with a light of their own, whatever TIME says
TRIM = {
    "porch": dict(room=0.0), "porch_near": dict(room=0.0), "street": dict(room=1.0, porch=0.8), "window": dict(room=1.0, front=0.0), "driveway": dict(room=0.0, front=0.0, porch=1.0),
    "vigil": {}, "drone": {},
    "year_dec_window": dict(room=0.0, front=0.0, porch=0.0), "year_dec": dict(room=0.0, front=0.0), "year_aug": dict(room=0.0, front=0.0), "year_may": dict(room=0.0, front=0.0),
}
_BASE = {k: k for k in SHOW}
_BASE.update(ALIAS)


def asked():
    """The camera names on shoot.py's command line ([] if that cannot be read)."""
    try:
        return sys.argv[sys.argv.index("--") + 2].split(",")
    except (ValueError, IndexError):
        return []


def wanted():
    """The cameras asked for, by their first names (all of them if the command line cannot be read)."""
    return {_BASE[n] for n in asked() if n in _BASE} or set(SHOW) - YEAR


def car_in(name):
    """Is the patrol car there? A camera name with _car0 or _car1 in it says so itself, any other goes by the CAR dial."""
    return "_car1" in name if "_car" in name else CAR == "1"


def which_camera():
    cam = bpy.context.scene.camera
    if cam is None:
        return None
    n = cam.get("stage_camera")
    if n in _BASE:
        return _BASE[n]
    for n in SHOW:
        if (cam.location - Vector(CAMERAS[n]["loc"])).length < 1e-3:
            return n
    return None


def apply_camera(name):
    cfg = CAMERAS.get(name, {})
    sc = bpy.context.scene
    cam = sc.camera
    if cam is not None:
        cam.data.clip_start, cam.data.clip_end = 0.03, 30000.0
        cam.data.shift_y = cfg.get("shift_y", 0.0)
        if cfg.get("focus_m"):
            cam.data.dof.use_dof = True
            cam.data.dof.focus_object = None
            cam.data.dof.focus_distance = cfg["focus_m"]
            cam.data.dof.aperture_fstop = cfg["fstop"]
            cam.data.dof.aperture_blades = 0
    asked_for = str(cam.get("stage_camera", "")) if cam is not None else ""
    show = set(SHOW.get(name, ()))
    if not car_in(asked_for):
        show.discard("suv")
    if asked_for.endswith("_word"):
        show.add("word")
    if asked_for == "drone_dawn":                                  # the town alone
        show.discard("quad")
    for c in bpy.context.scene.collection.children:
        if c.name in ALL:
            c.hide_render = c.name not in show
    sun = bpy.data.objects.get("first_light")
    if sun is not None:
        sun.rotation_euler = sun_rot(*SUN_AT.get(name, SUN["at"]))
    trim = dict(TRIM.get(name, {}))
    if name == "drone":
        parts_of_drone(asked_for)
        if asked_for == "drone_only_dark":
            trim["strobe"] = 0.0
    if name == "driveway":
        import lake_town_first
        trim.update(lake_town_first.beacons(asked_for))
    for li in g.LIGHTS:
        li["ob"].data.energy = li["power"] * trim.get(li["group"], 1.0)
    if cfg.get("time") != TIME and name not in YEAR:
        print(f"LAKE_TOWN note: camera {name} is planned for TIME={cfg.get('time')}, this run is TIME={TIME}", flush=True)
    sc.cycles.seed = 0
    sc.cycles.use_animated_seed = False
    sc.cycles.sample_clamp_indirect = 3.0
    sc.cycles.blur_glossy = 0.5
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.transparent_max_bounces = 24
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH"),
                 ("denoising_input_passes", "RGB_ALBEDO_NORMAL")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    print(f"LAKE_TOWN camera {asked_for or name} ({TIME}, CAR={int(car_in(asked_for))}): shows {sorted(show)}", flush=True)


def parts_of_drone(asked_for):
    """drone_only, drone_only_dark: the quadcopter alone on a clear film, in its part of the frame; the town lights it and
    shows in its lens, but the camera does not see it. Any other drone camera: as built."""
    alone = asked_for.startswith("drone_only")
    r = bpy.context.scene.render
    lays = bpy.context.view_layer.layer_collection.children
    for n in ("aerial", "range"):
        if n in lays:
            lays[n].indirect_only = alone
    aerial.strobe(asked_for != "drone_only_dark")
    r.film_transparent = alone
    if alone:
        r.image_settings.color_mode = "RGBA"
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = aerial.drone_box()
        r.use_border, r.use_crop_to_border = True, False
    elif bpy.context.scene.get("lake_border"):
        r.use_border = False
    bpy.context.scene["lake_border"] = alone


ALL = set().union(*SHOW.values()) | {"word"}
SEASON = []                       # [name] once lake_town_year has built the set


def _pre(scene, *_):
    if scene.world is not None and not scene.world.get("lake_sky"):
        if SEASON and SEASON[0] in ("aug", "may"):
            import lake_town_light
            lake_town_light.world(scene.world, SEASON[0])
        elif SEASON:
            import lake_town_year
            lake_town_year.world(scene.world, SEASON[0])
            if SEASON[0] == "first":
                scene.world.lightgroup = "base"
        else:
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
        if SEASON and SEASON[0] in ("aug", "may"):                  # one render, many states of the light
            import lake_town_light
            return lake_town_light.film(SEASON[0], orig, *args, **kw)
        if SEASON and SEASON[0] == "first":                         # one render, the bar's two halves laid on top
            import lake_town_first
            return lake_town_first.film(orig, *args, asked=str(bpy.context.scene.camera.get("stage_camera", "")), **kw)
        return orig(*args, **kw)
    render._orig = orig
    sk.render = render


# the first sun: azimuth and height in degrees, watts per square metre; the view from the air has its own, from the side
SUN = dict(at=(137.0, 13.0), power=6.5, size=1.8)
SUN_AT = {"drone": (188.0, 13.0)}


def sun_rot(az, alt):
    """The rotation of a sun lamp that shines from azimuth az (from north, clockwise) and height alt."""
    return (math.radians(90.0 - alt), 0.0, math.radians(180.0 - az))


def sky_lights():
    """The moon, high in the south-west, behind the camera's left shoulder at the house (night); the first sun, low in the
    south-east, raking the fronts and the ground (dawn)."""
    with g.into("sky_lights"):
        if TIME == "night":
            g.light("moon", "SUN", (0, 0, 60), 1.9, mt.MOON, "moon",
                    rot=(math.radians(52.0), 0.0, math.radians(-58.0)), size=0.6)
        else:
            g.light("first_light", "SUN", (0, 0, 60), SUN["power"], mt.SUNRISE, "moon", rot=sun_rot(*SUN["at"]), size=SUN["size"])


def build(cast=True):
    """`cast` is ignored: this stage has no people."""
    want = wanted()
    g.LIGHTS.clear()
    g.HALOS.clear()
    SEASON.clear()
    if want & YEAR:
        import lake_town_year
        seasons = {CAMERAS[n]["time"] for n in want}
        if want - YEAR or len(seasons) > 1:
            raise ValueError(f"lake_town: one season at a time, not {sorted(want)}")
        SEASON[:] = seasons
        if SEASON[0] == "first":
            import lake_town_first
            lake_town_first.build(sorted(want), sys.modules[__name__], cars, yard, any(car_in(n) for n in asked() or [""]))
        elif SEASON[0] in ("aug", "may"):
            import lake_town_light
            lake_town_light.build(SEASON[0], sorted(want), sys.modules[__name__])
        else:
            lake_town_year.build(SEASON[0], sorted(want), sys.modules[__name__])
        return
    mt.materials(TIME)
    sky_lights()
    home = want & {"porch", "porch_near", "street", "window", "driveway"}
    if home:
        house.build()
        with g.into("near"):
            st.build_near()
        with g.into("streets"):
            st.build_streets(-4 if "street" in want else -2, 0, -1, 0)
            # the valley floor past the blocks, out to the foot of the range
            g.obj("valley", g.fast_mesh("valley", [(-1000, -5000, -0.172), (900, -5000, -0.172), (900, 5000, -0.172), (-1000, 5000, -0.172)],
                                        [(0, 1, 2, 3)], mt.M["field"]))
        designs = {k: None for k in range(9)}
        with g.into("homes"):
            for k in designs:
                designs[k] = st.cottage(k, dim=TIME == "night")
        with g.into("trees"):
            kit = st.tree_kit()
        st.build_homes(designs, kit)
        st.build_poles()
        if "street" in want:
            st.parked(cars)
        if any(n.endswith("_word") for n in asked()):
            import lake_town_words
            lake_town_words.build()
    if home or "drone" in want:
        with g.into("range"):
            st.build_range(erode=True)
    if "driveway" in want:
        yard.build(cars, any(car_in(n) for n in asked() or [""]))
    if "window" in want:
        yard.window_branch(kit)
    if "vigil" in want:
        vigil.build()
    if "drone" in want:
        aerial.build(cars)
        if TIME == "dawn":
            aerial.leave_out(bpy.data.objects["first_light"])
    mt.haze_all(TIME)
    install_hook()
    print(f"LAKE_TOWN stage built for {sorted(want)}: TIME={TIME}, CAR={CAR}, {len(g.LIGHTS)} lights, {len(bpy.data.objects)} objects", flush=True)


def frame_metadata(cam, scene, res):
    return None
