"""Small things lying where people leave them, and the check that everything in a place truly stands on something (the author's points 1 and 4).

    PLACES[place](cam)                lays the things of that place; the same whichever camera looks, because a room does not tidy itself between two shots
    clutter_contact.contact(place)    lists what floats and what sinks, in millimetres
How things come to rest is in clutter_lay.py, what they look like in clutter_things.py. Here is only who left what where.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "stages"), os.path.join(HERE, "..", "..", "..", "noir-kit")):
    if p not in sys.path:
        sys.path.insert(0, p)

import clutter_things as t  # noqa: E402
from clutter_lay import Around, curve  # noqa: E402


def real(o):
    """Not the grey figure that only stands for somebody."""
    return o["only"] != "figure"


def student_room(cam=None):
    """His room. He eats, sits and types here and puts nothing away, but there is not much: a pencil, coins out of a pocket, a charger on the floor by the chair."""
    W, D = 3.05, 3.95
    # the shelf: what comes out of pockets, earth and a dead leaf under the plant
    a, z = Around("student_room", (W - 0.26, 2.58, 1.44), (W, 3.66, 1.80), real), 1.50
    a.put(t.pencil("shelf pencil", 0.118, "pencil black"), (W - 0.182, 3.235, z), rz=84, turn=7, reach=0.006)
    a.put(t.coin("shelf coin", 0.0259, 0.0019, "copper coin"), (W - 0.172, 3.085, z), reach=0.008)
    a.put(t.coin("shelf coin 2", 0.0214, 0.0017, "nickel coin", 7), (W - 0.160, 3.075, z), reach=0.012, gap=None, lean=9)
    a.put(t.paper_clip("shelf clip"), (W - 0.190, 3.372, z), reach=0.010)
    t.rubber_band(a, "shelf band", (W - 0.196, 3.020), z, 0.015)
    a.bits("plant crumbs", 34, (W - 0.118, 3.205, z), (0.032, 0.036), (0.0006, 0.0032), t.M("earth"), keep=((W - 0.105, 3.215, 0.032),))
    # the desk: round the place where he works, less towards the wall
    a, z = Around("student_room", (1.00, 3.33, 0.68), (2.46, D, 1.00), real), 0.735
    a.put(t.pencil("desk pencil", 0.151, "pencil green"), (1.596, 3.428, z), rz=-14, turn=8, reach=0.012)
    a.put(t.eraser("desk eraser"), (1.700, 3.535, z), rz=52, turn=20, reach=0.012)
    a.bits("eraser crumbs", 26, (1.700, 3.470, z), (0.055, 0.030), (0.0006, 0.0026), t.M("graphite"), long=2.6)
    a.put(t.pen_cap("desk pen cap"), (1.985, 3.440, z), rz=70, turn=25, reach=0.014, round_=True)
    for k, (x, y) in enumerate(((2.085, 3.470), (2.115, 3.505), (2.075, 3.520))):
        a.put(t.paper_clip(f"desk clip {k + 1}"), (x, y, z), reach=0.012, gap=0.001)
    for k, (d, h, m, s) in enumerate(((0.0245, 0.00185, "nickel coin", 0), (0.0203, 0.00165, "copper coin", 0), (0.0180, 0.0017, "nickel coin", 0))):
        a.put(t.coin(f"desk coin {k + 1}", d, h, m, s), (1.085 + 0.022 * k, 3.440 + 0.010 * (k % 2), z), reach=0.014, gap=None if k == 2 else 0.001, lean=9)
    a.bits("desk crumbs", 60, (1.440, 3.455, z), (0.120, 0.028), (0.0005, 0.0026), t.M("crumb"))
    # the floor: the charger by the chair, what fell, dust where nobody vacuums
    a, z = Around("student_room", (0.0, 1.60, -0.02), (W, D, 0.45), real), 0.0
    plug(a, "floor charger", (0.865, 3.150), z, rz=-28, at=(0.985, 2.985), R=0.046, loops=3.4, out=((1.080, 2.875), (1.150, 2.895)), seed=5)
    a.put(t.pencil("lost pencil", 0.096, "pencil blue"), (1.250, 3.560, z), rz=35, reach=0.02)
    a.bits("floor crumbs", 70, (1.300, 2.620, z), (0.170, 0.150), (0.0008, 0.0040), t.M("crumb"))
    for k, (x, n) in enumerate(((0.10, 90), (0.93, 120), (1.32, 70), (1.88, 110), (2.72, 120), (2.96, 80))):
        t.fluff(a, f"fluff {k + 1}", (x, D - 0.021 - 0.003 * (k % 3)), z, (0.030 - 0.003 * (k % 3), 0.012, 0.008), n)
    for k, (x, y) in enumerate(((1.046, 3.78), (1.055, 3.905), (2.935, 3.35), (0.030, 3.10))):
        t.fluff(a, f"fluff corner {k + 1}", (x, y), z, (0.018, 0.022, 0.007), 80)
    a.bits("lint", 46, (1.45, D - 0.05, z), (0.70, 0.045), (0.0010, 0.0036), t.M("fluff"), flat=0.35, long=2.0, fall=0.7)
    # crumbs where he sits
    a = Around("student_room", (1.20, 2.00, 0.36), (2.05, 2.80, 0.60), real)
    a.bits("seat crumbs", 30, (1.560, 2.450, 0.42), (0.120, 0.110), (0.0007, 0.0030), t.M("crumb"), step=0.06, top=0.03)
    # his room key on the second hook, there when the jacket is: the wall by day is bare
    t.keys_on_hook("hung keys", (W - 0.0560, 0.465, 1.8365 + 0.0042), (-1, 0, 0), (0, 1, 0), tag="jacket")


def plug(a, name, where, z, rz, at, R, loops, out, seed, colour="black", r=0.0017):
    """A charger dropped with its cable still wound: the plug on its side, the coil, the loose end."""
    p = a.put(t.wall_plug(name, "plug " + colour), (*where, z), rz=rz, turn=0, reach=0.01)
    if p is None:
        return None
    q = p.matrix_world
    s, g = q @ t.V3(-0.0275, 0, 0.024), q @ t.V3(-0.060, 0.004, 0.0)
    way = t.coil(at, R, loops, seed, way_in=((g.x, g.y), (s.x, s.y)), way_out=out, start=math.atan2(s.y - at[1], s.x - at[0]) + 0.9)
    o, P = t.line_of(a, name + " cable", way, r, "cable " + colour, z, start=s.z)
    a.add(o)
    t.lead_end(a, P, o.name, "cable " + colour)
    return p


def while_(words):
    """Only what is there in that state of a home (romania_table_kit.shown)."""
    from romania_table_kit import shown
    return lambda o: shown(o["only"], words)


def her_kitchen(cam=None):
    """Her kitchen is clean: no dust, nothing forgotten. Only what hands have just put down, and the crumbs of a meal."""
    X, Z = 1.36, 0.742
    table = (-X, -0.80, Z - 0.06), (-0.70, 0.20, Z + 0.22)
    a = Around("her_kitchen", *table, while_("dusk"), only="dusk")
    a.bits("nut crumbs", 26, (-1.030, -0.205, Z), (0.040, 0.030), (0.0007, 0.0045), t.M("nut shell"), flat=0.35, step=0.006, long=1.8)
    a = Around("her_kitchen", *table, while_("night"), only="night -place")
    a.bits("bread crumbs", 22, (-0.800, -0.020, Z), (0.045, 0.050), (0.0007, 0.0034), t.M("crumb"), step=0.006)
    # the worktop by the door: a tea towel folded once more, the spoon laid across it to dry
    a, z = Around("her_kitchen", (0.74, -0.80, 0.84), (X, -0.05, 1.20)), 0.905
    cloth = a.put(t.folded("tea towel", 0.215, 0.165, 4, 0.0019, "tea towel", 4, 1.3), (0.985, -0.395, z), rz=12, turn=5, reach=0.01, lean=4)
    if cloth:
        a.put(t.spoon("spoon by the towel"), (1.000, -0.385, z + 0.012), rz=58, turn=6, gap=None, lean=9, reach=0.01)
    # the window sill, where she stands: two pegs from the line above it, the tie out of her hair, a leaf and a little earth by the pot
    a, z = Around("her_kitchen", (-0.42, 1.42, 1.02), (0.76, 1.64, 1.40)), 1.080
    a.put(t.peg("sill peg"), (0.040, 1.500, z), rz=24, turn=12, reach=0.012)
    a.put(t.peg("sill peg 2"), (0.105, 1.512, z), rz=-38, turn=12, reach=0.012)
    t.hair_tie(a, "her hair tie", (0.215, 1.508), z, 0.022)
    a.bits("pot earth", 14, (-0.215, 1.480, z), (0.040, 0.016), (0.0006, 0.0026), t.M("earth"), keep=((-0.25, 1.515, 0.037),), step=0.006)
    t.leaf(a, "fallen leaf", (-0.165, 1.487), z, 0.026, 0.015, rz=35, curl=0.003, seed=4, m="herb leaf")


def friend_room(cam=None):
    """Her friend's window: what falls from two plants, and the tie out of her hair beside the cup."""
    a, z = Around("friend_room", (-0.58, 1.49, 0.76), (0.93, 1.76, 1.00), plane="sill"), 0.800
    for k, (x, y, r) in enumerate(((0.490, 1.552, 20), (0.628, 1.540, 70), (0.655, 1.575, -30))):
        a.put(t.pod(f"honesty pod {k + 1}", 0.034 - 0.002 * k, 0.027 - 0.001 * k), (x, y, z), rz=r, turn=20, reach=0.010, lean=10)
    t.hair_tie(a, "friend's hair tie", (0.385, 1.560), z, 0.021)
    a.bits("aloe earth", 20, (-0.215, 1.545, z), (0.050, 0.018), (0.0006, 0.0030), t.M("earth"), keep=((-0.235, 1.595, 0.042),), step=0.006)


def suitcase_hall(cam=None):
    """The hall of her home: what shoes bring in, two coins by the key dish, an end of the twine the parcel was tied with."""
    a = Around("suitcase_hall", (-0.56, -0.46, 0.40), (-0.24, 0.66, 0.62))
    z = 0.452
    w = [(-0.345, 0.178), (-0.322, 0.196), (-0.318, 0.226), (-0.338, 0.246), (-0.352, 0.232), (-0.340, 0.212), (-0.312, 0.204)]
    t.line_of(a, "twine end", curve(w, 10), 0.00115, "twine", z, seg=7)
    t.line_of(a, "twine end 2", curve([(-0.302, -0.150), (-0.312, -0.172), (-0.306, -0.196)], 10), 0.00115, "twine", z, seg=7)
    a, z = Around("suitcase_hall", (0.40, -0.55, 0.78), (0.56, 0.38, 0.95)), 0.820
    a.put(t.coin("hall coin", 0.0245, 0.00185, "nickel coin"), (0.452, 0.040, z), reach=0.006)
    a.put(t.coin("hall coin 2", 0.0203, 0.00165, "copper coin"), (0.474, 0.022, z), reach=0.006, gap=0.001)
    a, z = Around("suitcase_hall", (-0.56, 0.55, -0.03), (0.56, 1.75, 0.20)), 0.0
    a.bits("grit by the mat", 80, (0.060, 1.230, z), (0.190, 0.110), (0.0007, 0.0036), t.M("grit"), step=0.006)
    a.bits("grit on the mat", 60, (0.020, 1.500, 0.017), (0.170, 0.100), (0.0007, 0.0036), t.M("grit"), step=0.008)
    t.leaf(a, "hall leaf", (0.262, 1.185), z, 0.054, 0.031, rz=-35, curl=0.004, seed=7, m="damp leaf")


def lockers(cam=None):
    """A corridor swept once a week: grit and lint at the foot of the doors, a flake or two of cardboard, one leaf off a trolley's wheel."""
    a, z = Around("lockers", (-0.86, 0.9, -0.03), (0.86, 7.6, 0.16), real), 0.0
    for k, (side, y, n) in enumerate(((1, 3.05, 70), (1, 3.80, 110), (1, 4.62, 120), (1, 5.60, 90), (-1, 2.60, 80), (-1, 4.10, 80), (-1, 5.70, 60), (1, 6.90, 50))):
        a.bits(f"corridor grit {k + 1}", n, (side * 0.755, y, z), (0.028, 0.330), (0.0008, 0.0062), t.M("grit"), step=0.005, fall=0.8, inside=lambda x, y: abs(x) < 0.764)
    a.bits("corridor grit", 130, (0.10, 3.60, z), (0.34, 1.30), (0.0008, 0.0045), t.M("grit"), step=0.005, fall=0.8)
    a.bits("card flakes", 16, (0.52, 4.25, z), (0.16, 0.42), (0.003, 0.013), t.M("card crumb"), flat=0.12, long=1.8, step=0.005)
    for k, (x, y) in enumerate(((0.772, 3.58), (0.770, 4.87), (0.774, 4.96), (-0.772, 3.45), (-0.770, 4.84), (0.772, 6.10))):
        t.fluff(a, f"corridor fluff {k + 1}", (x, y), z, (0.016, 0.034, 0.009), 110)
    t.leaf(a, "corridor leaf", (0.560, 3.985), z, 0.058, 0.034, rz=62, curl=0.007, seed=3)


def teaching_lab(cam=None):
    """After a class: the cloth for the lenses, a pencil, an eraser by the notebook. Benches are wiped, so no crumbs but the eraser's."""
    Z = 0.900
    a = Around("teaching_lab", (-0.47, 0.18, 0.84), (0.47, 3.60, 1.10), real)
    a.put(t.folded("lens cloth", 0.120, 0.095, 4, 0.0011, "lens cloth", 2), (0.235, 0.905, Z), rz=24, turn=6, reach=0.01, lean=4)
    a.put(t.pencil("bench pencil", 0.137, "pencil green"), (0.250, 0.690, Z), rz=68, turn=8, reach=0.015)
    a.put(t.tissue_box("lens tissues", 0.118, 0.072, 0.048), (0.310, 1.610, Z), rz=82, turn=5, reach=0.012)
    a.put(t.eraser("bench eraser"), (0.330, 1.765, Z), rz=30, turn=20, reach=0.01)
    a.bits("bench eraser crumbs", 24, (0.285, 1.755, Z), (0.045, 0.028), (0.0006, 0.0026), t.M("graphite"), long=2.6, step=0.005)
    a.put(t.paper_clip("bench clip"), (0.345, 2.160, Z), reach=0.012)
    t.hair_tie(a, "bench hair tie", (0.290, 3.250), Z)
    a, z = Around("teaching_lab", (0.28, 0.2, -0.03), (1.70, 4.9, 0.25), real), 0.0
    a.put(t.pen_cap("lost pen cap"), (0.600, 1.330, z), rz=40, reach=0.02, round_=True)
    a.bits("lab grit", 110, (0.75, 2.60, z), (0.28, 1.10), (0.0007, 0.0032), t.M("grit"), step=0.005, fall=0.8)


def plain_room(cam=None):
    """A rented room, cleaned for the next guest: only the lint a vacuum leaves along the skirting."""
    W, D = 3.35, 3.15
    a, z = Around("plain_room", (0.3, 0.9, -0.03), (W, D, 0.14)), 0.0
    for k, (x, y) in enumerate(((2.10, D - 0.022), (2.73, D - 0.022), (W - 0.56, 1.990))):
        t.fluff(a, f"room fluff {k + 1}", (x, y), z, (0.030, 0.012, 0.007), 90)
    a.bits("room lint", 26, (2.05, D - 0.07, z), (0.45, 0.05), (0.0010, 0.0034), t.M("fluff"), flat=0.35, long=2.0, fall=0.7, step=0.006)


def shared_hall(cam=None):
    """A hall floor and nothing else: grit in the door mat, lint on the carpet upstairs."""
    UP, L = 2.60, 5.40
    a = Around("shared_hall", (0.30, 0.04, -0.02), (1.20, 0.90, 0.06))
    a.bits("mat grit", 130, (0.700, 0.300, 0.018), (0.150, 0.110), (0.0009, 0.0036), t.M("grit"), keep=((0.690, 0.168, 0.034),), step=0.012, fall=0.8)
    a.bits("hall grit", 60, (0.72, 0.64, 0.0), (0.26, 0.05), (0.0007, 0.0032), t.M("grit"), step=0.005)
    a, z = Around("shared_hall", (0.0, 4.20, UP - 0.03), (1.87, L + 0.06, UP + 0.12)), UP
    a.bits("carpet lint", 60, (1.20, 5.02, z), (0.38, 0.19), (0.0008, 0.0036), t.M("fluff"), flat=0.35, long=2.4, fall=0.8, step=0.006)
    for k, (x, y) in enumerate(((1.838, L - 0.030), (0.845, L - 0.022), (0.45, L - 0.022))):
        t.fluff(a, f"landing fluff {k + 1}", (x, y), z, (0.026, 0.012, 0.007), 90)


PLACES = {"student_room": student_room, "her_kitchen": her_kitchen, "friend_room": friend_room, "suitcase_hall": suitcase_hall, "lockers": lockers,
          "teaching_lab": teaching_lab, "plain_room": plain_room, "shared_hall": shared_hall}
