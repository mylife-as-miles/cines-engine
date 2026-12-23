"""desert_late: the road of desert_road.py on the evening of 1 November 2026, after the sun is down (V2 08.02 and 08.05).

The same road, cars, cameras and lens positions as desert_road.py (their depth pictures fit), in the light of
patrol_dusk.py: a last red line on the horizon, a cold wide sky, the cars' own lamps on the asphalt, and the light bars
turning low and slow. Nobody is to be seen. No signal orange, no words.

    late_response   desert_road's day_response: two patrol cars on their way, from behind. This one is not evening: it has the low
                    afternoon sun of the open door (house_exterior, door_afternoon), all of it in the DAY_ numbers below
    late_stop       desert_road's stop: the dark vehicle on the shoulder, the patrol car behind it
    late_bar        desert_road's stop_bar: the light bar, close

One render gives three pictures that match to the pixel (state_pictures.py): `color_<cam>.png` without a beacon, `_red` and
`_blue` with one half of the light bars lit.

    python3 tools/room_queue.py add 2 desert_late late_response,late_stop,late_bar out/stages/desert_road/color.png ...
"""
import math

import bpy
from mathutils import Vector

import setkit as sk
import desert_road as road
import desert_road_cars as cars
import desert_road_mats as mt
import house_exterior_sky as sky
import house_exterior_word as word
import light_layers as LL
import state_pictures as SP

EXPOSURE = 0.0
OF = {"late_response": "day_response", "late_stop": "stop", "late_bar": "stop_bar"}
CAMERAS = {n: dict(road.CAMERAS[o], exposure=EXPOSURE) for n, o in OF.items()}
SUN = mt._toward(-0.31, 0.95, 0.6)                       # just under the horizon, left of the road's end
RED, BLUE = (1.0, 0.045, 0.028), (0.050, 0.180, 1.0)
DUSK = dict(
    ramp=[(0, (0.300, 0.060, 0.062)), (0.018, (0.190, 0.060, 0.082)), (0.05, (0.076, 0.052, 0.104)), (0.11, (0.030, 0.045, 0.108)), (0.24, (0.0140, 0.0300, 0.082)),
          (0.50, (0.0066, 0.0140, 0.046)), (0.9, (0.0040, 0.0085, 0.0300))],
    sun=SUN,
    low=((0.980, 0.150, 0.075), 0.0125, 0.06, 0.66),
    glow=None,
    streaks=dict(k=0.60, scale=0.8, lo=0.46, hi=0.78, rgb=(0.030, 0.034, 0.080), rgb_sun=(0.135, 0.050, 0.075), seed=(2.4, 5.1, 0), turn=80, stretch=0.20),
    heaps=dict(k=0.92, scale=2.4, flat=9.0, lo=0.50, hi=0.64, lit=(0.250, 0.056, 0.066), shade=(0.0130, 0.0145, 0.0340), z0=(0.010, 0.035), z1=(0.08, 0.20),
               seed=(6.3, 2.2, 4.9)),
    stars=0.35, stars_from=(0.16, 0.45),
    dome=((0.044, 0.080, 0.190), (0.120, 0.095, 0.165), (0.014, 0.012, 0.014)))
# the gains of the groups, by camera: the sky, the cars' own lamps, each half of the light bar
GAIN = {"late_response": dict(sky=1.0, lamps=1.0, red=1.0, blue=1.0), "late_stop": dict(sky=1.0, lamps=1.0, red=1.5, blue=1.5),
        "late_bar": dict(sky=1.15, lamps=1.0, red=0.7, blue=0.34)}
BLOOM = ((5, 0.05), (22, 0.05), (90, 0.045), (260, 0.02))

# late_response alone plays before the sun is down: they are on their way in the same low sun that stands on the open door of the house
# a few seconds later (house_exterior's door_afternoon). Every number of that light is here; the two evening cameras never read them.
DAY = "late_response"
DAY_SUN = mt._toward(-0.92, -0.39, 11.5)                 # over the left verge and a little behind the lens, as at the door
DAY_LIGHT = dict(energy=14.0, color=(1.0, 0.750, 0.480), angle=1.1)
DAY_SKY = dict(
    ramp=[(0, (1.20, 0.96, 0.72)), (0.015, (1.00, 0.87, 0.76)), (0.04, (0.66, 0.70, 0.80)), (0.08, (0.35, 0.48, 0.70)), (0.14, (0.170, 0.290, 0.520)),
          (0.24, (0.082, 0.155, 0.335)), (0.5, (0.036, 0.076, 0.190)), (0.9, (0.025, 0.054, 0.135))],
    sun=DAY_SUN,
    low=((2.10, 1.42, 0.82), 0.024, 0.42, 0.50),
    glow=None,
    streaks=dict(k=0.29, scale=1.0, lo=0.50, hi=0.80, rgb=(1.50, 1.33, 1.17), rgb_sun=(1.84, 1.50, 1.13), seed=(7.3, 6.2, 0), turn=-20, stretch=0.18),
    dome=((0.096, 0.158, 0.285), (0.200, 0.207, 0.232), (0.130, 0.088, 0.054)))
DAY_AIR = dict(distance=15000.0, maximum=0.74, colour=(0.450, 0.425, 0.440))
DAY_ALBEDO = dict(asphalt=1.6, ground=1.0, gravel=1.0, litter=1.0)
DAY_LAMPS = dict(head=6.0, tail=0.85, beam=0.0, tailglow=0.0)
DAY_BAR = dict(red=20.0, blue=24.0)                      # by day only the diodes themselves are seen,
DAY_BEAM, DAY_SCATTER = 0.0, 0.30                        # not their light on the land; a little of it in the lens
DAY_GAIN = dict(sun=1.0, sky=1.0, lamps=1.0, red=1.0, blue=1.0)
DAY_BLOOM = ((4, 0.030), (16, 0.020), (70, 0.015))
# pigments of the place in this light: worn road yellow, seed heads on the rabbitbrush (it has gone over by November), paler straw
DAY_PIGMENT = (("asphalt", mt.CENTRE_PAINT, (0.60, 0.46, 0.18)),
               ("asphalt", (0.040, 0.049, 0.068), (0.049, 0.051, 0.057)),
               ("asphalt", (0.070, 0.083, 0.108), (0.086, 0.088, 0.094)),
               ("asphalt", (0.026, 0.033, 0.050), (0.035, 0.037, 0.043)),
               ("asphalt", (0.022, 0.028, 0.041), (0.030, 0.032, 0.036)),
               ("hills near", tuple(c * 0.65 for c in (0.330, 0.140, 0.075)), (0.205, 0.130, 0.080)),
               ("hills near", tuple(c * 1.25 for c in (0.330, 0.140, 0.075)), (0.410, 0.270, 0.165)),
               ("hills far", tuple(c * 0.65 for c in (0.300, 0.140, 0.095)), (0.195, 0.130, 0.090)),
               ("hills far", tuple(c * 1.25 for c in (0.300, 0.140, 0.095)), (0.380, 0.260, 0.175)),
               ("rabbitbrush", (0.80 * 0.72, 0.475 * 0.72, 0.040 * 0.72), (0.46, 0.34, 0.16)),
               ("rabbitbrush", (0.80 * 1.2, 0.475 * 1.2, 0.040 * 1.2), (0.74, 0.57, 0.29)),
               ("sage leaves", (0.135, 0.180, 0.105), (0.115, 0.138, 0.080)),
               ("sage leaves", (0.425, 0.490, 0.345), (0.345, 0.370, 0.250)),
               ("bar lens", (0.62, 0.016, 0.012), (0.200, 0.008, 0.006)),                # an unlit half is dark plastic: the lit one tells
               ("bar lens", (0.012, 0.060, 0.60), (0.006, 0.026, 0.210)),
               ("dry grass", (0.46, 0.205, 0.075), (0.42, 0.250, 0.115)),
               ("dry grass", (0.70, 0.455, 0.140), (0.68, 0.500, 0.230)))


def _child(o, h):
    bpy.context.scene.collection.objects.link(o)
    o.parent = h
    o.visible_camera = o.visible_glossy = False
    return o


def beacons(h):
    """Each half of the bar throws a wide soft beam behind the car and one to its side, and its lens lights what is near."""
    at = {k: cars.REG[h.name]["lights"][f"bar_{k}"].location.copy() for k in ("red", "blue")}
    for g, rgb, sy, w, near in (("red", RED, 1, 2000.0, 150.0), ("blue", BLUE, -1, 12000.0, 800.0)):
        x, z = at[g].x - 0.2, at[g].z
        for k, (loc, d, cone, f) in enumerate((((x - 0.12, sy * 0.40, z), (-1.0, sy * 0.60, -0.13), 150.0, 1.0), ((x, sy * 0.74, z), (-0.05, sy, -0.12), 140.0, 0.75),
                                               ((x + 0.12, sy * 0.40, z), (1.0, sy * 0.35, -0.10), 140.0, 0.8))):
            li = bpy.data.lights.new(f"{h.name}_beam_{g}{k}", "SPOT")
            li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = w * f, rgb, math.radians(cone), 1.0, 0.05
            o = _child(bpy.data.objects.new(li.name, li), h)
            o["night_w"], o["day_k"] = w * f, DAY_BEAM
            o.location = loc
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = Vector(d).to_track_quat("-Z", "Y")
            LL.group(g, o)
        li = bpy.data.lights.new(f"{h.name}_scatter_{g}", "POINT")
        li.energy, li.color, li.shadow_soft_size = near, rgb, 0.09
        o = _child(bpy.data.objects.new(li.name, li), h)
        o["night_w"], o["day_k"] = near, DAY_SCATTER
        o.location = (x, sy * 0.42, z + 0.075)
        LL.group(g, o)


def pigments(day):
    """The road's yellow, the seed heads and the grass: their afternoon colours, or the set's own again."""
    for name, own, light in DAY_PIGMENT:
        old, new = (own, light) if day else (light, own)
        for n in mt.M[name].node_tree.nodes:
            for i in n.inputs:
                if i.type == "RGBA" and not i.is_linked and max(abs(a - min(1.0, b)) for a, b in zip(i.default_value, old)) < 1e-4:
                    i.default_value = (*(min(1.0, c) for c in new), 1.0)


def daylight(day):
    """The low sun, the air and the pigments of the afternoon, and the light bars small in it; or none of that."""
    sun, after = road.OBJ["sun"], bpy.data.objects["afterglow"]
    sun.hide_render, after.hide_render = not day, day
    pigments(day)
    for o in bpy.data.objects:
        if o.type == "LIGHT" and "night_w" in o:
            o.data.energy = o["night_w"] * ((0.0 if o.parent.hide_render else o["day_k"]) if day else 1.0)
    if day:
        for k, v in dict(DAY_LIGHT, angle=math.radians(DAY_LIGHT["angle"])).items():
            setattr(sun.data, k, v)
        sun.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(DAY_SUN))
        LL.group("sun", sun)
        mt.set_air(**DAY_AIR)
        mt.set_albedo(**DAY_ALBEDO)
        mt.M["_sheen"].outputs[0].default_value = 0.0


def apply(name):
    """The cars, their lamps and the air for one camera."""
    for h in road.V.values():
        cars.show(h, False)
    road.st.set_glints(None, 0.0)
    if name == "late_response":
        put = {"patrol_a": road.PATROL_RESPONSE[0], "patrol_b": road.PATROL_RESPONSE[1]}
    else:
        put = {"patrol_s": road.STOP_PATROL, "suv_s": road.STOP_SUV}
    for key, (x, y, hd) in put.items():
        h = road.V[key]
        cars.show(h, True)
        cars.place(h, x, y, hd, road.st.terrain_z)
        going = name == "late_response"
        on = dict(head=26.0, tail=0.75, beam=26000.0, tailglow=22.0) if going else dict(head=0.0 if key == "suv_s" else 14.0, tail=0.6, beam=0.0 if key == "suv_s" else 9000.0, tailglow=10.0)
        if name == DAY:
            cars.set_lamps(h, bar=DAY_BAR, **DAY_LAMPS)
        else:
            cars.set_lamps(h, bar=dict(red=4.0, blue=8.0) if key.startswith("patrol") else None, **on)
        for o in cars._children(h):
            m = o.active_material.name if getattr(o, "active_material", None) else ""
            if m.startswith("led red"):
                LL.group("red", o)
            elif m.startswith("led blue"):
                LL.group("blue", o)
            elif m.startswith(("head lamp", "tail lamp")) or (o.type == "LIGHT" and ("_beam1" in o.name or "_beam-1" in o.name or "_tailglow" in o.name)):
                LL.group("lamps", o)
    road.OBJ["moon"].hide_render = road.OBJ["sun"].hide_render = True
    word.show(road.OBJ["word"], False)
    mt.set_air(distance=5200.0, maximum=0.86, colour=(0.052, 0.034, 0.070))
    mt.set_albedo(**road.ALBEDO_BY_TIME["night"])
    mt.M["_sheen"].outputs[0].default_value = 0.22
    daylight(name == DAY)
    cam = bpy.context.scene.camera
    cam.data.shift_y = CAMERAS[name].get("shift_y", 0.0)
    LL.group("sky")
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "CURVE", "LIGHT") and not o.lightgroup:
            if o.type == "LIGHT" and o.name != "afterglow":
                o.data.energy = 0.0
            o.lightgroup = "sky"


def which():
    cam = bpy.context.scene.camera
    n = cam.get("stage_camera")
    return n if n in CAMERAS else min(CAMERAS, key=lambda c: (cam.location - Vector(CAMERAS[c]["loc"])).length)


def world(w):
    lens = bpy.context.scene.camera.data.lens
    sky.build_world(w, DAY_SKY if which() == DAY else DUSK, 1.6 * 36.0 / lens / 1920.0)


def render(out, samples=24, res=(1600, 900), exposure=0.0, world_=0.0, noise_threshold=0.03, **_):
    name = which()
    apply(name)
    g = DAY_GAIN if name == DAY else GAIN[name]
    base = {k: g[k] for k in ("sky", "lamps", "sun") if k in g}
    SP.shoot(out, samples * 3, res, exposure, world, {"red": dict(base, red=g["red"]), "blue": dict(base, blue=g["blue"])}, base, keep=name,
             clip=(0.05, 40000.0), cold_bloom=DAY_BLOOM if name == DAY else BLOOM)


def build(cast=True):
    """`cast` is ignored: this stage has no people."""
    road.build(cast)
    for k in ("patrol_a", "patrol_b", "patrol_s"):
        beacons(road.V[k])
    li = bpy.data.lights.new("afterglow", "SUN")
    li.energy, li.color, li.angle = 0.30, (1.0, 0.34, 0.30), math.radians(38.0)
    o = bpy.data.objects.new("afterglow", li)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(mt._toward(-0.31, 0.95, 6.0)))
    o.visible_camera = False
    sk.render = render


def frame_metadata(cam, scene, res):
    return None
