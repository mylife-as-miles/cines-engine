"""Things that move over a finished still: her car rolling on to the drive behind its own head lights, an officer's torch on the
stairs, torches on the brick. Only what moves is rendered, picture by picture at 24 a second with real motion blur; everything
else is the still's own kept light layers, so the street and the hall stay rock steady.

  1  heavy <bpy python> -I scenes/stages/drive_night_act.py -- shoot <act> <keep dir> [--res 1280x720] [--spp 10] [--from 0 --to 60] [--step 1] [--only 30]
  2  <graphics python> scenes/stages/drive_night_act.py mix <act> <keep dir> <base layers.npz> <out.mp4> [--seconds 3.35] [--tail 1] [--still 2.2 out.png] [--push 1.03 --at 0.5,0.5]

Acts
    arrival   drive_night arrive_mist. She turns in from the road, brakes, stands; engine off, lamps out; the gold stays in the
              glass. Nobody gets out. Layers of each picture: all, tail, gold inside a box round the car, head over everything.
    stairs    shared_hall landing_police. A torch comes up the stairs past the spindles and finds the door (layer torch).
    brick     drive_night officers_blue. Two torches from the street on the brick and the front door (layers torch, torch2).
Pictures that are there already are not rendered again: a job that was stopped goes on where it was.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", "..", "noir-kit"), os.path.join(HERE, ".."), HERE):
    sys.path.insert(0, p)
import numpy as np  # noqa: E402

FPS = 24
SHOT = 3.125                                                # 1.08b in the cut: 75 pictures
STOP = 0.676 * SHOT                                         # she stands still (seconds into the shot): where the sound has it
OUT = 0.845 * SHOT                                          # the lamps go out
ACTS = {
    "arrival": dict(stage="drive_night", cam="arrive_mist", last=STOP),
    "stairs": dict(stage="shared_hall", cam="landing_police", last=6.1),
    "brick": dict(stage="drive_night", cam="officers_blue", last=4.6),
}


def ease(a, b, t):
    k = min(max((t - a) / (b - a), 0.0), 1.0)
    return k * k * (3 - 2 * k)


def along(keys, t):
    """A hand's way through (time, point): no corner, never quite still."""
    ts = [k[0] for k in keys]
    i = min(max(int(np.searchsorted(ts, t, side="right")) - 1, 0), len(keys) - 2)
    (a, p), (b, q) = keys[i], keys[i + 1]
    p, q = np.array(p, float), np.array(q, float)
    w = p + (q - p) * ease(a, b, t)
    return w + np.array((math.sin(t * 5.3 + 1) + 0.6 * math.sin(t * 11.9), 0.0, math.sin(t * 6.7) + 0.5 * math.sin(t * 13.1 + 2))) * 0.007


# ---------------------------------------------------------------- her way in
WB, AXR = 2.43, -1.265                                      # her wheel base, and the rear axle behind the middle
TURN, LINE = 5.2, 2.05                                      # she turns in on this radius, then rolls straight up the drive
WAY = 5.9                                                   # metres from the first picture to the last


def her_at(t, home=(-0.60, -3.90)):
    """Middle of the car, heading, wheel turn, and how far she still has to go at t seconds."""
    left = WAY * (1 - min(max(t / STOP, -0.2), 1.0)) ** 1.9
    ax = np.array((home[0], home[1] + AXR))
    if left <= LINE:
        p, h, turn = ax - np.array((0.0, left)), 90.0, 0.0
    else:
        h = 90.0 - math.degrees((left - LINE) / TURN)
        c = ax - np.array((TURN, LINE))
        a = math.radians(h)
        p, turn = c + TURN * np.array((math.sin(a), -math.cos(a))), 1.0
    turn = math.degrees(math.atan(WB / TURN)) * ease(LINE - 0.5, LINE + 0.6, left)           # the wheel comes straight as she does
    a = math.radians(h)
    m = p - np.array((math.cos(a), math.sin(a))) * AXR
    return float(m[0]), float(m[1]), h, turn, left


def lamps(t):
    """What burns on her car: head lamps, tail (running, braking, then only red plastic), gold."""
    head = 1.0 if t < OUT else math.exp(-(t - OUT) / 0.055)
    brake = ease(0.85, 0.97, t) * (1.0 if t < OUT - 0.25 else math.exp(-(t - OUT + 0.25) / 0.06))      # the foot is off the pedal before the lamps go: the head lamps are the last
    return dict(head=head, tail=0.10 + 0.32 * head + 0.75 * brake, gold=1.6)


# ---------------------------------------------------------------- 1: the pictures (Blender)
def shoot(a):
    import importlib
    import bpy
    import setkit as sk
    import drive_night_geo as g
    import drive_night_light as lt
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Matrix, Vector
    from shared_hall_clip import curves
    o = lambda k, d: a[a.index(k) + 1] if k in a else d
    act, keep = a[0], os.path.abspath(a[1])
    A = ACTS[act]
    os.makedirs(keep, exist_ok=True)
    res, spp, step = tuple(int(v) for v in o("--res", "1280x720").split("x")), int(o("--spp", 10)), int(o("--step", 1))
    soft = tuple(int(v) for v in o("--light-res", o("--res", "1280x720")).split("x"))          # the layer of pure light may be drawn smaller: nothing in it is sharp
    i0, i1 = int(o("--from", 0)), min(int(o("--to", 9999)), int(round(A["last"] * FPS)))
    todo = [int(v) for v in o("--only", "").split(",") if v] or list(range(i0, i1 + 1, step))
    sk.reset()
    mod = importlib.import_module(A["stage"])
    mod.build()
    import detail
    detail.dress(A["stage"], A["cam"])                                                       # the same things as in the still it lies on
    sc = bpy.context.scene
    sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("OMP_NUM_THREADS", 2))
    c = mod.CAMERAS[A["cam"]]
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=c["focus"] if c.get("focus") and c["focus"] in bpy.data.objects else None, fstop=c.get("fstop", 4.0))
    cam["stage_camera"] = A["cam"]
    cam.data.shift_y = c.get("shift_y", 0.0)
    hall = A["stage"] == "shared_hall"
    if hall:
        cam.data.clip_start = 0.02
        n, state, _ = mod.dress(A["cam"])
        mix = dict(mod.GAINS, **mod.STATE_GAINS.get(state, {}), **mod.TRIM.get(n, {}))
    else:
        c["hide"] = mod.CAMERAS[c.get("base", A["cam"])]["hide"] = ()                          # she is in this one
        n, state = mod.prepare(res)
        mix = dict(mod.GAINS, **mod.STATE_GAINS.get(state, {}), **mod.TRIM.get(n, {}))
    with open(os.path.join(keep, "mix.json"), "w") as h:
        json.dump(dict({k: float(v) for k, v in mix.items()}, STOP=STOP), h)                 # another moment for her stop needs no new picture: mix() goes through these faster or slower
    world = sc.world
    move, make = [], None

    def only(names):
        lt.use(names)
        for q in bpy.data.objects:
            if q.type == "LIGHT":
                q.hide_render = q.get("off", False) or q.lightgroup not in names
        sc.world = world if "all" in names else lt.no_sky()

    for q in bpy.data.objects:
        if q.type == "LIGHT" and q.hide_render:
            q["off"] = True
    if act == "arrival":
        import drive_night_hours as hr
        her = mod.SET["her"]
        root = her.root
        for m in {her.M["paint"], her.M["paint_low"]}:                                        # nobody has told what colour it was: here it is dark, its lights and its outline
            nt = m.node_tree
            for nd in [q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"]:
                i, k = nd.inputs["Base Color"], nt.nodes.new("ShaderNodeVectorMath")
                k.operation, k.inputs[1].default_value = "MULTIPLY", (0.16, 0.15, 0.15)
                if i.is_linked:
                    nt.links.new(i.links[0].from_socket, k.inputs[0])
                else:
                    k.inputs[0].default_value = i.default_value[:3]
                nt.links.new(k.outputs[0], i)
        for q in bpy.data.objects:                                                            # one sum of the quiet lights, in the strengths of the mix
            if not q.lightgroup or q.lightgroup in ("tail", "gold"):
                continue
            if q.type == "LIGHT":
                q.data.energy *= mix.get(q.lightgroup, 1.0)
            q.lightgroup = "all"
        world.lightgroup = "all"
        for q in bpy.data.objects:
            if "pane" in q:
                q.parent, q.matrix_parent_inverse = root, root.matrix_world.inverted()
        for sg in (-1, 1):
            b = hr.beam("her_head", (1.74, sg * 0.56, 0.66), (11.74, sg * 0.51, 0.56), 900, hr.HEAD, 95, hr.dipped, 0.045)
            r = g.area("her_tail_spill", (-1.90, sg * 0.64, 0.74), (0.10, 0.16), 3.2, (1.0, 0.035, 0.020), (-3.2, sg * 0.70, 0.10), glossy=False)
            b.parent = r.parent = root
            b.lightgroup, r.lightgroup = "head", "tail"
            g.only_on(r, [q for q in bpy.data.objects if q.type in ("MESH", "CURVE", "CURVES") and q not in her.parts], "red on the road")      # her own bumper keeps its colour: what comes back from the road is enough
        wheels = [q for q in her.parts if q.type == "EMPTY" and "wheel" in q.name]
        roll0 = {q: q.rotation_euler.y for q in wheels}
        move = [root] + wheels

        def make(t):
            x, y, h, turn, left = her_at(t)
            mod.cars.place(her, x, y, h, mod.st.ground)
            dive = math.radians(0.55) * ease(0.85, 1.25, t) * ease(STOP, STOP - 0.35, t)     # she brakes: the nose goes down a little
            root.rotation_euler.y += dive
            for q in wheels:
                q.rotation_euler = (0, roll0[q] - left / 0.288, math.radians(turn) if q.location.x > 0 else 0.0)

        lamp_at = [(8.3, -6.95, 5.5), (-8.68, -13.22, 5.5), (-12.0, -7.0, 5.6)]

        def box(t):
            """Round the car, its shadows and its mirror on the wet ground."""
            P = []
            for tt in (t - 0.5 / FPS, t + 0.5 / FPS):
                make(tt)
                bpy.context.view_layer.update()
                M = root.matrix_world.copy()
                for u in (-2.0, 1.95):
                    for v in (-0.98, 0.98):
                        for w in (-0.45, 1.58):
                            P.append(M @ Vector((u, v, w)))
                        top = M @ Vector((u * 0.7, v * 0.8, 1.48))
                        for L in lamp_at:
                            L = Vector(L)
                            k = min((L.z - 0.05) / (L.z - top.z), 1.75)
                            P.append(L + (top - L) * k)
            Q = [world_to_camera_view(sc, cam, p) for p in P]
            Q = [q for q in Q if q.z > 0.2] or Q
            x0, x1, y0, y1 = min(q.x for q in Q), max(q.x for q in Q), 1 - max(q.y for q in Q), 1 - min(q.y for q in Q)
            return tuple(float(min(max(v, 0.0), 1.0)) for v in (x0 - 0.02, y0 - 0.02, x1 + 0.02, y1 + 0.02))

        def body():
            """Her triangles in the picture (pixels): in her outline the red of her own lamps is taken back, so that she is not a car in two colours."""
            w, h = res
            O = []
            C = np.array(cam.matrix_world.inverted())
            f, sh = cam.data.lens / cam.data.sensor_width * w, cam.data.shift_y * w
            dg = bpy.context.evaluated_depsgraph_get()
            for q in her.parts:
                if q.type != "MESH":
                    continue
                e = q.evaluated_get(dg)
                me = e.to_mesh()
                V = np.empty(len(me.vertices) * 3, np.float32)
                me.vertices.foreach_get("co", V)
                me.calc_loop_triangles()
                F = np.empty(len(me.loop_triangles) * 3, np.int32)
                me.loop_triangles.foreach_get("vertices", F)
                P = V.reshape(-1, 3) @ np.array(C @ np.array(e.matrix_world))[:3, :3].T + (C @ np.array(e.matrix_world))[:3, 3]
                z = np.maximum(-P[:, 2], 0.05)
                X = np.stack([w / 2 + P[:, 0] / z * f, h / 2 - P[:, 1] / z * f + sh], 1)
                T3 = np.clip(X[F.reshape(-1, 3)] * 8, -32000, 32000).round().astype(np.int16)     # in eighths of a pixel
                T3 = T3[(z[F.reshape(-1, 3)] > 0.06).all(1)]
                a_, b_ = T3[:, 1].astype(int) - T3[:, 0], T3[:, 2].astype(int) - T3[:, 0]
                O.append(T3[np.abs(a_[:, 0] * b_[:, 1] - a_[:, 1] * b_[:, 0]) > 8])
                e.to_mesh_clear()
            return np.concatenate(O)

        passes = lambda t: [("car", ("all", "tail", "gold"), box(t), spp), ("light", ("head",), None, spp)]
    else:
        if act == "stairs":
            U = mod.UP
            T_ = [("torch", [(0.0, (0.66, 1.95, U - 0.62)), (2.6, (0.74, 2.25, U - 0.22)), (6.2, (0.76, 2.40, U - 0.12))],
                   [(0.0, (0.15, 5.0, U - 1.25)), (0.75, (0.20, 5.0, U - 1.05)), (1.75, (0.72, 5.4, U + 1.62)), (2.65, (1.34, 5.4, U + 1.02)), (4.3, (1.40, 5.4, U + 0.92)), (6.3, (1.33, 5.4, U + 0.84))], 420.0, 17)]
        else:
            T_ = [("torch", [(0.0, (-6.6, -10.4, 1.35)), (4.7, (-6.1, -9.6, 1.35))], [(0.0, (-4.6, 0.0, 0.4)), (1.5, (-1.3, 0.0, 1.5)), (2.8, (-1.9, 0.0, 1.2)), (4.7, (0.9, 0.0, 3.3))], 900.0, 9),
                  ("torch2", [(0.0, (-2.2, -12.6, 1.30)), (4.7, (-1.9, -11.9, 1.30))], [(0.0, (3.4, 0.0, 0.7)), (1.9, (2.2, 0.0, 1.7)), (3.2, (-0.4, 0.0, 2.2)), (4.7, (-1.5, 0.0, 1.3))], 900.0, 9)]
        for name, _, _, watt, cone in T_:
            q = g.spot(name, (0, 0, 0), watt, (0.86, 0.95, 1.0), (0, 1, 0), cone, 0.62, 0.022)
            q.lightgroup = name
            move.append(q)

        def make(t):
            for q, (_, at, to, _, _) in zip(move, T_):
                p, d = along(at, t), along(to, t)
                q.location = p
                q.rotation_quaternion = Vector(d - p).to_track_quat("-Z", "Y")

        passes = lambda t: [("light", tuple(q[0] for q in T_), None, spp)]
    for i in todo:
        t = i / FPS
        done = lambda what: os.path.join(keep, f"{act}_{i:03d}_{what}.npz")
        P = [p for p in passes(t) if not os.path.exists(done(p[0]))]
        if not P:
            continue
        for q in move:
            q.animation_data_clear()
        for k, tt in ((0, t - 1 / FPS), (2, t + 1 / FPS), (1, t)):
            make(tt)
            for q in move:
                for ch in ("location", "rotation_quaternion" if q.rotation_mode == "QUATERNION" else "rotation_euler"):
                    q.keyframe_insert(ch, frame=k)
        for q in move:
            for cv in curves(q):
                for kp in cv.keyframe_points:
                    kp.interpolation = "LINEAR"
        sc.frame_set(1)
        for what, names, bx, n_ in P:
            only(names)
            size = soft if what == "light" else res
            lt.settings(n_, size, float(o("--noise-threshold", 0.05)), 7)
            sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, 0.5
            os.environ["LAYERS_DIR"] = keep
            lt.layers(size, keep=f"part_{what}", box=bx)
            if what == "car":
                z = np.load(os.path.join(keep, f"part_{what}.npz"))
                L = {n: z[n] for n in z.files}
                np.savez(os.path.join(keep, f"part_{what}.npz"), BODY=body(), **L)
            os.replace(os.path.join(keep, f"part_{what}.npz"), done(what))
        print(f"ACT {act} picture {i}", flush=True)
    print("SHOOT total: act done", flush=True)


# ---------------------------------------------------------------- 2: the clip (graphics Python)
def mix(a):
    import subprocess
    import tempfile
    import cv2
    from drive_night_move import HALO, HALL_HALO, HI, LO, blur, cube, grade, over, roll
    o = lambda k, d: a[a.index(k) + 1] if k in a else d
    act, keep, base, out = a[0], a[1], a[2], os.path.abspath(a[3])
    gains = json.load(open(os.path.join(keep, "mix.json")))
    gains.update({q.split(":")[0]: float(q.split(":")[1]) for q in o("--mix", "").split(",") if ":" in q})
    pace = gains.pop("STOP", STOP) / STOP
    L = over(base.split(","))
    still = sum(L[n] * gains.get(n, 1.0) for n in L if gains.get(n, 1.0) and not n.startswith("head"))
    h, w = still.shape[:2]
    have = sorted(int(f.split("_")[1]) for f in os.listdir(keep) if f.startswith(act + "_") and f.endswith("_light.npz"))
    T, tail = float(o("--seconds", 3.35)), float(o("--tail", 1))
    halo = HALL_HALO if ACTS[act]["stage"] == "shared_hall" else HALO
    seen = {}

    def parts(i):
        i = min(have, key=lambda q: abs(q - i))
        if i not in seen:
            seen.clear()
            seen[i] = {}
            for what in ("car", "light"):
                f = os.path.join(keep, f"{act}_{i:03d}_{what}.npz")
                if os.path.exists(f):
                    z = np.load(f)
                    seen[i][what] = {n: z[n].astype(np.float32) for n in z.files}
                    for n, v in seen[i][what].items():
                        if n == "BODY":                                                       # her outline, 0..1
                            k_ = np.zeros((h, w), np.uint8)
                            for t3 in v.astype(np.int32):
                                cv2.fillConvexPoly(k_, t3, 255, cv2.LINE_AA, 3)
                            seen[i][what][n] = cv2.GaussianBlur(k_, (0, 0), 1.2)[..., None].astype(np.float32) / 255
                        elif what == "light" and v.ndim == 3 and v.shape[:2] != (h, w):
                            seen[i][what][n] = np.maximum(cv2.resize(v, (w, h), interpolation=cv2.INTER_CUBIC), 0)
        return seen[i]

    def frame(t):
        P = parts(int(round(t * (pace if act == "arrival" else 1.0) * FPS)))
        lin = still
        if "car" in P:
            x0, y0, x1, y1 = P["car"]["BOX"] * (w, h, w, h)
            e = lambda q, lo, hi, top: np.clip(np.minimum((q - lo - 2) / 14.0 if lo > 1 else 1.0, (hi - 2 - q) / 14.0 if hi < top - 1 else 1.0), 0, 1)
            m = (e(np.arange(h) + 0.5, y0, y1, h)[:, None] * e(np.arange(w) + 0.5, x0, x1, w)[None])[..., None].astype(np.float32)
            m = m * m * (3 - 2 * m)
            b = lamps(t)
            red = P["car"]["tail"]
            if "BODY" in P["car"]:                                                            # on her bumper less than half of her own red; her lamps themselves and the road keep it
                lens = np.clip((red.max(2, keepdims=True) - 0.011) / 0.008, 0, 1)
                red = red * (1 - P["car"]["BODY"] * (1 - lens) * (1 - float(gains.get("bumper", 0.35))))
            lin = lin * (1 - m) + (P["car"]["all"] + red * b["tail"] + P["car"]["gold"] * b["gold"]) * m
            lin = lin + P["light"]["head"] * b["head"] * float(gains.get("head", 1.0))
        else:
            for n, v in P["light"].items():
                lin = lin + v * float(gains.get(n, 1.0))
        k, c = h / 1080.0, np.minimum(lin, 40.0)
        return lin * (1 - sum(q for _, q in halo)) + sum(q * blur(c, max(s * k, 0.3)) for s, q in halo)

    W, H = (int(v) for v in o("--deliver", "1920x1080").split("x"))
    lut = cube(os.path.join(tempfile.mkdtemp(prefix="act_"), "agx.cube"))
    enc = lambda x: (np.clip((np.log2(np.maximum(x, 2.0 ** LO)) - LO) / (HI - LO), 0, 1) * 65535 + 0.5).astype(np.uint16)
    push, (cx, cy) = float(o("--push", 1.0)), (float(v) for v in o("--at", "0.5,0.5").split(","))
    n = int(round((T + tail) * FPS))
    zoom = f",scale={W * 2}:{H * 2}:flags=lanczos,zoompan=z='1+({push}-1)*(1-cos(PI*min(on/{n - 1},1)))/2':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}':d=1:s={W}x{H}:fps={FPS}" if push != 1.0 else f",scale={W}:{H}:flags=lanczos"
    src = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-"]
    look = f"lut3d=file={lut}:interp=tetrahedral"
    crisp = ",unsharp=5:5:0.35:5:5:0" if W > w else ""
    if "--still" in a:
        png = a[a.index("--still") + 2]
        raw = enc(frame(float(o("--still", 0)))).tobytes()
        subprocess.run([*src, "-vf", f"{look},scale={W}:{H}:flags=lanczos{crisp}", "-frames:v", "1", "-pix_fmt", "rgb24", png.replace("_graded", "")], input=raw, check=True)
        subprocess.run([*src, "-vf", f"{look},scale={W}:{H}:flags=lanczos{crisp}," + grade(), "-frames:v", "1", "-pix_fmt", "rgb24", png.replace(".png", "_graded.png")], input=raw, check=True)
        print("ACT still", png)
        return
    roll((enc(frame(i / FPS)) for i in range(n)), (w, h), out, look + zoom + crisp, FPS, (W, H))
    print(f"ACT {out}: {n} pictures from {len(have)}")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    (shoot if args[0] == "shoot" else mix)(args[1:])
