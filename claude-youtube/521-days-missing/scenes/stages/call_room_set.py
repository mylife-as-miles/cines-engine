"""The set for the call room (see call_room.py): a generic government meeting room at night.

World axes: the agents sit on the +Y side of a long table that runs along X; the window wall is +Y (behind them), the
plain wall is -X (left of the wide frame), the corridor door is in the -Y wall (behind the wide camera).

  shell      teal painted walls, a cream mineral-fibre ceiling with its grid and dark lay-in lights, navy carpet, base
             boards, a long window band in four bays with a sill and a perimeter convector under it
  blinds     2 in slats, their room edge lower, cords, head and bottom rails: real geometry, so the street's light comes
             through them in stripes
  table      a long cherry-veneered top on two slab legs, a flush cable box
  chairs     armless oxblood leather meeting chairs on five-star bases; the seated agent's own is set to the seat he was draped on
  laptop     plain and unmarked, its base where the seated agent's hands are (cast furniture), its lid leaning back
  speaker    a round conference speakerphone with a perforated top, a touch disc and one small lamp
  lamp       one long brass pendant over the table, the light left on: the only lamp that is lit
  dressing   three paper cups, a yellow pad, a blue folder (all blank), cables, a low cabinet

No text, mark, flag or badge on anything, and no pen or blade. Primitives follow tim_desk_set.py and courtroom_set.py.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import setkit as sk  # noqa: E402
import call_room_mats as mt  # noqa: E402

M = {}
LIGHTS = {}

R = dict(x0=-3.3, x1=3.7, y0=-3.5, y1=2.4, h=2.95)            # the room's inner faces
WALL_T = 0.24
WIN = dict(x0=-2.62, x1=3.18, z0=0.86, z1=2.34, bays=4, post=0.07)
SLAT, PITCH, TILT = 0.050, 0.044, 41.0                         # blinds: slat width, pitch, degrees (room edge lower)
TOP = 0.67                                                     # the table: the height agent_a was draped at
TAB = dict(x0=-2.10, x1=2.30, y0=-1.42, y1=-0.22, t=0.036, r=0.05)
SEAT_A = 0.38                                                  # agent_a's own seat
LAP = dict(x=0.046, y=-0.63, w=0.32, d=0.22, h=0.018, lid=0.212, lean=19.0)   # the base is where the cast's own was
FACE = (0.292, 0.183)                                          # the laptop's face, 16:10
SPK = (1.02, -0.86)                                            # the speakerphone's centre on the table
SPK_TURN = 0.0
LAMP_AZ, LAMP_R, LAMP_SIZE = -58.0, 0.0474, 0.0020             # its lamp: where on the ring (degrees), radius, lens radius
SPK_RIM = (0.1155, 0.0345)                                     # the top surface's edge: radius, height over the table
AMBER = (1.0, 0.30, 0.03)
NIGHT = (0.30, 0.52, 1.0)                                      # the city night through the blinds: blue
STREET = (0.36, 0.58, 1.0)
WARM = (1.0, 0.76, 0.50)                                       # the light over the table and the corridor: 3000 K
GOLD = (1.0, 0.74, 0.44)                                       # what a lit lamp looks like
PEND = dict(x0=0.55, x1=1.50, y=-0.74, z=1.65, w=0.085, h=0.060)   # the light over the table: one long lamp, hung low
COLD = NIGHT


# ---------------------------------------------------------------- primitives
def link_bm(name, bm, m, smooth=None):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if m is not None:
        ob.data.materials.append(m)
    if smooth is not None:
        for p in me.polygons:
            p.use_smooth = True
        es = ob.modifiers.new("split", "EDGE_SPLIT")
        es.split_angle = math.radians(smooth)
    return ob


def box(name, size, loc, m, bevel=0.0, rot=(0, 0, 0), seg=3, parent=None):
    ob = sk.box(name, size, loc, m, bevel=bevel, rot=rot)
    if bevel:
        ob.modifiers["bevel"].segments = seg
        ob.modifiers["bevel"].limit_method = "ANGLE"
    if parent is not None:
        ob.parent = parent
    return ob


def span(name, x, y, z, m, bevel=0.0, parent=None, seg=3):
    return box(name, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2), m,
               bevel=bevel, parent=parent, seg=seg)


def cyl(name, r, depth, loc, m, rot=(0, 0, 0), verts=32, r2=None, bevel=0.0, parent=None):
    ob = sk.cyl(name, r, depth, loc, m, rot=rot, verts=verts, r2=r2)
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = bevel, 3, "ANGLE"
        ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    if parent is not None:
        ob.parent = parent
    return ob


def lathe(name, profile, loc, m, segs=64, smooth=40.0, parent=None):
    """Spin an open or closed (r, z) profile about Z."""
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0.0, z)) for r, z in profile]
    es = [bm.edges.new((a, b)) for a, b in zip(vs, vs[1:])]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), steps=segs, angle=2 * math.pi)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = link_bm(name, bm, m, smooth)
    ob.location = loc
    if parent is not None:
        ob.parent = parent
    return ob


def tube(name, pts, r, m, res=5, parent=None, extrude=0.0, handles="AUTO"):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.extrude = "3D", r, res, extrude
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for p, co in zip(sp.bezier_points, pts):
        p.co = co
        p.handle_left_type = p.handle_right_type = handles
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(m)
    if parent is not None:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), turn=0.0):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location, e.rotation_euler = loc, (0, 0, math.radians(turn))
    return e


def area(name, loc, size, energy, colour, spread=180, aim=None):
    li = sk.area_light(name, loc, size, energy, colour, spread_deg=spread)
    if aim is not None:
        li.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    li.visible_camera = False
    LIGHTS[name] = li
    return li


def spot(name, loc, aim, energy, colour, size_deg, blend, radius):
    li = bpy.data.lights.new(name, "SPOT")
    li.energy, li.color = energy, colour
    li.spot_size, li.spot_blend = math.radians(size_deg), blend
    li.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    LIGHTS[name] = ob
    return ob


def materials():
    M.clear()
    M.update(
        wall=mt.plaster("wall paint", (0.030, 0.148, 0.190), rough=(0.66, 0.84), grime=0.25, bump=0.10, rgb2=(0.046, 0.190, 0.210)),
        ceiling=mt.ceiling_tile("ceiling tile", (0.42, 0.37, 0.30)),
        grid=mt.satin("ceiling grid", (0.40, 0.35, 0.27), rough=(0.45, 0.6)),
        dead=mt.satin("dead light lens", (0.30, 0.29, 0.24), rough=(0.35, 0.5)),
        carpet=mt.carpet("carpet tile", (0.022, 0.045, 0.115)),
        base=mt.satin("rubber base", (0.014, 0.026, 0.040), rough=(0.5, 0.65)),
        frame=mt.satin("window frame", (0.095, 0.058, 0.030), rough=(0.36, 0.5), metal=0.5),
        sill=mt.satin("window sill", (0.36, 0.29, 0.21), rough=(0.38, 0.55), grime=0.3),
        heater=mt.satin("convector", (0.060, 0.130, 0.145), rough=(0.45, 0.6), grime=0.4),
        slat=mt.slat("blind slat", (0.60, 0.53, 0.42)),
        cord=mt.matte("blind cord", (0.42, 0.36, 0.27)),
        top=mt.table_veneer("table top", light=(0.260, 0.105, 0.045), dark=(0.085, 0.028, 0.013), y0=TAB["y0"], edges=(TAB["y0"], TAB["y1"])),
        edge=mt.panel_veneer("table edge", axis="X", light=(0.200, 0.078, 0.034), dark=(0.070, 0.024, 0.012)),
        leg=mt.panel_veneer("table leg", axis="Z", light=(0.150, 0.060, 0.028), dark=(0.055, 0.020, 0.010)),
        cab=mt.panel_veneer("cabinet front", axis="X", light=(0.200, 0.085, 0.038), dark=(0.070, 0.026, 0.013)),
        cloth=mt.leather("chair leather", (0.155, 0.014, 0.022)),
        shell=mt.moulded("chair shell", (0.026, 0.016, 0.014), rough=(0.42, 0.55)),
        steel=mt.satin("chair steel", (0.230, 0.165, 0.095), rough=(0.26, 0.4), metal=0.9),
        rubber=mt.matte("rubber", (0.012, 0.012, 0.013), 0.75),
        box=mt.satin("cable box", (0.190, 0.140, 0.085), rough=(0.32, 0.45), metal=0.7),
        cable=mt.moulded("cable", (0.012, 0.012, 0.013), rough=(0.42, 0.5)),
        lap=mt.satin("laptop shell", (0.042, 0.062, 0.105), rough=(0.36, 0.48), metal=0.55),
        deck=mt.satin("laptop deck", (0.034, 0.048, 0.078), rough=(0.40, 0.52), metal=0.35),
        key=mt.moulded("laptop key", (0.013, 0.013, 0.015), rough=(0.45, 0.58)),
        bezel=mt.black_glass("laptop bezel", rough=(0.22, 0.36)),
        face=mt.screen("laptop face", AMBER, 4.2, *FACE, edge=0.10),
        spk=mt.moulded("speaker body", (0.013, 0.026, 0.042), rough=(0.36, 0.5)),
        grille=mt.satin("speaker grille", (0.050, 0.092, 0.125), rough=(0.30, 0.42), metal=0.75),
        under=mt.matte("speaker cloth", (0.004, 0.004, 0.005), 0.95),
        disc=mt.black_glass("speaker disc"),
        button=mt.moulded("speaker button", (0.022, 0.036, 0.052), rough=(0.38, 0.5)),
        lens=mt.lens("speaker lamp", AMBER, 9.0),
        cup=mt.paper("paper cup", (0.56, 0.49, 0.38)),
        lid=mt.moulded("cup lid", (0.020, 0.062, 0.050), rough=(0.4, 0.5)),
        sleeve=mt.paper("cup sleeve", (0.050, 0.220, 0.160)),
        pad=mt.paper("pad", (0.72, 0.60, 0.20)),
        folder=mt.moulded("folder", (0.030, 0.105, 0.360), rough=(0.5, 0.62), grain=700.0, bump=0.16),
        plate=mt.satin("wall plate", (0.42, 0.36, 0.26), rough=(0.4, 0.5)),
        door=mt.panel_veneer("door leaf", axis="Z", light=(0.230, 0.100, 0.045), dark=(0.080, 0.030, 0.015)),
        brass=mt.satin("pendant brass", (0.460, 0.300, 0.125), rough=(0.24, 0.38), metal=1.0),
        opal=mt.glow("pendant opal", GOLD, 6.0),
        night=mt.night("the night outside", (0.13, 0.30, 0.95), 1.5, 0.55, 0.0, 8.0),
        roofs=mt.glow("roofs opposite", (0.09, 0.16, 0.42), 0.95),
        hall=mt.glow("corridor glass", (1.0, 0.78, 0.52), 1.3),
    )
    return M


# ---------------------------------------------------------------- the shell
def shell():
    x0, x1, y0, y1, h = R["x0"], R["x1"], R["y0"], R["y1"], R["h"]
    t = WALL_T
    span("floor", (x0 - t, x1 + t), (y0 - t, y1 + t), (-0.10, 0.0), M["carpet"])
    span("ceiling", (x0 - t, x1 + t), (y0 - t, y1 + t), (h, h + 0.12), M["ceiling"])
    span("wall_left", (x0 - t, x0), (y0 - t, y1 + t), (0, h), M["wall"])
    span("wall_right", (x1, x1 + t), (y0 - t, y1 + t), (0, h), M["wall"])
    # the window wall round its opening
    wx0, wx1, z0, z1 = WIN["x0"], WIN["x1"], WIN["z0"], WIN["z1"]
    span("wall_win_low", (x0 - t, x1 + t), (y1, y1 + t), (0, z0), M["wall"])
    span("wall_win_high", (x0 - t, x1 + t), (y1, y1 + t), (z1, h), M["wall"])
    span("wall_win_l", (x0 - t, wx0), (y1, y1 + t), (z0, z1), M["wall"])
    span("wall_win_r", (wx1, x1 + t), (y1, y1 + t), (z0, z1), M["wall"])
    # the door wall
    dx0, dx1, dz = -1.42, -0.50, 2.12
    span("wall_door_l", (x0 - t, dx0), (y0 - t, y0), (0, h), M["wall"])
    span("wall_door_r", (dx1, x1 + t), (y0 - t, y0), (0, h), M["wall"])
    span("wall_door_h", (dx0, dx1), (y0 - t, y0), (dz, h), M["wall"])
    door(dx0, dx1, dz, y0)
    for n, a, b in (("l", (x0, x0 + 0.012), (y0, y1)), ("r", (x1 - 0.012, x1), (y0, y1)),
                    ("w", (x0, x1), (y1 - 0.012, y1)), ("d0", (x0, dx0 - 0.05), (y0, y0 + 0.012)),
                    ("d1", (dx1 + 0.05, x1), (y0, y0 + 0.012))):
        span(f"base_{n}", a, b, (0, 0.10), M["base"], bevel=0.003)
    # ceiling grid (0.6 m) and four dark lay-in lights
    bm = bmesh.new()
    nx, ny = int((x1 - x0) / 0.6) + 2, int((y1 - y0) / 0.6) + 2
    gx = [x0 + 0.05 + 0.6 * i for i in range(nx) if x0 + 0.05 + 0.6 * i < x1]
    gy = [y0 + 0.25 + 0.6 * i for i in range(ny) if y0 + 0.25 + 0.6 * i < y1]
    for x in gx:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, (y0 + y1) / 2, h - 0.004)) @ Matrix.Diagonal((0.024, y1 - y0, 0.010, 1)))
    for y in gy:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((x0 + x1) / 2, y, h - 0.004)) @ Matrix.Diagonal((x1 - x0, 0.024, 0.010, 1)))
    link_bm("ceiling_grid", bm, M["grid"])
    for k, (i, j) in enumerate(((2, 3), (7, 3), (2, 7), (7, 7))):
        if i + 1 < len(gx) and j + 1 < len(gy):
            span(f"dead_light{k}", (gx[i] + 0.02, gx[i] + 0.58), (gy[j] + 0.02, gy[j] + 0.58), (h - 0.012, h - 0.003), M["dead"], bevel=0.002)


def door(x0, x1, z1, y):
    """The corridor door: a flush leaf with one narrow glazed panel, the corridor's warm light behind it."""
    f = 0.05
    span("door_frame_l", (x0 - 0.01, x0 + f), (y - 0.14, y + 0.018), (0, z1 + 0.01), M["frame"], bevel=0.003)
    span("door_frame_r", (x1 - f, x1 + 0.01), (y - 0.14, y + 0.018), (0, z1 + 0.01), M["frame"], bevel=0.003)
    span("door_frame_h", (x0 - 0.01, x1 + 0.01), (y - 0.14, y + 0.018), (z1 - f, z1 + 0.01), M["frame"], bevel=0.003)
    a, b, yy = x0 + f + 0.003, x1 - f - 0.003, (y - 0.062, y - 0.018)
    vx, vz = (b - 0.21, b - 0.10), (0.95, 1.92)                # the glazed panel, by the handle
    span("door_leaf_a", (a, vx[0]), yy, (0.008, z1 - f - 0.004), M["door"], bevel=0.002)
    span("door_leaf_b", (vx[1], b), yy, (0.008, z1 - f - 0.004), M["door"], bevel=0.002)
    span("door_leaf_c", vx, yy, (0.008, vz[0]), M["door"], bevel=0.001)
    span("door_leaf_d", vx, yy, (vz[1], z1 - f - 0.004), M["door"], bevel=0.001)
    for n, xx, zz in (("l", (vx[0] - 0.008, vx[0] + 0.008), (vz[0] - 0.01, vz[1] + 0.01)), ("r", (vx[1] - 0.008, vx[1] + 0.008), (vz[0] - 0.01, vz[1] + 0.01)),
                      ("b", vx, (vz[0] - 0.01, vz[0] + 0.006)), ("t", vx, (vz[1] - 0.006, vz[1] + 0.01))):
        span(f"door_bead_{n}", xx, (y - 0.02, y - 0.012), zz, M["frame"], bevel=0.001)
    span("door_glass", vx, (y - 0.045, y - 0.040), vz, M["hall"])
    span("door_back", (x0 - 0.1, x1 + 0.1), (y - WALL_T - 0.02, y - WALL_T), (0, z1 + 0.1), M["wall"])
    cyl("door_rose", 0.026, 0.008, (b - 0.055, y - 0.014, 1.02), M["steel"], rot=(math.pi / 2, 0, 0), bevel=0.002)
    tube("door_lever", [(b - 0.055, y - 0.012, 1.02), (b - 0.055, y + 0.036, 1.02), (b - 0.075, y + 0.044, 1.02), (b - 0.175, y + 0.044, 1.02)],
         0.0085, M["steel"], handles="VECTOR")


def window():
    """The band of four bays: frame, sill, the blinds in front of the glass line, the convector below."""
    x0, x1, z0, z1, n, p = WIN["x0"], WIN["x1"], WIN["z0"], WIN["z1"], WIN["bays"], WIN["post"]
    y = R["y1"]
    span("win_frame_b", (x0, x1), (y + 0.12, y + 0.18), (z0, z0 + 0.05), M["frame"], bevel=0.003)
    span("win_frame_t", (x0, x1), (y + 0.12, y + 0.18), (z1 - 0.05, z1), M["frame"], bevel=0.003)
    w = (x1 - x0 - p * (n - 1)) / n
    bays = []
    for i in range(n + 1):
        xa = x0 + i * (w + p) - p
        a, b = (x0, x0 + 0.05) if i == 0 else ((x1 - 0.05, x1) if i == n else (xa, xa + p))
        span(f"win_post{i}", (a, b), (y + 0.02 if 0 < i < n else y + 0.12, y + 0.18), (z0, z1), M["frame"], bevel=0.003)
        if i < n:
            bays.append((x0 + i * (w + p), x0 + i * (w + p) + w))
    span("win_sill", (x0 - 0.04, x1 + 0.04), (y - 0.055, y + 0.12), (z0 - 0.03, z0), M["sill"], bevel=0.006)
    for i, (a, b) in enumerate(bays):
        blind(f"blind{i}", a + 0.008, b - 0.008, z0 + 0.012, z1, y + 0.055, TILT + (0.0, 1.5, -1.0, 0.7)[i % 4], seed=i)
    # the convector: a long low casing with a slotted top
    cx0, cx1, cy0 = x0 + 0.05, x1 - 0.05, y - 0.19
    span("heater", (cx0, cx1), (cy0, y - 0.002), (0.10, 0.60), M["heater"], bevel=0.006)
    span("heater_plinth", (cx0 + 0.02, cx1 - 0.02), (cy0 + 0.03, y - 0.002), (0.0, 0.10), M["base"])
    bm = bmesh.new()
    k = int((cx1 - cx0 - 0.1) / 0.016)
    for i in range(k):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx0 + 0.05 + i * 0.016, y - 0.095, 0.6005)) @ Matrix.Diagonal((0.008, 0.12, 0.003, 1)))
    link_bm("heater_slots", bm, M["rubber"])
    for i in range(1, 4):
        xx = cx0 + (cx1 - cx0) * i / 4
        span(f"heater_joint{i}", (xx - 0.0012, xx + 0.0012), (cy0 - 0.0006, cy0 + 0.004), (0.11, 0.595), M["rubber"])


def blind(p, x0, x1, z0, z1, y, tilt, seed=0):
    """One bay's venetian blind, its slats' centre line at `y` (slats crowned, each a hair off true)."""
    rng = random.Random(90 + seed)
    w, cx = x1 - x0, (x0 + x1) / 2
    box(f"{p}_head", (w, 0.055, 0.045), (cx, y, z1 - 0.0235), M["slat"], bevel=0.003)
    top = z1 - 0.075
    n = int((top - z0 - 0.02) / PITCH) + 1
    bm = bmesh.new()
    segs = 5
    for i in range(n):
        z = top - i * PITCH + rng.uniform(-0.0008, 0.0008)
        a = math.radians(tilt + rng.uniform(-1.6, 1.6))
        sag = rng.uniform(-0.0012, 0.0012)
        rows = []
        for xx, dz in ((x0, 0.0), (cx, sag), (x1, 0.0)):
            up, dn = [], []
            for s in range(segs + 1):
                u = s / segs - 0.5                              # -0.5: the room edge
                c = 0.0035 * (1 - (2 * u) ** 2)                 # the crown
                for lst, th in ((up, 0.0004), (dn, -0.0004)):
                    lx, lz = u * SLAT, c + th
                    lst.append(bm.verts.new((xx, y + lx * math.cos(a) - lz * math.sin(a), z + dz + lx * math.sin(a) + lz * math.cos(a))))
            rows.append(up + dn[::-1])
        for r0, r1 in zip(rows, rows[1:]):
            m = len(r0)
            for j in range(m):
                bm.faces.new((r0[j], r0[(j + 1) % m], r1[(j + 1) % m], r1[j]))
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    link_bm(f"{p}_slats", bm, M["slat"], smooth=50.0)
    zb = top - n * PITCH + 0.012
    box(f"{p}_rail", (w, 0.05, 0.022), (cx, y, zb), M["slat"], bevel=0.004)
    for k, xx in enumerate((x0 + 0.16, cx, x1 - 0.16)):
        for s in (-1, 1):
            cyl(f"{p}_ladder{k}{s}", 0.0011, top - zb + 0.03, (xx, y + s * 0.0245 * math.cos(math.radians(tilt)), (top + zb) / 2 + s * 0.012), M["cord"], verts=6)
    cyl(f"{p}_wand", 0.004, 0.72, (x0 + 0.06, y - 0.040, z1 - 0.05 - 0.36), M["slat"], verts=10)
    for s in (-1, 1):
        cyl(f"{p}_pull{s}", 0.0011, 0.95 + 0.03 * s, (x1 - 0.07 + s * 0.004, y - 0.038, z1 - 0.05 - 0.475), M["cord"], verts=6)
    cyl(f"{p}_tassel", 0.006, 0.035, (x1 - 0.07, y - 0.038, z1 - 1.045), M["slat"], verts=14, r2=0.004, bevel=0.0015)


def outside():
    """The night: a lit haze low over the street, one long roof line opposite, a little darker. Emission only."""
    me = bpy.data.meshes.new("night")
    y = 24.0
    me.from_pydata([(-40, y, -6), (40, y, -6), (40, y, 22), (-40, y, 22)], [], [(0, 3, 2, 1)])
    ob = bpy.data.objects.new("night", me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(M["night"])
    bl = [box("block", (90.0, 1.0, 6.0), (0.0, 22.0, -1.2), M["roofs"])]
    return [ob] + bl


# ---------------------------------------------------------------- furniture
def rounded_slab(name, x0, x1, y0, y1, z0, z1, r, mats, seg=8):
    """A slab with rounded plan corners: material 0 on top and below, 1 round the edge."""
    bm = bmesh.new()
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    lo = [bm.verts.new((x, y, z0)) for x, y in pts]
    hi = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(hi)
    bm.faces.new(lo[::-1])
    k = len(pts)
    for i in range(k):
        f = bm.faces.new((lo[i], lo[(i + 1) % k], hi[(i + 1) % k], hi[i]))
        f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = link_bm(name, bm, None)
    for m in mats:
        ob.data.materials.append(m)
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.0035, 3, "ANGLE", math.radians(40)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def table():
    t = TAB
    rounded_slab("table_top", t["x0"], t["x1"], t["y0"], t["y1"], TOP - t["t"], TOP, t["r"], (M["top"], M["edge"]))
    ym = (t["y0"] + t["y1"]) / 2
    for k, x in enumerate((t["x0"] + 0.62, t["x1"] - 0.62)):
        span(f"table_leg{k}", (x - 0.035, x + 0.035), (ym - 0.36, ym + 0.36), (0.02, TOP - t["t"]), M["leg"], bevel=0.004)
        span(f"table_foot{k}", (x - 0.055, x + 0.055), (ym - 0.42, ym + 0.42), (0.0, 0.035), M["steel"], bevel=0.005)
    span("table_beam", (t["x0"] + 0.62, t["x1"] - 0.62), (ym - 0.03, ym + 0.03), (TOP - 0.17, TOP - t["t"]), M["leg"], bevel=0.003)
    # the flush cable box: a frame, two lids with a finger gap between
    bx, by = 0.52, -0.84
    span("box_frame", (bx - 0.15, bx + 0.15), (by - 0.062, by + 0.062), (TOP - 0.004, TOP + 0.0014), M["box"], bevel=0.0012)
    for s in (-1, 1):
        span(f"box_lid{s}", (bx - 0.142, bx + 0.142), (by + (0.004 if s > 0 else -0.056), by + (0.056 if s > 0 else -0.004)),
             (TOP, TOP + 0.0024), M["box"], bevel=0.0008)
    span("box_gap", (bx - 0.142, bx + 0.142), (by - 0.0035, by + 0.0035), (TOP + 0.0010, TOP + 0.0017), M["rubber"])


def _back_cage(hw, z0, z1, lean, wrap, t):
    """The backrest: a pillow over a coarse cage (subdivided), wrapped a little round the sitter, leaning back."""
    bm = bmesh.new()
    U, V = 5, 5
    front, back = [], []
    for j in range(V + 1):
        v = j / V
        z = z0 + (z1 - z0) * v
        half = hw * (1.0 - 0.10 * max(0.0, v - 0.55) / 0.45 - 0.06 * max(0.0, 0.25 - v) / 0.25)
        rf, rb = [], []
        for i in range(U + 1):
            u = 2 * i / U - 1
            y = math.tan(math.radians(lean)) * (z - z0) - wrap * u * u + 0.018 * math.sin(math.pi * min(1.0, v * 1.6)) * -1.0
            rim = max(abs(u), abs(2 * v - 1))
            th = t * (1.0 if rim < 0.9 else 0.62)
            rf.append(bm.verts.new((u * half, y - th / 2, z)))
            rb.append(bm.verts.new((u * half, y + th / 2, z)))
        front.append(rf)
        back.append(rb)
    for j in range(V):
        for i in range(U):
            bm.faces.new((front[j][i], front[j][i + 1], front[j + 1][i + 1], front[j + 1][i]))
            bm.faces.new((back[j][i + 1], back[j][i], back[j + 1][i], back[j + 1][i + 1]))
    for i in range(U):
        bm.faces.new((back[0][i], back[0][i + 1], front[0][i + 1], front[0][i]))
        bm.faces.new((front[V][i], front[V][i + 1], back[V][i + 1], back[V][i]))
    for j in range(V):
        bm.faces.new((front[j][0], front[j + 1][0], back[j + 1][0], back[j][0]))
        bm.faces.new((front[j + 1][U], front[j][U], back[j][U], back[j + 1][U]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def chair(name, seat_z, star=0.0, back_y=0.262):
    """An armless meeting chair; the sitter faces -Y, the seat's flat top at `seat_z`, its middle at the origin of the
    returned empty (x 0, y 0.015 as in the cast's file)."""
    e = empty(name)
    s = box(f"{name}_seat", (0.485, 0.47, 0.072), (0, 0.012, seat_z - 0.036), M["cloth"], bevel=0.024, seg=5, parent=e)
    s.modifiers["bevel"].limit_method = "NONE"
    box(f"{name}_pan", (0.44, 0.42, 0.022), (0, 0.015, seat_z - 0.080), M["shell"], bevel=0.009, parent=e)
    b = link_bm(f"{name}_back", _back_cage(0.232, 0.0, 0.43, 9.0, 0.040, 0.062), M["cloth"])
    b.location, b.parent = (0, back_y, seat_z + 0.135), e
    ss = b.modifiers.new("ss", "SUBSURF")
    ss.levels = ss.render_levels = 3
    for p in b.data.polygons:
        p.use_smooth = True
    # the piping round the back's edge is what catches the window: a thin welt set just behind the front face
    bar = [(0, 0.06, seat_z - 0.098), (0, 0.23, seat_z - 0.094), (0, 0.315, seat_z - 0.03), (0, 0.330, seat_z + 0.10), (0, 0.345, seat_z + 0.27)]
    t = tube(f"{name}_bar", bar, 0.004, M["steel"], parent=e, extrude=0.030)
    t.data.twist_mode = "Z_UP"
    box(f"{name}_mech", (0.16, 0.20, 0.045), (0, 0.03, seat_z - 0.112), M["shell"], bevel=0.010, parent=e)
    cyl(f"{name}_lift", 0.0145, seat_z - 0.21, (0, 0.015, 0.10 + (seat_z - 0.21) / 2), M["steel"], parent=e)
    cyl(f"{name}_sleeve", 0.026, max(0.05, seat_z - 0.275), (0, 0.015, 0.08 + max(0.05, seat_z - 0.275) / 2), M["shell"], bevel=0.003, parent=e)
    cyl(f"{name}_hub", 0.042, 0.055, (0, 0.015, 0.095), M["shell"], bevel=0.008, parent=e)
    for k in range(5):
        a = math.radians(star + 72 * k)
        c, sn = math.cos(a), math.sin(a)
        bm = bmesh.new()
        for r0, z0, hw, hh in ((0.03, 0.098, 0.021, 0.018), (0.262, 0.080, 0.013, 0.010)):
            for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                bm.verts.new((c * r0 - sn * sx * hw, 0.015 + sn * r0 + c * sx * hw, z0 + sz * hh))
        bm.verts.ensure_lookup_table()
        v = bm.verts
        for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            bm.faces.new([v[i] for i in q])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        leg = link_bm(f"{name}_star{k}", bm, M["steel"])
        leg.parent = e
        bv = leg.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = 0.006, 3
        for p in leg.data.polygons:
            p.use_smooth = True
        leg.modifiers.new("wn", "WEIGHTED_NORMAL")
        cx, cy = c * 0.258, 0.015 + sn * 0.258
        turn = a + 0.9 + k * 1.1
        for w in (-1, 1):
            cyl(f"{name}_wheel{k}{w}", 0.0255, 0.018, (cx - math.sin(turn) * 0.012 * w, cy + math.cos(turn) * 0.012 * w, 0.0255), M["shell"],
                rot=(math.pi / 2, 0, turn), verts=24, bevel=0.004, parent=e)
        cyl(f"{name}_stem{k}", 0.006, 0.05, (cx, cy, 0.055), M["steel"], verts=12, parent=e)
    return e


def copy_chair(src, name, x, y, turn):
    """A linked copy of a chair (same meshes) somewhere else."""
    e = empty(name, (x, y, 0), turn)
    for o in list(src.children):
        d = o.copy()
        bpy.context.scene.collection.objects.link(d)
        d.name = o.name.replace(src.name, name)
        d.parent = e
    return e


CHAIRS = [                                                       # name, x, y, turn (0: the sitter faces -Y)
    ("side_a", 1.30, 0.42, -24.0), ("side_b", -1.72, 0.16, 9.0),
    ("near_a", -1.52, -1.74, 176.0), ("near_b", -0.62, -1.86, 190.0), ("near_c", 0.36, -1.78, 168.0),
    ("end_l", -2.62, -0.80, 84.0), ("end_r", 2.86, -0.62, -112.0), ("near_d", 3.05, -2.45, 140.0),
]


def chairs():
    a = chair("chair_a", SEAT_A, star=54.0)
    src = chair("chair_src", 0.44, star=20.0)
    src.location = (CHAIRS[0][1], CHAIRS[0][2], 0)
    src.rotation_euler = (0, 0, math.radians(CHAIRS[0][3]))
    for n, x, y, t in CHAIRS[1:]:
        copy_chair(src, f"chair_{n}", x, y, t)
    return a


# ---------------------------------------------------------------- the laptop
def laptop():
    """Open on the table where the seated agent's hands are. The base takes the cast's own place and size (0.32 x 0.22,
    its top at 0.688, the hinge edge at y -0.74); the lid leans back from the hinge, as a real one does. Returns the
    face object `screen_laptop` (local X right and Y up as he sees it, +Z toward him) and its normal in the world."""
    L = LAP
    x, y, w, d, h = L["x"], L["y"], L["w"], L["d"], L["h"]
    z = TOP
    box("lap_base", (w, d, h - 0.0032), (x, y, z + 0.0022 + (h - 0.0032) / 2), M["lap"], bevel=0.0045, seg=4)
    box("lap_deck", (w - 0.008, d - 0.008, 0.0012), (x, y, z + h - 0.0010), M["deck"], bevel=0.0005)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f"lap_foot{sx}{sy}", 0.007, 0.0026, (x + sx * (w / 2 - 0.022), y + sy * (d / 2 - 0.02), z + 0.0013), M["rubber"], verts=16)
    # the keys: six rows of blank caps and a bar (he looks down from +Y: his rows run away from him to -Y)
    bm = bmesh.new()
    kw, kp = 0.0158, 0.0184
    ky0 = y - d / 2 + 0.030
    for r in range(6):
        yy = ky0 + r * (kp if r else 0.0)
        if r == 0:
            cells = [(i - 7) * kp for i in range(15)]
            sizes = [kw] * 15
        elif r == 5:
            cells, sizes = [], []
            for c0, c1 in ((-7, -7), (-6, -6), (-5, -5), (-4, -4), (-3, 2), (3, 3), (4, 4), (5, 5), (6, 6), (7, 7)):
                cells.append((c0 + c1) / 2 * kp)
                sizes.append((c1 - c0) * kp + kw)
        else:
            sh = (0.0, 0.0, 0.0035, 0.007, 0.0105)[r]
            n = 14
            x0c = -7 * kp + sh
            cells, sizes = [], []
            left = -7 * kp - kw / 2
            first = kw + sh
            cells.append(left + first / 2)
            sizes.append(first)
            cur = left + first + (kp - kw)
            for i in range(n - 1):
                cells.append(cur + kw / 2)
                sizes.append(kw)
                cur += kp
            end = 7 * kp + kw / 2
            cells.append((cur + end) / 2)
            sizes.append(max(0.006, end - cur))
        for c, s in zip(cells, sizes):
            dy = kw * (0.62 if r == 0 else 1.0)
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x - c, yy - (0.002 if r == 0 else 0), z + h - 0.0002)) @ Matrix.Diagonal((s, dy, 0.0018, 1)))
    k = link_bm("lap_keys", bm, M["key"])
    bv = k.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = 0.0007, 2
    for p in k.data.polygons:
        p.use_smooth = True
    k.modifiers.new("wn", "WEIGHTED_NORMAL")
    box("lap_pad", (0.104, 0.062, 0.0008), (x, y + d / 2 - 0.040, z + h - 0.0002), M["deck"], bevel=0.0003)
    # the lid in its own frame: X right as he sees it, Y up the lid, Z toward him
    lean = math.radians(L["lean"])
    n = Vector((0, math.cos(lean), math.sin(lean)))
    up = Vector((0, -math.sin(lean), math.cos(lean)))
    hinge = Vector((x, y - d / 2 + 0.004, z + h + 0.001))
    F = Matrix((( -1, 0, 0, hinge.x), (0, up.y, n.y, hinge.y), (0, up.z, n.z, hinge.z), (0, 0, 0, 1)))
    H = L["lid"]

    def on_lid(ob, cx, cy, cz):
        ob.matrix_world = F @ Matrix.Translation((cx, cy, cz))
        return ob
    on_lid(box("lap_lid", (w, H, 0.0058), (0, 0, 0), M["lap"], bevel=0.0026, seg=4), 0, H / 2 + 0.002, -0.0030)
    on_lid(box("lap_bezel", (w - 0.006, H - 0.006, 0.0010), (0, 0, 0), M["bezel"], bevel=0.0004), 0, H / 2 + 0.002, 0.0002)
    me = bpy.data.meshes.new("screen_laptop")
    fw, fh = FACE
    me.from_pydata([(-fw / 2, -fh / 2, 0), (fw / 2, -fh / 2, 0), (fw / 2, fh / 2, 0), (-fw / 2, fh / 2, 0)], [], [(0, 1, 2, 3)])
    face = bpy.data.objects.new("screen_laptop", me)
    bpy.context.scene.collection.objects.link(face)
    me.materials.append(M["face"])
    on_lid(face, 0, 0.018 + fh / 2, 0.00085)
    for s in (-1, 1):
        cyl(f"lap_hinge{s}", 0.0042, 0.050, (x + s * 0.105, hinge.y - 0.001, z + h - 0.0008), M["rubber"], rot=(0, math.pi / 2, 0), verts=20, bevel=0.001)
    bpy.context.view_layer.update()
    return face, n


# ---------------------------------------------------------------- the speakerphone
def _dome(r):
    """Height of the speaker's perforated top over the table at radius r."""
    return 0.0462 - 0.0122 * (max(0.0, r - 0.050) / 0.0625) ** 1.9


def speakerphone():
    """A round conference speakerphone, 24 cm across, turned from nothing on the market: a moulded body, a perforated
    metal top (real holes over black cloth), a flat satin ring, a black touch disc with one round blank key and, on the
    ring, one lamp. Returns its empty and the lamp's lens."""
    e = empty("speaker", (SPK[0], SPK[1], TOP), SPK_TURN)
    lathe("spk_foot", [(0.0, 0.0), (0.096, 0.0), (0.097, 0.004), (0.0, 0.004)], (0, 0, 0), M["rubber"], parent=e)
    lathe("spk_body", [(0.0, 0.0035), (0.100, 0.0035), (0.108, 0.0050), (0.1145, 0.0085), (0.1185, 0.0140), (0.1200, 0.0205),
                       (0.1200, 0.0225), (0.1192, 0.0232), (0.1192, 0.0242), (0.1200, 0.0249), (0.1198, 0.0290), (0.1186, 0.0325),
                       (0.1166, 0.0346), (0.1146, 0.0351), (0.1130, 0.0346), (0.1126, 0.0325), (0.1126, 0.0290), (0.0, 0.0290)],
          (0, 0, 0), M["spk"], segs=128, smooth=32.0, parent=e)
    lathe("spk_under", [(0.040, 0.0425), (0.060, 0.0418), (0.080, 0.0390), (0.095, 0.0355), (0.1126, 0.0300)], (0, 0, 0), M["under"], parent=e)
    # the perforated top: hexagonal cells 2.5 mm apart, each with a 1.5 mm hole and its wall
    pitch, hole, wall = 0.0025, 0.00076, 0.0009
    bm = bmesh.new()
    K = 12
    ri = pitch / 2 / math.cos(math.pi / 6)
    ang = [math.radians(30 * i + 30) for i in range(K)]
    cell = []
    for a in ang:                                              # a point on the hexagon's outline every 30 degrees
        q = (a - math.pi / 6) % (math.pi / 3)
        rad = ri if q < 1e-6 or q > math.pi / 3 - 1e-6 else ri * math.cos(math.pi / 6)
        cell.append((rad * math.cos(a), rad * math.sin(a)))
    rows = int(0.114 / (pitch * math.sqrt(3) / 2)) + 1
    for j in range(-rows, rows + 1):
        for i in range(-rows * 2, rows * 2 + 1):
            cx, cy = pitch * (i + 0.5 * (j % 2)), pitch * math.sqrt(3) / 2 * j
            rr = math.hypot(cx, cy)
            if not 0.0515 < rr < 0.1128:
                continue
            out = [bm.verts.new((cx + px, cy + py, _dome(math.hypot(cx + px, cy + py)))) for px, py in cell]
            zc = _dome(rr)
            mid = [bm.verts.new((cx + hole * math.cos(a), cy + hole * math.sin(a), _dome(math.hypot(cx + hole * math.cos(a), cy + hole * math.sin(a))) - 0.00005)) for a in ang]
            low = [bm.verts.new((v.co.x, v.co.y, zc - wall)) for v in mid]
            for q in range(K):
                r = (q + 1) % K
                bm.faces.new((out[q], out[r], mid[r], mid[q]))
                bm.faces.new((mid[q], mid[r], low[r], low[q]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    g = link_bm("spk_grille", bm, M["grille"], smooth=35.0)
    g.parent = e
    # the ring, the disc and its key
    zr = 0.0469
    lathe("spk_ring", [(0.0415, zr - 0.006), (0.0415, zr - 0.0006), (0.0421, zr), (0.0525, zr - 0.0003), (0.0533, zr - 0.0012), (0.0533, zr - 0.006)],
          (0, 0, 0), M["spk"], segs=96, smooth=32.0, parent=e)
    lathe("spk_disc", [(0.0, zr + 0.0004), (0.030, zr + 0.0002), (0.0400, zr - 0.0004), (0.0409, zr - 0.0010), (0.0409, zr - 0.005)], (0, 0, 0), M["disc"], segs=96, parent=e)
    lathe("spk_groove", [(0.0262, 0.0002), (0.0264, 0.0006), (0.0274, 0.0006), (0.0276, 0.0002)], (0, 0, zr), M["button"], segs=72, parent=e)
    lathe("spk_key", [(0.0, 0.0017), (0.0105, 0.0015), (0.0122, 0.0007), (0.0124, -0.001)], (0, 0, zr), M["button"], parent=e)
    # the lamp: a frosted lens in a countersunk seat on the ring
    a = math.radians(LAMP_AZ)
    at = (LAMP_R * math.cos(a), LAMP_R * math.sin(a), zr)
    lathe("spk_seat", [(LAMP_SIZE + 0.0009, 0.00012), (LAMP_SIZE + 0.0002, -0.0002), (LAMP_SIZE, -0.001)], at, M["rubber"], segs=32, parent=e)
    ln = lathe("spk_lamp", [(0.0, 0.00075), (LAMP_SIZE * 0.5, 0.00062), (LAMP_SIZE * 0.85, 0.0003), (LAMP_SIZE, -0.0002)], at, M["lens"], segs=32, parent=e)
    bpy.context.view_layer.update()
    return e, ln


# ---------------------------------------------------------------- dressing
def cup(name, x, y, turn=0.0, sleeve=True):
    e = empty(name, (x, y, TOP), turn)
    lathe(f"{name}_cup", [(0.0, 0.004), (0.0275, 0.004), (0.028, 0.0), (0.0295, 0.0), (0.0395, 0.104), (0.0405, 0.1045), (0.0405, 0.1075), (0.0385, 0.1080)],
          (0, 0, 0), M["cup"], parent=e)
    if sleeve:
        lathe(f"{name}_sleeve", [(0.0325, 0.030), (0.0337, 0.030), (0.0389, 0.084), (0.0377, 0.084)], (0, 0, 0), M["sleeve"], parent=e)
    lathe(f"{name}_lid", [(0.0415, 0.1035), (0.0422, 0.105), (0.0420, 0.1095), (0.0400, 0.1110), (0.0385, 0.1185), (0.0370, 0.1195),
                          (0.0345, 0.1190), (0.0330, 0.1155), (0.0, 0.1155)], (0, 0, 0), M["lid"], parent=e)
    box(f"{name}_sip", (0.012, 0.004, 0.0008), (0, -0.026, 0.1158), M["rubber"], bevel=0.0003, parent=e)
    return e


def folder(name, x, y, turn):
    """A closed document folder with a few sheets in it: nothing on its cover."""
    e = empty(name, (x, y, TOP), turn)
    w, d = 0.235, 0.315
    box(f"{name}_back", (w, d, 0.0024), (0, 0, 0.0012), M["folder"], bevel=0.0008, parent=e)
    for i in range(4):
        box(f"{name}_sheet{i}", (0.224, 0.300, 0.0014), (0.006 + 0.0025 * (i % 2), 0.002 * (i % 3 - 1), 0.0034 + 0.0015 * i), M["cup"], parent=e,
            rot=(0, 0, math.radians((0.5, -0.4, 0.3, -0.2)[i])))
    box(f"{name}_cover", (w, d, 0.0024), (0, 0, 0.0104), M["folder"], bevel=0.0008, parent=e, rot=(0, math.radians(-0.7), 0))
    cyl(f"{name}_spine", 0.0052, d, (-w / 2 + 0.001, 0, 0.0055), M["folder"], rot=(math.pi / 2, 0, 0), verts=20, parent=e)
    return e


def pendant():
    """The light left on over the table: a long brass channel with an opal face, on two wires. Returns the face."""
    p = PEND
    xm, L = (p["x0"] + p["x1"]) / 2, p["x1"] - p["x0"]
    box("pend_body", (L, p["w"], p["h"]), (xm, p["y"], p["z"] + p["h"] / 2 + 0.004), M["brass"], bevel=0.006)
    for s in (-1, 1):
        box(f"pend_lip{s}", (L, 0.004, 0.010), (xm, p["y"] + s * (p["w"] / 2 - 0.002), p["z"] + 0.003), M["brass"], bevel=0.001)
        x = xm + s * (L / 2 - 0.13)
        zt = p["z"] + p["h"]
        cyl(f"pend_wire{s}", 0.0012, R["h"] - zt, (x, p["y"], (R["h"] + zt) / 2), M["steel"], verts=8)
        cyl(f"pend_grip{s}", 0.006, 0.022, (x, p["y"], zt + 0.013), M["brass"], verts=20, bevel=0.0015)
        cyl(f"pend_rose{s}", 0.030, 0.014, (x, p["y"], R["h"] - 0.007), M["brass"], verts=32, bevel=0.003)
    tube("pend_flex", [(xm + L / 2 - 0.13, p["y"] + 0.012, p["z"] + p["h"]), (xm + L / 2 - 0.125, p["y"] + 0.018, p["z"] + 0.4),
                       (xm + L / 2 - 0.13, p["y"] + 0.012, R["h"])], 0.0024, M["cable"])
    me = bpy.data.meshes.new("pend_face")
    w = p["w"] / 2 - 0.005
    me.from_pydata([(-L / 2 + 0.006, -w, 0), (L / 2 - 0.006, -w, 0), (L / 2 - 0.006, w, 0), (-L / 2 + 0.006, w, 0)], [], [(0, 3, 2, 1)])
    ob = bpy.data.objects.new("pend_face", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (xm, p["y"], p["z"] + 0.0035)
    me.materials.append(M["opal"])
    return ob


def pad(name, x, y, turn):
    e = empty(name, (x, y, TOP), turn)
    box(f"{name}_card", (0.212, 0.298, 0.0014), (0, 0, 0.0007), M["sleeve"], parent=e)
    box(f"{name}_block", (0.210, 0.296, 0.0068), (0, 0, 0.0048), M["pad"], bevel=0.0006, parent=e)
    box(f"{name}_head", (0.2115, 0.022, 0.0090), (0, 0.139, 0.0050), M["folder"], bevel=0.0012, parent=e)
    s = box(f"{name}_loose", (0.210, 0.297, 0.0005), (0.006, -0.004, 0.0085), M["pad"], parent=e, rot=(0, 0, math.radians(1.6)))
    return s


def cabinet():
    """A low cabinet against the plain wall, its top clear but for a tray."""
    x0, x1, y0, y1, h = R["x0"] + 0.004, R["x0"] + 0.46, -0.55, 1.65, 0.72
    span("cab_plinth", (x0, x1 - 0.04), (y0 + 0.03, y1 - 0.03), (0, 0.08), M["base"])
    span("cab_carcass", (x0, x1 - 0.022), (y0, y1), (0.08, h - 0.026), M["leg"], bevel=0.002)
    span("cab_top", (x0, x1 + 0.006), (y0 - 0.01, y1 + 0.01), (h - 0.026, h), M["cab"], bevel=0.004)
    n = 4
    w = (y1 - y0) / n
    for i in range(n):
        span(f"cab_door{i}", (x1 - 0.022, x1), (y0 + i * w + 0.002, y0 + (i + 1) * w - 0.002), (0.085, h - 0.032), M["cab"], bevel=0.002)
        yy = y0 + (i + (0.88 if i % 2 == 0 else 0.12)) * w
        tube(f"cab_pull{i}", [(x1, yy, 0.50), (x1 + 0.026, yy, 0.50), (x1 + 0.026, yy, 0.62), (x1, yy, 0.62)], 0.004, M["steel"], handles="VECTOR")
    span("cab_tray", (x0 + 0.08, x0 + 0.38), (0.9, 1.35), (h, h + 0.014), M["steel"], bevel=0.004)


def dressing():
    cup("cupb", -0.40, -0.67, 25.0)
    cup("cupc", 1.76, -0.62, -50.0)
    cup("cupl", -1.22, -0.74, 70.0, sleeve=False)
    folder("folder", 0.68, -0.43, -11.0)
    pad("pad", 1.60, -1.02, -24.0)
    z = TOP + 0.0024
    x, y = SPK
    tube("cable_speaker", [(x - 0.112, y + 0.040, z + 0.006), (x - 0.150, y + 0.052, z), (x - 0.235, y + 0.028, z), (x - 0.310, y + 0.050, z),
                           (0.655, -0.838, z + 0.001), (0.625, -0.842, TOP - 0.004)], 0.0022, M["cable"])
    lx, ly = LAP["x"] + LAP["w"] / 2, LAP["y"] - 0.070
    box("lap_plug", (0.016, 0.009, 0.006), (lx + 0.007, ly, TOP + 0.0105), M["cable"], bevel=0.0015)
    tube("cable_laptop", [(lx + 0.012, ly, TOP + 0.0105), (lx + 0.045, ly - 0.004, z + 0.001), (lx + 0.095, ly - 0.075, z), (0.355, -0.80, z),
                          (0.405, -0.840, z + 0.001), (0.430, -0.842, TOP - 0.004)], 0.0019, M["cable"])
    for n, xx, yy in (("a", R["x0"], -1.35),):
        box(f"outlet_{n}", (0.006, 0.075, 0.118), (xx + 0.003, yy, 0.42), M["plate"], bevel=0.002)


# ---------------------------------------------------------------- the lights
def lights(face, normal):
    """Built energies; call_room.py mixes them per camera (each is its own light group, see call_room_layers.py).

    street    a lamp across the road, behind the agents and to the left: through the blinds, in stripes, toward the
              cameras in front. street_people is the same lamp's light on the people alone (light linking), so their
              rims and the stripes on the table can be set apart
    window    the soft glow the blinds give the room, and the bright night between the slats
    down      the lamp over the table, the one light left on: a warm pool on the cherry wood, agent_a's face and shoulders,
              the lower walls (pend: its opal face as the camera sees it)
    hall      the corridor, through the door's glass, warm; slash is the same glass thrown on the far wall and cabinet
    key       the lamp's light on the two who stand, and on nothing else (light linking): it hangs below their eyes, so
              this stands in for what the table, the papers and the ceiling send up to their faces
    rim       the blinds' glow on the people alone: the soft edge that lifts them off the dark (rim_c: on agent_c)
    room      the lamp's light back off the pale ceiling: what lifts the teal of the walls
    lap_face, lap_light, lamp   the signal (amber): the laptop's face, what it throws, the speakerphone's lamp"""
    aim = Vector((0.1, -0.75, TOP))
    el, d = math.radians(12.5), 13.0
    h = Vector((-0.45, 0.893, 0)).normalized()
    at = aim + h * d + Vector((0, 0, d * math.tan(el)))
    c = Vector(((WIN["x0"] + WIN["x1"]) / 2, R["y1"], 1.6))
    street = spot("street", at, c, 30000.0, STREET, 42.0, 0.15, 0.022)
    rim = spot("street_people", at, c, 30000.0, STREET, 42.0, 0.15, 0.022)
    wins = []
    x0, x1 = WIN["x0"], WIN["x1"]
    for k in range(2):
        a, b = x0 + (x1 - x0) * k / 2, x0 + (x1 - x0) * (k + 1) / 2
        wins.append(area(f"window_glow{k}", ((a + b) / 2, R["y1"] - 0.02, 1.60), (b - a - 0.1, 1.35), 17.0, COLD, spread=165,
                         aim=((a + b) / 2, R["y1"] - 3.0, 1.10)))
    p = PEND
    px = (p["x0"] + p["x1"]) / 2
    down = area("down", (px, p["y"], p["z"] - 0.002), (p["x1"] - p["x0"] - 0.02, p["w"] - 0.012), 30.0, WARM, spread=180, aim=(px, p["y"], 0.0))
    hall = area("hall", (-0.70, R["y0"] + 0.06, 1.45), (0.16, 1.0), 5.0, WARM, spread=150, aim=(-0.1, 0.0, 1.0))
    slash = area("slash", (-0.70, R["y0"] + 0.05, 1.42), (0.11, 0.70), 3.0, WARM, spread=9, aim=(R["x0"], -0.75, 0.98))
    kb = area("key_b", (0.95, -0.60, 2.20), (0.7, 0.4), 6.0, WARM, spread=140, aim=(-0.70, 0.15, 1.45))
    kc = area("key_c", (0.40, -0.80, 2.20), (0.7, 0.4), 14.0, WARM, spread=140, aim=(0.92, 1.80, 1.50))
    # the blinds' glow again, on the people alone: a soft edge from behind on hair, shoulders and sleeves
    y = R["y1"] - 0.05
    rims = [area("rim_ab", (0.35, y, 1.95), (0.7, 0.9), 12.0, COLD, spread=140, aim=(-0.40, 0.05, 1.35)),
            area("rim_c0", (-0.10, y, 1.85), (0.3, 1.0), 4.0, COLD, spread=150, aim=(0.92, 1.80, 1.45)),
            area("rim_c1", (1.95, y, 1.85), (0.3, 1.0), 4.0, COLD, spread=150, aim=(0.92, 1.80, 1.45))]
    room = area("room", (0.5, -0.5, R["h"] - 0.04), (3.4, 2.6), 9.0, (1.0, 0.82, 0.62), spread=180)
    room.data.cycles.is_caustics_light = False
    room.visible_glossy = False
    fc = face.matrix_world.translation
    lap = area("lap_light", fc + normal * 0.012, (FACE[0] * 0.96, FACE[1] * 0.92), 9.0, AMBER, spread=170, aim=fc + normal * 1.0)
    lamp_ob = bpy.data.objects["spk_lamp"]
    lp = lamp_ob.matrix_world.translation + Vector((0, 0, 0.0052))
    li = bpy.data.lights.new("lamp", "POINT")
    li.energy, li.color, li.shadow_soft_size = 0.020, AMBER, 0.0022
    lo = bpy.data.objects.new("lamp", li)
    bpy.context.scene.collection.objects.link(lo)
    lo.location, lo.visible_camera = lp, False
    lo.visible_glossy = False                                 # a soft pool round it, no streak down the perforations
    LIGHTS["lamp"] = lo
    return dict(street=[street], street_people=[rim], window=wins, down=[down], hall=[hall], slash=[slash], key=[kb, kc], rim=rims[:1], rim_c=rims[1:], room=[room], lap_light=[lap], lamp=[lo])
