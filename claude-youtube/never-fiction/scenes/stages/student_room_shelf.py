"""The shelf in the student's room: books that are books and have no word on them, a jar of coins, pens, a small plant.

Every book has boards that stand out over its pages, a groove beside its back, cream pages. Nothing on the shelf is long and dark with a
grip to it: what lies here must be what it is, also on a phone.
"""
import math
import random

import numpy as np

import hospital_bay_mats as mats
import student_room_things as things
from hospital_bay_kit import M, Mat, holder, lathe, mesh, prism, rbox, span, tube

B, OVER = 0.0028, 0.0030                                                            # a board's thickness, how far it stands out over the pages


def build_mats():
    def pages(name, turn):
        """Cream paper, leaf on leaf. turn: the noise's stretch, fine across the leaves."""
        m = Mat(name, (0.60, 0.57, 0.47), 0.95, spec=0.1)
        o = m.obj()
        fine, soft = m.noise(o, 1.0, 3.0, 0.7, map=turn), m.noise(o, 22.0, 3.0, 0.6)
        m.set(base=m.mix(m.mr(fine, 0.36, 0.62, 0.0, 1.0), (0.40, 0.375, 0.295), m.mix(m.mr(soft, 0.3, 0.7, 0.0, 1.0), (0.66, 0.63, 0.53), (0.58, 0.545, 0.435))))
        m.bump(fine, 0.25, 0.0004)
    pages("pages standing", (3.0, 620.0, 3.0))
    pages("pages lying", (3.0, 3.0, 620.0))
    mats.plastic("coin copper", (0.62, 0.27, 0.13), 0.30, 0.3, dirt=0.25, spec=0.9)      # worn bronze in a dark room: its colour, and a light on the rim; bare metal would only mirror the dark
    mats.plastic("coin dull", (0.34, 0.16, 0.085), 0.42, 0.4, dirt=0.3, spec=0.7)
    mats.plastic("coin nickel", (0.52, 0.53, 0.50), 0.26, 0.3, dirt=0.25, spec=0.9)
    mats.enamel("bracket steel", (0.58, 0.55, 0.48), 0.5, chips=0.8, base=(0.16, 0.15, 0.14), scale=1.4, dirt=0.25)      # painted over together with the wall, the steel looks through
    mats.plastic("book band", (0.52, 0.50, 0.42), 0.6, 0.2)
    mats.plastic("crease", (0.46, 0.44, 0.38), 0.9, 0.3)


def back(d, t, e=0.0, n=9, round_=0.0056):
    """The line of a book's back, from y 0 to y t."""
    return [(-d - e - round_ * math.sin(math.pi * q), 0.0006 - e + (t - 0.0012 + 2 * e) * q) for q in np.linspace(0, 1, n)]


def book(n, t, h, d, at, lean=0.0, kind="hard", band=None, slip=False, out=False):
    """Standing on the board at `at`, its right lower corner; lean: degrees to the right. kind: hard, or soft with a back bent by reading.
    band: where a plain band goes round the back (share of the height). out: its pages look into the room, not its back."""
    o = holder("book", at)
    o.rotation_euler.x = math.radians(lean)
    p = holder("book turned", (-d, t, 0) if out else (0, 0, 0), 180 if out else 0, o)
    if kind == "soft":                                                              # read to pieces: the back is hollow and the covers stand a little aside of each other
        s, c = 0.0065, 0.0007
        line = [(-d + s * q + 0.0026 * math.sin(math.pi * q), t * q) for q in np.linspace(0, 1, 9)]
        prism("book cover", [(0, 0), *line, (s, t), (s, t - c), *[(x + c, min(max(y, c), t - c)) for x, y in line[::-1]], (0, c)][::-1], h, M[n], 0, parent=p)
        prism("book pages", [(-0.0012, c), *[(x + c + 0.0001, min(max(y, c), t - c)) for x, y in line], (s - 0.0012, t - c)][::-1], h - 0.0012, M["pages standing"], 0, parent=p)
        for q, w in ((0.26, 0.0007), (0.47, 0.0011), (0.55, 0.0006), (0.74, 0.0008)):
            x = -d + s * q + 0.0026 * math.sin(math.pi * q)
            rbox("crease", (0.0004, w, h * 0.985), (x - 0.0001, t * q, h * 0.495), M["crease"], 0, parent=p)
        return o
    g = 0.0075                                                                      # the groove: cloth alone, pressed in between board and back
    line = back(d, t)
    half = [(0, 0), (-d + g, 0), (-d + g - 0.0016, 0.0018), (-d + 0.0018, 0.0018)]
    other = [(x, t - y) for x, y in half[::-1]]
    inner = [(x + 0.0022, min(max(y, B), t - B)) for x, y in line[::-1]]
    prism("book cover", [*half, *line, *other, (0, t - B), *inner, (0, B)][::-1], h, M[n], 0.0005, 1, parent=p, angle=50)
    rbox("book pages", (d - 0.003 - OVER, t - 2 * B, h - 2 * OVER), (-(d - 0.003 - OVER) / 2 - OVER, t / 2, h / 2), M["pages standing"], 0, parent=p)
    if band:
        z0, z1 = band
        prism("book band", [*back(d, t, 0.0003), *[(x + 0.0009, y) for x, y in back(d, t)[::-1]]][::-1], (z1 - z0) * h, M["book band"], 0, parent=p, loc=(0, 0, z0 * h))
    if slip:
        V, F, nu, nv, w, up = [], [], 13, 21, 0.036, 0.078                            # a strip torn from a pad; the corner nearest to us has bent over
        for j in range(nv):
            for i in range(nu):
                a, z = w * i / (nu - 1), up * j / (nv - 1)
                e = max(0.0, 0.013 - (a + (up - z))) / math.sqrt(2)                       # how far beyond the fold
                q = min(e / 0.0045, 1.9)
                r = 0.0045
                fold = r * math.sin(q) + max(0.0, e - 1.9 * r) * math.cos(1.9), r * (1 - math.cos(q)) + max(0.0, e - 1.9 * r) * math.sin(1.9)
                n = (fold[0] - e) / math.sqrt(2)                                      # back along the corner's own line
                V.append((a - n, -fold[1] - 0.0016 * (z / up) ** 2 * math.sin(2.2 * a / w), z + n))
        for j in range(nv - 1):
            for i in range(nu - 1):
                F.append((j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i))
        q = mesh("book slip", V, F, M["paper"], smooth=180, parent=p, loc=(-d * 0.80, t * 0.55, h - 0.050))
        q.rotation_euler = (math.radians(3), math.radians(5), 0)
    return o


def flat_book(n, t, a, b, o):
    """Lying down: a along x, b along y, its back at -y."""
    line = back(b / 2, t)
    half = [(b / 2, 0), (-b / 2 + 0.0075, 0), (-b / 2 + 0.0059, 0.0018), (-b / 2 + 0.0018, 0.0018)]
    other = [(x, t - y) for x, y in half[::-1]]
    inner = [(x + 0.0022, min(max(y, B), t - B)) for x, y in line[::-1]]
    prism("flat cover", [*half, *line, *other, (b / 2, t - B), *inner, (b / 2, B)], a, M[n], 0.0005, 1, parent=o, loc=(-a / 2, 0, 0), angle=50, rot=(math.pi / 2, 0, math.pi / 2))
    span("flat pages", (-a / 2 + OVER, a / 2 - OVER), (-b / 2 + 0.003, b / 2 - OVER), (B, t - B), M["pages lying"], 0, parent=o)


def jar(loc):
    """A screw-top jar, and the copper that nobody takes to a shop: a few coins without a face, one leaning on the glass."""
    p = holder("jar", loc)
    glass = lathe("jar glass", [(0, 0.0), (0.030, 0.0), (0.034, 0.004), (0.0345, 0.078), (0.029, 0.088), (0.029, 0.098), (0.0268, 0.098), (0.0268, 0.088), (0.0320, 0.077), (0.0315, 0.006), (0, 0.005)], M["jar glass"], 56, parent=p, smooth=50)
    glass.visible_shadow = False                                                     # the light goes through to the coins
    lathe("jar lid", [(0, 0.1018), (0.026, 0.1018), (0.0312, 0.0993), (0.0318, 0.0885), (0.0300, 0.0885), (0.0300, 0.0974), (0, 0.0981)], M["jar lid"], 56, parent=p, smooth=35)
    rng, z = random.Random(8), 0.0054
    small, large = (0.0102, 0.0016), (0.0129, 0.0019)

    def coin(size, at, tilt=(0, 0, 0), m="coin copper"):
        r, t = size
        c = lathe("coin", [(0, 0.0003), (r - 0.0014, 0.0003), (r - 0.0010, 0), (r - 0.0003, 0), (r, 0.0003), (r, t - 0.0003), (r - 0.0003, t), (r - 0.0010, t), (r - 0.0014, t - 0.0003), (0, t - 0.0003)], M[m], 36, parent=p, smooth=30)
        c.location, c.rotation_euler = at, tuple(math.radians(q) for q in tilt)
    for k, (n, r, turn) in enumerate(((5, 0.0188, 20), (4, 0.0178, 62), (5, 0.0186, 5), (4, 0.0172, 70), (5, 0.0180, 31), (4, 0.0165, 8), (3, 0.0150, 50), (3, 0.0130, 100))):
        for i in range(n):
            a = math.radians(turn + 360 * i / n + rng.uniform(-6, 6))
            coin(large if (i + k) % 3 == 0 and k else small, (r * math.cos(a), r * math.sin(a), z + 0.0023 * k), (rng.uniform(-5, 5), rng.uniform(-5, 5), 0), ("coin copper", "coin dull", "coin copper", "coin nickel", "coin copper")[(2 * i + 3 * k) % 5])
    coin(large, (-0.0205, -0.0085, 0.0335), (0, -62, 24))                            # on its edge against the glass, its face to the room and to the light
    coin(small, (0.0030, -0.0225, 0.0330), (64, 0, 8), "coin nickel")
    coin(large, (-0.040, -0.038, 0.0002), (0, 0, 40))                                 # two that were counted out
    coin(small, (-0.020, -0.056, 0.0002), (0, 0, 10), "coin nickel")
    return p


def bracket(y, z, W):
    """Flat steel bent to an L, two screws in the wall and one from below in the board."""
    L = [(0, 0), (0.172, 0), (0.172, -0.003), (0.009, -0.003), (0.0048, -0.0048), (0.003, -0.009), (0.003, -0.178), (0, -0.178)]
    prism("bracket", L, 0.022, M["bracket steel"], 0.0005, 1, loc=(W, y - 0.011, z), rot=(math.pi / 2, 0, math.pi))
    for q in (0.098, 0.156):                                                         # from above, the board hides what is higher
        lathe("bracket screw", [(0, 0.0024), (0.0022, 0.0022), (0.0040, 0.0008), (0.0044, 0), (0, 0)], M["chrome"], 20, loc=(W - 0.003, y, z - q), rot=(0, -math.pi / 2, 0))
        rbox("screw slot", (0.0006, 0.0064, 0.0010), (W - 0.0053, y, z - q), M["black plastic"], 0).rotation_euler.x = 0.5 + 9 * q


def shelf(W):
    """One board on two brackets; the books lean on those that stand, as they were left."""
    build_mats()
    z, y0, y1, d = 1.50, 2.62, 3.62, 0.225
    span("shelf", (W - d, W), (y0, y1), (z - 0.022, z), M["desk side"], 0.002, 2)
    for y in (y0 + 0.16, y1 - 0.16):
        bracket(y, z - 0.022, W)
    y, x = y0 + 0.030, W - 0.030
    for n, t, h, dp, in_, more in (
            ("book f", 0.038, 0.222, 0.165, 0.004, dict(band=(0.80, 0.86))), ("book b", 0.029, 0.236, 0.158, 0.000, {}), ("book a", 0.021, 0.204, 0.138, 0.012, dict(band=(0.10, 0.22))),
            ("book d", 0.026, 0.178, 0.112, 0.006, dict(kind="soft")), ("book e", 0.034, 0.212, 0.150, 0.003, dict(out=True)), ("book c", 0.020, 0.194, 0.134, 0.018, {}),
            ("book g", 0.027, 0.228, 0.160, 0.000, dict(slip=True, band=(0.84, 0.865)))):
        book(n, t, h, dp, (x - in_, y, z), **more)
        y += t + 0.0009
    wall, a = y, math.radians(10.0)                                                  # the face of the last one that stands
    lean, (t1, h1), (t2, h2), (t3, h3), b = [], (0.024, 0.213), (0.018, 0.203), (0.022, 0.187), math.radians(14.5)
    y = wall + h1 * math.sin(a) + 0.0006                                            # its upper corner touches
    book("book e", t1, h1, 0.146, (x - 0.006, y, z), 10.0, band=(0.70, 0.74))
    y += (t1 + 0.0008) / math.cos(a)
    book("book h", t2, h2, 0.132, (x - 0.014, y, z), 10.0)
    y += (t2 + 0.0008) / math.cos(a)
    y += h3 * math.sin(b) - h3 * math.cos(b) * math.tan(a) + 0.0005
    book("book a", t3, h3, 0.126, (x - 0.002, y, z), 14.5)
    print(f"SHELF books from {y0 + 0.03:.3f} to {y + t3 / math.cos(b):.3f}, the jar stands at {y0 + 0.480:.3f}", flush=True)
    for k, (n, t) in enumerate((("book g", 0.030), ("book b", 0.022))):
        flat_book(n, t, 0.205, 0.140, holder("flat book", (W - 0.110, y1 - 0.155, z + sum((0.030, 0.022)[:k])), 90 + (4, -7)[k]))
    things.plant((W - 0.120, y1 - 0.395, z))
    jar((W - 0.155, y0 + 0.480, z))                                                  # in front, out of the books' shadow
    lathe("pen tin", [(0, 0), (0.036, 0), (0.037, 0.003), (0.037, 0.098), (0.0355, 0.099), (0.0350, 0.006), (0, 0.006)], M["bed steel"], 48, loc=(W - 0.10, y1 - 0.295, z))
    for k in range(5):
        a, r = 1.3 * k, 0.018
        tube("pen", [(W - 0.10 + r * math.cos(a), y1 - 0.295 + r * math.sin(a), z + 0.0064), (W - 0.10 + 1.7 * r * math.cos(a + 0.4), y1 - 0.295 + 1.7 * r * math.sin(a + 0.4), z + 0.135 + 0.010 * k)], 0.0038, M[("pen blue", "black plastic", "book b", "white plastic", "book c")[k]], seg=8)
