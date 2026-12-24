"""Sweep candidate cameras for the game table (projection only, no render)."""
import math
import os
import sys

FILM = "/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, os.path.join(FILM, "..", "noir-kit"))
sys.path.insert(0, os.path.join(FILM, "scenes", "stages"))
import bpy  # noqa
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import setkit as sk

sk.reset()
import game_table as gt
gt.build(cast=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
TOP = gt.TOP


def setcam(loc, aim, lens, shift=0.0):
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(loc, aim, lens=lens)
    cam.data.shift_y = shift
    bpy.context.view_layer.update()


def px(p):
    q = world_to_camera_view(sc, sc.camera, Vector(p))
    return (round(q.x, 3), round(1 - q.y, 3))


def pawn_px(ob):
    c = Vector((ob.location.x, ob.location.y, TOP))
    h = ob["height"]
    return px(c), px(c + Vector((0, 0, h)))


mode = sys.argv[sys.argv.index("--") + 1]
P = gt.S["pawns"]
if mode == "shadow":
    po = gt.slot(gt.ODD)
    u = po.normalized()
    t = Vector((-u.y, u.x, 0.0))
    for alpha in (25, 35, 45):
        for D in (0.36, 0.42):
            for h in (0.10, 0.13):
                d = (t * math.cos(math.radians(alpha)) + u * math.sin(math.radians(alpha))).normalized()
                loc = po + d * D
                loc.z = TOP + h
                aim = po - u * 0.018 + Vector((0, 0, TOP + 0.02))
                setcam(loc, aim, 70)
                b, tp = pawn_px(P[gt.ODD])
                tip = px((po.x - u.x * 0.045, po.y - u.y * 0.045, TOP))
                s3 = pawn_px(P[3])
                s5 = pawn_px(P[5])
                print(f"a{alpha} D{D} h{h}: odd {b} top {tp} wrongtip {tip} | s3 {s3} | s5 {s5}")
elif mode == "pair":
    a, b = gt.slot(0), gt.slot(1)
    mid = (a + b) / 2
    u = mid.normalized()
    for az in (20, 35, 50):
        for D in (0.40, 0.48):
            for h in (0.14, 0.18):
                loc = mid + Vector((math.cos(math.radians(18 + az)), math.sin(math.radians(18 + az)), 0)) * D
                loc.z = TOP + h
                aim = mid + Vector((0, 0, TOP + 0.02))
                setcam(loc, aim, 85)
                print(f"az{az} D{D} h{h}: p0 {pawn_px(P[0])} p1 {pawn_px(P[1])} p2 {pawn_px(P[2])} p9 {pawn_px(P[9])} p8 {pawn_px(P[8])}")
elif mode == "ring":
    for D, h, lens, shift, off in ((0.70, 0.20, 26, -0.06, 0.06), (0.74, 0.19, 26, -0.05, 0.06), (0.70, 0.22, 26, -0.075, 0.06), (0.66, 0.21, 24, -0.07, 0.05)):
        loc = gt.polar(D, 226.0)
        loc.z = TOP + h
        aim = gt.polar(off, 136.0)
        aim.z = TOP + h
        setcam(loc, aim, lens, shift)
        ys = [pawn_px(p)[0][1] for p in P]
        xs = [pawn_px(p)[0][0] for p in P]
        print(f"D{D} h{h} f{lens} s{shift}: pawn base y {min(ys)}-{max(ys)} x {min(xs)}-{max(xs)}; socket top "
              f"{px((0, 0, gt.S['top_z'] + 0.042))} mouth {px((0.074, 0, gt.S['mouth_z']))} {px((-0.074, 0, gt.S['mouth_z']))}"
              f" table near edge {px(tuple(gt.polar(0.55, 226.0, TOP)))}")
elif mode == "two":
    for az, D, h, lens in ((242, 0.46, 0.09, 60), (246, 0.46, 0.09, 60), (250, 0.46, 0.095, 60), (246, 0.50, 0.10, 60)):
        loc = gt.PAIR_C + gt.polar(D, az)
        loc.z = TOP + h
        aim = gt.PAIR_C * 0.92
        aim.z = TOP + 0.022
        setcam(loc, aim, lens)
        g, o = gt.S["pair"]
        ring = [pawn_px(p)[0] for i, p in enumerate(P) if i not in (6, 7)]
        print(f"az{az} D{D} h{h}: girl {pawn_px(g)} other {pawn_px(o)} ring y {min(r[1] for r in ring)}-{max(r[1] for r in ring)}"
              f" x {min(r[0] for r in ring)}-{max(r[0] for r in ring)}")
elif mode == "ring_out":
    L = gt.LONER_AT
    for az, D, h, lens, k in ((185, 0.38, 0.045, 50, 0.4), (195, 0.38, 0.05, 50, 0.4), (175, 0.40, 0.05, 50, 0.45)):
        loc = L + gt.polar(D, az)
        loc.z = TOP + h
        aim = L * k
        aim.z = TOP + 0.03
        setcam(loc, aim, lens)
        ring = [pawn_px(p)[0] for i, p in enumerate(P) if i != 6]
        print(f"az{az} D{D} h{h} k{k}: loner {pawn_px(bpy.data.objects['loner'])} ring x {min(r[0] for r in ring)}-"
              f"{max(r[0] for r in ring)} y {min(r[1] for r in ring)}-{max(r[1] for r in ring)} lamp mouth {px((0, 0, gt.S['mouth_z']))}"
              f" deck {px(tuple(bpy.data.objects['cards_deck'].location))}")
