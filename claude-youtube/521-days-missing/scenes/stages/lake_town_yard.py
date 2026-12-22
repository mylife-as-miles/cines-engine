"""lake_town's driveway pieces: where the jacket lies on the concrete (lake_town_jacket.py makes it) and the plain dark SUV
at the side street's kerb; and the soft branch in the foreground of the window camera.
"""
import math

import lake_town_geo as g
import lake_town_jacket as jacket
import lake_town_mats as mt

M = mt.M
JACKET = dict(at=(-2.02, -10.62), turn=math.radians(-1.0))         # where it lies at the foot of the drive, collar to the house
SUV_AT = (-11.0, -0.8, 90.8)

# ---------------------------------------------------------------- the SUV
def suv(cars):
    """A plain dark unmarked SUV, parked, everything off: a slim dark light bar on its roof, a blank plate, dark glass."""
    paint = mt.car_paint("suv paint", mt.P("suv"), cars.SPEC["suv"])
    h = cars.vehicle("suv", "suv", paint)
    s = cars.SPEC["suv"]
    zr = s["gh"]["zr"] + s["gh"]["crown"]
    b = g.Buf()
    x = -0.35
    for sy in (-1, 1):
        b.box((x - 0.05, sy * 0.60 - 0.03, zr - 0.05), (x + 0.05, sy * 0.60 + 0.03, zr + 0.045))
    b.box((x - 0.14, -0.62, zr + 0.035), (x + 0.14, 0.62, zr + 0.060))
    base = b.obj("suv_bar_base", M["black_trim"], bevel=0.008)
    b = g.Buf()
    b.box((x - 0.135, -0.615, zr + 0.060), (x + 0.135, 0.615, zr + 0.105))
    lens = b.obj("suv_bar_lens", M["bar_lens"], bevel=0.016, segs=4)
    for o in (base, lens):
        o.parent = h
    cars.place(h, *SUV_AT, lambda a, b_: -0.135)
    return h


def build(cars, car):
    import lake_town_set as st
    with g.into("driveway"):
        def dz(x, y):
            return 0.014 + (0.118 - 0.014) * min(1.0, max(0.0, (y + 10.2) / 11.12))
        jacket.build(JACKET["at"], JACKET["turn"], dz)
    if car:
        with g.into("suv"):
            suv(cars)


def window_branch(kit):
    """A street tree whose near boughs come in, soft, at the right edge of the window camera's frame."""
    T, _ = kit
    with g.into("window_fg"):
        g.instance("fg_w", T[0][1], (14.1, -11.4, -0.05), rot_z=2.2, scale=0.85)
        g.instance("fg_l", T[0][2], (14.1, -11.4, -0.05), rot_z=2.2, scale=0.85)
