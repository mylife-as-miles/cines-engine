"""desert_late.py -> my copy with the afternoon for late_response only."""
import re, sys
S = "$WORK/agents/sun"
s = open(S + "/desert_late.before.py").read()

def sub(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80])
    s = s.replace(old, new)

# 1 the numbers of the afternoon
sub('BLOOM = ((5, 0.05), (22, 0.05), (90, 0.045), (260, 0.02))\n', '''BLOOM = ((5, 0.05), (22, 0.05), (90, 0.045), (260, 0.02))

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
''')

# 2 the beams know their own strength
sub('''            li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = w * f, rgb, math.radians(cone), 1.0, 0.05
            o = _child(bpy.data.objects.new(li.name, li), h)
''', '''            li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = w * f, rgb, math.radians(cone), 1.0, 0.05
            o = _child(bpy.data.objects.new(li.name, li), h)
            o["night_w"], o["day_k"] = w * f, DAY_BEAM
''')
sub('''        li.energy, li.color, li.shadow_soft_size = near, rgb, 0.09
        o = _child(bpy.data.objects.new(li.name, li), h)
''', '''        li.energy, li.color, li.shadow_soft_size = near, rgb, 0.09
        o = _child(bpy.data.objects.new(li.name, li), h)
        o["night_w"], o["day_k"] = near, DAY_SCATTER
''')

# 3 the state of a camera
sub('''def apply(name):
    """The cars, their lamps and the air for one camera."""
''', '''def pigments(day):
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
''')
sub('''        cars.set_lamps(h, bar=dict(red=4.0, blue=8.0) if key.startswith("patrol") else None, **on)
''', '''        if name == DAY:
            cars.set_lamps(h, bar=DAY_BAR, **DAY_LAMPS)
        else:
            cars.set_lamps(h, bar=dict(red=4.0, blue=8.0) if key.startswith("patrol") else None, **on)
''')
sub('''    cam = bpy.context.scene.camera
    cam.data.shift_y = CAMERAS[name].get("shift_y", 0.0)
    LL.group("sky")
''', '''    daylight(name == DAY)
    cam = bpy.context.scene.camera
    cam.data.shift_y = CAMERAS[name].get("shift_y", 0.0)
    LL.group("sky")
''')
sub('''    sky.build_world(w, DUSK, 1.6 * 36.0 / lens / 1920.0)
''', '''    sky.build_world(w, DAY_SKY if which() == DAY else DUSK, 1.6 * 36.0 / lens / 1920.0)
''')
sub('''    g = GAIN[name]
    base = {"sky": g["sky"], "lamps": g["lamps"]}
''', '''    g = DAY_GAIN if name == DAY else GAIN[name]
    base = {k: g[k] for k in ("sky", "lamps", "sun") if k in g}
''')
sub('''             clip=(0.05, 40000.0), cold_bloom=BLOOM)
''', '''             clip=(0.05, 40000.0), cold_bloom=DAY_BLOOM if name == DAY else BLOOM)
''')
open(S + "/lab/desert_late.py", "w").write(s)
