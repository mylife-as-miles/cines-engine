"""suitcase_hall_open: 1.06b, the door opens before Maria and the blue of the street comes in over the tiles.

In Blender (ALSO=1, called by romania_table_layers.install for the camera `door_open`): the hall once for every picture in which the leaf moves, she
herself gone from the camera's eye only, so that her shadow and her dark are there; and she alone at a few moments, the door as far open as it is then.
At the desk:  <gfx python> -I suitcase_hall_open.py <folder> <out.mp4|out.png> [gold=1 blue=1 homes=1] [seconds=4.2] [at=3.0] [push=0.03]
lays her over the hall and makes the clip, with the film's glow, print and grain."""
import json
import math
import os
import subprocess
import sys

import numpy as np

FPS, BEGINS, LASTS, FROM, TO = 24, 0.30, 2.05, 13.0, 88.0           # the leaf: seconds, degrees
SHE = (1.30, 3.50)                                                 # her weight goes on to the front foot between these seconds
STOPS = (0.0, 0.32, 0.55, 0.78, 1.0)                               # where she is drawn, as shares of the way from the first picture to SHE[1]
ease = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1))


def turned(s):
    """Degrees the door is open s seconds after the start: pulled, quick in the middle, slowing by itself."""
    q = np.clip((s - BEGINS) / LASTS, 0, 1)
    return FROM + (TO - FROM) * float(ease(q ** 0.82))


def hers(s):
    return float(ease((s - SHE[0]) / (SHE[1] - SHE[0])))


def shoot(c, path, samples, res, tmp, threshold=None):
    import bpy
    import home_people
    import romania_table_layers as la
    import suitcase_hall_room as room
    sc, vl = bpy.context.scene, bpy.context.view_layer
    r, cy = sc.render, sc.cycles
    out = os.environ.get("OPEN_TO") or path.replace(".png", "_open")
    os.makedirs(out, exist_ok=True)
    who = next(iter(home_people.HERE.values()))
    leaf = [o for o in bpy.data.objects if o.get("leaf") and o.parent is None]
    hinge = bpy.data.objects.new("leaf_turn", None)
    sc.collection.objects.link(hinge)
    hinge.location = (*room.HINGE, 0)
    hinge.rotation_euler.z = math.radians(88.0)                    # as it was built
    bpy.context.view_layer.update()
    for o in leaf:
        o.parent, o.matrix_parent_inverse = hinge, hinge.matrix_world.inverted()
    last = int(round((BEGINS + LASTS) * FPS)) + 1
    for f in range(-1, last + 2):
        hinge.rotation_euler.z = math.radians(turned(f / FPS))
        hinge.keyframe_insert("rotation_euler", index=2, frame=f + 10)
    for g, names in {"gold": ("lamp", "hall"), "homes": ("homes", "sky")}.items():
        for o in bpy.data.objects:
            if o.type in ("LIGHT", "MESH") and o.lightgroup in names:
                la.group(g, o)
    for o in bpy.data.objects:
        if o.type in ("LIGHT", "MESH") and o.lightgroup and o.lightgroup not in ("gold", "homes"):
            la.group("blue", o)
    was = [g.name for g in vl.lightgroups]
    for n in was:
        if n not in ("gold", "blue", "homes"):
            vl.lightgroups.remove(vl.lightgroups[n]) if hasattr(vl.lightgroups, "remove") else None
    groups = {n: f"Combined_{n}" for n in ("gold", "blue", "homes")}
    r.engine, cy.device, cy.use_denoising, cy.use_light_tree, r.use_persistent_data = "CYCLES", "CPU", False, True, True
    vl.cycles.denoising_store_passes = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = *res, 100
    r.image_settings.file_format = "PNG"
    cy.samples, cy.use_adaptive_sampling = samples, bool(threshold)
    if threshold:
        cy.adaptive_threshold, cy.adaptive_min_samples = threshold, max(6, samples // 2)
    r.use_motion_blur, r.motion_blur_shutter = True, 0.5
    body = [o for o in who.objects if not o.get("never_rendered")]
    for o in body:
        o.visible_camera = False
        o.cycles.use_motion_blur = False
    who.second(0.5)
    step = int(os.environ.get("STEP", "1"))
    first = max(0, int(BEGINS * FPS) - 1)
    for f in [0, *range(first + 1, last + 1, step), last]:         # 0: as long as nothing moves
        p = os.path.join(out, f"hall_{f:03d}.npz")
        if os.path.exists(p):
            continue
        sc.frame_set(f + 10)
        L = la._passes(groups, res, tmp, tuple(groups))
        np.savez(p, **{n: np.minimum(a, 6.0e4).astype(np.float16) for n, a in L.items()})
        print(f"HALL {f}", flush=True)
    r.use_motion_blur, r.film_transparent = False, True
    rest = [o for o in sc.objects if o.type not in ("EMPTY", "CAMERA") and not o.hide_render and o.visible_camera]
    for o in rest:
        o.visible_camera = False
    for o in body:
        o.visible_camera = True
    cy.samples = samples * 2
    for i, q in enumerate(STOPS):
        p = os.path.join(out, f"she_{i}.npz")
        if os.path.exists(p):
            continue
        s = q * SHE[1]
        who.second(hers(s))
        sc.frame_set(min(last, int(round(s * FPS))) + 10)
        L = la._passes({**groups, "m_alpha": "Alpha"}, res, tmp, (*groups, "m_alpha"))
        np.savez(p, **{n: np.minimum(a, 6.0e4).astype(np.float16) for n, a in L.items()})
        print(f"SHE {i} at {s:.2f} s", flush=True)
    json.dump(dict(last=last, step=step, res=list(res), exposure=c.get("exposure", 0.0)), open(os.path.join(out, "shot.json"), "w"))


def main(argv):
    import cv2
    import romania_table_layers as la
    import romania_table_move as mv
    src, dst = argv[:2]
    arg = dict(a.split("=", 1) for a in argv[2:])
    J = json.load(open(os.path.join(src, "shot.json")))
    gain = {n: np.float32([float(v) for v in arg.get(n, "1").split(",")]) for n in ("gold", "blue", "homes")}
    secs, push = float(arg.get("seconds", 4.2)), float(arg.get("push", 0.0))
    light = lambda Z: sum(Z[n].astype(np.float32) * gain[n] for n in gain)
    have = sorted(int(f[5:8]) for f in os.listdir(src) if f.startswith("hall_"))
    halls, shes = {}, []
    for i in range(len(STOPS)):
        Z = np.load(os.path.join(src, f"she_{i}.npz"))
        shes.append(np.dstack([light(Z), Z["m_alpha"][..., 0].astype(np.float32)]))

    def hall(f):
        a = max([h for h in have if h <= f] or [have[0]])
        b = min([h for h in have if h >= f] or [have[-1]])
        if a == 0 and b > 0 and f < BEGINS * FPS:
            b = 0
        for h in (a, b):
            if h not in halls:
                if len(halls) > 4:
                    halls.pop(next(iter(halls)))
                halls[h] = light(np.load(os.path.join(src, f"hall_{h:03d}.npz")))
        q = (f - a) / max(1, b - a)
        return halls[a] * (1 - q) + halls[b] * q

    def frame(s):
        x = np.clip(s / SHE[1], 0, 1)
        i = int(np.clip(np.searchsorted(STOPS, x, "right") - 1, 0, len(STOPS) - 2))
        q = float(ease((x - STOPS[i]) / (STOPS[i + 1] - STOPS[i])))
        h = shes[i] * (1 - q) + shes[i + 1] * q
        lin = hall(s * FPS) * (1 - h[..., 3:]) + h[..., :3]
        z = 1.02 + push * float(mv.curve(int(secs * FPS) + 1)[min(int(s * FPS), int(secs * FPS))])
        w_, h_ = 1920, 1080
        k = w_ / lin.shape[1] * z
        M = np.float32([[k, 0, w_ / 2 - k * lin.shape[1] * 0.5], [0, k, h_ / 2 - k * lin.shape[0] * 0.5]])
        lin = cv2.warpAffine(np.minimum(lin, 30), M, (w_, h_), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return la.sharp(la.picture(np.maximum(lin, 0), J["exposure"], seed=int(s * FPS)))
    if dst.endswith(".png"):
        la.write(frame(float(arg.get("at", 3.2))), dst)
        la.luma(la.graded(dst))
        return
    p = end = None
    for i in range(int(round(secs * FPS))):
        px = frame(i / FPS)
        if p is None:
            end = la.Finish(dst, px)
            p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-", "-vf", end.vf + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", *mv.ENCODE, dst], stdin=subprocess.PIPE)
        p.stdin.write(end.glow(px).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg failed")
    print(f"FILM {dst}", flush=True)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main(sys.argv[1:])
