"""Moving pictures of shared_hall and plain_room: a door that swings shut, a key that turns, a key that falls, the camera that
backs out of the room. What moves is rendered picture by picture with real motion blur; where nothing moves the last picture is
held, and only the grain lives.

    heavy <bpy python> -I scenes/stages/shared_hall_clip.py -- <stage> <camera> <out.mp4> --seconds 8.9
        [--lead 0.0] [--move 0.0,2.95] [--rate 1.0] [--res 960x540] [--spp 12] [--fps 24] [--step 1] [--deliver 1920x1080] [--keep dir]

--move a,b   the stage's own clock runs from a to b (seconds of pose()); before and after it the picture stands.
--lead       seconds of the clip before the clock starts.        --rate  how fast the clock runs.
--step 2     renders every second picture of the movement only and shows each twice (a look, not a final).
--keep       keeps the developed pictures there, and uses those it finds: a job that was stopped goes on where it was.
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
    sc = bpy.context.scene
    sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("OMP_NUM_THREADS", 2))
    c = mod.CAMERAS[cam]
    f = c.get("focus")
    camera = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=f if f and f in bpy.data.objects else None, fstop=c.get("fstop", 4.0))
    camera["stage_camera"] = cam
    camera.data.shift_y, camera.data.clip_start = c.get("shift_y", 0.0), 0.02
    base = c.get("base", cam)
    hall = stage == "shared_hall"
    if hall:
        _, state, _ = mod.dress(cam)
        mix0, halo = dict(mod.GAINS, **mod.STATE_GAINS.get(state, {}), **mod.TRIM.get(base, {})), None
    else:
        mix0 = dict(mod.GAINS, **mod.TRIM.get(base, {}))
    move = [q for q in movers(mod, hall) + [camera] if q]

    def at(t):
        return mod.pose(base, t, state) if hall else mod.pose(base, t)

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
        lt.settings(spp, res, 0.04, 9, clamp=3.0)
        sc.cycles.diffuse_bounces = 5
        L = lt.layers(res)
        mix = dict(mix0)
        if hall:
            mix["pane"] = mix.get("pane", 1.0) * max(0.12, 1.0 - door / 45.0)
        lt.develop(L, mix, path, 0.0, halo=((2, 0.03), (8, 0.03), (30, 0.025)) if hall else ((2, 0.03), (7, 0.035), (30, 0.03)))

    n, done, order = int(round(T * fps)), {}, []
    t0 = time.time()
    for i in range(n):
        t = min(max(m0 + (i / fps - lead) * rate, m0), m1)
        q = round((t - m0) * fps / rate / step) * step                                           # the same moment is rendered once
        t = min(m0 + q * rate / fps, m1)
        if q not in done:
            p = os.path.join(keep, f"{stage}_{cam}_{q:04d}.png")
            if not os.path.exists(p):
                picture(t, p + ".part.png")
                os.replace(p + ".part.png", p)
                print(f"CLIP {i + 1}/{n}: clock {t:.2f} s, {time.time() - t0:.0f} s in all", flush=True)
            done[q] = p
        order.append(done[q])
    lst = os.path.join(keep, f"{stage}_{cam}.txt")
    with open(lst, "w") as h:
        for p in order:
            h.write(f"file '{p}'\nduration {1 / fps:.6f}\n")
    crisp = ",unsharp=5:5:0.35:5:5:0" if W > res[0] else ""
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", f"fps={fps:g},scale={W}:{H}:flags=lanczos{crisp}," + grade(), "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "14",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    print(f"CLIP {out}: {n} pictures, {len(done)} of them rendered, {time.time() - t0:.0f} s", flush=True)


def movers(mod, hall):
    if hall:
        L = mod.hs.LATCH
        return [L[k] for k in ("hinge", "knob", "flap", "bolt") if L.get(k)] + [mod.SET["key"]]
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
