"""The family house in lake_town: generic (not a copy of any real house, no number, no name). A storey-and-a-half
bungalow facing south (-y): a side-gabled roof that runs down over a deep front porch, a front-gabled dormer with the one
upstairs window, brick porch piers with tapered posts, concrete steps, an attached two-car garage on the west side with
its concrete drive to the street.

Everything the cameras come near is built, not painted: lapped boards with their own tone and butt joints, laminated
shingles, bricks and mortar, floor boards, balusters, sash windows with rooms or drawn curtains behind the glass. The
porch lamp beside the shut door is a small lantern, pale gold (never the signal's orange). The upstairs window's room has
its own lights (group "room"), on only for the May night (street, window); the front room's lamps are group "front".

    x 0..10.4, y 0..8.6 the house; y -2.75..0 the porch; x -6.7..0 the garage; the drive x -6.2..-0.7 to the street
"""
import math

import bpy  # noqa: F401
import numpy as np

import setkit as sk
import lake_town_geo as g
import lake_town_mats as mt
from lake_town_geo import Buf, Frame

M = mt.M
H = {}                     # key positions: lamp, door, window

X0, X1, Y1 = 0.0, 10.4, 8.6
G = 0.10                   # the ground at the house
FF = 0.62                  # the porch floor
ZR0 = 3.62                 # roof surface over the front wall
SL = 0.76                  # main roof slope (rise / run)
YR = 4.3                   # the ridge
SP = 0.194                 # porch roof slope
YE = -3.10                 # the porch eave
PY = -2.55                 # the porch beam's line
DOOR, LAMPX = 5.20, 4.36   # the door's centre, the lamp
DX, DW, DY = 4.0, 3.2, 1.0       # dormer: centre, width, face
STEP = (4.45, 6.55)
PIERS = (0.28, 4.10, 6.90, 10.12)

FRONT = Frame((0, 0, 0), (1, 0, 0), (0, -1, 0))
EAST = Frame((X1, 0, 0), (0, 1, 0), (1, 0, 0))
WEST = Frame((X0, 0, 0), (0, 1, 0), (-1, 0, 0))


def curtains(name, fr, uc, z_top, z_bot, w, d, m, gap=0.02):
    """Two panels gathered into soft folds, meeting near the middle; still."""
    for side in (-1, 1):
        nu, nv = 44, 10
        u_in, u_out = uc + side * gap / 2, uc + side * (w / 2 + 0.12)
        V = []
        for j in range(nv + 1):
            for i in range(nu + 1):
                t = i / nu
                fold = (0.026 * math.sin(t * 8.5 * math.pi + side * 0.6) + 0.008 * math.sin(t * 21.0 + j * 0.3)) * (0.7 + 0.4 * j / nv)
                V.append(fr(u_in + (u_out - u_in) * t, d + fold, z_top - (z_top - z_bot) * j / nv))
        F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        g.obj(f"{name}_panel{side}", g.fast_mesh(f"{name}_panel{side}", V, F, m, smooth=True))


def window(name, trim, dark, fr, uc, zs, w, h, cols=3, room="dark", n=1, curtain=True, d0=0.013):
    """n double-hung sashes side by side in one casing. Trim into `trim`, the dark box behind into `dark`."""
    W = w * n + 0.09 * (n - 1)
    t, p = 0.105, d0 + 0.024
    a, b = uc - W / 2, uc + W / 2
    trim.box((a - t, 0, zs), (a, p, zs + h), 0, fr)
    trim.box((b, 0, zs), (b + t, p, zs + h), 0, fr)
    trim.box((a - t - 0.015, 0, zs + h), (b + t + 0.015, p + 0.006, zs + h + 0.135), 0, fr)
    trim.box((a - t - 0.045, 0, zs + h + 0.135), (b + t + 0.045, p + 0.045, zs + h + 0.165), 0, fr)
    trim.box((a - t - 0.04, -0.10, zs - 0.045), (b + t + 0.04, p + 0.055, zs), 0, fr)
    trim.box((a - t, 0, zs - 0.145), (b + t, p, zs - 0.045), 0, fr)
    # reveals
    trim.box((a - 0.02, -0.14, zs), (a, 0.004, zs + h), 0, fr)
    trim.box((b, -0.14, zs), (b + 0.02, 0.004, zs + h), 0, fr)
    trim.box((a, -0.14, zs + h), (b, 0.004, zs + h + 0.02), 0, fr)
    glass = Buf()
    s = 0.048
    for k in range(n):
        ua = a + k * (w + 0.09)
        ub = ua + w
        if k:
            trim.box((ua - 0.09, -0.10, zs), (ua, p - 0.004, zs + h), 0, fr)
        for q, (z0, z1, dd) in enumerate(((zs, zs + h * 0.5 + 0.02, -0.085), (zs + h * 0.5 - 0.02, zs + h, -0.045))):
            foot = 0.075 if q == 0 else s
            trim.box((ua, dd - 0.035, z0), (ub, dd, z0 + foot), 0, fr)
            trim.box((ua, dd - 0.035, z1 - s), (ub, dd, z1), 0, fr)
            trim.box((ua, dd - 0.035, z0), (ua + s, dd, z1), 0, fr)
            trim.box((ub - s, dd - 0.035, z0), (ub, dd, z1), 0, fr)
            if q == 1:
                for c in range(1, cols):
                    uu = ua + s + (w - 2 * s) * c / cols
                    trim.box((uu - 0.011, dd - 0.030, z0), (uu + 0.011, dd - 0.004, z1), 0, fr)
            gz0, gz1 = z0 + foot, z1 - s
            glass.add(fr.pts([(ua + s, dd - 0.018, gz0), (ub - s, dd - 0.018, gz0), (ub - s, dd - 0.018, gz1), (ua + s, dd - 0.018, gz1)]), [(0, 1, 2, 3)])
        if curtain:
            curtains(f"{name}_curt{k}", fr, (ua + ub) / 2, zs + h + 0.05, zs - 0.03, w, -0.22,
                     M["curtain_dark"] if room == "dark" else M["curtain"], gap={"dark": 0.16, "front": 0.05, "lit": 0.0}[room])
    glass.obj(f"{name}_glass", M["wglass"])
    if room == "front":
        dark = Buf()
        for q, f in ((a + W * 0.30, 1.0), (a + W * 0.74, 0.55)):
            p_ = fr(q, -0.50, zs + h * 0.62)
            g.light(f"{name}_lamp{f}", "POINT", tuple(p_), 9.0 * f, mt.ROOM, "front", size=0.10, falloff=1.0)
    if room != "lit":
        for A, B in (((a - 0.02, -0.62, zs - 0.05), (b + 0.02, -0.60, zs + h + 0.05)),
                     ((a - 0.04, -0.62, zs - 0.07), (a - 0.02, -0.13, zs + h + 0.07)),
                     ((b + 0.02, -0.62, zs - 0.07), (b + 0.04, -0.13, zs + h + 0.07)),
                     ((a - 0.04, -0.62, zs + h + 0.05), (b + 0.04, -0.13, zs + h + 0.07)),
                     ((a - 0.04, -0.62, zs - 0.07), (b + 0.04, -0.10, zs - 0.05))):
            dark.box(A, B, 0, fr)
    if room == "front":
        dark.obj(f"{name}_room", M["room_wall"])
    H[name] = tuple(fr(uc, 0.0, zs + h / 2))
    return a - 0.03, b + 0.03, zs - 0.06, zs + h + 0.03


def pier(bricks, core, cx, cy, half, z0, z1):
    for fr, off, proud in ((Frame((cx, cy - half, 0), (1, 0, 0), (0, -1, 0)), 0, 0.0),
                           (Frame((cx, cy + half, 0), (-1, 0, 0), (0, 1, 0)), 0, 0.0),
                           (Frame((cx + half, cy, 0), (0, 1, 0), (1, 0, 0)), 1, 0.0006),
                           (Frame((cx - half, cy, 0), (0, -1, 0), (-1, 0, 0)), 1, 0.0006)):
        e = half - (0.0012 if off else 0)
        g.brick_face(bricks, fr, -e, e, z0, z1, proud=proud, depth=0.05, offset=off)
    core.box((cx - half + 0.007, cy - half + 0.007, z0), (cx + half - 0.007, cy + half - 0.007, z1))


def roof_board(buf, o, u, s, n, wid, length, th, m=0):
    """The deck under the shingles, as a slab with thickness (its edges are the fascia line)."""
    o, u, s, n = (np.array(v, float) for v in (o, u, s, n))
    P = []
    for h in (-th, -0.002):
        for a, b in ((0, 0), (wid, 0), (wid, length), (0, length)):
            P.append(o + u * a + s * b + n * h)
    buf.add(P, g._BOX_F, m, 0.5)


def build_shell():
    trim, dark, lap_x, lap_y = Buf(1), Buf(2), Buf(3), Buf(4)
    # ---------------- the front wall under the porch: door, a triple window east, a double window west
    holes = [window("win_west", trim, dark, FRONT, 2.05, FF + 0.72, 0.74, 1.42, n=2),
             window("win_east", trim, dark, FRONT, 8.35, FF + 0.62, 0.72, 1.52, n=3, room="front")]
    dw, dh = 0.93, 2.06
    da, db = DOOR - dw / 2, DOOR + dw / 2
    holes.append((da - 0.03, db + 0.03, FF - 0.1, FF + dh + 0.03))
    g.lap_wall(lap_x, FRONT, X0, X1, FF, ZR0 - 0.12, holes)
    # door casing, threshold, leaf: a stile-and-rail door, three small lights at the top, two tall panels under a shelf
    for A, B in (((da - 0.115, 0, FF), (da, 0.040, FF + dh)), ((db, 0, FF), (db + 0.115, 0.040, FF + dh)),
                 ((da - 0.13, 0, FF + dh), (db + 0.13, 0.046, FF + dh + 0.15)), ((da - 0.165, 0, FF + dh + 0.15), (db + 0.165, 0.085, FF + dh + 0.182)),
                 ((da - 0.02, -0.12, FF), (da, 0.004, FF + dh)), ((db, -0.12, FF), (db + 0.02, 0.004, FF + dh)),
                 ((da, -0.12, FF + dh), (db, 0.004, FF + dh + 0.02))):
        trim.box(A, B, 0, FRONT)
    leaf = Buf(5)
    D = -0.055
    leaf.box((da + 0.003, D - 0.035, FF + 0.02), (db - 0.003, D - 0.014, FF + dh - 0.004), 0, FRONT, 0.4)
    st = 0.115
    for A, B in (((da + 0.003, D - 0.035, FF + 0.02), (da + st, D, FF + dh - 0.004)), ((db - st, D - 0.035, FF + 0.02), (db - 0.003, D, FF + dh - 0.004)),
                 ((da + st, D - 0.035, FF + 0.02), (db - st, D, FF + 0.24)), ((da + st, D - 0.035, FF + 1.40), (db - st, D, FF + 1.53)),
                 ((da + st, D - 0.035, FF + dh - 0.125), (db - st, D, FF + dh - 0.004)),
                 ((DOOR - 0.045, D - 0.035, FF + 0.24), (DOOR + 0.045, D, FF + 1.40)),
                 ((da + 0.06, D - 0.01, FF + 1.525), (db - 0.06, D + 0.045, FF + 1.552))):
        leaf.box(A, B, 0, FRONT)
    for k in (1, 2):
        u = da + st + (dw - 2 * st) * k / 3
        leaf.box((u - 0.014, D - 0.035, FF + 1.53), (u + 0.014, D, FF + dh - 0.125), 0, FRONT)
    leaf.obj("door_leaf", M["door"], bevel=0.005)
    q = Buf()
    q.add(FRONT.pts([(da + st, D - 0.012, FF + 1.53), (db - st, D - 0.012, FF + 1.53), (db - st, D - 0.012, FF + dh - 0.12), (da + st, D - 0.012, FF + dh - 0.12)]), [(0, 1, 2, 3)])
    q.obj("door_lights", M["glass"])
    hw = Buf()
    hw.box((db - 0.085, D, FF + 0.86), (db - 0.035, D + 0.008, FF + 1.12), 0, FRONT)
    hw.cyl(FRONT(db - 0.06, D, FF + 0.95), FRONT(db - 0.06, D + 0.055, FF + 0.95), 0.011)
    hw.cyl(FRONT(db - 0.06, D + 0.045, FF + 0.95), FRONT(db - 0.06, D + 0.085, FF + 0.95), 0.026, 0.024, n=20)
    hw.cyl(FRONT(db - 0.06, D, FF + 1.075), FRONT(db - 0.06, D + 0.016, FF + 1.075), 0.021, n=20)
    hw.obj("door_hardware", M["brass"], bevel=0.003, smooth=True)
    trim.box((da - 0.03, -0.12, FF - 0.02), (db + 0.03, 0.05, FF + 0.022), 0, FRONT)
    g.bx("doormat", DOOR - 0.40, DOOR + 0.40, -0.66, -0.12, FF, FF + 0.014, M["mat"], bevel=0.004)
    # ---------------- the side walls with their gables
    def gable(z):
        ya = max(0.0, (z - (ZR0 - 0.14)) / SL)
        return ya, Y1 - ya
    eh = [window("win_e1", trim, dark, EAST, 2.6, FF + 0.72, 0.80, 1.42, n=1), window("win_e2", trim, dark, EAST, 6.3, FF + 0.72, 0.80, 1.42, n=1),
          window("win_e3", trim, dark, EAST, 4.3, FF + 3.35, 0.70, 1.15, n=1)]
    g.lap_wall(lap_y, EAST, 0.0, Y1, FF - 0.22, ZR0 + SL * YR, eh, top=gable)
    g.lap_wall(lap_y, WEST, 0.0, Y1, G + 0.1, ZR0 + SL * YR, [], top=gable)
    # corner boards
    for x, sx in ((X1, 1), (X0, -1)):
        trim.box((x - sx * 0.12, -0.030, FF - 0.2), (x + sx * 0.030, 0.0, ZR0 - 0.1))
        trim.box((x, -0.030, FF - 0.2), (x + sx * 0.030, 0.12, ZR0 - 0.05))
    trim.box((X0, -0.045, ZR0 - 0.42), (X1, 0.0, ZR0 - 0.16))
    # the foundation
    g.bx("house_found", X0 + 0.02, X1 - 0.02, 0.05, Y1 - 0.05, -0.4, FF - 0.18, M["foundation"], bevel=0.01)
    g.bx("house_found_front", X0 + 0.02, X1 - 0.02, PY + 0.1, 0.1, -0.4, FF - 0.10, M["interior"])
    # ---------------- the roof: porch slope, main slope, back slope; the dormer
    sh, deck = Buf(6), Buf(7)
    over = 0.55
    wid = X1 - X0 + 2 * over
    c = math.hypot(1, SP)
    sP, nP = np.array((0, 1, SP)) / c, np.array((0, -SP, 1)) / c
    LP = -YE * c
    oP = (X0 - over, YE, ZR0 + YE * SP)
    g.shingle_plane(sh, oP, (1, 0, 0), sP, nP, wid, LP)
    roof_board(deck, oP, (1, 0, 0), sP, nP, wid, LP, 0.13)
    c = math.hypot(1, SL)
    sM, nM = np.array((0, 1, SL)) / c, np.array((0, -SL, 1)) / c
    LM = YR * c

    def main_clip(a, b):
        x, y = a - over, b / c
        z = ZR0 + y * SL
        return not (abs(x - DX) < DW / 2 - 0.05 and y > DY + 0.12 and z < 5.40 + 0.65 * (DW / 2 - abs(x - DX)))
    oM = (X0 - over, 0.0, ZR0)
    g.shingle_plane(sh, oM, (1, 0, 0), sM, nM, wid, LM, clip=main_clip)
    roof_board(deck, oM, (1, 0, 0), sM, nM, wid, LM, 0.13)
    sB, nB = np.array((0, -1, SL)) / c, np.array((0, SL, 1)) / c
    Lb = (Y1 + 0.45 - YR) * c
    oB = (X1 + over, Y1 + 0.45, ZR0 + SL * YR - SL * (Y1 + 0.45 - YR))
    roof_board(deck, oB, (-1, 0, 0), sB, nB, wid, Lb, 0.13)
    zridge = ZR0 + SL * YR
    x = X0 - over
    while x < X1 + over:                                      # ridge caps, overlapping
        for sgn in (-1, 1):
            n_ = np.array((0, sgn * SL, 1)) / c
            s_ = np.array((0, sgn, -SL)) / c
            o = np.array((x, YR, zridge + 0.018))
            P = [o, o + (0.27, 0, -0.006), o + np.array((0.27, 0, -0.006)) + s_ * 0.15, o + s_ * 0.15]
            P += [p - n_ * 0.012 for p in P]
            sh.add(P, [(0, 1, 2, 3), (4, 7, 6, 5), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)] if sgn < 0 else [(0, 3, 2, 1), (4, 5, 6, 7), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)])
        x += 0.205
    # barge boards on the main gable, brackets under them
    for xe, sx in ((X1 + over, 1), (X0 - over, -1)):
        for ya, yb in ((0.0, YR), (Y1 + 0.45, YR)):
            za = ZR0 if ya == 0.0 else ZR0 + SL * YR - SL * (ya - YR)
            trim.beam((xe - sx * 0.018, ya, za - 0.115), (xe - sx * 0.018, yb, zridge - 0.115), 0.036, 0.20)
        trim.beam((xe - sx * 0.018, YE, ZR0 + YE * SP - 0.105), (xe - sx * 0.018, 0.0, ZR0 - 0.105), 0.036, 0.19)
        for yb in (0.35, YR, Y1 - 0.35):
            zb = ZR0 + SL * (YR - abs(yb - YR)) - 0.30
            wallx = X1 if sx > 0 else X0
            trim.box((wallx, yb - 0.045, zb - 0.09), (wallx + sx * 0.46, yb + 0.045, zb))
            trim.box((wallx, yb - 0.045, zb - 0.52), (wallx + sx * 0.05, yb + 0.045, zb))
            trim.beam((wallx + sx * 0.04, yb, zb - 0.48), (wallx + sx * 0.40, yb, zb - 0.07), 0.08, 0.07)
    # the porch eave: fascia, soffit rafters' ends, a gutter with its brackets, a downspout
    ze = ZR0 + YE * SP
    trim.box((X0 - over, YE - 0.022, ze - 0.185), (X1 + over, YE, ze - 0.004))
    x = X0 - over + 0.2
    while x < X1 + over:
        P = [(x - 0.022, YE + 0.005, ze - 0.13), (x + 0.022, YE + 0.005, ze - 0.13), (x + 0.022, PY + 0.1, ze + (PY + 0.1 - YE) * SP - 0.13), (x - 0.022, PY + 0.1, ze + (PY + 0.1 - YE) * SP - 0.13)]
        P = [(p[0], p[1], p[2] - 0.10) for p in P] + P
        trim.add(P, g._BOX_F)
        x += 0.406
    gut = Buf(8)
    for A, B in (((X0 - over, YE - 0.135, ze - 0.150), (X1 + over, YE - 0.022, ze - 0.143)), ((X0 - over, YE - 0.135, ze - 0.150), (X1 + over, YE - 0.128, ze - 0.035)),
                 ((X0 - over, YE - 0.142, ze - 0.045), (X1 + over, YE - 0.118, ze - 0.030)), ((X0 - over, YE - 0.135, ze - 0.150), (X0 - over + 0.006, YE - 0.022, ze - 0.035)),
                 ((X1 + over - 0.006, YE - 0.135, ze - 0.150), (X1 + over, YE - 0.022, ze - 0.035))):
        gut.box(A, B)
    x = X0 - over + 0.35
    while x < X1 + over:
        gut.box((x - 0.012, YE - 0.13, ze - 0.040), (x + 0.012, YE - 0.01, ze - 0.034))
        x += 0.8
    px = PIERS[3] + 0.33
    gut.beam((px, YE - 0.075, ze - 0.14), (px, PY - 0.0, ze - 0.42), 0.075, 0.055)
    gut.beam((px, PY, ze - 0.40), (px, PY, G + 0.16), 0.075, 0.055, up=(0, 1, 0))
    gut.beam((px, PY, G + 0.20), (px + 0.05, PY - 0.34, G + 0.06), 0.075, 0.055)
    gut.obj("gutter", M["trim_x"], bevel=0.006)
    # ---------------- the dormer
    dl, dr = DX - DW / 2, DX + DW / 2
    zf = ZR0 + DY * SL                                # where its face meets the main roof
    ds, zd = 0.65, 5.42                                 # dormer slope, its roof at the side walls
    zpk = zd + ds * DW / 2
    Dfr = Frame((0, DY, 0), (1, 0, 0), (0, -1, 0))
    room = "lit"
    hol = window("win_lit", trim, dark, Dfr, DX, 4.62, 1.02, 1.18, cols=3, room=room)
    g.lap_wall(lap_x, Dfr, dl, dr, zf - 0.02, zpk, [hol],
               top=lambda z: (dl, dr) if z < zd - 0.1 else (DX - (zpk - 0.06 - z) / ds, DX + (zpk - 0.06 - z) / ds))
    for sx, xw in ((-1, dl), (1, dr)):
        fr = Frame((xw, 0, 0), (0, 1, 0), (sx, 0, 0))
        k = 0
        z = zf
        while z < zd:                                  # the cheeks: courses that run back into the main roof
            yb = min((z + 0.118 - ZR0) / SL + 0.25, YR)
            lap_y.add(fr.pts([(DY, 0.013, z), (yb, 0.013, z), (yb, 0.003, z + 0.13), (DY, 0.003, z + 0.13), (DY, 0, z), (yb, 0, z)]), [(0, 1, 2, 3), (4, 5, 1, 0), (4, 0, 3)])
            z += 0.118
            k += 1
        trim.box((xw - sx * 0.10, DY - 0.030, zf - 0.04), (xw + sx * 0.030, DY, zd + 0.02))
        trim.box((xw, DY - 0.030, zf - 0.04), (xw + sx * 0.030, DY + 0.10, zd + 0.02))
        # its roof: an eave of 0.30, a front overhang of 0.38
        c2 = math.hypot(1, ds)
        ov, fo = 0.30, 0.38
        yb = (zpk + 0.12 - ZR0) / SL + 0.1
        s2, n2 = np.array((-sx, 0, ds)) / c2, np.array((sx * ds, 0, 1)) / c2
        o2 = np.array((xw + sx * ov, DY - fo, zd - ov * ds + 0.10))
        L2 = (DW / 2 + ov) * c2
        uu = np.array((0, 1, 0))
        if sx > 0:
            g.shingle_plane(sh, o2, uu, s2, n2, yb - DY + fo, L2)
        else:
            g.shingle_plane(sh, o2 + uu * (yb - DY + fo), -uu, s2, n2, yb - DY + fo, L2)
        roof_board(deck, o2, uu, s2, n2, yb - DY + fo, L2, 0.10)
        trim.beam((xw + sx * ov, DY - fo + 0.018, zd - ov * ds + 0.10 - 0.095), (DX, DY - fo + 0.018, zpk + 0.10 - 0.095), 0.036, 0.165)
        trim.box((xw + sx * (ov - 0.02), DY - fo, zd - ov * ds - 0.06), (xw + sx * ov, yb - 1.4, zd - ov * ds + 0.09))
        for yk in (0,):
            trim.box((xw - sx * 0.09, DY - fo + 0.05, zd - 0.13), (xw - sx * 0.01, DY + 0.0, zd - 0.05))
            trim.beam((xw - sx * 0.05, DY - 0.03, zd - 0.42), (xw - sx * 0.05, DY - fo + 0.09, zd - 0.11), 0.07, 0.06)
    # the lit room behind the dormer window (its lights are trimmed off for every frame but the May night)
    rb = Buf(9)
    a, b, d0_, d1_, z0, z1 = DX - 0.80, DX + 0.80, -0.125, -2.5, 3.9, 5.90
    for A, B in (((a, d1_ - 0.03, z0), (b, d1_, z1)), ((a - 0.03, d1_, z0), (a, d0_, z1)), ((b, d1_, z0), (b + 0.03, d0_, z1)),
                 ((a, d1_, z0 - 0.03), (b, d0_, z0)), ((a, d1_, z1), (b, d0_, z1 + 0.03)),
                 ((a, d0_ - 0.02, z0), (hol[0], d0_, z1)), ((hol[1], d0_ - 0.02, z0), (b, d0_, z1)), ((hol[0], d0_ - 0.02, z0), (hol[1], d0_, 4.60)),
                 ((hol[0], d0_ - 0.02, 5.82), (hol[1], d0_, z1))):
        rb.box(A, B, 0, Dfr, 0.5)
    rb.obj("room", M["room_wall"])
    g.light("room_light", "AREA", (DX + 0.15, DY + 1.35, 5.84), 58.0, mt.ROOM, "room", size=(0.6, 0.6))
    g.light("room_lamp", "POINT", (DX - 0.55, DY + 1.7, 4.95), 18.0, mt.ROOM, "room", size=0.09)
    H["lit_window"] = (DX, DY, 5.2)
    # ---------------- the chimney
    br, co = Buf(10), Buf(11)
    cx, cy = 9.35, 5.2
    for fr, off, e, pr in ((Frame((cx, cy - 0.36, 0), (1, 0, 0), (0, -1, 0)), 0, 0.31, 0.0), (Frame((cx + 0.31, cy, 0), (0, 1, 0), (1, 0, 0)), 1, 0.359, 0.0006),
                           (Frame((cx - 0.31, cy, 0), (0, -1, 0), (-1, 0, 0)), 1, 0.359, 0.0006), (Frame((cx, cy + 0.36, 0), (-1, 0, 0), (0, 1, 0)), 0, 0.31, 0.0)):
        g.brick_face(br, fr, -e, e, 5.6, 7.78, proud=pr, depth=0.05, offset=off)
    co.box((cx - 0.303, cy - 0.353, 5.6), (cx + 0.303, cy + 0.353, 7.78))
    g.bx("chimney_cap", cx - 0.38, cx + 0.38, cy - 0.43, cy + 0.43, 7.78, 7.87, M["cap"], bevel=0.02)
    g.tube("chimney_pot", (cx, cy, 7.85), (cx, cy, 8.13), 0.11, M["foundation"], verts=20, r2=0.095)
    g.tube("vent_pipe", (7.2, 5.4, 6.0), (7.2, 5.4, 7.15), 0.045, M["galv"])
    # ---------------- the porch: piers, tapered posts, beam, ceiling, floor, rails
    for k, xc in enumerate(PIERS):
        pier(br, co, xc, PY + 0.02, 0.255, G - 0.1, FF + 0.92)
        g.bx(f"pier_cap{k}", xc - 0.305, xc + 0.305, PY - 0.285, PY + 0.325, FF + 0.92, FF + 0.985, M["cap"], bevel=0.012)
        trim.taper((xc, PY + 0.02, FF + 1.05), (xc, PY + 0.02, 2.74), 0.165, 0.118)
        trim.box((xc - 0.19, PY - 0.17, FF + 0.985), (xc + 0.19, PY + 0.21, FF + 1.055))
        trim.box((xc - 0.145, PY - 0.125, 2.70), (xc + 0.145, PY + 0.165, 2.77))
    trim.box((X0 - 0.25, PY - 0.10, 2.77), (X1 + 0.25, PY + 0.14, 2.975))
    trim.box((X0 - 0.25, PY - 0.115, 2.935), (X1 + 0.25, PY + 0.155, 2.975))
    for xs_ in (X0 + 0.0, X1 - 0.12):
        trim.box((xs_, PY + 0.14, 2.80), (xs_ + 0.12, 0.0, 2.975))
    # open gable ends of the porch attic: boarded
    for xw, sx in ((X1, 1), (X0, -1)):
        fr = Frame((xw, 0, 0), (0, 1, 0), (sx, 0, 0))
        z = 2.96
        while z < ZR0 - 0.16:
            ya = max(PY, (z + 0.12 - (ZR0 - 0.13)) / SP)
            if ya < -0.1:
                lap_y.add(fr.pts([(ya, 0.013, z), (0, 0.013, z), (0, 0.003, z + 0.13), (ya, 0.003, z + 0.13), (ya, 0, z), (0, 0, z)]), [(0, 1, 2, 3), (4, 5, 1, 0)])
            z += 0.118
    ceil = Buf(12)
    y = PY + 0.14
    while y < 0:
        ceil.box((X0, y + 0.0015, 2.966), (X1, min(0.0, y + 0.083), 2.985))
        y += 0.0845
    ceil.box((X0, PY + 0.1, 2.985), (X1, 0, 2.995))
    ceil.obj("porch_ceiling", M["ceiling"], bevel=0.002, segs=1)
    fl = Buf(13)
    x = X0 - 0.06
    while x < X1 + 0.06:
        fl.box((x + 0.0018, PY - 0.24, FF - 0.030), (x + 0.0872, -0.0, FF + fl.rs.uniform(-0.0012, 0.0012)))
        x += 0.089
    fl.obj("porch_floor", M["floor"], bevel=0.003, segs=1)
    # skirt under the floor's edge: a rim board, then lattice of vertical slats, dark behind
    for a, b in ((X0 - 0.05, STEP[0] - 0.02), (STEP[1] + 0.02, X1 + 0.05)):
        trim.box((a, PY - 0.225, FF - 0.205), (b, PY - 0.190, FF - 0.030))
        x = a + 0.02
        while x < b - 0.05:
            trim.box((x, PY - 0.205, G - 0.05), (x + 0.062, PY - 0.190, FF - 0.205))
            x += 0.105
    for a, b in ((PIERS[0] + 0.255, PIERS[1] - 0.255), (PIERS[2] + 0.255, PIERS[3] - 0.255)):
        trim.box((a, PY - 0.03, FF + 0.80), (b, PY + 0.07, FF + 0.845))
        trim.box((a, PY + 0.0, FF + 0.755), (b, PY + 0.04, FF + 0.80))
        trim.box((a, PY - 0.005, FF + 0.085), (b, PY + 0.045, FF + 0.145))
        n = int(round((b - a) / 0.118))
        for i in range(1, n):
            u = a + (b - a) * i / n
            trim.box((u - 0.018, PY + 0.002, FF + 0.145), (u + 0.018, PY + 0.038, FF + 0.755))
    for xs_ in (PIERS[0], PIERS[3]):                      # the ends
        trim.box((xs_ - 0.05, PY + 0.28, FF + 0.80), (xs_ + 0.05, 0.0, FF + 0.845))
        trim.box((xs_ - 0.025, PY + 0.28, FF + 0.085), (xs_ + 0.025, 0.0, FF + 0.145))
        for i in range(1, 19):
            y = PY + 0.28 + (-PY - 0.28) * i / 19
            trim.box((xs_ - 0.018, y - 0.018, FF + 0.145), (xs_ + 0.018, y + 0.018, FF + 0.80))
    # steps: three concrete steps between low brick cheeks
    for k in range(3):
        zt = FF - 0.035 - (k + 1) * (FF - 0.035 - G) / 4
        g.bx(f"step{k}", STEP[0], STEP[1], PY - 0.24 - (k + 1) * 0.31, PY - 0.22, G - 0.2, zt, M["walk"], bevel=0.014)
    for xc in (STEP[0] - 0.12, STEP[1] + 0.12):
        for fr, off, a, b, pr in ((Frame((xc, PY - 1.20, 0), (1, 0, 0), (0, -1, 0)), 0, -0.115, 0.115, 0.0),
                                  (Frame((xc + 0.115, 0, 0), (0, 1, 0), (1, 0, 0)), 1, PY - 1.199, PY - 0.24, 0.0006),
                                  (Frame((xc - 0.115, 0, 0), (0, -1, 0), (-1, 0, 0)), 1, -PY + 0.24, -PY + 1.199, 0.0006)):
            g.brick_face(br, fr, a, b, G - 0.1, FF - 0.12, proud=pr, depth=0.05, offset=off)
        co.box((xc - 0.108, PY - 1.193, G - 0.1), (xc + 0.108, PY - 0.24, FF - 0.12))
        g.bx(f"cheek_cap{xc:.1f}", xc - 0.15, xc + 0.15, PY - 1.235, PY - 0.235, FF - 0.12, FF - 0.06, M["cap"], bevel=0.012)
    H["steps"] = ((STEP[0] + STEP[1]) / 2, PY - 0.7, 0.4)
    br.obj("house_bricks", M["brick"], bevel=0.0035, segs=1)
    co.obj("house_mortar", M["mortar"])
    sh.obj("house_shingles", M["shingle"])
    deck.obj("house_deck", M["trim_x"], bevel=0.004)
    lap_x.obj("house_siding_x", M["lap_x"])
    lap_y.obj("house_siding_y", M["lap_y"])
    return trim, dark


def build_garage(trim, dark):
    """The attached garage: front-gabled, one wide sectional door, shut."""
    gx0, gx1, gy, ge, gs = -6.7, 0.0, 0.9, 2.78, 0.52
    mid = (gx0 + gx1) / 2
    zpk = ge + gs * (mid - gx0)
    fr = Frame((0, gy, 0), (1, 0, 0), (0, -1, 0))
    da, db, dh = -5.90, -1.00, 2.24
    lap, side = Buf(21), Buf(22)
    g.lap_wall(lap, fr, gx0, gx1, G + 0.02, zpk, [(da - 0.02, db + 0.02, -1, dh + 0.02), (mid - 0.30, mid + 0.30, zpk - 1.02, zpk - 0.46)],
               top=lambda z: (gx0, gx1) if z < ge else (gx0 + (z - ge + 0.04) / gs, gx1 - (z - ge + 0.04) / gs))
    g.lap_wall(side, Frame((gx0, 0, 0), (0, 1, 0), (-1, 0, 0)), gy, 7.4, G + 0.02, ge, [])
    lap.obj("garage_siding", M["lap_x"])
    side.obj("garage_siding_w", M["lap_y"])
    for A, B in (((da - 0.13, 0, G), (da, 0.042, dh)), ((db, 0, G), (db + 0.13, 0.042, dh)), ((da - 0.15, 0, dh), (db + 0.15, 0.050, dh + 0.18)),
                 ((da - 0.18, 0, dh + 0.18), (db + 0.18, 0.095, dh + 0.212)), ((da, -0.16, G), (da + 0.02, 0, dh)), ((db - 0.02, -0.16, G), (db, 0, dh)),
                 ((da, -0.16, dh - 0.02), (db, 0, dh)), ((gx0 - 0.03, 0, G), (gx0 + 0.12, 0.03, ge)), ((gx1 - 0.12, 0, G), (gx1, 0.03, ge))):
        trim.box(A, B, 0, fr)
    # louvred vent
    trim.box((mid - 0.36, 0, zpk - 1.08), (mid - 0.29, 0.035, zpk - 0.40), 0, fr)
    trim.box((mid + 0.29, 0, zpk - 1.08), (mid + 0.36, 0.035, zpk - 0.40), 0, fr)
    trim.box((mid - 0.36, 0, zpk - 1.08), (mid + 0.36, 0.045, zpk - 1.01), 0, fr)
    trim.box((mid - 0.36, 0, zpk - 0.47), (mid + 0.36, 0.045, zpk - 0.40), 0, fr)
    for k in range(7):
        z = zpk - 1.0 + k * 0.077
        P = [(mid - 0.29, 0.02, z), (mid + 0.29, 0.02, z), (mid + 0.29, -0.05, z + 0.06), (mid - 0.29, -0.05, z + 0.06)]
        trim.add(fr.pts(P + [(a, b, c + 0.012) for a, b, c in P]), g._BOX_F)
    dark.box((mid - 0.3, -0.10, zpk - 1.05), (mid + 0.3, -0.06, zpk - 0.42), 0, fr)
    # the sectional door: four sections, each with four long raised panels; a row of dark lights in the top section
    d = Buf(23)
    D = -0.115
    sec = (dh - G - 0.045) / 4
    pw = (db - da - 0.04) / 4
    for r in range(4):
        z0 = G + 0.03 + r * sec
        d.box((da + 0.02, D - 0.04, z0 + 0.003), (db - 0.02, D, z0 + sec - 0.003), 0, fr, 0.4 + 0.1 * (r % 2))
        for c in range(4):
            u0 = da + 0.02 + c * pw
            if r == 3:
                for A, B in (((u0 + 0.10, D, z0 + 0.09), (u0 + pw - 0.10, D + 0.012, z0 + 0.115)), ((u0 + 0.10, D, z0 + sec - 0.115), (u0 + pw - 0.10, D + 0.012, z0 + sec - 0.09)),
                             ((u0 + 0.10, D, z0 + 0.09), (u0 + 0.125, D + 0.012, z0 + sec - 0.09)), ((u0 + pw - 0.125, D, z0 + 0.09), (u0 + pw - 0.10, D + 0.012, z0 + sec - 0.09))):
                    d.box(A, B, 0, fr, 0.5)
                for q in (1, 2, 3):
                    uu = u0 + 0.125 + (pw - 0.25) * q / 4
                    d.box((uu - 0.009, D, z0 + 0.1), (uu + 0.009, D + 0.010, z0 + sec - 0.1), 0, fr, 0.5)
                gl = Buf()
                gl.box((u0 + 0.12, D, z0 + 0.11), (u0 + pw - 0.12, D + 0.003, z0 + sec - 0.11), 0, fr)
                gl.obj(f"garage_light{c}", M["glass"])
            else:
                a, b, z_a, z_b = u0 + 0.10, u0 + pw - 0.10, z0 + 0.09, z0 + sec - 0.09
                P = [(a, D, z_a), (b, D, z_a), (b, D, z_b), (a, D, z_b), (a + 0.035, D + 0.014, z_a + 0.035), (b - 0.035, D + 0.014, z_a + 0.035),
                     (b - 0.035, D + 0.014, z_b - 0.035), (a + 0.035, D + 0.014, z_b - 0.035)]
                d.add(fr.pts(P), [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 0, 0.5)
    d.box((mid - 0.07, D, G + 0.55), (mid + 0.07, D + 0.03, G + 0.58), 0, fr, 0.2)
    d.obj("garage_door", M["gdoor"], bevel=0.004)
    g.bx("garage_seal", da + 0.02, db - 0.02, gy + 0.10, gy + 0.16, G - 0.02, G + 0.032, M["black_trim"], bevel=0.006)
    # roof
    sh, deck = Buf(24), Buf(25)
    c = math.hypot(1, gs)
    ov, fo, yb = 0.38, 0.42, 7.6
    for sx, xe in ((-1, gx0), (1, gx1)):
        s2, n2 = np.array((-sx, 0, gs)) / c, np.array((sx * gs, 0, 1)) / c
        o2 = np.array((xe + sx * ov, gy - fo, ge - ov * gs + 0.13))
        L = (mid - gx0 + ov) * c
        uu = np.array((0, 1.0, 0))
        w = yb - gy + fo
        if sx > 0:
            g.shingle_plane(sh, o2, uu, s2, n2, w, L)
        else:
            g.shingle_plane(sh, o2 + uu * w, -uu, s2, n2, w, L)
        roof_board(deck, o2, uu, s2, n2, w, L, 0.12)
        trim.beam((xe + sx * ov, gy - fo - 0.018, ge - ov * gs + 0.13 - 0.105), (mid, gy - fo - 0.018, zpk + 0.13 - 0.105), 0.036, 0.19)
        trim.box((xe + sx * (ov - 0.0), gy - fo, ge - ov * gs - 0.06), (xe + sx * (ov + 0.022), yb, ge - ov * gs + 0.115))
    sh.obj("garage_shingles", M["shingle"])
    deck.obj("garage_deck", M["trim_x"], bevel=0.004)
    # a coach lamp by the garage door: off
    lb = Buf(26)
    ux, z = -0.52, 1.95
    lb.box((ux - 0.05, 0.012, z - 0.10), (ux + 0.05, 0.030, z + 0.12), 0, fr)
    lb.box((ux - 0.012, 0.03, z + 0.07), (ux + 0.012, 0.10, z + 0.095), 0, fr)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        lb.box((ux + a * 0.055 - 0.006, 0.115 + b * 0.055 - 0.006, z - 0.12), (ux + a * 0.055 + 0.006, 0.115 + b * 0.055 + 0.006, z + 0.08), 0, fr)
    lb.box((ux - 0.075, 0.04, z + 0.08), (ux + 0.075, 0.19, z + 0.10), 0, fr)
    lb.box((ux - 0.065, 0.05, z - 0.135), (ux + 0.065, 0.18, z - 0.12), 0, fr)
    lb.obj("garage_lamp", M["dark_metal"], bevel=0.003)
    gl = Buf()
    gl.box((ux - 0.05, 0.065, z - 0.118), (ux + 0.05, 0.165, z + 0.078), 0, fr)
    gl.obj("garage_lamp_glass", M["lens_off"])


def build_lamp():
    """The porch lamp: a lantern on the wall beside the door, frosted panes, a pale-gold bulb."""
    fr = FRONT
    ux, z = LAMPX, FF + 1.72
    d0 = 0.15
    b = Buf(31)
    b.box((ux - 0.055, 0.012, z - 0.13), (ux + 0.055, 0.030, z + 0.13), 0, fr)
    b.box((ux - 0.013, 0.03, z + 0.135), (ux + 0.013, d0 + 0.01, z + 0.160), 0, fr)
    b.box((ux - 0.013, 0.02, z + 0.02), (ux + 0.013, 0.045, z + 0.16), 0, fr)
    w = 0.078
    for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        b.box((ux + a * w - 0.007, d0 + c * w - 0.007, z - 0.135), (ux + a * w + 0.007, d0 + c * w + 0.007, z + 0.105), 0, fr)
    for a, c in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        b.box((ux + a * w - (0.004 if a else w), d0 + c * w - (0.004 if c else w), z + 0.035),
              (ux + a * w + (0.004 if a else w), d0 + c * w + (0.004 if c else w), z + 0.043), 0, fr)
    b.box((ux - w - 0.028, d0 - w - 0.028, z + 0.105), (ux + w + 0.028, d0 + w + 0.028, z + 0.120), 0, fr)
    P = [(ux - w - 0.02, d0 - w - 0.02, z + 0.12), (ux + w + 0.02, d0 - w - 0.02, z + 0.12), (ux + w + 0.02, d0 + w + 0.02, z + 0.12),
         (ux - w - 0.02, d0 + w + 0.02, z + 0.12), (ux, d0, z + 0.185)]
    b.add(fr.pts(P), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
    ob = b.obj("porch_lantern", M["dark_metal"], bevel=0.0025)
    ob.visible_shadow = False
    f = Buf()
    f.box((ux - w - 0.012, d0 - w - 0.012, z - 0.147), (ux + w + 0.012, d0 + w + 0.012, z - 0.135), 0, fr)
    foot = f.obj("porch_lantern_foot", M["dark_metal"], bevel=0.003)
    foot.visible_shadow = False
    p = Buf()
    p.box((ux - w + 0.004, d0 - w + 0.004, z - 0.133), (ux + w - 0.004, d0 + w - 0.004, z + 0.104), 0, fr)
    pane = p.obj("porch_lantern_glass", M["porch_glass"])
    pane.visible_shadow = False
    loc = tuple(fr(ux, d0, z - 0.01))
    g.light("porch_lamp", "POINT", loc, 96.0, mt.PORCH, "porch", size=0.028, falloff=0.85)
    g.halo("porch_halo", loc, 0.55, M["halo_porch"])
    H["lamp"] = loc


def build_furniture():
    """The porch, lived in: a hanging swing, a slatted chair with a small table, pots, a broom, a plain letter box."""
    b = Buf(41)
    # the swing, hung from the ceiling in the west bay, facing the street
    cx, cy, zs, w = 2.15, -1.55, FF + 0.44, 1.36
    for k in range(7):
        y = cy - 0.24 + k * 0.078
        b.box((cx - w / 2, y, zs + 0.012 * abs(k - 2)), (cx + w / 2, y + 0.062, zs + 0.012 * abs(k - 2) + 0.018))
    for sx in (-1, 0, 1):
        x = cx + sx * (w / 2 - 0.05)
        b.beam((x, cy - 0.26, zs - 0.03), (x, cy + 0.30, zs - 0.01), 0.04, 0.07)
        b.beam((x, cy + 0.28, zs - 0.04), (x, cy + 0.44, zs + 0.56), 0.04, 0.045, up=(0, 1, 0))
    for k in range(13):
        x = cx - w / 2 + 0.05 + (w - 0.1) * k / 12
        b.beam((x, cy + 0.275, zs + 0.05), (x, cy + 0.41, zs + 0.53), 0.045, 0.014, up=(0, 1, 0))
    b.beam((cx - w / 2, cy + 0.425, zs + 0.55), (cx + w / 2, cy + 0.425, zs + 0.55), 0.03, 0.07)
    for sx in (-1, 1):
        x = cx + sx * (w / 2)
        b.box((x - 0.04, cy - 0.28, zs + 0.245), (x + 0.04, cy + 0.34, zs + 0.268))
        b.box((x - 0.022, cy - 0.24, zs - 0.02), (x + 0.022, cy - 0.19, zs + 0.245))
        for yy in (-0.22, 0.30):
            p = np.array((x, cy + yy, zs + 0.25))
            q = np.array((x + sx * 0.05, cy + 0.04, 2.60))
            g.curve(f"swing_chain{sx}{yy}", [tuple(p), tuple(q)], 0.0055, M["galv"])
        g.curve(f"swing_chain{sx}_top", [(x + sx * 0.05, cy + 0.04, 2.60), (x + sx * 0.05, cy + 0.04, 2.98)], 0.0055, M["galv"])
    # a slatted chair in the east bay, turned a little to the steps
    a = math.radians(24)
    R = np.array(((math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))))
    base = np.array((8.05, -1.35))

    def P(x, y, z):
        p = base + R @ np.array((x, y))
        return (p[0], p[1], FF + z)
    for k in range(6):
        t = k / 5
        b.beam(P(-0.27, -0.36 + 0.50 * t, 0.38 - 0.12 * t), P(0.27, -0.36 + 0.50 * t, 0.38 - 0.12 * t), 0.082, 0.018)
    for k in range(5):
        x = -0.22 + 0.11 * k
        hh = 0.98 - 0.045 * abs(k - 2) ** 1.5
        b.beam(P(x * 0.9, 0.14, 0.20), P(x * 1.12, 0.46, hh), 0.095, 0.018, up=(0, 1, 0))
    b.beam(P(-0.27, 0.36, 0.72), P(0.27, 0.36, 0.72), 0.02, 0.07)
    for sx in (-1, 1):
        b.beam(P(sx * 0.35, -0.42, 0.55), P(sx * 0.33, 0.38, 0.55), 0.13, 0.022)
        b.beam(P(sx * 0.29, -0.36, 0.0), P(sx * 0.29, -0.36, 0.54), 0.03, 0.09, up=(0, 1, 0))
        b.beam(P(sx * 0.255, -0.40, 0.36), P(sx * 0.255, 0.52, 0.03), 0.025, 0.12)
        b.beam(P(sx * 0.31, 0.32, 0.12), P(sx * 0.31, 0.32, 0.54), 0.03, 0.07, up=(0, 1, 0))
    # a small round table beside it
    tx, ty = 8.95, -1.35
    b.cyl((tx, ty, FF + 0.47), (tx, ty, FF + 0.492), 0.25, n=36)
    for k in range(3):
        an = k * 2.094 + 0.4
        b.beam((tx + 0.06 * math.cos(an), ty + 0.06 * math.sin(an), FF + 0.47), (tx + 0.19 * math.cos(an), ty + 0.19 * math.sin(an), FF), 0.026, 0.026, up=(0.1, 0.2, 1))
    b.obj("porch_furniture", M["swing"], bevel=0.004)
    # a broom against the wall
    br = Buf(42)
    br.cyl((6.32, -0.16, FF + 0.30), (6.40, -0.035, FF + 1.42), 0.011)
    br.obj("broom_stick", M["swing"], smooth=True)
    rs = np.random.RandomState(4)
    P_ = np.stack([np.full(420, 6.32) + rs.uniform(-0.05, 0.05, 420), np.full(420, -0.165) + rs.uniform(-0.018, 0.018, 420), np.full(420, FF + 0.33)], 1)
    D_ = g._unit(np.stack([(P_[:, 0] - 6.32) * 3.2, rs.uniform(-0.12, 0.02, 420), np.full(420, -1.0)], 1))
    g.obj("broom_head", g.leaves_obj("broom_head", P_, D_, rs.uniform(0.29, 0.33, 420), M["blade_dry"], 5, droop=0.0))
    # a plain letter box beside the door (nothing on it)
    lb = Buf(43)
    lb.box((6.02, 0.012, FF + 1.02), (6.34, 0.115, FF + 1.22), 0, FRONT)
    lb.box((6.012, 0.010, FF + 1.215), (6.348, 0.128, FF + 1.235), 0, FRONT)
    lb.obj("letter_box", M["dark_metal"], bevel=0.007)
    # pots with plants: on the porch by the door, on the steps' cheeks, by the swing
    prof = [(0.0, 0.0), (0.105, 0.0), (0.112, 0.012), (0.150, 0.235), (0.162, 0.240), (0.165, 0.275), (0.148, 0.278), (0.142, 0.245), (0.0, 0.24)]
    sm = g.shrub_mesh("pot_plant", 0.23, 0.40, M["leaf_shrub"], 3, n=620, leaf=0.075, lumps=4)
    sb = g.shrub_mesh("pot_bloom", 0.21, 0.30, M["leaf_shrub"], 8, n=460, leaf=0.050, lumps=4, bloom=(M["bloom"], 30, 0.046))
    sw = g.shrub_mesh("pot_bloom_w", 0.21, 0.30, M["leaf_shrub"], 9, n=460, leaf=0.050, lumps=4, bloom=(M["bloom_white"], 30, 0.046))
    for k, (x, y, z, s, me) in enumerate(((STEP[0] - 0.12, PY - 1.02, FF - 0.06, 0.82, sb), (STEP[1] + 0.12, PY - 1.02, FF - 0.06, 0.82, sw),
                                          (6.35, -0.62, FF, 1.10, sm), (3.62, -0.42, FF, 0.95, sb), (9.55, -0.55, FF, 1.25, sm))):
        ob = g.lathe(f"pot{k}", prof, (x, y, z), M["pot"], n=40)
        ob.scale = (s, s, s)
        g.instance(f"pot_plant{k}", me, (x, y, z + 0.235 * s), rot_z=k * 1.3, scale=s)


def build():
    H.clear()
    with g.into("house"):
        trim, dark = build_shell()
        build_garage(trim, dark)
        trim.obj("house_trim", M["trim"], bevel=0.0045)
        dark.obj("house_dark", M["interior"])
        build_lamp()
        build_furniture()
