"""Framing check for the girl_room stage without rendering: build it as shoot.py does, then for each camera print
the stage's own framing report and a character map of what each part of the frame sees (ray casts, glass skipped,
haze removed). Writes nothing to disk."""
import os
import sys

ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, os.path.join(ROOT, "..", "noir-kit"))
sys.path.insert(0, os.path.join(ROOT, "scenes"))
sys.path.insert(0, os.path.join(ROOT, "scenes", "stages"))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
cams = args[0].split(",") if args and args[0] != "-" else None
EXTRA = {}
if len(args) > 1:
    import json
    EXTRA = json.load(open(args[1]))
COLS, ROWS = 96, 27
WEDGE = None
RECV = ("floor", "bed_frame", "comforter", "throw")

CODE = [("dusk_backdrop", "s"), ("yard", "s"), ("neighbour", "s"), ("fence", "s"),
        ("shade", "="), ("win_", "#"), ("hall_dome", "*"), ("hall_canopy", "*"), ("room_dome", "*"), ("room_canopy", "*"),
        ("hall_", "w"), ("wall_", "w"), ("ceiling", "^"), ("floor", "."), ("rug", ","), ("base", "_"),
        ("switch", "_"), ("outlet", "_"),
        ("comforter", "C"), ("throw", "T"), ("pillow", "P"), ("headboard", "B"), ("bed_", "B"), ("mattress", "B"),
        ("desk", "D"), ("lamp", "L"), ("cable", "~"), ("charger", "~"), ("book", "k"), ("notebook", "k"),
        ("stand_book", "k"), ("bottle", "o"), ("stand", "n"), ("chair", "h"), ("jacket", "J"), ("pack", "K"),
        ("door_", "d"), ("jamb", "|"), ("stop_", "|"), ("casing", "|"), ("closet", "c")]


def code(name):
    for pre, c in CODE:
        if name.startswith(pre):
            return c
    return "?"


def grid(sc, cam):
    global WEDGE
    dg = bpy.context.evaluated_depsgraph_get()
    ev = cam.evaluated_get(dg)
    mw = ev.matrix_world
    fr = [mw @ v for v in ev.data.view_frame(scene=sc)]   # TR, BR, BL, TL
    tr, br, bl, tl = fr
    o = mw.translation
    rows, count, hits = [], {}, {}
    for j in range(ROWS):
        line = []
        fy = (j + 0.5) / ROWS
        for i in range(COLS):
            fx = (i + 0.5) / COLS
            top = tl.lerp(tr, fx)
            bot = bl.lerp(br, fx)
            p = top.lerp(bot, fy)
            d = (p - o).normalized()
            start = o.copy()
            ch = " "
            for _ in range(6):
                ok, loc, nrm, idx, ob, _m = sc.ray_cast(dg, start, d)
                if not ok:
                    break
                if "glass" in ob.name:
                    start = loc + d * 1e-3
                    continue
                ch = code(ob.name)
                hits[ob.name] = hits.get(ob.name, 0) + 1
                if WEDGE is not None and ob.name in RECV:
                    lp = WEDGE.matrix_world.translation
                    to = lp - loc
                    ax = WEDGE.matrix_world.to_3x3() @ Vector((0, 0, -1))
                    cone = (-to.normalized()).dot(ax) >= __import__("math").cos(WEDGE.data.spot_size / 2)
                    s0 = loc + nrm * 2e-3
                    blocked = False
                    for _ in range(6):
                        ok2, l2, _n2, _i2, o2, _m2 = sc.ray_cast(dg, s0, to.normalized(), distance=(lp - s0).length - 0.05)
                        if not ok2:
                            break
                        if "glass" in o2.name or o2.name.startswith("hall_dome") or o2.name == "room_haze":
                            s0 = l2 + to.normalized() * 1e-3
                            continue
                        blocked = True
                        break
                    if cone and not blocked:
                        ch = "+" if ob.name == "floor" else "@"
                break
            count[ch] = count.get(ch, 0) + 1
            line.append(ch)
        rows.append("".join(line))
    return rows, count, hits


sk.reset()
import girl_room as gr  # noqa: E402
gr.build(cast=False)
for k, v in EXTRA.items():
    v = dict(v)
    for t in ("loc", "aim"):
        v[t] = tuple(v[t])
    gr.CAMERAS[k] = v
    like = {"D": "doorway", "B": "backpack", "W": "window", "C": "cable"}.get(k[0])
    if like:
        if like in gr.TRIMS:
            gr.TRIMS[k] = gr.TRIMS[like]
        for li in gr.CAM_LIGHTS.values():
            if like in li:
                li[k] = li[like]
if EXTRA and cams is None:
    cams = list(EXTRA)
hz = bpy.data.objects.get("room_haze")
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
for n in (cams or list(gr.CAMERAS)):
    c = gr.CAMERAS[n]
    for ob in [ob for ob in bpy.data.objects if ob.type == "CAMERA"]:
        bpy.data.objects.remove(ob)
    focus = c.get("focus")
    focus = focus if focus and focus in bpy.data.objects else None
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=focus, fstop=c.get("fstop", 4.0))
    cam["stage_camera"] = n
    gr.apply_camera(n)
    gr.report_camera(n, (1280, 720))
    if hz is not None:
        hz.hide_viewport = True
    bpy.context.view_layer.update()
    w = bpy.data.objects.get("hall_wedge")
    WEDGE = w if (w is not None and w.data.energy > 0) else None
    globals()["WEDGE"] = WEDGE
    rows, count, hits = grid(sc, cam)
    if hz is not None:
        hz.hide_viewport = False
    print(f"MAP {n} (lens {c.get('lens')}, focus {focus})")
    print("+" + "-" * COLS + "+")
    for r in rows:
        print("|" + r + "|")
    print("+" + "-" * COLS + "+")
    tot = COLS * ROWS
    print("COVER " + ", ".join(f"{k!r} {v * 100 / tot:.0f}%" for k, v in sorted(count.items(), key=lambda kv: -kv[1])))
    print("OBJECTS " + ", ".join(f"{k} {v}" for k, v in sorted(hits.items(), key=lambda kv: -kv[1])[:24]))
