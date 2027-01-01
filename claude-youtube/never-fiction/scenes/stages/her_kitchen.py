"""her_kitchen: a small rented kitchen in the English Midlands, late on a winter night. One lamp low over a table for two: a dinner kept under a
second plate, tea gone cold, a telephone lying face up with its screen on and nothing on it. Washing on the line, nobody on the road.
Somebody is being waited for.

Cameras: wide, phone (close past the phone to the window), window (from behind the place where a man will stand and look out: about
x 0.12, y 0.50, facing +y), table. Gold from the one lamp, blue from the street.
"""
import sys
import traceback

import bpy  # first

import her_kitchen_room as room
import her_kitchen_things as things
import romania_table_food as food
import romania_table_kit as k
import romania_table_room as rr
import romania_table_soft as soft
import romania_table_ware as ware
from romania_table_kit import SNOW

MAN = (0.12, 0.50)                                                 # his place at the window: feet here, looking along +y
CAMERAS = {
    "wide": dict(loc=(1.18, -1.74, 1.52), aim=(-0.50, 0.36, 1.00), lens=26, focus="cover_mark", fstop=5.0, final_res=(1920, 1080)),
    "phone": dict(loc=(-1.045, -0.960, 0.905), aim=(-0.640, 0.300, 0.905), lens=34, focus="phone_mark", fstop=3.2, final_res=(1920, 1080)),
    "window": dict(loc=(-0.06, -1.74, 1.50), aim=(0.14, 1.45, 1.37), lens=30, focus="sill_mark", fstop=4.0, final_res=(1920, 1080)),
    "table": dict(loc=(-0.400, -0.760, 1.240), aim=(-1.035, -0.075, 0.775), lens=45, focus="cover_mark", fstop=3.5, final_res=(1920, 1080)),
}
EXPOSURE = 0.0


def light():
    """The lamp over the table (in things.pendant), the blue of the street at the window, the telephone's own glow."""
    w = room.WIN
    cx = (w["x0"] + w["x1"]) / 2
    k.light("street_shade", "AREA", (cx, room.Y1 + 0.42, 1.62), SNOW, 4.0, (cx - 0.1, 0.0, 0.75), shape="RECTANGLE", size=1.05, size_y=0.90)
    k.light("phone_glow", "AREA", (-0.905, -0.455, room.TABLE["h"] + 0.022), (0.66, 0.80, 1.0), 0.045, (-0.905, -0.455, 2.0), shape="RECTANGLE", size=0.064, size_y=0.140)
    k.empty("sill_mark", (0.15, room.Y1 + 0.02, 1.30))


def finish():
    sc = bpy.context.scene
    c = sc.cycles
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct = 4.0, 0.0
    c.transparent_max_bounces, c.max_bounces, c.transmission_bounces = 24, 10, 10
    c.diffuse_bounces, c.glossy_bounces = 4, 4
    sc.world = sc.world or bpy.data.worlds.new("night")
    k.glow_round_lights()


def build(cast=True):
    for q in (ware, rr, food, soft, room, things):
        q.materials()
    here = {}

    def front():
        here["front"] = room.fridge()

    def dinner():
        things.table()
        things.laid(things.runner())
    for f in (room.shell, room.window, room.units, front, room.street, dinner, things.washing, things.clutter, lambda: things.magnets(here["front"]), things.chairs, things.pendant, light, finish):
        try:
            f()
        except Exception:
            print("BROKEN", getattr(f, "__name__", f), flush=True)
            traceback.print_exc(file=sys.stdout)
