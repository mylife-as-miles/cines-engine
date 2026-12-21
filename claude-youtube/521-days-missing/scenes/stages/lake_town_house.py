"""The family house in lake_town: generic (not a copy of any real house, no number, no name). A two-storey frame
house with a side-gabled roof and a full-width front porch, on the east side of the cross street (x = -300), facing
west to the street, the land falling away behind it to the lake.

Painted lap siding with corner boards, a frieze and a water table; real window openings (pockets cut into the walls)
with casings, double-hung sashes and thin glass, dark rooms behind (curtains drawn); ONE upstairs room lit, its
sheer curtains still and glowing cold white. The porch: painted floor boards, four steps, posts, a beam, a railing,
a beadboard ceiling, a shed roof of standing-seam metal, and the porch lamp beside the door: a small lantern with
frosted panes and a cold-white bulb (never amber), the only light on the porch. Gutters, downspouts, an attic vent,
a concrete walk to the street, a blank mailbox. No people.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import setkit as sk
import lake_town_mats as mt
import lake_town_set as st

M = mt.M
H = {}      # key positions for the stage (lamp, windows, door)

XF, XB = -284.0, -274.4          # front (west) and back wall planes
Y0, Y1 = 145.5, 154.5            # south and north wall planes
DOOR_Y = 151.6
WIN_Y = 147.4                    # the ground-floor window, and the lit window above it
WIN2_Y = 151.9                   # the dark upstairs window above the door
LAMP_Y = 150.72


def _cut(ob, cutter):
    cutter.hide_render = True
    cutter.display_type = "WIRE"
    bo = ob.modifiers.new(f"cut_{cutter.name}", "BOOLEAN")
    bo.operation, bo.object, bo.solver = "DIFFERENCE", cutter, "EXACT"
    return bo


def _front_window(name, yc, zs, w, h, walls, room=False, depth=0.42):
    """A double-hung window in the front (west) wall at y = yc, sill height zs."""
    x = XF
    st.bx(f"{name}_cutter", x - 0.2, x + depth, yc - w / 2, yc + w / 2, zs, zs + h, M["trim"])
    _cut(walls, bpy.data.objects[f"{name}_cutter"])
    if room:
        # the room behind the lit window: wider and taller than the opening
        st.bx(f"{name}_roomcut", x + 0.2, x + 2.45, yc - 1.65, yc + 1.45, zs - 1.0, zs + 2.15, M["trim"])
        _cut(walls, bpy.data.objects[f"{name}_roomcut"])
    t, p = 0.1, 0.035     # casing width, casing projection
    st.bx(f"{name}_head", x - p, x + 0.005, yc - w / 2 - t, yc + w / 2 + t, zs + h, zs + h + t + 0.02, M["trim"], bevel=0.008)
    st.bx(f"{name}_cap", x - p - 0.025, x + 0.005, yc - w / 2 - t - 0.03, yc + w / 2 + t + 0.03, zs + h + t + 0.02,
          zs + h + t + 0.05, M["trim"], bevel=0.008)
    for sgn in (-1, 1):
        y_in = yc + sgn * w / 2
        y_out = y_in + sgn * t
        st.bx(f"{name}_jamb{sgn}", x - p, x + 0.005, min(y_in, y_out), max(y_in, y_out), zs - 0.03, zs + h, M["trim"], bevel=0.008)
    st.bx(f"{name}_sill", x - p - 0.05, x + 0.1, yc - w / 2 - t - 0.02, yc + w / 2 + t + 0.02, zs - 0.045, zs + 0.005, M["trim"], bevel=0.01)
    st.bx(f"{name}_apron", x - p + 0.01, x + 0.005, yc - w / 2 - 0.02, yc + w / 2 + 0.02, zs - 0.16, zs - 0.045, M["trim"], bevel=0.006)
    # sashes: lower in front, upper behind; frames and glass
    fw = 0.055
    for k, (z0, z1, dx) in enumerate(((zs + 0.01, zs + h / 2 + 0.02, 0.07), (zs + h / 2 - 0.02, zs + h - 0.01, 0.12))):
        xa, xb = x + dx, x + dx + 0.045
        st.bx(f"{name}_s{k}_t", xa, xb, yc - w / 2, yc + w / 2, z1 - fw, z1, M["trim"], bevel=0.004)
        st.bx(f"{name}_s{k}_b", xa, xb, yc - w / 2, yc + w / 2, z0, z0 + fw * (1.4 if k == 0 else 1.0), M["trim"], bevel=0.004)
        st.bx(f"{name}_s{k}_l", xa, xb, yc - w / 2, yc - w / 2 + fw, z0, z1, M["trim"], bevel=0.004)
        st.bx(f"{name}_s{k}_r", xa, xb, yc + w / 2 - fw, yc + w / 2, z0, z1, M["trim"], bevel=0.004)
        g = st.mesh_obj(f"{name}_glass{k}", [(xa + 0.02, yc - w / 2 + fw, z0 + fw), (xa + 0.02, yc + w / 2 - fw, z0 + fw),
                                            (xa + 0.02, yc + w / 2 - fw, z1 - fw), (xa + 0.02, yc - w / 2 + fw, z1 - fw)],
                        [(0, 1, 2, 3)], M["wglass"])
        g.visible_shadow = True
    H[name] = (x, yc, zs + h / 2)


def _curtains(name, uc, z_top, z_bot, w, n, m, gap=0.02, normal="x"):
    """Two hanging panels gathered into soft folds, meeting near the middle; still. uc: the window centre along the
    wall; n: the panels' plane coordinate on the wall's normal axis ("x" for the front wall, "y" for the side)."""
    def P(nn, u, z):
        return (nn, u, z) if normal == "x" else (u, nn, z)
    sgn_in = 1.0      # both walls face outward toward -x / -y, so the room is toward +
    for side in (-1, 1):
        V, F = [], []
        nu, nv = 36, 10
        u_in = uc + side * gap / 2
        u_out = uc + side * (w / 2 + 0.12)
        for j in range(nv + 1):
            z = z_top - (z_top - z_bot) * j / nv
            for i in range(nu + 1):
                t = i / nu
                u = u_in + (u_out - u_in) * t
                fold = 0.028 * math.sin(t * 7.5 * math.pi + side * 0.6) * (0.75 + 0.35 * j / nv)
                V.append(P(n + sgn_in * fold, u, z))
        for j in range(nv):
            for i in range(nu):
                a = j * (nu + 1) + i
                F.append((a, a + 1, a + nu + 2, a + nu + 1))
        st.mesh_obj(f"{name}_panel{side}", V, F, m, smooth=True)
    st.tube(f"{name}_rod", P(n - 0.03, uc - w / 2 - 0.2, z_top + 0.04), P(n - 0.03, uc + w / 2 + 0.2, z_top + 0.04), 0.012,
            M["dark_metal"], verts=8)


def build():
    H.clear()
    zg = st.flat_z(XF - 3.6, DOOR_Y)          # the yard at the foot of the steps (it falls toward the lake)
    FF = zg + 0.72
    EAVE = FF + 5.6
    H["zg"], H["FF"] = zg, FF
    # ---------------- walls (siding) on a concrete foundation
    st.bx("house_found", XF - 0.02, XB + 0.02, Y0 - 0.02, Y1 + 0.02, zg - 1.4, FF - 0.18, M["foundation"], bevel=0.015)
    walls = st.bx("house_walls", XF, XB, Y0, Y1, FF - 0.2, EAVE, M["siding_house"])
    walls.modifiers.new("wn", "WEIGHTED_NORMAL")
    # door opening
    st.bx("door_cutter", XF - 0.2, XF + 0.14, DOOR_Y - 0.5, DOOR_Y + 0.5, FF, FF + 2.1, M["trim"])
    _cut(walls, bpy.data.objects["door_cutter"])
    # windows: front ground floor (dark), front upstairs (lit) and (dark), south wall ground and upstairs (dark)
    _front_window("win_ground", WIN_Y, FF + 0.85, 0.9, 1.45, walls)
    _front_window("win_lit", WIN_Y, FF + 3.75, 0.85, 1.35, walls, room=True)
    _front_window("win_up2", WIN2_Y, FF + 3.75, 0.85, 1.35, walls)
    # dark rooms behind the dark windows: a back panel and a drawn dark curtain
    for nm, yc, zs, hgt in (("win_ground", WIN_Y, FF + 0.85, 1.45), ("win_up2", WIN2_Y, FF + 3.75, 1.35)):
        st.bx(f"{nm}_back", XF + 0.38, XF + 0.41, yc - 0.6, yc + 0.6, zs - 0.2, zs + hgt + 0.2, M["interior"])
        _curtains(f"{nm}_curt", yc, zs + hgt + 0.08, zs - 0.05, 0.9, XF + 0.3, M["curtain_dark"], gap=0.22)
    # the lit room: plain walls, a ceiling, sheer curtains drawn, a ceiling light and the glow on the back wall
    zs = FF + 3.75
    rx0, rx1 = XF + 0.2, XF + 2.4
    for nm, a in (("back", (rx1 - 0.03, rx1, WIN_Y - 1.6, WIN_Y + 1.4, zs - 0.95, zs + 2.1)),
                  ("left", (rx0, rx1, WIN_Y + 1.37, WIN_Y + 1.4, zs - 0.95, zs + 2.1)),
                  ("right", (rx0, rx1, WIN_Y - 1.6, WIN_Y - 1.57, zs - 0.95, zs + 2.1)),
                  ("ceil", (rx0, rx1, WIN_Y - 1.6, WIN_Y + 1.4, zs + 2.07, zs + 2.1)),
                  ("floor", (rx0, rx1, WIN_Y - 1.6, WIN_Y + 1.4, zs - 0.95, zs - 0.92))):
        st.bx(f"room_{nm}", *a, M["room_wall"])
    st.bx("room_glowpanel", rx1 - 0.05, rx1 - 0.035, WIN_Y - 1.1, WIN_Y + 0.9, zs - 0.4, zs + 1.6, M["room_dim"])
    _curtains("win_lit_curt", WIN_Y, zs + 1.35 + 0.1, zs - 0.12, 0.85, XF + 0.27, M["curtain"], gap=0.0)
    st.light("room_light", "AREA", (XF + 1.35, WIN_Y, zs + 1.9), 95.0, mt.ROOM, "room", rot=(0, 0, 0), size=(1.2, 1.2))
    st.light("room_fill", "AREA", (XF + 1.9, WIN_Y, zs + 0.7), 30.0, mt.ROOM, "room", rot=(0, math.radians(90), 0), size=(1.5, 1.2))
    H["lit_window"] = (XF, WIN_Y, zs + 0.675)
    # south wall: windows (dark), cut as shallow pockets with a dark back
    for nm, zz in (("swin_ground", FF + 0.85), ("swin_up", FF + 3.75)):
        xc = -279.4
        w, h = 0.9, 1.4
        st.bx(f"{nm}_cutter", xc - w / 2, xc + w / 2, Y0 - 0.2, Y0 + 0.42, zz, zz + h, M["trim"])
        _cut(walls, bpy.data.objects[f"{nm}_cutter"])
        st.bx(f"{nm}_back", xc - 0.6, xc + 0.6, Y0 + 0.38, Y0 + 0.41, zz - 0.2, zz + h + 0.2, M["interior"])
        p, t = 0.035, 0.1
        st.bx(f"{nm}_head", xc - w / 2 - t, xc + w / 2 + t, Y0 - p, Y0 + 0.005, zz + h, zz + h + t + 0.02, M["trim"], bevel=0.008)
        st.bx(f"{nm}_sill", xc - w / 2 - t - 0.02, xc + w / 2 + t + 0.02, Y0 - p - 0.05, Y0 + 0.1, zz - 0.045, zz + 0.005, M["trim"], bevel=0.01)
        for sgn in (-1, 1):
            a, b = sorted((xc + sgn * w / 2, xc + sgn * (w / 2 + t)))
            st.bx(f"{nm}_jamb{sgn}", a, b, Y0 - p, Y0 + 0.005, zz - 0.03, zz + h, M["trim"], bevel=0.008)
        st.bx(f"{nm}_rail", xc - w / 2, xc + w / 2, Y0 + 0.08, Y0 + 0.13, zz + h / 2 - 0.03, zz + h / 2 + 0.03, M["trim"], bevel=0.004)
        for sgn in (-1, 1):
            st.bx(f"{nm}_stile{sgn}", *sorted((xc + sgn * w / 2, xc + sgn * (w / 2 - 0.055))), Y0 + 0.07, Y0 + 0.14, zz, zz + h, M["trim"], bevel=0.004)
        st.mesh_obj(f"{nm}_glass", [(xc - w / 2, Y0 + 0.11, zz), (xc + w / 2, Y0 + 0.11, zz), (xc + w / 2, Y0 + 0.11, zz + h),
                                   (xc - w / 2, Y0 + 0.11, zz + h)], [(0, 1, 2, 3)], M["wglass"])
        _curtains(f"{nm}_curt", xc, zz + h + 0.08, zz - 0.05, 0.9, Y0 + 0.3, M["curtain_dark"], gap=0.3, normal="y")
    # ---------------- trim: corner boards, frieze, water table
    for (cx, cy) in ((XF, Y0), (XF, Y1), (XB, Y0), (XB, Y1)):
        sx = -1 if cx == XF else 1
        sy = -1 if cy == Y0 else 1
        st.bx(f"corner_{cx}_{cy}", *sorted((cx, cx + sx * 0.03)), *sorted((cy - sy * 0.12, cy + sy * 0.03)), FF - 0.2, EAVE - 0.02, M["trim"], bevel=0.006)
        st.bx(f"corner2_{cx}_{cy}", *sorted((cx - sx * 0.12, cx + sx * 0.03)), *sorted((cy, cy + sy * 0.03)), FF - 0.2, EAVE - 0.02, M["trim"], bevel=0.006)
    st.bx("frieze_w", XF - 0.03, XF + 0.001, Y0, Y1, EAVE - 0.24, EAVE, M["trim"], bevel=0.006)
    st.bx("frieze_e", XB - 0.001, XB + 0.03, Y0, Y1, EAVE - 0.24, EAVE, M["trim"], bevel=0.006)
    st.bx("water_s", XF, XB, Y0 - 0.035, Y0 + 0.001, FF - 0.22, FF - 0.06, M["trim"], bevel=0.006)
    st.bx("water_n", XF, XB, Y1 - 0.001, Y1 + 0.035, FF - 0.22, FF - 0.06, M["trim"], bevel=0.006)
    # ---------------- the main roof: side-gabled, ridge along y, asphalt shingles
    rise = (XB - XF) / 2 * math.tan(math.radians(35))
    st.gable_ends("house_attic", XF, XB, Y0, Y1, EAVE, rise, "y", M["siding_house"])
    st.gable("house_roof", XF, XB, Y0, Y1, EAVE, rise, ridge="y", over=0.45, m=M["shingle_y"], trim=M["trim"])
    # rake boards along the gable edges
    mid = (XF + XB) / 2
    for yy, sgn in ((Y0, -1), (Y1, 1)):
        for xa in (XF - 0.45, XB + 0.45):
            za = EAVE - 0.45 * math.tan(math.radians(35))
            st.tube(f"rake_{yy}_{xa}", (xa, yy + sgn * 0.33, za - 0.04), (mid, yy + sgn * 0.33, EAVE + rise - 0.04), 0.07, M["trim"], verts=4)
    # attic vent on the south gable
    vz = EAVE + rise * 0.45
    st.bx("vent_frame", mid - 0.32, mid + 0.32, Y0 - 0.04, Y0 + 0.001, vz - 0.3, vz + 0.3, M["trim"], bevel=0.01)
    for k in range(6):
        z = vz - 0.22 + k * 0.088
        st.bx(f"vent_slat{k}", mid - 0.25, mid + 0.25, Y0 - 0.055, Y0 - 0.02, z - 0.02, z + 0.02, M["trim_dark"], bevel=0.004)
    # gutters along both eaves, downspouts at the front corners
    zl = EAVE - 0.45 * math.tan(math.radians(35))
    for xg in (XF - 0.5, XB + 0.5):
        st.bx(f"gutter_{xg}", xg - 0.065, xg + 0.065, Y0 - 0.35, Y1 + 0.35, zl - 0.2, zl - 0.06, M["galv"], bevel=0.02)
    for yy in (Y0 + 0.12, Y1 - 0.12):
        st.bx(f"dspout_{yy}", XF - 0.11, XF - 0.04, yy - 0.04, yy + 0.04, zg + 0.05, zl - 0.15, M["galv"], bevel=0.015)
        st.bx(f"dspout_top_{yy}", XF - 0.5, XF - 0.06, yy - 0.04, yy + 0.04, zl - 0.25, zl - 0.17, M["galv"], bevel=0.015)
        st.bx(f"splash_{yy}", XF - 0.45, XF - 0.05, yy - 0.15, yy + 0.15, zg - 0.02, zg + 0.04, M["concrete"], bevel=0.02)
    st.tube("flue", (XB - 2.2, 152.0, EAVE + 0.5), (XB - 2.2, 152.0, EAVE + rise + 0.8), 0.09, M["galv"], verts=14)
    # ---------------- the front door
    st.bx("door_leaf", XF + 0.06, XF + 0.1, DOOR_Y - 0.47, DOOR_Y + 0.47, FF, FF + 2.05, M["door"], bevel=0.006)
    for k, (za, zb) in enumerate(((FF + 0.15, FF + 0.85), (FF + 0.98, FF + 1.42), (FF + 1.55, FF + 1.92))):
        for sgn in (-1, 1):
            ya, yb = sorted((DOOR_Y + sgn * 0.06, DOOR_Y + sgn * 0.37))
            st.bx(f"door_panel{k}{sgn}", XF + 0.045, XF + 0.065, ya, yb, za, zb, M["door"], bevel=0.012)
    sk.sphere("door_knob", 0.03, (XF + 0.0, DOOR_Y - 0.36, FF + 0.98), M["galv"], segs=16)
    st.bx("door_plate", XF + 0.03, XF + 0.06, DOOR_Y - 0.385, DOOR_Y - 0.335, FF + 0.9, FF + 1.12, M["galv"], bevel=0.006)
    t = 0.11
    st.bx("door_head", XF - 0.04, XF + 0.005, DOOR_Y - 0.5 - t, DOOR_Y + 0.5 + t, FF + 2.1, FF + 2.1 + t + 0.02, M["trim"], bevel=0.008)
    st.bx("door_cap", XF - 0.065, XF + 0.005, DOOR_Y - 0.5 - t - 0.03, DOOR_Y + 0.5 + t + 0.03, FF + 2.1 + t + 0.02, FF + 2.1 + t + 0.05,
          M["trim"], bevel=0.008)
    for sgn in (-1, 1):
        a, b = sorted((DOOR_Y + sgn * 0.5, DOOR_Y + sgn * (0.5 + t)))
        st.bx(f"door_jamb{sgn}", XF - 0.04, XF + 0.005, a, b, FF - 0.02, FF + 2.1, M["trim"], bevel=0.008)
    st.bx("door_threshold", XF - 0.06, XF + 0.12, DOOR_Y - 0.5, DOOR_Y + 0.5, FF - 0.03, FF + 0.012, M["galv"], bevel=0.006)
    H["door"] = (XF, DOOR_Y, FF + 1.0)
    # ---------------- the porch
    PX = XF - 2.3
    st.bx("porch_deck", PX, XF, Y0 - 0.2, Y1 + 0.2, FF - 0.09, FF - 0.03, M["porch_floor"], bevel=0.012)
    st.bx("porch_rim", PX - 0.03, PX + 0.03, Y0 - 0.22, Y1 + 0.22, FF - 0.3, FF - 0.03, M["trim"], bevel=0.008)
    st.bx("porch_skirt", PX + 0.02, XF, Y0 - 0.2, Y1 + 0.2, zg - 0.3, FF - 0.3, M["batten"], bevel=0.01)
    st.bx("doormat", XF - 0.65, XF - 0.08, DOOR_Y - 0.42, DOOR_Y + 0.42, FF - 0.03, FF - 0.012, M["black_trim"], bevel=0.006)
    # steps: four risers in front of the door, treads of boards, painted stringers
    rise_s = (FF - 0.03 - zg) / 4
    ya, yb = DOOR_Y - 1.0, DOOR_Y + 1.0
    for k in range(4):
        x1 = PX - k * 0.29
        ztop = FF - 0.03 - (k + 1) * rise_s
        st.bx(f"step{k}_riser", x1 - 0.29, x1, ya, yb, zg - 0.2, ztop - 0.03, M["trim"], bevel=0.008)
        st.bx(f"step{k}_tread", x1 - 0.32, x1 + 0.005, ya, yb, ztop - 0.035, ztop + 0.0, M["tread"], bevel=0.008)
    for sgn, yy in ((-1, ya), (1, yb)):
        V = [(PX, yy, FF - 0.03), (PX - 4 * 0.29 - 0.05, yy, zg - 0.02), (PX - 4 * 0.29 - 0.05, yy, zg - 0.2),
             (PX, yy, zg - 0.2)]
        ob = st.mesh_obj(f"stringer{sgn}", V, [(0, 1, 2, 3)], M["trim"])
        sol = ob.modifiers.new("solid", "SOLIDIFY")
        sol.thickness = 0.05
        sol.offset = -sgn
    H["steps"] = (PX - 0.6, DOOR_Y, zg + 0.4)
    # posts, beam, railing
    posts = (Y0 - 0.1, 150.2, 153.0, Y1 + 0.1)
    for k, yy in enumerate(posts):
        st.bx(f"post{k}", PX + 0.06, PX + 0.2, yy - 0.07, yy + 0.07, FF - 0.03, FF + 2.62, M["trim"], bevel=0.012)
        st.bx(f"post{k}_base", PX + 0.04, PX + 0.22, yy - 0.09, yy + 0.09, FF - 0.03, FF + 0.16, M["trim"], bevel=0.01)
        st.bx(f"post{k}_cap", PX + 0.04, PX + 0.22, yy - 0.09, yy + 0.09, FF + 2.5, FF + 2.62, M["trim"], bevel=0.01)
    st.bx("porch_beam", PX + 0.03, PX + 0.23, Y0 - 0.25, Y1 + 0.25, FF + 2.62, FF + 2.86, M["trim"], bevel=0.01)
    for k, (ya_, yb_) in enumerate(((posts[0] + 0.07, posts[1] - 0.07), (posts[2] + 0.07, posts[3] - 0.07))):
        st.bx(f"rail_top{k}", PX + 0.08, PX + 0.18, ya_, yb_, FF + 0.86, FF + 0.92, M["trim"], bevel=0.008)
        st.bx(f"rail_bot{k}", PX + 0.1, PX + 0.16, ya_, yb_, FF + 0.08, FF + 0.13, M["trim"], bevel=0.006)
        for j, yy in enumerate(np.arange(ya_ + 0.08, yb_ - 0.04, 0.13)):
            st.bx(f"baluster{k}_{j}", PX + 0.11, PX + 0.15, yy - 0.02, yy + 0.02, FF + 0.13, FF + 0.86, M["trim"], bevel=0.004)
    # the porch's side rails (south and north ends)
    for k, yy in enumerate((Y0 - 0.1, Y1 + 0.1)):
        st.bx(f"rail_side_top{k}", PX + 0.2, XF, yy - 0.05, yy + 0.05, FF + 0.86, FF + 0.92, M["trim"], bevel=0.008)
        st.bx(f"rail_side_bot{k}", PX + 0.2, XF, yy - 0.03, yy + 0.03, FF + 0.08, FF + 0.13, M["trim"], bevel=0.006)
        for j, xx in enumerate(np.arange(PX + 0.33, XF - 0.05, 0.13)):
            st.bx(f"baluster_s{k}_{j}", xx - 0.02, xx + 0.02, yy - 0.02, yy + 0.02, FF + 0.13, FF + 0.86, M["trim"], bevel=0.004)
    # ceiling and shed roof
    st.bx("porch_ceiling", PX + 0.2, XF, Y0 - 0.2, Y1 + 0.2, FF + 2.68, FF + 2.7, M["porch_floor"])
    z_wall = FF + 3.32
    z_edge = FF + 2.86
    over = 0.32
    slope = (z_wall - z_edge) / (XF - PX - 0.1)
    V = []
    for yy in (Y0 - 0.45, Y1 + 0.45):
        V += [(XF, yy, z_wall), (PX - over, yy, z_edge - over * slope), (PX - over, yy, z_edge - over * slope + 0.1),
              (XF, yy, z_wall + 0.1)]
    F = [(0, 4, 5, 1), (3, 2, 6, 7), (1, 5, 6, 2), (0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4)]
    roof = st.mesh_obj("porch_roof", V, F, M["roof_dark_y"])
    st.bevel(roof, 0.015, 2, 30)
    st.bx("porch_fascia", PX - over - 0.03, PX - over + 0.0, Y0 - 0.45, Y1 + 0.45, z_edge - over * slope - 0.17,
          z_edge - over * slope + 0.1, M["trim"], bevel=0.008)
    st.bx("porch_gutter", PX - over - 0.16, PX - over - 0.03, Y0 - 0.45, Y1 + 0.45, z_edge - over * slope - 0.15,
          z_edge - over * slope - 0.02, M["galv"], bevel=0.015)
    st.bx("porch_flash", XF - 0.06, XF + 0.001, Y0 - 0.45, Y1 + 0.45, z_wall + 0.06, z_wall + 0.2, M["trim"], bevel=0.006)
    # ---------------- the porch lamp: a small lantern on the wall beside the door, cold white
    lz = FF + 1.88
    lx = XF - 0.15
    st.bx("lamp_back", XF - 0.025, XF + 0.002, LAMP_Y - 0.06, LAMP_Y + 0.06, lz - 0.14, lz + 0.12, M["dark_metal"], bevel=0.008)
    st.bx("lamp_arm", XF - 0.09, XF - 0.02, LAMP_Y - 0.015, LAMP_Y + 0.015, lz + 0.05, lz + 0.08, M["dark_metal"], bevel=0.005)
    w = 0.075
    for k, (xa, xb, ya_, yb_) in enumerate(((lx - w, lx + w, LAMP_Y - w - 0.004, LAMP_Y - w + 0.004),
                                            (lx - w, lx + w, LAMP_Y + w - 0.004, LAMP_Y + w + 0.004),
                                            (lx - w - 0.004, lx - w + 0.004, LAMP_Y - w, LAMP_Y + w),
                                            (lx + w - 0.004, lx + w + 0.004, LAMP_Y - w, LAMP_Y + w))):
        pane = st.bx(f"lamp_pane{k}", xa, xb, ya_, yb_, lz - 0.11, lz + 0.11, M["porch_glass"])
        pane.visible_shadow = False         # frosted glass: the bulb's light passes
    for (xx, yy) in ((lx - w, LAMP_Y - w), (lx - w, LAMP_Y + w), (lx + w, LAMP_Y - w), (lx + w, LAMP_Y + w)):
        st.bx(f"lamp_rib_{xx}_{yy}", xx - 0.009, xx + 0.009, yy - 0.009, yy + 0.009, lz - 0.12, lz + 0.12, M["dark_metal"], bevel=0.003)
    st.bx("lamp_cap", lx - w - 0.025, lx + w + 0.025, LAMP_Y - w - 0.025, LAMP_Y + w + 0.025, lz + 0.11, lz + 0.15, M["dark_metal"], bevel=0.01)
    cap = st.mesh_obj("lamp_roof", [(lx - w - 0.02, LAMP_Y - w - 0.02, lz + 0.15), (lx + w + 0.02, LAMP_Y - w - 0.02, lz + 0.15),
                                    (lx + w + 0.02, LAMP_Y + w + 0.02, lz + 0.15), (lx - w - 0.02, LAMP_Y + w + 0.02, lz + 0.15),
                                    (lx, LAMP_Y, lz + 0.23)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], M["dark_metal"])
    bot = st.bx("lamp_bottom", lx - w - 0.015, lx + w + 0.015, LAMP_Y - w - 0.015, LAMP_Y + w + 0.015, lz - 0.14, lz - 0.11,
                M["dark_metal"], bevel=0.008)
    bot.visible_shadow = False              # an open frame under the panes in life; here a plate that lets light by
    bulb = sk.sphere("lamp_bulb", 0.03, (lx, LAMP_Y, lz - 0.01), M["porch_bulb"], segs=12)
    bulb.visible_shadow = False
    st.light("porch_lamp", "POINT", (lx, LAMP_Y, lz - 0.01), 110.0, mt.PORCH, "porch", size=0.035)
    st.halo("porch_halo", (lx, LAMP_Y, lz - 0.01), 0.26, M["halo_porch"])
    H["lamp"] = (lx, LAMP_Y, lz)
    # ---------------- the yard: a walk to the street, a mailbox, a gravel drive on the north side
    st.lot("walk", -294.2, PX - 4 * 0.29 - 0.05, DOOR_Y - 0.6, DOOR_Y + 0.6, M["concrete"], step=0.6, lift=0.02)
    st.lot("drive", -294.2, -276.0, 156.6, 160.2, M["gravel"], step=1.0, lift=0.02)
    mz = st.flat_z(-294.6, 154.2)
    st.bx("mailbox_post", -294.66, -294.54, 154.14, 154.26, mz - 0.4, mz + 1.02, M["dock"], bevel=0.01)
    mb = st.bx("mailbox", -294.9, -294.3, 154.08, 154.32, mz + 1.02, mz + 1.24, M["dark_metal"], bevel=0.03)
    # neighbours: dark, one dim window each, set well apart
    for k, (x0, x1, y0, y1, lit) in enumerate(((-288.0, -277.0, 172.0, 181.0, "dim"), (-289.0, -279.0, 112.0, 122.0, "dark"))):
        z = st.box_building(f"neigh{k}", x0, x1, y0, y1, 2.9, M["siding_grey"], roof="gable_y", rise=2.4, roof_m=M["shingle_y"])
        face = ("y", y0, -1) if k == 0 else ("y", y1, 1)
        st.opening(f"neigh{k}_win", face, (x0 + x1) / 2, z + 0.9, 1.1, 1.2, kind=lit)
        st.opening(f"neigh{k}_win2", ("x", x0, -1), (y0 + y1) / 2, z + 0.9, 1.1, 1.2, kind="dark")
