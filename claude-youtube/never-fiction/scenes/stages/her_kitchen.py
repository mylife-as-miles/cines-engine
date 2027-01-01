"""her_kitchen: a small rented kitchen in the English Midlands. One lamp low over a table for two, washing on the line, a window on a street of
brick houses; the weekend is mild and wet and the warm room has misted the foot of the glass.

Three states, by camera: `dusk` (an afternoon: coffee for two, a cigarette left on a saucer, the blue coming up outside), `night` (a dinner kept
warm under a second plate, tea gone cold, a dark telephone: somebody is being waited for) and `street` (the same night seen from the road).
The telephone is black glass; only `phone_lights` shows it lit, by its own light group, so the same picture exists dark and lit.

People stand or sit on the markers <who>_spot (moved for each camera; <who>_spot.<camera> stay). Gold from the one lamp, blue from outside.
"""
import os
import sys
import traceback

import bpy  # first
import numpy as np

import her_kitchen_room as room
import her_kitchen_things as things
import romania_table_food as food
import romania_table_kit as k
import romania_table_layers as layers
import romania_table_room as rr
import romania_table_soft as soft
import romania_table_ware as ware
from romania_table_kit import GOLD, SNOW

BIG = (1280, 720)                                                  # delivered at 1920x1080 by romania_table_layers
_cx, _cy, _cz, _cr = things.CLOCK
_phone = dict(loc=(-1.330, -0.950, 0.915), aim=(-0.505, 0.055, 0.711), lens=27, focus="phone_mark", fstop=2.8, state="night near", final_res=BIG, gains={"lamp": 0.82, "bounce": 0.80, "shade": 0.58, "street": 0.5})
CAMERAS = {
    # night
    # one way in three parts (2.23, 3.02, 3.16): each begins where the last one stopped and comes closer; the camera stands in the middle of that way
    "phone": dict(_phone, loc=(-1.2978, -0.9107, 0.9070), over=1.23, final_res=(1600, 900), states={"late": {"homes": 0.0, "sky": 0.05, "street": 0.4, "shade": 0.46}, "lit": {"phone": 4.0, "pool": 1.0, "lamp": 0.64, "bounce": 0.62}}),      # later the same night; and the one moment it lights up (2.14)
    # 2.14: it wakes. Close, so that what is on the glass can be read on a telephone too; the way in is long, so the picture has a wide margin
    "phone_lights": dict(_phone, loc=(-1.0844, -0.6886, 0.8892), aim=(-0.727, 0.1143, 0.4121), lens=28, fstop=7.0, over=1.24, final_res=(1600, 900), gains={"lamp": 0.27, "bounce": 0.27, "shade": 0.30, "street": 0.5},
                         states={"lit": {"phone": 18.0, "pool": 2.4, "phone_picture": 5.0, "lamp": 0.24, "bounce": 0.24}}),
    "wide": dict(loc=(1.20, -1.80, 1.46), aim=(-0.47, 0.36, 1.06), lens=25, focus="cover_mark", fstop=5.0, over=1.24, state="night", time=22.20, final_res=BIG),      # over: how wide the clip's way needs it (home_places/margin.py), and two in a hundred more
    "phone_him": dict(_phone, state="night near sat", finals="night", spots={"partner": ((-0.420, -0.100, 0.0), -15.0)}, pose={"partner": "sit"}),
    "place": dict(loc=(-0.370, -0.700, 1.240), aim=(-1.000, -0.010, 0.795), lens=46, focus="cover_mark", fstop=3.5, state="night place", final_res=BIG),
    "clock": dict(loc=(_cx + 1.55, _cy + 0.21, _cz - 0.195), aim=(_cx, _cy, _cz - 0.020), lens=85, focus="clock_mark", fstop=5.6, state="night", final_res=BIG),
    "ceiling": dict(loc=(0.55, -1.35, 1.05), aim=(-0.85, 0.45, 2.05), lens=24, focus=None, fstop=8.0, state="night", frame=60, final_res=BIG),
    "maria_reaches": dict(loc=(-0.25, -1.85, 1.55), aim=(-1.00, -0.45, 0.92), lens=32, focus="phone_mark", fstop=3.2, state="night reach", hide=("k_wall_near",),
                          spots={"maria": ((-1.030, -0.960, 0.0), 0.0)}, pose={"maria": "sit reach"}, final_res=BIG),
    "partner_stands": dict(loc=(0.35, -2.35, 1.45), aim=(-0.75, 0.0, 1.05), lens=30, focus="partner_back", fstop=3.5, state="night up", hide=("k_wall_near",),
                           spots={"partner": ((-0.300, -0.450, 0.0), 42.0)}, pose={"partner": "phone"}, cast={"partner": "phone"}, final_res=BIG),
    "partner_window": dict(loc=(1.05, -1.74, 1.50), aim=(0.135, 1.45, 1.38), lens=38, focus="partner_back", fstop=3.5, state="night", over=1.12, spots={"partner": ((0.550, 0.440, 0.0), 0.0)}, cast={"partner": "window"}, final_res=BIG),
    # dusk
    "cups": dict(loc=(-0.330, -1.060, 1.120), aim=(-0.963, -0.198, 0.800), lens=48, focus="cups_mark", fstop=3.2, state="dusk", final_res=BIG),
    "cups_close": dict(loc=(-1.140, -0.890, 0.825), aim=(-0.665, 0.300, 0.945), lens=36, focus="cups_mark", fstop=2.8, over=1.23, state="dusk", final_res=BIG),
    "place_dusk": dict(loc=(-0.300, -1.000, 1.350), aim=(-1.020, -0.240, 0.770), lens=36, focus="cover_mark", fstop=4.0, state="set", cam="place", finals="dusk", light="dusk", final_res=BIG),
    # 1.04: from behind her, out of the corner by the table: the lit shade on the left, she a third from the right edge, in front of the last blue of the window
    "maria_window": dict(loc=(-1.200, -2.200, 1.440), aim=(-0.5168, 0.4329, 1.5046), lens=66, focus="maria_back", fstop=3.5, state="dusk", over=1.10, hide=("k_wall_near",), gone=("m_flower", "m_lemon", "m_house", "m_bird", "m_dot"),      # so small and in this light the other magnets were dark spots; gone, not hidden: a hidden thing leaves its shadow
                         hair={"head": (-0.90, 0.30, 1.78, (1.0, 0.70, 0.42), 170.0, 0.30, 0.90), "pool": (0.72, -0.62, 1.72, SNOW, 70.0, 0.16, 0.90),
                               "small": (-0.35, 1.15, 1.90, (1.0, 0.78, 0.55), 160.0, 0.70, 0.90)},
                         gains={"head": 0.75, "pool": 1.0, "small": (0.25, 0.30, 0.35)}, beads=0,
                         spots={"maria": ((-0.080, 0.445, 0.0), 0.0)}, cast={"maria": "window"}, final_res=BIG),
    # the same night from the road
    "from_street": dict(loc=(-1.60, 9.60, 1.30), aim=(0.28, 1.60, 1.62), lens=82, focus="sill_mark", fstop=4.0, state="night street", finals="night", spots={"partner": ((0.200, 0.560, 0.0), 180.0)}, cast={"partner": "phone"}, final_res=BIG),
}
EXPOSURE = 0.0
# the same pictures in depth, far to near (romania_table_layers.render_planes): each plane by how its things' names begin
_hers = " ".join("k_chair_hers_" + q for q in ("post", "slat", "seat", "rails", "leg", "rung"))
_out, _room, _washing = ("out", "far_light pavement_ road terrace garden_wall t_ lamp_post lamp_box lamp_glass car_ night_back"), ("room", ""), ("washing", "clothes_line line_ pillowcase peg_ sock")
_chair, _table = ("chair", _hers + " cardigan"), ("table", "k_table_top k_apron k_leg runner")
_things = ("things", "dinner cover k_fork k_napkin mug_ k_knife phone k_bowl clementine salt pepper plate_his fork_his knife_his cup ash_saucer cigarette stub crumbs walnut k_shell steam smoke")
for _n in ("phone", "phone_lights", "cups", "cups_close", "place", "place_dusk"):
    CAMERAS[_n].update(planes=(_out, _room, _washing, _chair, _table, _things, ("near", "k_chair_other k_chair_hers_now pendant")))
CAMERAS["wide"].update(planes=(_out, _room, _washing, _chair, _table, _things, ("near", "k_chair_other"), ("lamp", "pendant")))
for _n in ("partner_window", "partner_stands"):                    # somebody in it: a plane of their own, before all of it
    CAMERAS[_n].update(planes=(_out, _room, _washing, _chair, _table, _things, ("near", "k_chair_other k_chair_hers_now pendant"), ("him", "cast_partner")))
CAMERAS["maria_window"].update(planes=(_out, _room, _washing, _chair, _table, _things, ("her", "cast_maria"), ("near", "k_chair_other k_chair_hers_now pendant")))
CAMERAS["from_street"].update(planes=(("inside", ""), ("him", "cast_partner"), ("sill", "clothes_line line_ pillowcase peg_ sock rack_ kettle sink_ tap_ soap_ sponge scourer jar wooden_spoon spoon_ herb_ paper_flake k_sill k_reveal"),
                                              ("front", "k_sash k_frame k_gasket k_pane k_handle front_ up_ pavement_ road lamp_ car_ garden_wall t_ terrace far_light_ night_back")))      # from the road: the room, somebody in it, what hangs at the window, the house
CAMERAS["day"] = {n: v for n, v in CAMERAS["place"].items() if n != "planes"}      # 3.01a, the camera stands still: day, dusk and night go over the same table
for _n in ("ceiling", "day"):             # a light goes by outside, a car's or the sun's (her_kitchen_sweep)
    CAMERAS[_n]["sweep"] = ((-1.5, 1.5), (-2.1, 1.75), (-0.05, 2.45))
GROUPS = [("k_pane", "shade"), ("far_light_1", "street"), ("far_light_2", "homes"), ("pendant_light2", "lamp_2"), ("pendant_light", "lamp"), ("pendant", "bounce"), ("lamp_bounce", "bounce"), ("street_shade", "shade"), ("blue_air", "shade"), ("night_back", "sky"), ("sky_over_road", "sky"), ("t_curtain", "homes"), ("t_fanlight", "homes"),
          ("lamp_glass", "street"), ("street_lamp", "street"), ("front_lamp", "street"), ("headlight", "head"), ("phone_pool", "pool"), ("phone", "phone")]
GAINS = {"night": {"sky": 0.10, "shade": 1.0, "street": 1.0, "homes": 1.0, "phone": 0.0, "pool": 0.0, "head": 0.0},
         "dusk": {"lamp": 0.85, "bounce": 0.85, "sky": 1.0, "shade": 2.2, "street": 0.5, "homes": 0.8, "phone": 0.0, "pool": 0.0, "head": 0.0}}
for _n, _c in CAMERAS.items():
    _c["gains"] = {**GAINS[_c.get("light") or _c["state"].split()[0]], **_c.get("gains", {})}


def light():
    """The lamp over the table is in things.pendant. Here: what its light does when it comes back off the primrose wall, the blue of the street at
    the window and in the corners the lamp does not reach, and the telephone's own glow."""
    w = room.WIN
    cx = (w["x0"] + w["x1"]) / 2
    k.light("lamp_bounce", "AREA", (room.X0 + 0.05, -0.30, 1.45), (1.0, 0.70, 0.36), 6.5, (0.55, -0.30, 1.00), shape="RECTANGLE", size=1.7, size_y=1.1)
    k.light("street_shade", "AREA", (cx, room.Y1 + 0.42, 1.62), SNOW, 13.0, (cx - 0.1, 0.0, 0.75), shape="RECTANGLE", size=1.05, size_y=0.90)
    k.light("blue_air", "AREA", (0.55, -0.35, room.TOP - 0.04), (0.30, 0.48, 1.0), 5.0, (0.45, -0.30, 0.0), shape="RECTANGLE", size=1.3, size_y=2.6)
    for n in ("lamp_bounce", "blue_air"):
        bpy.data.objects[n].visible_glossy = False
    x, y, _ = things.PHONE
    k.light("phone_glow", "AREA", (x, y, room.TABLE["h"] + 0.022), (0.42, 0.66, 1.0), 0.16, (x, y, 2.0), shape="RECTANGLE", size=0.064, size_y=0.140)
    o = k.light("phone_pool", "AREA", (x, y, room.TABLE["h"] + 0.125), (0.42, 0.68, 1.0), 0.030, (x, y, 0.0), shape="DISK", size=0.10)      # what it does to the cloth round it, as one would see it
    o.visible_camera = o.visible_glossy = False
    k.empty("sill_mark", (0.15, room.Y1 + 0.02, 1.30))
    k.empty("partner_back", (0, 0, 1.3))
    k.empty("maria_back", (0, 0, 1.3))


def hair_lights(c):
    """Two soft lights that only the hair of whoever stands there receives, or dark hair before a window is one black piece: warm from the lamp's side,
    left and a little above, and a thin cool edge from the window. `hair` in the camera {light group: (to her right, towards the eye, height, colour,
    watts, wide, high)}, metres from where she stands; the groups are ones that are dark in that picture, so the desk can still say how much."""
    for o in [o for o in bpy.data.objects if o.name.startswith("hair_light_")]:
        bpy.data.objects.remove(o)
    if not c.get("hair"):
        return
    who = next(iter(c["cast"]))
    hair = [o for o in bpy.data.objects if o.name.startswith(f"cast_{who}_") and "hair" in o.name.lower() and not any(q in o.name.lower() for q in ("vellus", "brow"))]
    if not hair:
        print("BROKEN hair_lights: no hair found", flush=True)
        return
    col = bpy.data.collections.get("only_hair") or bpy.data.collections.new("only_hair")
    for o in hair:
        if o.name not in col.objects:
            col.objects.link(o)
    at, eye = np.array(c["spots"][who][0], float), np.array(c["loc"], float)
    d = (eye - at)[:2] / np.linalg.norm((eye - at)[:2])
    right = np.array([-d[1], d[0]])
    for g, (r, n, h, rgb, watts, wide, high) in c["hair"].items():
        p = at[:2] + right * r + d * n
        o = k.light(f"hair_light_{g}", "AREA", (p[0], p[1], h), rgb, watts, (at[0], at[1], 1.50), shape="RECTANGLE", size=wide, size_y=high)
        o.visible_camera = o.visible_glossy = False
        o.light_linking.receiver_collection = col
        o.light_linking.blocker_collection = col
        layers.group(g, o)
    print("HAIR", [o.name for o in hair], list(c["hair"]), flush=True)


def prepare(name, c):
    """Before each picture: the hour, the frame, and the focus mark at the back of whoever stands there."""
    sc = bpy.context.scene
    sc.frame_set(c.get("frame", 1))
    things.set_clock(c.get("time", 16.10 if "dusk" in (c["state"], c.get("light")) else 22.15))
    for who, (at, facing) in c.get("spots", {}).items():
        o = bpy.data.objects.get(who + "_back")
        if o is not None:
            o.location = (at[0], at[1], 1.30)
    cam = sc.camera
    hair_lights(c)
    bpy.data.materials["kitchen pane"].node_tree.nodes["beads"].outputs[0].default_value = float(c.get("beads", 1))
    f = c.get("focus")
    if f and f.endswith("_back") and cam.data.dof.use_dof:
        cam.data.dof.focus_object = bpy.data.objects[f]


def finish():
    sc = bpy.context.scene
    c = sc.cycles
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct = 4.0, 0.0
    c.transparent_max_bounces, c.max_bounces, c.transmission_bounces = 8, 7, 5      # compared with 24, 10, 10 on cups_close: 0.001 levels apart
    c.diffuse_bounces, c.glossy_bounces = 4, 3
    sc.world = sc.world or bpy.data.worlds.new("night")
    k.glow_round_lights()


def by_lamp():
    layers.group_all(GROUPS, "small")
    layers.install(CAMERAS, None, EXPOSURE)
    k.by_camera(CAMERAS, prepare)


def build(cast=True):
    for q in (ware, rr, food, soft, room, things):
        q.materials()
    here = {}
    part = os.environ.get("RT_PART", "")

    def front():
        here["front"] = room.fridge()

    def dinner():
        things.table()
        things.laid(things.runner())

    def outside():
        k.only("street", room.facade)
    for f in (room.shell, room.window, room.units, front, room.street, room.headlights, outside, dinner, things.washing, things.clutter, lambda: things.magnets(here["front"]), things.clock, things.chairs, things.pendant, light, finish, by_lamp):
        if part == "bare" and f in (things.washing, things.chairs):
            continue
        try:
            f()
        except Exception:
            print("BROKEN", getattr(f, "__name__", f), flush=True)
            traceback.print_exc(file=sys.stdout)
    _ = GOLD
