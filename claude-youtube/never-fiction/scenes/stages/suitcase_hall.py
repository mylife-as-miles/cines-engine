"""suitcase_hall: the front hall of her small English house, twice.

  night    the evening she drives out: one small lamp on the shelf, a damp blue road outside. `coat_on`: she stands in her coat with her back to
           us; `door_open`: the door stands open (the word "open" in a camera's state) and she is on her way out. The suitcase stays.
  morning  the suitcase, a parcel in brown paper on the bench, a wooden hanger on the hook where her coat was. A low sun through the reeded
           panes and under the door; behind us the house is still blue.

Gold from the lamp or from the door, blue from the road or from the back of the house. She stands on `maria_spot` (moved for each camera;
maria_spot.<camera> stay). It is the house of her_kitchen: the same road lies outside.
"""
import os
import sys
import traceback

import bpy  # first
import numpy as np

import her_kitchen_room as kr
import romania_table_kit as k
import romania_table_layers as layers
import romania_table_room as rr
import romania_table_soft as soft
import romania_table_ware as ware
import suitcase_hall_room as room
import suitcase_hall_things as things

CASE = (-0.310, 0.905, 12.0)                                       # feet x, y and turn: clear of the door's swing
PARCEL = (-0.412, -0.015, -76.0)                                   # on the bench, under the hanger
BIG = (1280, 720)                                                  # delivered at 1920x1080 by romania_table_layers
CAMERAS = {
    "coat_on": dict(loc=(0.22, -1.62, 1.46), aim=(-0.05, 0.60, 1.28), lens=34, focus="maria_back", fstop=3.5, state="night", spots={"maria": ((0.0, 0.25, 0.0), 0.0)}, final_res=BIG),
    "door_open": dict(loc=(0.075, -2.43, 1.22), aim=(0.055, 1.00, 0.860), lens=31, focus="maria_back", fstop=4.0, state="night open", spots={"maria": ((0.115, 0.500, 0.0), 0.0)}, cast={"maria": "door"}, second=1.0,
                      also="suitcase_hall_open", final_res=BIG),                                                       # she stands inside, clear of the leaf; it opens before her
    "hook": dict(loc=(0.37, -0.66, 1.70), aim=(-0.50, 0.15, 1.585), lens=40, focus="hook_mark", fstop=3.5, state="morning", sun=(15.0, 17.5), gains={"blue": 1.6, "door": 1.2}, final_res=BIG),
    "parcel": dict(loc=(0.34, -0.80, 1.02), aim=(-0.42, 0.03, 0.525), lens=42, focus="parcel_mark", fstop=3.5, state="morning", sun=(15.0, 20.0), gains={"sun": 1.35, "door": 3.5, "blue": 3.0}, final_res=BIG),
    "case": dict(loc=(0.34, -0.52, 0.62), aim=(-0.235, 1.05, 0.370), lens=34, focus="case_mark", fstop=3.5, over=1.20, state="morning", sun=(15.0, 14.0), gains={"sun": 1.30, "door": 1.3, "blue": 3.4}, final_res=BIG),
}
EXPOSURE = 0.0
GROUPS = [("sun_was", "sun_1"), ("sun_will", "sun_3"), ("sun", "sun"), ("door_sky", "door"), ("under_door", "door"), ("outside", "door"), ("blue_house", "blue"), ("lamp_glass", "street"), ("lamp_", "lamp"), ("hall_gold", "hall"), ("street_in", "street"), ("street_lamp", "street"),
          ("night_back", "sky"), ("sky_over_road", "sky"), ("t_", "homes")]
GAINS = {"morning": {"lamp": 0.0, "sun_1": 0.0, "sun_3": 0.0}, "night": {"sky": 0.10}}
# in depth, far to near (romania_table_layers.render_planes)
_out, _case, _bench, _parcel = ("out", "outside pavement_ road terrace garden_wall t_ lamp_post lamp_box lamp_glass car_ night_back low_"), ("case", "case_"), ("bench", "bench_ boot slipper"), ("parcel", "parcel twine")
CAMERAS["hook"]["planes"] = (_out, ("room", ""), ("board", "hook_ hanger_ key_thread spare_key umbrella"))
for _n in ("parcel", "case"):
    CAMERAS[_n]["planes"] = (_out, ("room", ""), _case, _bench, _parcel, ("near", "umbrella"))
CAMERAS["door_open"]["planes"] = (_out, ("room", ""), _case, _bench, ("maria", "cast_maria"))
for _c in CAMERAS.values():
    _c["gains"] = {**GAINS[_c["state"].split()[0]], **_c.get("gains", {})}


def dust(n=420, seed=8):
    """Motes in the sun."""
    rng = np.random.default_rng(seed)
    V, F = k.ball_geo(1.0, 8, 6)
    lo, hi = np.array((room.X0 + 0.05, -1.30, 0.25)), np.array((room.X1 - 0.05, room.Y1 - 0.08, 1.95))
    m, nt, b = k.new("mote")
    b.inputs["Base Color"].default_value = (0.80, 0.72, 0.60, 1)
    k.set_(b, rough=1.0, spec=0.1)
    o = k.mesh("dust", *k.join([k.place_all(V, F, loc=tuple(rng.uniform(lo, hi)), scale=0.00022 + 0.00050 * rng.random() ** 3) for _ in range(n)]), m)
    o.visible_shadow = False


def prepare(name, c):
    """Before each picture: where the sun stands, and the focus mark at her back."""
    if "morning" in c["state"]:
        room.set_sun(*c.get("sun", ()))
    for who, (at, _) in c.get("spots", {}).items():
        bpy.data.objects[who + "_back"].location = (at[0], at[1] - 0.14, 1.30)
    bpy.context.scene.frame_set(1)


def finish():
    sc = bpy.context.scene
    c = sc.cycles
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct = 5.0, 0.0
    c.transparent_max_bounces, c.max_bounces, c.transmission_bounces = 8, 7, 5
    c.diffuse_bounces, c.glossy_bounces = 5, 3
    sc.world = sc.world or bpy.data.worlds.new("morning")
    k.glow_round_lights(threshold=1.6, strength=0.30, size=0.40)


def by_lamp():
    layers.group_all(GROUPS, "homes")
    layers.install(CAMERAS, None, EXPOSURE)
    k.by_camera(CAMERAS, prepare)


def build(cast=True):
    for q in (ware, rr, kr, soft, room, things):
        q.materials()
    at = {}

    def leaves():
        k.only("morning night -open", lambda: (room.leaf(), room.chain()))
        was = set(bpy.data.objects)
        k.only("open", lambda: room.leaf(88.0))
        for o in set(bpy.data.objects) - was:
            o["leaf"] = True
        k.only("open", lambda: room.chain(False))

    def hooks():
        at.update(room.rail())
        k.empty("maria_back", (0, 0, 1.3))

    def on_the_hooks():
        things.hanger(at[2])
        things.door_key(at[3])
        room.umbrella(at[4])

    def outside():
        k.only("morning", lambda: (room.outside_morning(), room.morning_light(), dust()))
        k.only("night", lambda: (room.outside_night(), room.night_light()))
    todo = [room.shell, room.door, leaves, room.mat_and_runner, room.right_wall, room.lamp, room.bench, hooks, on_the_hooks, lambda: things.suitcase(*CASE), lambda: things.parcel(*PARCEL, z=room.BENCH["h"]), outside, finish, by_lamp]
    if os.environ.get("RT_PART", "") == "bare":
        todo = [f for f in todo if f is not on_the_hooks]
    for f in todo:
        try:
            f()
        except Exception:
            print("BROKEN", getattr(f, "__name__", f), flush=True)
            traceback.print_exc(file=sys.stdout)
