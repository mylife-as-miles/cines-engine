"""People who move, in a picture that is finished: only the small box around them is rendered again, and the clip tool lays it over the still.

    heavy $BPY -I scenes/stages/hospital_bay_living.py -- <shot id> [--res 1280x720] [--spp 24] [--only 0,12,24]

Two ways:
    keys    somebody who sits or stands: the figure's two states (cast_link: second(0) .. second(1)) in a few steps, the camera where the still
            has it. Writes <final>.live.npz; the clip goes through the steps as slowly as it likes (hospital_bay_relight.Life).
    walk    somebody who walks through: every picture of the clip, from the place where the clip's camera really is then
            (hospital_bay_relight.py way <shot id> writes it first). Writes <final>.walk.npz.
The same seed for all steps, so the grain of the render does not crawl.
"""
import importlib
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "..", "noir-kit")]
OUT = os.path.join(HERE, "..", "..", "out", "stages")
TV = tuple(f"tv{k}" for k in range(1, 7))
SHOTS = {
    "0.01a": dict(place="hospital_bay", cam="him", final="final_him_night", who="student", keys=7, apart=("flicker", "phone", "screen", "fill", "side"), clock=(3.35, 47, 9)),
    "2.01a": dict(place="student_room", cam="him", final="final_him_tv", who="student", keys=13, apart=TV),
    "2.04a": dict(place="teaching_lab", cam="him", final="final_him_day", who="student", keys=9, apart=("day", "sky")),
    "2.08a": dict(place="lockers", cam="wide", final="final_wide_night", who="student", keys=9, apart=tuple(f"t{k}" for k in range(1, 9))),
    "2.20a": dict(place="pavement", cam="empty", final="final_empty_one_in_the_morning", who="student", walk=((4.6, 14.2), (1.2, 22.4)), spp=48),
    "2.27b": dict(place="hospital_bay", cam="him_far", final="final_him_far_night", who="student", keys=7, apart=("flicker", "phone", "screen", "fill", "side")),
    "2.27b nurse": dict(place="hospital_bay", cam="him_far", final="final_him_far_night", who="nurse", walk=((1.95, 12.6), (1.15, 19.4)), apart=("flicker",), spp=48),
}
STEP = 0.72                                                                         # metres from heel to heel


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    s = SHOTS[a[0]]
    res = tuple(int(v) for v in opt("--res", "1280x720").split("x"))
    spp = int(opt("--spp", s.get("spp", 24)))
    out = os.path.abspath(opt("--beside", os.path.join(OUT, s["place"], s["final"])))         # --beside: another still than the final, for a test
    sys.argv = [sys.argv[0], "--", s["place"], s["cam"], out + ".png"]              # the sets read what is asked for from here
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    import setkit as sk
    sk.reset()
    import hospital_bay_kit as kit
    import hospital_bay_layers as ll
    mod = importlib.import_module(s["place"])
    mod.build()
    import detail
    detail.dress(s["place"], s["cam"])
    sc, W, H = bpy.context.scene, *res
    sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("OMP_NUM_THREADS", 2))
    c = mod.CAMERAS[s["cam"]]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    focus = c.get("focus") if c.get("focus") in bpy.data.objects else None
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=focus, fstop=c.get("fstop", 4.0), **({"clip_end": c["clip_end"]} if "clip_end" in c else {}))
    cam["stage_camera"] = s["cam"]
    walk = s.get("walk")
    if walk:
        import cast_link
        h = Vector((walk[1][0] - walk[0][0], walk[1][1] - walk[0][1]))
        who = cast_link.place(s["who"], "walk", loc=(0, 0, 0), turn=math.degrees(math.atan2(h.x, -h.y)))
    else:
        who = kit.PEOPLE[s["who"]]
    if not who.can_move:
        if "--sway" not in a:
            raise SystemExit(f"{s['who']} ({who.pose}) has no second state")
        home = who.root.matrix_world.copy()                                          # a test of the way, before the figure is ready: it only slides 4 cm
        who.second = lambda v: setattr(who.root, "matrix_world", Matrix.Translation((0.04 * v, 0, 0)) @ home)
    gains, apart = c.get("gains", {}), tuple(s.get("apart", ()))

    def corners():
        """The box around the figure in both its states, in the figure's own axes."""
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for v in (0.0, 1.0):
            who.second(v)
            bpy.context.view_layer.update()
            dg, inv = bpy.context.evaluated_depsgraph_get(), who.root.matrix_world.inverted()
            for o in who.objects:
                if o.type in ("MESH", "CURVES", "CURVE") and not o.get("never_rendered"):
                    e = o.evaluated_get(dg)
                    for q in e.bound_box:
                        p = inv @ e.matrix_world @ Vector(q)
                        lo, hi = np.minimum(lo, p), np.maximum(hi, p)
        who.second(0.0)
        return [Vector((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]

    def box(pts, more):
        """Pixels (left, top, right, bottom) of those corners; more: how much wider on each side, in heights of the figure."""
        m, d = cam.matrix_world.inverted(), cam.data
        f = d.lens / 36.0 * W
        cx, cy = W * (0.5 - d.shift_x), H * 0.5 + d.shift_y * W
        q = [m @ (who.root.matrix_world @ p) for p in pts]
        x, y = [cx + f * p.x / -p.z for p in q], [cy - f * p.y / -p.z for p in q]
        t = max(y) - min(y)
        b = (min(x) - more[0] * t, min(y) - more[1] * t, max(x) + more[2] * t, max(y) + more[3] * t)
        return max(0, int(b[0])), max(0, int(b[1])), min(W, int(b[2]) + 1), min(H, int(b[3]) + 1)

    def shoot(b):
        """The layers of this box: what the clip changes apart, the rest as the still mixes it."""
        r = sc.render
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (b[0] + 0.25) / W, (b[2] + 0.25) / W, (H - b[3] + 0.25) / H, (H - b[1] + 0.25) / H
        L = ll.render_layers(spp, res, c.get("skip", ()), **s.get("cycles", {}))
        rest = ll.mix({n: v for n, v in L.items() if n not in apart}, gains)
        got = {"rest": rest, **{n: L[n] for n in apart}}
        if rest.shape[:2] != (b[3] - b[1], b[2] - b[0]):
            raise RuntimeError(f"box {b} came back as {rest.shape}")
        return {n: np.minimum(v, 6e4).astype(np.float16) for n, v in got.items()}

    def lay(b, edge=12):
        """The figure changed, the picture did not: this box anew, all its lamps apart, laid into the kept layers, with its depth."""
        who.second(0.0)
        r = sc.render
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (b[0] + 0.25) / W, (b[2] + 0.25) / W, (H - b[3] + 0.25) / H, (H - b[1] + 0.25) / H
        L = ll.render_layers(spp, res, c.get("skip", ()), noise=float(opt("--noise-threshold", 0.03)))
        r.use_border = r.use_crop_to_border = False
        old = ll.kept(out + ".layers.npz")
        h, w = b[3] - b[1], b[2] - b[0]
        one = lambda n, lo, hi: np.minimum(np.where(lo, 1e3, np.arange(n) + 0.5), np.where(hi, 1e3, n - np.arange(n) - 0.5))
        q = np.clip(np.minimum(one(h, b[1] == 0, b[3] == H)[:, None], one(w, b[0] == 0, b[2] == W)[None]) / edge, 0, 1)
        m = (q * q * (3 - 2 * q))[..., None]
        for n, v in L.items():
            k = old.setdefault(n, np.zeros((H, W, 3), np.float32))
            k[b[1]:b[3], b[0]:b[2]] = k[b[1]:b[3], b[0]:b[2]] * (1 - m) + v * m
        ll.keep(out + ".layers.npz", old)
        ll.LAST["depth"] = ll.clean_depth()
        ll.write_depth(out + ".png")
        ll.write_camera(out + ".png", exposure=c.get("exposure", -2.0), gains={n: [float(q) for q in np.atleast_1d(v)] for n, v in gains.items()})
        print(f"LAID {b} into {out}.layers.npz", flush=True)

    def live(path, samples, r_, *_, **__):
        """Takes the place of the stage's render: everything of its camera is set by now."""
        sc.render.use_persistent_data = True
        t0, pts = time.time(), corners()
        keep = {"_res": np.array([W, H])}
        if "--lay" in a:
            return lay(box(pts, (0.12, 0.10, 0.12, 0.10)))
        if not walk:
            b = box(pts, (0.12, 0.10, 0.12, 0.10))
            ks = np.linspace(0, 1, s["keys"])
            got = []
            for k in ks:
                who.second(k)
                got.append(shoot(b))
            keep.update(_keys=ks, _box=np.array(b), **{n: np.stack([g[n] for g in got]) for n in got[0]})
            np.savez_compressed(out + ".live.npz", **keep)
            if "clock" in s:                                                         # the second hand goes on: the clock alone, once for every second
                import hospital_bay_set as hs
                who.second(0.0)
                when, first, n = s["clock"]
                e = bpy.data.objects["clock case"]
                m, d = cam.matrix_world.inverted(), cam.data
                q = [m @ e.matrix_world @ Vector(v) for v in e.bound_box]
                x = [W * (0.5 - d.shift_x) + d.lens / 36.0 * W * v.x / -v.z for v in q]
                y = [H * 0.5 + d.shift_y * W - d.lens / 36.0 * W * v.y / -v.z for v in q]
                b = (max(0, int(min(x)) - 8), max(0, int(min(y)) - 8), min(W, int(max(x)) + 9), min(H, int(max(y)) + 9))
                got = []
                for i in range(n):
                    hs.set_clock(when, first + i)
                    got.append(shoot(b))
                np.savez_compressed(out + ".hand.npz", _box=np.array(b), _res=np.array([W, H]), **{k: np.stack([g[k] for g in got]) for k in got[0]})
                hs.set_clock(when, first)
                print(f"HAND {n} seconds of {b}", flush=True)
            print(f"LIVING {a[0]}: {len(ks)} steps of {b}, {time.time() - t0:.0f} s", flush=True)
            return
        way = json.load(open(f"{out}.way.json"))
        A, B, L = Vector(walk[0]), Vector(walk[1]), (Vector(walk[1]) - Vector(walk[0])).length
        v, side = L / way["over"], Vector((-(B - A).y, (B - A).x)) / L
        dg = bpy.context.evaluated_depsgraph_get()
        who.show(False)
        bpy.context.view_layer.update()
        floor = []
        for u in np.linspace(-0.05, 1.25, 60):                                       # the ground under the way, every kerb of it
            p = A + (B - A) * u
            hit, at, *_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((p.x, p.y, 0.55)), Vector((0, 0, -1)))
            floor.append(at.z if hit else 0.0)
        floor = np.convolve(np.pad(floor, 2, "edge"), np.ones(5) / 5, "valid")
        who.show(True)
        turn = who.root.matrix_world.to_3x3().to_4x4()
        for i, f in enumerate(way["pictures"]):
            if "--only" in a and i not in [int(q) for q in opt("--only", "").split(",")]:
                continue
            n = v * i / way["fps"] / STEP
            tri = abs(n % 2 - 1)
            who.second(0.75 * tri + 0.25 * (0.5 + 0.5 * math.cos(math.pi * n)))
            p = A + (B - A) * (n * STEP / L) + side * 0.012 * math.sin(math.pi * n)
            z = float(np.interp(n * STEP / L, np.linspace(-0.05, 1.25, 60), floor))
            who.root.matrix_world = Matrix.Translation((p.x, p.y, z + 0.020 * math.sin(math.pi * n) ** 2)) @ turn
            cam.matrix_world = Matrix(f["camera"])
            cam.data.lens, cam.data.shift_x, cam.data.shift_y = f["lens"], *f["shift"]
            bpy.context.view_layer.update()
            b = box(pts, (0.55, 0.12, 0.55, 0.60))
            g = shoot(b)
            keep.update({f"_box{i}": np.array(b), **{f"{q}{i}": w for q, w in g.items()}})
        np.savez_compressed(out + ".walk.npz", _groups=np.array(["rest", *apart]), **keep)
        print(f"LIVING {a[0]}: {len(way['pictures'])} pictures, {time.time() - t0:.0f} s", flush=True)

    ll.LIVE = live
    sk.render(out + ".png", spp, res, exposure=-2.0)


if __name__ == "__main__":
    main()
