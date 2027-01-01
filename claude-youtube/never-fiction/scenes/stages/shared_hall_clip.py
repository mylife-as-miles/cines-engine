"""Moving pictures of shared_hall and plain_room: a door that swings shut, a key that turns, a key that falls, the camera that
backs out of the room. What moves is rendered picture by picture with real motion blur; where nothing moves the last picture is
held, and only the grain lives.

    heavy <bpy python> -I scenes/stages/shared_hall_clip.py -- <stage> <camera> <out.mp4> --seconds 8.9
        [--lead 0.0] [--move 0.0,2.95] [--rate 1.0] [--res 960x540] [--spp 12] [--fps 24] [--step 1] [--deliver 1920x1080] [--keep dir]

--move a,b   the stage's own clock runs from a to b (seconds of pose()); before and after it the picture stands.
--lead       seconds of the clip before the clock starts.        --rate  how fast the clock runs.
--step 2     renders every second picture of the movement only and shows each twice (a look, not a final).
--keep       keeps the developed pictures there, and uses those it finds: a job that was stopped goes on where it was.
--land 0.9   (mat) the moment the key strikes the mat, in seconds of the clip, instead of --move.
--rest f     the kept layers of the finished still (LAYERS_DIR), in which everything lies still: then only a box round the thing that
             moves (SET["drop"]) is rendered, with the still's own samples, and the rest of the picture stays rock steady. Before
             the thing is in the picture the same picture without it is used, which is rendered once.
--back       from the last picture to the first: a second job with the same --keep walks towards the first; the later one prints.
"""
import importlib
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", "..", "noir-kit"), os.path.join(HERE, ".."), HERE):
    sys.path.insert(0, p)
import bpy  # noqa: E402

import setkit as sk  # noqa: E402
import drive_night_light as lt  # noqa: E402
from drive_night_move import grade  # noqa: E402


def main(a):
    o = lambda k, d: a[a.index(k) + 1] if k in a else d
    stage, cam, out = a[0], a[1], os.path.abspath(a[2])
    T, fps, lead, rate = float(o("--seconds", 5)), float(o("--fps", 24)), float(o("--lead", 0)), float(o("--rate", 1))
    m0, m1 = (float(v) for v in o("--move", "0,5").split(","))
    res = tuple(int(v) for v in o("--res", "960x540").split("x"))
    W, H = (int(v) for v in o("--deliver", "1920x1080").split("x"))
    spp, step = int(o("--spp", 12)), int(o("--step", 1))
    keep = o("--keep", None) or tempfile.mkdtemp(prefix="clip_")
    os.makedirs(keep, exist_ok=True)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    mod = importlib.import_module(stage)
    sc = bpy.context.scene
    sk.reset()
    sc = bpy.context.scene
    mod.build()
    import detail
    detail.dress(stage, cam)
    sc = bpy.context.scene
    sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("OMP_NUM_THREADS", 2))
    c = mod.CAMERAS[cam]
    f = c.get("focus")
    camera = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=f if f and f in bpy.data.objects else None, fstop=c.get("fstop", 4.0))
    camera["stage_camera"] = cam
    camera.data.shift_y, camera.data.clip_start = c.get("shift_y", 0.0), 0.02
    base = c.get("base", cam)
    if "--land" in a:                                                                            # the key strikes the mat so many seconds into the clip; 0.65 s later nothing moves
        hit = 0.58 + (2 * (mod.hs.LATCH["slot"][2] - mod.hs.REST[2] - 0.022) / 9.81) ** 0.5
        m0, m1 = hit - float(o("--land", 0.9)), hit + 0.66
        print(f"CLIP the key lands at {hit:.3f} s of the stage's clock: {m0:.3f} to {m1:.3f}", flush=True)
    hall = stage == "shared_hall"
    if hall:
        _, state, _ = mod.dress(cam)
        mix0, halo = dict(mod.GAINS, **mod.STATE_GAINS.get(state, {}), **mod.TRIM.get(base, {})), None
    else:
        mod.one_light(mod.TRIM.get(base, {}))
        mix0, halo = {"all": 1.0}, None
        sc.render.use_persistent_data = True
    move = [q for q in movers(mod, hall) + [camera] if q]

    def at(t):
        return mod.pose(base, t, state) if hall else mod.pose(base, t)

    rest = o("--rest", None)

    def whole():
        """The picture with nothing in it: rendered once, kept beside the others."""
        import numpy as np
        f = os.path.join(keep, "empty.npz")
        if not os.path.exists(f):
            if not claim(f + ".mine"):
                while not os.path.exists(f):
                    time.sleep(5)
            else:
                at(m0)
                for q in mod.SET["drop"]:
                    q.hide_render = True
                lt.settings(spp, res, 0.03, 9, clamp=3.0)
                sc.cycles.diffuse_bounces = 5
                sc.render.use_motion_blur = False
                L = lt.layers(res)
                np.savez(f + ".part.npz", **{n: q.astype(np.float16) for n, q in L.items()})
                os.replace(f + ".part.npz", f)
        return f

    def box(ts):
        """Where the thing is between these moments, with its shadow; None: not in the picture."""
        from bpy_extras.object_utils import world_to_camera_view
        from mathutils import Vector
        P = []
        for tt in ts:
            at(tt)
            bpy.context.view_layer.update()
            for q in mod.SET["drop"]:
                if not q.hide_render:
                    P += [world_to_camera_view(sc, camera, q.matrix_world @ Vector(c_)) for c_ in q.bound_box]
        P = [q for q in P if q.z > 0.02]
        if not P:
            return None
        x0, x1, y0, y1 = min(q.x for q in P) - 0.04, max(q.x for q in P) + 0.04, 1 - max(q.y for q in P) - 0.06, 1 - min(q.y for q in P) + 0.07
        x0, x1, y0, y1 = max(x0, 0.0), min(x1, 1.0), max(y0, 0.0), min(y1, 1.0)
        return (x0, y0, x1, y1) if x1 - x0 > 0.01 and y1 - y0 > 0.01 else None

    def picture(t, path):
        """One frame, its shutter open for half the time between two pictures."""
        dt = rate / fps
        for q in move:
            q.animation_data_clear()
        for k, tt in ((0, max(t - dt, m0)), (2, min(t + dt, m1)), (1, t)):
            door = at(tt)
            bpy.context.view_layer.update()
            for q in move:
                for ch in ("location", "rotation_quaternion" if q.rotation_mode == "QUATERNION" else "rotation_euler"):
                    q.keyframe_insert(ch, frame=k)
        for q in move:
            for cv in curves(q):
                for kp in cv.keyframe_points:
                    kp.interpolation = "LINEAR"
        sc.frame_set(1)
        sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, 0.5
        if rest:
            from drive_night_move import over
            b = box((max(t - dt / 4, m0), t, min(t + dt / 4, m1)))                                   # the shutter is open for half a picture
            lies = t >= m1 - 1e-6
            files = [rest] if lies else [whole()]
            if b and not lies:
                at(t)
                sc.frame_set(1)
                lt.settings(spp, res, 0.03, 9, clamp=3.0)
                sc.cycles.diffuse_bounces = 5
                sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, 0.5
                os.environ["LAYERS_DIR"] = keep
                part = f"box_{os.getpid()}"
                lt.layers(res, keep=part, box=b)
                files.append(os.path.join(keep, part + ".npz"))
            L = over(files)
            if len(files) > 1:
                os.remove(files[-1])
            lt.develop(L, dict(mix0), path, 0.0, halo=((1.5, 0.03),))
            return
        lt.settings(spp, res, 0.04, 9, clamp=3.0)
        sc.cycles.diffuse_bounces = 5
        L = lt.layers(res)
        mix = dict(mix0)
        if hall:
            mix["pane"] = mix.get("pane", 1.0) * max(0.12, 1.0 - door / 45.0)
        lt.develop(L, mix, path, 0.0, halo=((1.5, 0.03),))

    n, clock, order = int(round(T * fps)), {}, []
    t0 = time.time()
    name = lambda q: os.path.join(keep, f"{stage}_{cam}_{q:04d}.png")
    for i in range(n):
        t = min(max(m0 + (i / fps - lead) * rate, m0), m1)
        q = round((t - m0) * fps / rate / step) * step                                           # the same moment is rendered once
        clock[q] = min(m0 + q * rate / fps, m1)
        order.append(name(q))
    todo = sorted(clock, reverse="--back" in a)
    for k, q in enumerate(todo):
        p = name(q)
        if os.path.exists(p) or not claim(p + ".mine"):
            continue
        picture(clock[q], p + ".part.png")
        os.replace(p + ".part.png", p)
        os.remove(p + ".mine")
        print(f"CLIP {k + 1}/{len(todo)}: clock {clock[q]:.2f} s, {time.time() - t0:.0f} s in all", flush=True)
    if not all(os.path.exists(name(q)) for q in clock):
        print(f"CLIP {out}: this half is done, the other one prints, {time.time() - t0:.0f} s", flush=True)
        return
    lst = os.path.join(keep, f"{stage}_{cam}.txt")
    with open(lst, "w") as h:
        h.write("\n".join(order) + "\n")
    subprocess.run(["/root/venv-gfx/bin/python", os.path.join(HERE, "drive_night_move.py"), "pictures", lst, out, f"{W}x{H}", f"{fps:g}"], check=True)       # glow, print and grain
    print(f"CLIP {out}: {n} pictures, {len(clock)} of them rendered, {time.time() - t0:.0f} s", flush=True)


def claim(path):
    """True if this picture is ours: two jobs may walk towards each other through one clip. A claim left by a job that is gone counts for nothing."""
    try:
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except FileExistsError:
        try:
            who = open(path).read().strip()
            if not who:
                return False
            os.kill(int(who), 0)                                                                 # signal 0 stops nobody: it only asks whether that job still lives
            return False
        except (ProcessLookupError, FileNotFoundError):
            pass
    with open(path, "w") as h:
        h.write(str(os.getpid()))
    return True


def movers(mod, hall):
    if hall:
        L = mod.hs.LATCH
        return [L[k] for k in ("hinge", "knob", "flap", "bolt") if L.get(k)] + [mod.SET["key"], mod.SET["tag"]]
    return [mod.SET["hinge"]]


def curves(ob):
    """The f-curves of an object, whichever way this Blender keeps them."""
    act = ob.animation_data and ob.animation_data.action
    if not act:
        return []
    if getattr(act, "layers", None):
        return [cv for ly in act.layers for st in ly.strips for bag in st.channelbags for cv in bag.fcurves]
    return list(act.fcurves)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:])
