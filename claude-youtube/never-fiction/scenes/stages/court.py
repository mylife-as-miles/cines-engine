"""Stage: an English Crown Court on a winter morning, empty. Dark oak, a high bench with three tall red leather chairs, the clerk's
desk below it, counsel's long rows, the jury's seats, the dock at the back behind glass. Three tall round-headed windows on the left give
all the light there is, cold and grey-blue; only the judge's desk lamp burns, warm white, the same lamp as on the evidence table.

No people here, ever (`cast` is ignored). No arms, no crest, no flag, no name and no word: over the bench hangs a plain wooden shield.
No particular court is meant.

The sun is out, low and pale behind a thin sky: it comes through the windows, lies across counsel's rows and the front of the bench and
reaches the judge's chair. The haze it is seen in is not rendered here but computed by gfx/court.py, free of noise, from the depth and from
where the windows are (WINDOWS, SUN below), for every frame of the camera's move.

Cameras
  wide     from the public seats at the back right, past the dock's glass, to the windows, counsel's rows and the bench
  bench    the judge's empty chair, the shield, the clock and the lamp, from low in the well
  dock     the dock with its glass and its empty seat, from beside the clerk's desk; written twice, with the sun and without (.dim)
  door     past the dock's glass to the small door behind it, open on a dark stair
  reports  two bound reports on the judge's desk, seen from the chair, the empty court behind them

    <bpy python> -I scenes/shoot.py -- court all out/gfx/looks/court.png --res 960x540 --spp 24

A camera rendered as final_<name>.png also gets its depth (final_<name>.depth.npz, glass looked through) and, where NEAR names what stands
close, a second picture without that (final_<name>_bare.png, with its own depth): what the move of the camera uncovers.

Metres, floor z = 0; the room runs along Y, the bench at +Y, the windows at -X.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", "..", "noir-kit"), HERE): sys.path.insert(0, p)
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import setkit as sk  # noqa: E402
import court_mats as mt  # noqa: E402

EXPOSURE = 0.25
SUN, SUN_ANGLE, SUN_W = (.80, .36, -.33), 2.6, 9.0                                # which way it shines; how wide its disc is behind the thin sky (degrees); W/m2
DOOR = (-6.75, -5.90, 2.02)                                                 # the small door in the left wall behind the dock: y, y, height
NOISE_THRESHOLD = .04
X0, X1, Y0, Y1, H = -6.2, 6.2, -9.2, 7.6, 7.4
WIN_Y, WIN_W, WIN_Z, WIN_H = (-1.5, 1.6, 4.7), 1.75, 2.35, 4.35             # windows: middles, width, sill, height to the top of the round head
DAIS, CAP = 1.05, 2.05                                                      # the judge's floor; the top of the bench's front
BENCH_Y, BENCH_X = 4.75, 3.1
DOCK = (-2.35, 1.90, -5.00, -3.20, .55, 1.62, 3.25)                         # x, x, y, y, floor, top of the panelling, top of the glass
COLD, WARM = (.66, .82, 1.0), (1.0, .80, .58)

CAMERAS = {
    "wide": dict(loc=(4.6, -6.3, 2.05), aim=(-1.55, 3.9, 2.75), lens=26, focus="fx_rows", fstop=8.0),
    "bench": dict(loc=(2.05, .35, 1.32), aim=(-.15, 6.6, 3.05), lens=38, focus="fx_chair", fstop=4.0),
    "dock": dict(loc=(-3.35, 2.2, 1.60), aim=(.15, -4.2, 1.95), lens=42, focus="fx_dock", fstop=4.0),
    "door": dict(loc=(-3.25, -1.15, 1.52), aim=(-5.55, -6.3, 1.22), lens=34, focus="fx_door", fstop=4.0),
    "reports": dict(loc=(-.50, 6.12, 2.47), aim=(.06, 4.80, 1.95), lens=32, focus="fx_reports", fstop=5.6),
}
NEAR = {"wide": ("dock",), "door": ("dock",), "reports": ("report", "judge lamp", "bench cap", "blotter")}      # what stands close to these cameras (the beginnings of its names)
WINDOWS = dict(x=X0, y=WIN_Y, wide=WIN_W, sill=WIN_Z, high=WIN_H)
M = {}


# ---------------------------------------------------------------- making things
def mesh(name, bm, m, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o


def bx(name, x0, x1, y0, y1, z0, z1, m, bevel=.004, segs=2):
    x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1))); o = mesh(name, bm, m); o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    if bevel: b = o.modifiers.new("bevel", "BEVEL"); b.width, b.segments, b.limit_method = min(bevel, .45 * min(x1 - x0, y1 - y0, z1 - z0)), segs, "ANGLE"
    return o


def profile(name, pts, a0, a1, m, place):
    """A moulding: the outline pts (out, up) drawn along its run from a0 to a1; place(a, out, up) -> (x, y, z)."""
    bm = bmesh.new(); A, B = [bm.verts.new(place(a0, *p)) for p in pts], [bm.verts.new(place(a1, *p)) for p in pts]; n = len(pts)
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bm.faces.new(A[::-1]); bm.faces.new(B); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return mesh(name, bm, m)


CROWN = [(0, 0), (.02, 0), (.025, .03), (.05, .05), (.085, .065), (.10, .10), (.10, .125), (0, .125)]
RAIL = [(0, 0), (.012, 0), (.022, .012), (.040, .020), (.046, .036), (.046, .060), (.036, .072), (0, .072)]
SKIRT = [(0, 0), (.030, 0), (.030, .15), (.022, .165), (.018, .19), (0, .20)]


def wall(name, axis, a0, a1, at, out, z0, z1, n, mf, mp, rail=.11, cap=None, skirt=True, rows=1):
    """Panelling along `axis` ("x" or "y") from a0 to a1, its face at `at`, looking toward `out` (+1/-1 along the other axis): a frame of
    stiles and rails with raised panels in it, a skirting below and a moulding on top."""
    P = (lambda a, o, u: (a, at + out * o, u)) if axis == "x" else (lambda a, o, u: (at + out * o, a, u)); k = 0
    def b(s, p0, p1, u0, u1, o0, o1, m, bev): (x0, y0, zz0), (x1, y1, zz1) = P(p0, o0, u0), P(p1, o1, u1); return bx(f"{name} {s}", x0, x1, y0, y1, zz0, zz1, m, bev)
    b("back", a0, a1, z0, z1, -.03, .004, mp, 0); w = (a1 - a0) / n; h = (z1 - z0) / rows
    for i in range(n + 1): c = a0 + w * i; b(f"stile{i}", max(a0, c - rail / 2), min(a1, c + rail / 2), z0, z1, 0, .030, mf, .005)
    for r in range(rows + 1):
        c = z0 + h * r
        for i in range(n): b(f"rail{r}_{i}", a0 + w * i + rail / 2, a0 + w * (i + 1) - rail / 2, max(z0, c - rail / 2), min(z1, c + rail / 2), 0, .0295, mf, .005)
    for r in range(rows):
        for i in range(n): g = .012; b(f"panel{r}_{i}", a0 + w * i + rail / 2 + g, a0 + w * (i + 1) - rail / 2 - g, z0 + h * r + rail / 2 + g, z0 + h * (r + 1) - rail / 2 - g, .002, .024, mp, .022)
    if skirt: profile(name + " skirt", SKIRT, a0, a1, mf, lambda a, o, u: P(a, .030 + o, z0 + u))
    if cap: profile(name + " cap", cap, a0, a1, mf, lambda a, o, u: P(a, .020 + o, z1 + u))


def cyl(name, r, p0, p1, m, seg=24, r2=None):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length, matrix=Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
    o = mesh(name, bm, m, True); e = o.modifiers.new("e", "EDGE_SPLIT"); e.split_angle = math.radians(40); return o


def slab(name, pts, thick, m, matrix, bevel=.01, segs=3):
    """A flat outline (x, z) with thickness along y, rounded, then placed."""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, -thick / 2, z)) for x, z in pts]); e = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[q for q in e["geom"] if isinstance(q, bmesh.types.BMVert)], vec=(0, thick, 0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = mesh(name, bm, m, True); o.matrix_world = matrix; b = o.modifiers.new("bevel", "BEVEL"); b.width, b.segments, b.limit_method, b.angle_limit = bevel, segs, "ANGLE", math.radians(35); o.modifiers.new("wn", "WEIGHTED_NORMAL"); return o


def area(name, at, size, watts, rgb, rot, spread=180): o = sk.area_light(name, at, size, watts, rgb, spread, rot); o.visible_camera = False; return o


# ---------------------------------------------------------------- the room
def arch(c, w, z0, h, n=28):
    r = w / 2; top = z0 + h - r; return [(c - r, z0), (c + r, z0)] + [(c + r * math.cos(math.pi * i / n), top + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def sheet(name, outlines, x, thick, m):
    """A wall in the y-z plane with holes: the first outline is its edge, the others are cut out of it."""
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions, c.fill_mode, c.extrude = "2D", "BOTH", thick / 2
    for o in outlines:
        s = c.splines.new("POLY"); s.points.add(len(o) - 1); s.use_cyclic_u = True
        for p, (y, z) in zip(s.points, o): p.co = (y, z, 0, 1)
    ob = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(ob); c.materials.append(m); ob.matrix_world = Matrix.Translation((x, 0, 0)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); return ob


def window(k, c):
    t = .42; A = arch(c, WIN_W, WIN_Z, WIN_H); r = WIN_W / 2; spring = WIN_Z + WIN_H - r; xg = X0 - .26
    bm = bmesh.new(); n = len(A); f, g = [bm.verts.new((X0 + .004, *p)) for p in A], [bm.verts.new((X0 - t, *p)) for p in A]                                   # the splayed reveal
    for i in range(n): bm.faces.new((f[i], f[(i + 1) % n], g[(i + 1) % n], g[i]))
    o = mesh(f"win{k} reveal", bm, M["white"]); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .01
    bx(f"win{k} sill", X0 - .3, X0 + .09, c - r - .10, c + r + .10, WIN_Z - .06, WIN_Z + .005, M["white"], .012)
    bar = lambda nme, y0, z0, y1, z1, w=.030: (lambda d, L: slab(nme, [(-w / 2, 0), (w / 2, 0), (w / 2, L), (-w / 2, L)], .05, M["white"], Matrix.Translation((xg, y0, z0)) @ Matrix(((0, 1, 0, 0), (d[1], 0, d[0], 0), (-d[0], 0, d[1], 0), (0, 0, 0, 1))), .006, 2))(((y1 - y0) / math.hypot(y1 - y0, z1 - z0), (z1 - z0) / math.hypot(y1 - y0, z1 - z0)), math.hypot(y1 - y0, z1 - z0))
    for i in range(1, 4): bar(f"win{k} v{i}", c - r + WIN_W * i / 4, WIN_Z, c - r + WIN_W * i / 4, spring)
    for i in range(1, 5): bar(f"win{k} h{i}", c - r, WIN_Z + (spring - WIN_Z) * i / 5, c + r, WIN_Z + (spring - WIN_Z) * i / 5, .055 if i == 3 else .030)
    bar(f"win{k} spring", c - r, spring, c + r, spring, .07)
    for i in range(1, 6): a = math.pi * i / 6; bar(f"win{k} ray{i}", c + .30 * math.cos(a), spring + .30 * math.sin(a), c + r * math.cos(a), spring + r * math.sin(a))
    for rr, w in ((.30, .03), (r - .02, .06)):
        pts = [(c + rr * math.cos(math.pi * i / 24), spring + rr * math.sin(math.pi * i / 24)) for i in range(25)]
        for i in range(24): bar(f"win{k} arc{rr:.1f}_{i}", *pts[i], *pts[i + 1], w)
    for s in (-1, 1): bar(f"win{k} side{s}", c + s * (r - .02), WIN_Z, c + s * (r - .02), spring, .06)
    bar(f"win{k} foot", c - r, WIN_Z + .03, c + r, WIN_Z + .03, .07)
    bm = bmesh.new(); bm.faces.new([bm.verts.new((xg - .01, *p)) for p in A]); mesh(f"win{k} glass", bm, M["pane"]).visible_shadow = False
    area(f"day{k}", (X0 - .05, c, WIN_Z + WIN_H * .47), (WIN_W * .96, WIN_H * .86), 330.0, COLD, (0, math.radians(-78), 0), 165)


def tree(name, at, height, seed):
    """A bare tree outside, as one dark shape: only the camera sees it."""
    q = random.Random(seed); bm = bmesh.new()
    def limb(p, d, L, r, g):
        e = p + d * L; R = d.to_track_quat("Z", "Y").to_matrix().to_4x4(); R.translation = (p + e) / 2; bmesh.ops.create_cone(bm, cap_ends=False, segments=6, radius1=r, radius2=r * .7, depth=L, matrix=R)
        if g >= 6 or r < .008: return
        for _ in range(2 if g < 2 else q.choice((2, 3))):
            ax = Vector((q.uniform(-1, 1), q.uniform(-1, 1), 0)).normalized(); a = math.radians(q.uniform(18, 46)); nd = (d * math.cos(a) + ax * math.sin(a)).normalized(); nd.z = max(nd.z, .12); limb(e, nd.normalized(), L * q.uniform(.62, .82), r * .68, g + 1)
    limb(Vector(at), Vector((0, 0, 1)), height * .30, .20, 0); o = mesh(name, bm, M["far"]); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False


def room():
    bx("floor", X0, X1, Y0, Y1, -.1, 0, M["floor"], 0); bx("well carpet", -3.2, 3.9, -1.9, BENCH_Y - .1, 0, .010, M["carpet"], .004); bx("aisle carpet", 3.05, 4.25, Y0, 4.6, 0, .009, M["carpet"], .004)
    bx("ceiling", X0 - .5, X1, Y0, Y1, H, H + .1, M["ceiling"], 0); bx("wall right", X1, X1 + .2, Y0, Y1, 0, H, M["wall"], 0); bx("wall end", X0, X1, Y1, Y1 + .2, 0, H, M["wall"], 0); bx("wall back", X0, X1, Y0 - .2, Y0, 0, H, M["wall"], 0)
    sheet("wall left", [[(Y0, 0), (Y1, 0), (Y1, H), (Y0, H)]] + [arch(c, WIN_W, WIN_Z, WIN_H) for c in WIN_Y] + [[(DOOR[0], -.01), (DOOR[1], -.01), (DOOR[1], DOOR[2]), (DOOR[0], DOOR[2])]], X0 - .21, .42, M["wall"])
    for k, c in enumerate(WIN_Y):
        window(k, c); r = WIN_W / 2 + .05; n = 24; S = WIN_Z + WIN_H - WIN_W / 2; pts = [(c + r * math.cos(math.pi * i / n), S + r * math.sin(math.pi * i / n)) for i in range(n + 1)]                    # a plaster band round each head
        for i in range(n):
            (y0, z0), (y1, z1) = pts[i], pts[i + 1]; L = math.hypot(y1 - y0, z1 - z0) + .006; d = ((y1 - y0) / L, (z1 - z0) / L); slab(f"win{k} band{i}", [(-.06, 0), (.06, 0), (.06, L), (-.06, L)], .06, M["white"], Matrix.Translation((X0 + .02, y0, z0)) @ Matrix(((0, 1, 0, 0), (d[1], 0, d[0], 0), (-d[0], 0, d[1], 0), (0, 0, 0, 1))), .01, 2)
    wall("dado left", "y", DOOR[1] + .09, Y1, X0, 1, 0, 2.05, 11, M["oak"], M["panel"], cap=RAIL, rows=1); wall("dado left back", "y", Y0, DOOR[0] - .09, X0, 1, 0, 2.05, 2, M["oak"], M["panel"], cap=RAIL, rows=1); stair(); wall("dado right", "y", Y0, Y1, X1, -1, 0, 2.05, 14, M["oak"], M["panel"], cap=RAIL); wall("dado back", "x", X0, X1, Y0, 1, 0, 2.05, 10, M["oak"], M["panel"], cap=RAIL)
    for s, a in ((-1, X0), (1, X1)): profile(f"cornice{s}", [(0, 0), (.05, 0), (.07, .06), (.16, .12), (.24, .20), (.26, .28), (0, .28)], Y0, Y1, M["white"], lambda q, o, u, a=a, s=s: (a - s * o, q, H - .28 + u))
    profile("cornice end", [(0, 0), (.05, 0), (.07, .06), (.16, .12), (.24, .20), (.26, .28), (0, .28)], X0, X1, M["white"], lambda q, o, u: (q, Y1 - o, H - .28 + u))
    for i, y in enumerate((-7.1, -3.1, .9, 4.9)): bx(f"beam{i}", X0, X1, y - .16, y + .16, H - .34, H, M["oak"], .02)
    s = bpy.data.objects.new("sky", bpy.data.meshes.new("sky")); bpy.data.objects.remove(s); bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-30, -50, -4), (-30, 50, -4), (-30, 50, 34), (-30, -50, 34))]); o = mesh("sky", bm, M["sky"]); o.visible_diffuse = o.visible_shadow = False
    for i, (x, y, h, q) in enumerate(((-13, 7.5, 9.5, 3), (-15, 15.5, 11, 8), (-12.5, 1.2, 8.5, 12), (-16, 24, 12, 21), (-14, -6, 9.5, 31))): tree(f"tree{i}", (x, y, -2.5), h, q)


def stair():
    """The small door behind the dock: an oak frame, the leaf open against the wall, and steps that go down into the dark."""
    y0, y1, h = DOOR; X = X0
    for n, a, b, c, d in (("l", y0 - .10, y0, 0, h + .10), ("r", y1, y1 + .10, 0, h + .10), ("t", y0, y1, h, h + .10)): bx(f"door frame {n}", X - .42, X + .05, a, b, c, d, M["oak2"], .010)
    for s in (-1, 1): bx(f"stair wall{s}", X - 3.6, X - .40, (y0 if s < 0 else y1) + (-.12 if s < 0 else 0), (y0 if s < 0 else y1) + (0 if s < 0 else .12), -2.6, h + .6, M["stairwall"], 0)
    bx("stair end", X - 3.7, X - 3.6, y0 - .1, y1 + .1, -2.6, h + .6, M["stairwall"], 0); bx("stair ceiling", X - 3.7, X - .40, y0 - .1, y1 + .1, h + .02, h + .1, M["stairwall"], 0); bx("stair landing", X - .75, X + .01, y0, y1, -.12, -.002, M["floor"], 0)
    for i in range(12): bx(f"stair step{i}", X - .75 - .25 * (i + 1), X - .75 - .25 * i, y0, y1, -.19 * (i + 1) - .5, -.19 * (i + 1), M["stone"], .006)
    cyl("stair rail", .019, (X - .55, y1 - .07, .92), (X - 3.4, y1 - .07, .92 - 2.85 * .76), M["steel"], 12); area("stair light", (X - 2.9, (y0 + y1) / 2, .5), (.25, .25), 1.6, (.86, .95, 1.0), (0, 0, 0), 170)
    w = y1 - y0 - .012; R = Matrix.Translation((X + .052, y0 + .004, 0)) @ Matrix.Rotation(math.radians(101), 4, "Z").inverted(); k = w / 2                                     # hinged on its far side, folded back against the wall
    for n, a, b, c, d, t, m in (("leaf", 0, w, .012, h - .008, .022, "oak"), ("top", .12, w - .12, h * .56, h - .14, .030, "panel"), ("foot", .12, w - .12, .22, h * .46, .030, "panel")): o = bx(f"door {n}", -t, t, a, b, c, d, M[m], .010); o.matrix_world = R @ Matrix.Translation((0, (a + b) / 2, (c + d) / 2))
    for s in (-1, 1): o = cyl("door knob", .026, (0, 0, 0), (.055, 0, 0), M["brass"], 24, .030); o.matrix_world = R @ Matrix.Translation((.02 if s > 0 else -.02, w - .07, .98)) @ Matrix.Rotation(0 if s > 0 else math.pi, 4, "Z")


def report(name, x, y, z, turn, m, thick=.021):
    """A bound report, A4: plain card covers, a stack of paper between them, a black comb at its back. No word on it."""
    R = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z"); w, h = .210, .297
    for n, x0, x1, y0, y1, z0, z1, q, b in (("back", 0, w + .003, 0, h + .003, 0, .0011, m, .0004), ("paper", .004, w, .0015, h + .0015, .0011, thick - .0011, "paper", .0006), ("front", 0, w + .003, 0, h + .003, thick - .0011, thick, m, .0004)): o = bx(f"{name} {n}", x0, x1, y0, y1, z0, z1, M[q], b); o.matrix_world = R @ Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    n = 21
    for i in range(n): o = cyl(f"{name} comb{i}", thick * .56, (0, -.0034, 0), (0, .0034, 0), M["black"], 18); o.matrix_world = R @ Matrix.Translation((.006, .012 + (h - .024) * i / (n - 1), thick / 2))


def chair(name, x, y, z, h=1.50, w=.62, turn=0.0, leather="red"):
    """A tall court chair facing -Y: an oak frame with a bowed top, red leather front, brass nails left out at this distance."""
    R = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z"); bow = lambda w, z0, z1, n=14: [(-w / 2, z0), (w / 2, z0)] + [(w / 2 - w * i / n, z1 + .075 * math.sin(math.pi * i / n)) for i in range(n + 1)]; lean = Matrix.Translation((0, .25, .44)) @ Matrix.Rotation(math.radians(-7), 4, "X")
    slab(name + " back", bow(w, -.05, h - .50), .055, M["oak"], R @ lean, .014); slab(name + " pad", bow(w - .11, .09, h - .565), .085, M[leather], R @ lean @ Matrix.Translation((0, -.040, 0)), .034, 5)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((w - .04, .50, .13, 1))); s = mesh(name + " seat", bm, M[leather], True); s.matrix_world = R @ Matrix.Translation((0, 0, .44)); b = s.modifiers.new("b", "BEVEL"); b.width, b.segments = .045, 5
    for sx in (-1, 1):
        for sy in (-.22, .22): o = bx(name + " leg", -.025, .025, -.025, .025, 0, .40, M["oak"], .006); o.matrix_world = R @ Matrix.Translation((sx * (w / 2 - .05), sy, .20))
        o = bx(name + " post", -.022, .022, -.022, .022, 0, .26, M["oak"], .006); o.matrix_world = R @ Matrix.Translation((sx * (w / 2 - .012), -.20, .55)); o = bx(name + " arm", -.035, .035, -.26, .26, -.018, .018, M["oak"], .014, 3); o.matrix_world = R @ Matrix.Translation((sx * (w / 2 - .012), .005, .69))


def lamp(name, x, y, z, turn=0.0, lit=True):
    """A plain brass reading lamp: round foot, a stem, a small opal-lined metal shade. The only lamp that burns."""
    R = Matrix.Rotation(math.radians(turn), 3, "Z"); p = lambda a, b, c: Vector((x, y, z)) + R @ Vector((a, b, c)); cyl(name + " foot", .085, p(0, 0, 0), p(0, 0, .022), M["brass"], 40, .078); cyl(name + " stem", .0085, p(0, 0, .02), p(0, 0, .40), M["brass"]); cyl(name + " arm", .0075, p(0, 0, .395), p(0, -.14, .43), M["brass"])
    prof = [(.030, .075), (.034, .06), (.070, .030), (.100, 0), (.097, 0), (.067, .027), (.030, .056)]; bm = bmesh.new(); n = 48; V = [[bm.verts.new((r * math.cos(6.2832 * i / n), r * math.sin(6.2832 * i / n), q)) for i in range(n)] for r, q in prof]
    for a, b in zip(V, V[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    o = mesh(name + " shade", bm, M["shade"], True); o.matrix_world = Matrix.Translation(p(0, -.145, .385)) @ R.to_4x4() @ Matrix.Rotation(math.radians(-8), 4, "X"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=.024, matrix=Matrix.Translation(p(0, -.145, .412))); b = mesh(name + " bulb", bm, M["bulb"], True); b.visible_shadow = False
    l = bpy.data.lights.new(name, "SPOT"); l.energy, l.color, l.spot_size, l.spot_blend, l.shadow_soft_size = (46.0 if lit else 0.0), WARM, math.radians(128), .65, .024; o = bpy.data.objects.new(name + " light", l); bpy.context.scene.collection.objects.link(o); o.location = p(0, -.145, .405)


def bench():
    """The judge's side: a raised floor, the long front with its deep cap, three chairs, a tall panelled back under a canopy, the plain shield."""
    y = BENCH_Y; X = BENCH_X; bx("dais", -X - .35, X + .35, y, Y1, 0, DAIS, M["oak"], .01); wall("bench front", "x", -X, X, y, -1, 0, CAP - .075, 7, M["oak2"], M["panel2"], cap=CROWN); bx("bench cap", -X - .04, X + .04, y - .16, y + .40, CAP + .045, CAP + .095, M["top"], .014, 3); bx("bench top", -X, X, y + .05, y + .95, CAP - .20, CAP - .16, M["top"], .006)
    for s in (-1, 1): wall(f"bench end{s}", "y", y, y + 1.15, s * X, s, 0, CAP - .075, 2, M["oak2"], M["panel2"], cap=CROWN); bx(f"bench pier{s}", s * X - .11, s * X + .11, y - .07, y + .15, 0, CAP + .05, M["oak2"], .012)
    wall("high back", "x", -X - .2, X + .2, Y1, -1, DAIS, 4.30, 7, M["oak"], M["panel"], cap=None, rows=2)
    for i, a in enumerate((-X - .25, -1.05, 1.05, X + .25)): bx(f"pilaster{i}", a - .13, a + .13, Y1 - .13, Y1, DAIS, 4.35, M["oak2"], .012); bx(f"pilaster foot{i}", a - .16, a + .16, Y1 - .16, Y1, DAIS, DAIS + .32, M["oak2"], .012); bx(f"pilaster head{i}", a - .16, a + .16, Y1 - .17, Y1, 4.22, 4.35, M["oak2"], .016)
    bx("canopy", -X - .5, X + .5, Y1 - .42, Y1, 4.35, 4.52, M["oak2"], .012); profile("canopy crown", [(0, 0), (.05, 0), (.07, .05), (.13, .09), (.19, .17), (.20, .24), (0, .24)], -X - .5, X + .5, M["oak2"], lambda a, o, u: (a, Y1 - .42 - o, 4.52 + u)); bx("canopy top", -X - .6, X + .6, Y1 - .62, Y1, 4.76, 4.80, M["oak2"], .008)
    for i, (x, h, t) in enumerate(((-1.75, 1.42, 6), (0, 1.72, -5), (1.75, 1.42, -3))): chair(f"judge chair{i}", x, y + 1.42, DAIS, h, .66 if i == 1 else .60, t)
    n = 20; w, h = .50, .62; S = [(-w / 2, h * .5), (w / 2, h * .5)] + [(w / 2 * math.cos(a) ** .8, h * .5 - h * .28 - h * .72 * math.sin(a) ** 1.25) for a in (math.pi / 2 * i / n for i in range(n + 1))] + [(-w / 2 * math.cos(a) ** .8, h * .5 - h * .28 - h * .72 * math.sin(a) ** 1.25) for a in (math.pi / 2 * (n - 1 - i) / n for i in range(n))]
    sc = lambda k: [(a * k, b * k) for a, b in S]; at = Matrix.Translation((0, Y1 - .66, 5.38)) @ Matrix.Rotation(math.radians(8), 4, "X"); slab("shield rim", sc(1.16), .07, M["oak2"], at, .018); slab("shield", sc(1.0), .05, M["gilt"], at @ Matrix.Translation((0, -.035, 0)), .020, 4)
    lamp("judge lamp", .62, y + .42, CAP - .16, -18); bx("blotter", -.30, .26, y + .36, y + .78, CAP - .16, CAP - .153, M["green"], .003); report("report a", -.20, y + .44, CAP - .153, 5.0, "blue"); report("report b", -.075, y + .405, CAP - .132, -11.0, "card")


def clerk():
    y = BENCH_Y - 1.55; bx("clerk floor", -1.9, 1.9, y, BENCH_Y, 0, .22, M["oak"], .01); wall("clerk front", "x", -1.75, 1.75, y, -1, 0, 1.12, 4, M["oak2"], M["panel2"], cap=RAIL); bx("clerk top", -1.80, 1.80, y - .07, y + .62, 1.18, 1.222, M["top"], .010)
    for s in (-1, 1): wall(f"clerk end{s}", "y", y, y + .6, s * 1.75, s, 0, 1.12, 1, M["oak2"], M["panel2"], cap=RAIL)
    chair("clerk chair", .35, y + 1.0, .22, 1.16, .54, 8, "green"); bx("papers", -.75, -.53, y + .12, y + .43, 1.222, 1.246, M["paper"], .002); bx("papers2", -.72, -.51, y + .16, y + .46, 1.246, 1.252, M["paper"], .001)


def row(k, y, x0=-2.7, x1=2.6):
    """One of counsel's rows: a long sloping desk with a panelled front, and the bench seat behind it."""
    wall(f"row{k} front", "x", x0, x1, y, 1, 0, .94, 6, M["oak2"], M["panel2"]); profile(f"row{k} desk", [(-.50, .900), (.06, 1.00), (.06, 1.035), (-.50, .935)], x0 - .03, x1 + .03, M["top"], lambda a, o, u: (a, y + o, u)); bx(f"row{k} ledge", x0 - .03, x1 + .03, y - .02, y + .085, 1.00, 1.042, M["top"], .008)
    for s in (x0, x1):
        slab(f"row{k} end", [(-.06, 0), (.10, 0), (.10, 1.05), (-.02, 1.05), (-.52, .96), (-.55, .90), (-.46, .84), (-.46, .50), (-1.08, .50), (-1.10, .98), (-1.19, .98), (-1.17, 0)][::1], .055, M["oak2"], Matrix.Translation((s, y, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z"), .010)
    bx(f"row{k} seat", x0, x1, y - 1.05, y - .62, .42, .46, M["top"], .012); b = bx(f"row{k} cushion", x0 + .04, x1 - .04, y - 1.02, y - .63, .46, .51, M["green"], .02, 4); r = bx(f"row{k} back", x0, x1, y - 1.13, y - 1.095, .50, .97, M["oak2"], .012)


def dock():
    x0, x1, y0, y1, f, t, g = DOCK; bx("dock floor", x0, x1, y0, y1, 0, f, M["oak"], .01); wall("dock front", "x", x0, x1, y1, 1, 0, t, 5, M["oak2"], M["panel2"], cap=RAIL)
    for s, x in ((-1, x0), (1, x1)): wall(f"dock side{s}", "y", y0, y1, x, s, 0, t, 3, M["oak2"], M["panel2"], cap=RAIL)
    wall("dock back", "x", x0, x1, y0, -1, 0, t, 5, M["oak2"], M["panel2"], cap=RAIL); zc = t + .072
    for nme, a, b in (("front", (x0, y1), (x1, y1)), ("left", (x0, y0), (x0, y1)), ("right", (x1, y0), (x1, y1))):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = round(L / .78); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for i in range(n):
            s0, s1 = L * i / n + .012, L * (i + 1) / n - .012; p = lambda s, z: (a[0] + d[0] * s, a[1] + d[1] * s, z); bm = bmesh.new(); bm.faces.new([bm.verts.new(q) for q in (p(s0, zc + .012), p(s1, zc + .012), p(s1, g), p(s0, g))]); o = mesh(f"dock glass {nme}{i}", bm, M["glass"]); o.visible_shadow = False
            for s in (s0, s1): cyl(f"dock glass edge {nme}{i}", .0045, p(s, zc + .012), p(s, g), M["edge"], 8)
            for s in (s0 + .10, s1 - .10): q = p(s, zc); bx(f"dock clip {nme}{i}", q[0] - .022, q[0] + .022, q[1] - .022, q[1] + .022, zc - .005, zc + .055, M["steel"], .004)
        cyl(f"dock rail {nme}", .019, (a[0], a[1], g + .01), (b[0], b[1], g + .01), M["steel"])
    for x in (x0, x1):
        for y in (y0, y1): cyl("dock post", .022, (x, y, t), (x, y, g + .02), M["steel"])
    bx("dock seat", x0 + .25, x1 - .25, y0 + .22, y0 + .66, f + .41, f + .45, M["top"], .012); bx("dock seat back", x0 + .25, x1 - .25, y0 + .14, y0 + .18, f + .50, f + .98, M["oak2"], .012)
    for s in (x0 + .32, 0, x1 - .32): bx("dock seat leg", s - .03, s + .03, y0 + .24, y0 + .62, f, f + .41, M["oak2"], .006)


def jury():
    """Two rising rows of twelve seats along the right wall."""
    for k, (x, z) in enumerate(((4.55, .18), (5.55, .55))): bx(f"jury floor{k}", x - .15, X1, -.9, 4.3, 0, z, M["oak"], .01); wall(f"jury front{k}", "y", -.9, 4.3, x - .15, -1, 0, z + .78, 7, M["oak2"], M["panel2"], cap=RAIL); bx(f"jury ledge{k}", x - .24, x + .06, -.92, 4.32, z + .84, z + .875, M["top"], .01)
    for k, (x, z) in enumerate(((5.02, .18), (5.98, .55))):
        for i in range(6): y = -.45 + i * .86; bx(f"jury seat{k}{i}", x - .24, x + .16, y - .24, y + .24, z + .42, z + .48, M["green"], .03, 4); o = bx(f"jury back{k}{i}", x + .17, x + .22, y - .23, y + .23, z + .50, z + .98, M["green"], .022, 4)


def witness():
    x0, x1, y0, y1 = -4.95, -3.75, 2.55, 3.75; bx("witness floor", x0, x1, y0, y1, 0, .42, M["oak"], .01)
    wall("witness front", "y", y0, y1, x1, 1, 0, 1.46, 2, M["oak2"], M["panel2"], cap=RAIL); wall("witness side", "x", x0, x1, y0, -1, 0, 1.46, 2, M["oak2"], M["panel2"], cap=RAIL); bx("witness ledge", x1 - .26, x1 + .07, y0, y1, 1.53, 1.565, M["top"], .01); bx("witness book", x1 - .20, x1 - .04, y0 + .5, y0 + .62, 1.565, 1.60, M["black"], .004)


def gallery():
    """The public seats at the back, seen only as near, soft shapes."""
    for k, y in enumerate((-7.55, -8.45)): bx(f"pew{k} seat", -3.4, 2.7, y - .42, y, .42, .46, M["top"], .012); bx(f"pew{k} back", -3.4, 2.7, y - .47, y - .43, .46, .95, M["oak2"], .012); bx(f"pew{k} cap", -3.4, 2.7, y - .50, y - .40, .94, .985, M["top"], .012)
    for k, y in enumerate((-7.55, -8.45)):
        for x in (-3.4, 2.7): slab(f"pew{k} end", [(0, 0), (-.50, 0), (-.54, .99), (-.40, 1.0), (-.36, .66), (-.02, .60), (.02, .50)], .06, M["oak2"], Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z"), .012)


def clock(x, y, z, hours=10.0, minutes=31.0, r=.24):
    """A plain round wall clock in an oak ring: strokes, no name."""
    cyl("clock case", r + .035, (x, y, z), (x, y - .07, z), M["oak2"], 64, r + .030); cyl("clock face", r, (x, y - .060, z), (x, y - .074, z), M["face"], 64)
    def hand(n, L, w, a, d): a = math.radians(a); o = slab(n, [(-w / 2, -L * .18), (w / 2, -L * .18), (w / 2 * .7, L), (-w / 2 * .7, L)], .004, M["black"], Matrix.Translation((x, y - .078 - d, z)) @ Matrix.Rotation(a, 4, "Y"), .0015, 1); return o
    for i in range(60): big = i % 5 == 0; a = math.radians(i * 6); L = r * (.13 if big else .05); m = Matrix.Translation((x, y - .0745, z)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation((0, 0, r * .93 - L)); w = .0095 if big else .003; slab("clock stroke", [(-w / 2, 0), (w / 2, 0), (w / 2, L), (-w / 2, L)], .002, M["black"], m, 0.0003, 1)
    hand("clock hour", r * .52, .020, 30 * (hours % 12 + minutes / 60), 0); hand("clock minute", r * .80, .013, 6 * minutes, .006); cyl("clock boss", .013, (x, y - .07, z), (x, y - .092, z), M["black"])


def materials():
    V = dict(contrast=.62, rough=(.30, .48), coat=.28, tone_var=.14, figure=.032, stretch=20.0); M.clear()
    M.update(oak=mt.veneer("dark oak", (.118, .058, .026), "Z", **V), panel=mt.veneer("dark oak panels", (.138, .068, .030), "Z", **V), oak2=mt.veneer("oak", (.205, .108, .047), "X", **V), panel2=mt.veneer("oak panels", (.235, .126, .056), "Z", **V), top=mt.veneer("oak tops", (.250, .138, .062), "X", **dict(V, rough=(.24, .44), grain_rough=True, scratch=1.0, kick=0.0)),
             red=mt.leather("red leather", (.150, .016, .011), .46), green=mt.leather("green leather", (.020, .062, .034), .50), brass=mt.dark_metal("old brass"), gilt=mt.veneer("shield oak", (.33, .185, .075), "Z", **V), wall=mt.plaster("painted wall", (.50, .52, .40), bump=.05), white=mt.plaster("old white", (.66, .64, .56), grime=.25, bump=.03), ceiling=mt.plaster("ceiling", (.62, .60, .52), bump=.02),
             stone=mt.plaster("worn stone", (.20, .20, .19), bump=.06), stairwall=mt.plaster("stair paint", (.21, .24, .22), bump=.05), blue=mt.satin("blue card", (.030, .050, .085), (.55, .75)), card=mt.satin("grey card", (.30, .31, .30), (.6, .8)), floor=mt.boards("old boards"), carpet=mt.carpet("red carpet", (.075, .020, .018)), glass=mt.glass("dock glass", (.90, .955, .935), .045), pane=mt.glass("window pane", (.93, .96, .97), .02, .08), edge=mt.satin("glass edge", (.10, .34, .26), (.12, .2)), steel=mt.satin("steel", (.50, .51, .52), (.24, .36), 1.0), paper=mt.satin("paper", (.74, .71, .63), (.8, .9)),
             shade=mt.satin("lamp shade", (.045, .050, .046), (.28, .40)), black=mt.satin("black", (.012, .012, .013), (.4, .6)), face=mt.satin("clock white", (.78, .77, .70), (.4, .5)), bulb=mt.glow("bulb", WARM, 30.0), sky=mt.sky("winter sky"), far=mt.matte("far trees", (.03, .035, .045), air=(.34, .42, .52)))


def build(cast=True):
    materials(); room(); bench(); clerk(); row(0, 1.95); row(1, .55); row(2, -.85); dock(); jury(); witness(); gallery(); clock(1.72, Y1, 5.42, r=.29)
    l = bpy.data.lights.new("sun", "SUN"); l.energy, l.color, l.angle = SUN_W, (1.0, .955, .87), math.radians(SUN_ANGLE); o = bpy.data.objects.new("sun", l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = Vector(SUN).to_track_quat("-Z", "Y").to_euler(); o.location = (X0 - 8, -3, 8)
    area("bounce", (4.8, -2.0, 6.6), (5.0, 9.0), 110.0, (.93, .95, 1.0), (0, math.radians(28), 0))                                                  # the pale ceiling and far wall send the day back
    for n, p in dict(fx_rows=(0, 1.6, 1.0), fx_chair=(0, BENCH_Y + 1.4, 2.4), fx_dock=(-.2, DOCK[3], 2.2), fx_door=(X0, (DOOR[0] + DOOR[1]) / 2, 1.2), fx_reports=(.02, BENCH_Y + .62, CAP - .10)).items(): e = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(e); e.location = p
    bpy.context.scene.cycles.transparent_max_bounces = 24


def frame_metadata(name, sc, res):
    """Beside a finished picture: its depth, what stands behind its near things, and the dock once more when the sun has gone."""
    import setkit
    import drive_night_depth as D
    where = os.path.join(HERE, "..", "..", "out", "stages", "court"); stem = f"final_{name}"; spp = int(os.environ.get("COURT_SPP", 24)); rr = (sc.render.resolution_x, sc.render.resolution_y)
    D.save(where, stem, "court")
    near = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.name.startswith(NEAR.get(name, ("-",)))]
    if near:
        for o in near: o.hide_render = True
        setkit.render(os.path.join(where, stem + "_bare.png"), max(8, spp // 2), rr, exposure=EXPOSURE, noise_threshold=NOISE_THRESHOLD * 1.5); D.save(where, stem + "_bare", "court")
        for o in near: o.hide_render = False
    if name == "dock": bpy.data.objects["sun"].hide_render = True; setkit.render(os.path.join(where, stem + ".dim.png"), spp, rr, exposure=EXPOSURE, noise_threshold=NOISE_THRESHOLD); bpy.data.objects["sun"].hide_render = False
    return None
