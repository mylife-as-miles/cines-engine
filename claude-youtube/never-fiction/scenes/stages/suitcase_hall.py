"""suitcase_hall: the front hall of a small English house on a winter morning, somebody about to go home for Christmas. A suitcase stands
packed by the door with its handle up, a parcel in brown paper beside it, a long camel coat and a cream scarf on the hook. The sun comes low
through the reeded panes and under the door; behind us the house is still blue.

Cameras: wide, case, coat. Gold from the door, blue from the back of the house. Dust drifts in the light; the sun breathes as thin cloud passes.
"""
import math
import os
import sys
import traceback

import bpy  # first
import numpy as np

import her_kitchen_room as kr
import romania_table_kit as k
import romania_table_room as rr
import romania_table_soft as soft
import romania_table_ware as ware
import suitcase_hall_room as room
import suitcase_hall_things as things
from romania_table_kit import M

CASE = (-0.205, 1.030, 17.0)                                       # feet x, y and turn
PARCEL = (0.130, 0.800, -24.0)
CAMERAS = {
    "wide": dict(loc=(0.310, -2.060, 1.220), aim=(-0.120, 1.000, 0.965), lens=26, focus="case_mark", fstop=5.0, final_res=(1920, 1080)),
    "case": dict(loc=(0.350, -0.640, 0.430), aim=(-0.030, 1.050, 0.345), lens=36, focus="case_mark", fstop=3.5, final_res=(1920, 1080)),
    "coat": dict(loc=(0.420, -0.930, 1.400), aim=(-0.380, 0.230, 1.330), lens=40, focus="coat_mark", fstop=3.2, final_res=(1920, 1080)),
}
EXPOSURE = 0.0


def dust(n=420, seed=8):
    """Motes in the sun: each drifts on its own slow way and comes round again after twenty seconds of film."""
    rng = np.random.default_rng(seed)
    V, F = k.ball_geo(1.0, 8, 6)
    parts = []
    lo, hi = np.array((room.X0 + 0.05, -1.30, 0.25)), np.array((room.X1 - 0.05, room.Y1 - 0.08, 1.95))
    for i in range(n):
        r = 0.00022 + 0.00050 * rng.random() ** 3
        parts.append(k.place_all(V, F, loc=tuple(rng.uniform(lo, hi)), scale=r))
    m, nt, b = k.new("mote")
    b.inputs["Base Color"].default_value = (0.80, 0.72, 0.60, 1)
    k.set_(b, rough=1.0, spec=0.1)
    for j in range(3):
        o = k.mesh(f"dust_{j}", *k.join(parts[j::3]), m)
        o.visible_shadow = False
        d = rng.normal(0, 1, 3) * (0.05, 0.05, 0.03)
        for f, s in ((1, 0.0), (121, 0.5), (241, 1.0), (361, 0.5), (481, 0.0)):
            o.location = tuple(d * s + (0, 0, 0.02 * math.sin(s * math.pi)))
            o.keyframe_insert("location", frame=f)


def breathing(sun):
    """Thin cloud: the sun never quite holds still."""
    w = sun.data.energy
    for f, q in ((1, 1.0), (61, 0.90), (130, 1.04), (200, 0.94), (270, 1.02), (360, 1.0)):
        sun.data.energy = w * q
        sun.data.keyframe_insert("energy", frame=f)
    sun.data.energy = w


def finish():
    sc = bpy.context.scene
    c = sc.cycles
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct = 5.0, 0.0
    c.transparent_max_bounces, c.max_bounces, c.transmission_bounces = 16, 10, 8
    c.diffuse_bounces, c.glossy_bounces = 5, 4
    sc.world = sc.world or bpy.data.worlds.new("morning")
    k.glow_round_lights(threshold=1.6, strength=0.30, size=0.40)


def build(cast=True):
    part = os.environ.get("RT_PART", "")
    for q in (ware, rr, kr, soft, room, things):
        q.materials()
    at = {}

    def hooks():
        at.update(room.rail())

    def coat():
        at["coat"] = things.hang_coat(at[2])
        p = at[2]
        k.empty("coat_mark", (room.X0 + 0.15, p[1], p[2] - 0.35))

    def scarf():
        things.scarf(at[2], at["coat"])

    def sunlight():
        breathing(room.light())
    todo = [room.shell, room.door, room.mat_and_runner, room.right_wall, hooks, coat, scarf, lambda: room.umbrella(at[4]), lambda: things.suitcase(*CASE), lambda: things.parcel(*PARCEL), sunlight, dust, finish]
    if part == "bare":
        todo = [f for f in todo if f not in (coat, scarf)]
    for f in todo:
        try:
            f()
        except Exception:
            print("BROKEN", getattr(f, "__name__", f), flush=True)
            traceback.print_exc(file=sys.stdout)
