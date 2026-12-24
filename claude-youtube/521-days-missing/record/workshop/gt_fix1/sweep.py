import os, sys, math
FILM = "/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, os.path.join(FILM, "..", "noir-kit"))
sys.path.insert(0, os.path.join(FILM, "scenes", "stages"))
import bpy  # noqa
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import setkit as sk
sk.reset()
import game_table as gt
if sys.argv[-4:-3] == ["sil"]: gt.RING_R = float(sys.argv[-1])
gt.build(cast=False)
sc = bpy.context.scene
W, H = 1280, 720
sc.render.resolution_x, sc.render.resolution_y = W, H
TOP = gt.TOP
pawns = gt.S["pawns"]
dg = bpy.context.evaluated_depsgraph_get()
verts = {p.name: [p.matrix_world @ v.co for v in list(p.data.vertices)[::5]] for p in pawns}


def setcam(loc, aim, lens, sx=0.0, sy=0.0):
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(loc, aim, lens=lens)
    cam.data.shift_x, cam.data.shift_y = sx, sy
    bpy.context.view_layer.update()


def box(name):
    pts = [world_to_camera_view(sc, sc.camera, v) for v in verts[name]]
    return min(p.x for p in pts) * W, max(p.x for p in pts) * W, (1 - max(p.y for p in pts)) * H, (1 - min(p.y for p in pts)) * H


mode = sys.argv[sys.argv.index("--") + 1]
if mode == "ring":
  for el in (21, 23, 25):
    print("elev", el)
    for az in range(208, 246, 2):
        loc = gt._orbit_cam((0, 0, TOP), az, gt.RING_D, el)
        setcam(loc, (0, 0, TOP + gt.RING_AIM_Z), gt.RING_LENS, gt.RING_SHIFT_X)
        b = {p.name: box(p.name) for p in pawns}
        worst = 99
        bad = []
        ks = list(b)
        for i, a in enumerate(ks):
            for c in ks[i + 1:]:
                A, B = b[a], b[c]
                ox = min(A[1], B[1]) - max(A[0], B[0])
                oy = min(A[3], B[3]) - max(A[2], B[2])
                if oy > 0:
                    worst = min(worst, -ox)
                    if ox > -6:
                        bad.append((a[5:], c[5:], round(ox)))
        if worst > -8: print(az, "min x-gap among vertically overlapping pairs", round(worst, 1), bad)
if mode == "sil":
    import numpy as np
    az, el, R = float(sys.argv[-3]), float(sys.argv[-2]), float(sys.argv[-1])
    loc = gt._orbit_cam((0, 0, TOP), az, gt.RING_D, el)
    setcam(loc, (0, 0, TOP + gt.RING_AIM_Z), gt.RING_LENS, gt.RING_SHIFT_X)
    sil = {}
    for p in pawns:
        pts = [world_to_camera_view(sc, sc.camera, p.matrix_world @ v.co) for v in p.data.vertices]
        rows = {}
        for q in pts:
            y = int((1 - q.y) * H)
            x = q.x * W
            lo, hi = rows.get(y, (1e9, -1e9))
            rows[y] = (min(lo, x), max(hi, x))
        sil[p.name] = rows
    ks = list(sil)
    for i, a in enumerate(ks):
        for c in ks[i + 1:]:
            best = -1e9
            for y, (l1, h1) in sil[a].items():
                for dy in (-1, 0, 1):
                    if y + dy in sil[c]:
                        l2, h2 = sil[c][y + dy]
                        best = max(best, min(h1, h2) - max(l1, l2))
            if best > -6:
                print(" close", a, c, "max row overlap px", round(best, 1))
    print("done", az, el)
if mode == "shadow":
    po = gt.slot(gt.ODD)
    u = po.normalized()
    t = Vector((-u.y, u.x, 0.0))
    res = []
    for alpha in (24, 30, 36):
        for el in (26, 30, 34, 38):
            for D in (0.55, 0.65, 0.75):
                for ain in (0.03, 0.06, 0.09):
                    for lens in (50, 58):
                        d = (u * math.cos(math.radians(alpha)) + t * math.sin(math.radians(alpha))).normalized()
                        aim = po - u * ain
                        loc = aim + d * D * math.cos(math.radians(el))
                        loc = Vector((loc.x, loc.y, TOP + 0.02 + D * math.sin(math.radians(el))))
                        setcam(tuple(loc), (aim.x, aim.y, TOP + 0.02), lens)
                        b = {p.name: box(p.name) for p in pawns}
                        cut = [k for k, v in b.items() if (v[0] < 3 or v[1] > W - 3 or v[2] < 3 or v[3] > H - 3)
                               and not (v[1] < 0 or v[0] > W or v[3] < 0 or v[2] > H)]
                        need = [f"pawn_{gt.ODD - 1}", f"pawn_{gt.ODD}", f"pawn_{gt.ODD + 1}"]
                        inside = all(b[k][0] > 20 and b[k][1] < W - 20 and b[k][2] > 20 and b[k][3] < H - 20 for k in need)
                        pc = world_to_camera_view(sc, sc.camera, Vector((0, 0, TOP)))
                        pcin = 0.08 < pc.x < 0.92 and 0.08 < pc.y < 0.92
                        odd_h = b[f"pawn_{gt.ODD}"][3] - b[f"pawn_{gt.ODD}"][2]
                        if not cut and inside and pcin:
                            res.append((odd_h, alpha, el, D, ain, lens))
    res.sort(reverse=True)
    for r in res[:25]:
        print(r)
    print(len(res))
if mode == "shadow2":
    po = gt.slot(gt.ODD)
    u = po.normalized()
    t = Vector((-u.y, u.x, 0.0))
    res = []
    for alpha in (18, 22, 26, 30, 34, 38):
        for el in (24, 26, 28, 30):
            for D in (0.5, 0.55, 0.6, 0.65, 0.7, 0.75):
                for ain in (0.04, 0.06, 0.08):
                  for at in (-0.03, 0.0, 0.03):
                    for lens in (55, 60):
                        d = (u * math.cos(math.radians(alpha)) + t * math.sin(math.radians(alpha))).normalized()
                        aim = po - u * ain + t * at
                        loc = aim + d * D * math.cos(math.radians(el))
                        loc = Vector((loc.x, loc.y, TOP + 0.02 + D * math.sin(math.radians(el))))
                        setcam(tuple(loc), (aim.x, aim.y, TOP + 0.02), lens)
                        b = {p.name: box(p.name) for p in pawns}
                        M = 22
                        bad = [k for k, v in b.items() if (v[0] < M or v[1] > W - M or v[2] < M or v[3] > H - M)
                               and not (v[1] < 0 or v[0] > W or v[3] < 0 or v[2] > H)]
                        need = [f"pawn_{gt.ODD - 1}", f"pawn_{gt.ODD}", f"pawn_{gt.ODD + 1}"]
                        if bad or any(k not in b for k in need):
                            continue
                        pc = world_to_camera_view(sc, sc.camera, Vector((0, 0, TOP)))
                        if not (0.1 < pc.x < 0.9 and 0.1 < pc.y < 0.9):
                            continue
                        okt = True
                        for j, sgn in ((gt.ODD, -1), (gt.ODD - 1, 1), (gt.ODD + 1, 1)):
                            pj = gt.slot(j)
                            tip = pj + pj.normalized() * 0.045 * sgn
                            q = world_to_camera_view(sc, sc.camera, Vector((tip.x, tip.y, TOP)))
                            if not (0.05 < q.x < 0.95 and 0.06 < q.y < 0.94):
                                okt = False
                        if not okt:
                            continue
                        cam_inv = sc.camera.matrix_world.inverted()
                        dep = [-(cam_inv @ Vector((gt.slot(j).x, gt.slot(j).y, TOP + 0.02))).z for j in (gt.ODD - 1, gt.ODD, gt.ODD + 1)]
                        if max(dep) - min(dep) > 0.10:
                            continue
                        vis = [k for k, v in b.items() if not (v[1] < 0 or v[0] > W or v[3] < 0 or v[2] > H)]
                        ov = 0
                        for i, a in enumerate(vis):
                            for c in vis[i + 1:]:
                                A, B = b[a], b[c]
                                ox = min(A[1], B[1]) - max(A[0], B[0])
                                oy = min(A[3], B[3]) - max(A[2], B[2])
                                if ox > 0 and oy > 0:
                                    ov += ox * oy
                        oh = b[f"pawn_{gt.ODD}"][3] - b[f"pawn_{gt.ODD}"][2]
                        res.append((round(ov), round(oh), alpha, el, D, ain, at, lens, len(vis), round(max(dep) - min(dep), 3)))
    res.sort(key=lambda r: (r[0] > 300, -r[1]))
    for r in res[:30]:
        print(r)
    print(len(res))
if mode == "pair":
    im = gt.INSERT_MID
    out = []
    for az in range(30, 100, 4):
        for D in (0.40, 0.48, 0.56):
            for h in (0.08, 0.11, 0.14):
                for lens in (70, 85):
                  for aoff in (-0.02, 0.0, 0.02):
                    side = Vector((-math.sin(math.radians(az)), math.cos(math.radians(az)), 0))
                    loc = im + gt.polar(D, az)
                    aim = im + side * aoff
                    setcam((loc.x, loc.y, TOP + h), (aim.x, aim.y, TOP + 0.021), lens)
                    b = {p.name: box(p.name) for p in pawns}
                    vis = {k: v for k, v in b.items() if not (v[1] < 0 or v[0] > W or v[3] < 0 or v[2] > H)}
                    cut = [k for k, v in vis.items() if v[0] < 20 or v[1] > W - 20 or v[2] < 15 or v[3] > H - 15]
                    if cut:
                        continue
                    s0, s1 = vis.get("pawn_0"), vis.get("pawn_1")
                    if not s0 or not s1:
                        continue
                    sep = abs((s0[0] + s0[1]) / 2 - (s1[0] + s1[1]) / 2)
                    hh = max(s0[3] - s0[2], s1[3] - s1[2])
                    ov = 0
                    ks = list(vis)
                    for i, a in enumerate(ks):
                        for c in ks[i + 1:]:
                            A, B = vis[a], vis[c]
                            ox = min(A[1], B[1]) - max(A[0], B[0])
                            oy = min(A[3], B[3]) - max(A[2], B[2])
                            if ox > 0 and oy > 0 and ("pawn_0" in (a, c) or "pawn_1" in (a, c)):
                                ov += ox * oy
                    if 100 < sep < 380 and 200 < hh < 420:
                        out.append((round(ov), round(sep), round(hh), az, D, h, lens, aoff, len(vis)))
    out.sort(key=lambda r: (r[0], -r[2]))
    for r in out[:25]:
        print(r)
    print(len(out))
if mode == "pair2":
    im = gt.INSERT_MID
    for az in (82, 86, 90, 94):
        for h in (0.12, 0.15, 0.18):
            for D in (0.44, 0.50):
                loc = im + gt.polar(D, az)
                setcam((loc.x, loc.y, TOP + h), (im.x, im.y, TOP + 0.021), 70)
                b = {p.name: box(p.name) for p in pawns}
                vis = {k: v for k, v in b.items() if not (v[1] < 0 or v[0] > W or v[3] < 0 or v[2] > H)}
                cut = [k for k, v in vis.items() if v[0] < 20 or v[1] > W - 20 or v[2] < 15 or v[3] > H - 15]
                worst = []
                for o in vis:
                    if o in ("pawn_0", "pawn_1"):
                        continue
                    for s_ in ("pawn_0", "pawn_1"):
                        A, B = vis[o], vis[s_]
                        ox = min(A[1], B[1]) - max(A[0], B[0])
                        oy = min(A[3], B[3]) - max(A[2], B[2])
                        if ox > -10 and oy > -10:
                            worst.append((o, s_, round(ox), round(oy)))
                print(az, h, D, "cut" if cut else "", [(k, [round(x) for x in v[:4]]) for k, v in vis.items()], worst)
if mode == "cards":
    c = gt.CAMERAS["ring"]
    setcam(c["loc"], c["aim"], c["lens"], c["shift_x"])
    for az, r, tw in ((330, 0.30, 100), (325, 0.31, 80), (335, 0.29, 120), (320, 0.30, 60), (130, 0.30, 230)):
        a = math.radians(tw)
        fwd = Vector((-math.sin(a), math.cos(a), 0))
        side = Vector((math.cos(a), math.sin(a), 0))
        at = gt.polar(r, az)
        pts = []
        for ds, df in ((0, 0), (0.072, 0.012), (0.128, -0.006)):
            q = at + side * ds + fwd * df
            for cx, cy in ((-0.045, -0.045), (0.045, 0.045), (-0.045, 0.045), (0.045, -0.045)):
                pts.append(world_to_camera_view(sc, sc.camera, Vector((q.x + cx, q.y + cy, TOP))))
        print(az, r, tw, "x", round(min(p.x for p in pts) * W), round(max(p.x for p in pts) * W), "y",
              round((1 - max(p.y for p in pts)) * H), round((1 - min(p.y for p in pts)) * H))
