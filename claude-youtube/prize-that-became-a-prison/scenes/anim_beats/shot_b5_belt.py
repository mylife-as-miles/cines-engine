"""Beat B5: Dawn's two checked bags travelling on the baggage belt. One build per camera of the baggage_belt stage:

    <bpy python> -I scenes/anim_beats/shot_b5_belt.py -- --cam overhead [--out out/anim_beats/blend/B5_overhead.blend]
    <bpy python> -I scenes/anim_beats/shot_b5_belt.py -- --cam curtain
    <bpy python> -I scenes/anim_beats/shot_b5_belt.py -- --cam belt

The set, lights and bags are scenes/stages/baggage_belt.py exactly as that camera's plate has them (its per-camera
layout of the bags, light levels and focus, set by the stage's own set_layout). The stage's belt runs along +X: out
of the check-in side through the strip curtain, over a powered-roller transfer, then down the hall. On top of it:
- the belt runs at 0.45 m/s (27 m/min, an airport's take-away belt). Every bag of the layout rides it, placed so it is
  exactly where the plate has it at the middle of the cut; the belt's own surface texture and its lacing seams run
  with it (a seam is hidden until it has come up round the hall belt's nose pulley at x 1.30); on the transfer rollers
  a bag bobs a millimetre and rocks a fraction of a degree at each roller (63 mm pitch);
- curtain: the rubber strips are laid over whatever is pushing through them every frame by the stage's own drape
  (scenes/stages/baggage_belt_set.drape_strips), then given weight: each vertex follows that shape through a damped
  spring (0.75 Hz, damping ratio 0.3) except where a bag pushes it, where it goes with the bag; so the strips part over
  the case as it comes through, ride its lid, slap back down and swing to rest behind it. Stored as one shape key per
  frame (no simulation cache: the file stays self-contained);
- cameras: overhead trucks along the belt at 0.14 m/s (about 3 % of the frame a second, slower than the bags, so they
  travel through the frame); curtain dollies back 0.25 m from the plate's position as the bags come toward it; belt
  pushes 0.3 m down the tunnel after them. All eased only in the handles.
Clock: overhead 5.0 s body (05-08 runs 4.83 s), the others 4.5 s, plus a 10-frame handle at each end.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beats_common as BC  # noqa: E402

C = BC.C
import bpy  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

V = 0.45                                    # belt speed, m/s
BODY = {"overhead": 120, "curtain": 108, "belt": 108}
TRUCK = {"overhead": (Vector((1, 0, 0)), 0.14), "curtain": (Vector((1, 0, 0)), 0.25 / 4.5),
         "belt": (None, 0.3 / 4.5)}         # direction (None: along the view axis), speed m/s over the body
STRIP_F, STRIP_ZETA = 0.75, 0.30
ROLLER_PITCH = None                         # set from the stage


def cam_matrix(mod, cam):
    cfg = mod.CAMERAS[cam]
    loc, aim = Vector(cfg["loc"]), Vector(cfg["aim"])
    q = (aim - loc).to_track_quat("-Z", "Y")
    if "roll" in cfg:                       # the stage's overhead: rolled about the view axis
        q = q @ Quaternion((0, 0, 1), math.radians(cfg["roll"]))
    m = q.to_matrix().to_4x4()
    m.translation = loc
    return m


def belt_texture_run(st, frames):
    """The belt rubber's texture rides with the belt: its position input shifted by V*t along X, keyed per frame."""
    m = st.M.get("belt") or bpy.data.materials["belt rubber"]
    nt = m.node_tree
    geo = next(n for n in nt.nodes if n.type == "NEW_GEOMETRY")
    sub = nt.nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.name = "belt run"
    outs = [l for l in nt.links if l.from_node == geo and l.from_socket.name == "Position"]
    for l in outs:
        to = l.to_socket
        nt.links.remove(l)
        nt.links.new(sub.outputs[0], to)
    nt.links.new(geo.outputs["Position"], sub.inputs[0])
    C.bake_vector(nt, 'nodes["belt run"].inputs[1].default_value', frames, [(V * C.t_of(f), 0.0, 0.0) for f in frames])
    return len(outs)


def strip_dynamics(targets, pushed, fps):
    """targets[f][v]: the drape's vertex positions per frame; pushed[f][v]: True where a bag holds the strip. Returns
    positions with weight: a damped spring toward the drape, rigid where pushed."""
    w = 2 * math.pi * STRIP_F
    n = 20
    h = 1.0 / fps / n
    x = [Vector(p) for p in targets[0]]
    v = [Vector((0, 0, 0)) for _ in x]
    out = [[tuple(p) for p in x]]
    for f in range(1, len(targets)):
        T0, T1 = targets[f - 1], targets[f]
        for i in range(len(x)):
            if pushed[f][i]:
                nv = (Vector(T1[i]) - x[i]) * fps
                x[i] = Vector(T1[i])
                v[i] = nv * 0.6                 # rubber does not keep all the bag's speed when it lets go
                continue
            for k in range(n):
                tgt = Vector(T0[i]).lerp(Vector(T1[i]), (k + 1) / n)
                a = (tgt - x[i]) * (w * w) - v[i] * (2 * STRIP_ZETA * w)
                v[i] += a * h
                x[i] += v[i] * h
        out.append([tuple(p) for p in x])
    return out


def build(cam):
    frames = BC.set_clock(BODY[cam], 10)
    mod = C.stage("baggage_belt", cast=False)
    import baggage_belt_set as st
    C.remove_stage_cameras()
    mod.set_layout(cam)                      # the plate's bags, lights, seam and focus for this camera
    mod.render_settings()
    lay = mod.LAYOUT[cam]
    roots = {n: r for n, r in mod._STATE["roots"].items() if n in lay}
    t_mid = C.t_of((C.CUT0 + C.CUT1) / 2)
    xs = {n: [lay[n][0] + V * (C.t_of(f) - t_mid) for f in frames] for n in roots}
    ta, tb = st.TRANSFER
    rr = 0.027
    x0r, x1r = ta + 0.03 + rr + 0.012, tb - 0.03 - rr - 0.012
    pitch = (x1r - x0r) / 7

    def bob(x):
        """(dz, pitch deg) of a bag whose centre is at x: only on the rollers."""
        if not (x0r - 0.1 < x < x1r + 0.1):
            return 0.0, 0.0
        ph = (x - x0r) / pitch
        return 0.0012 * abs(math.sin(math.pi * ph)), 0.35 * math.sin(2 * math.pi * ph)

    for n, r in roots.items():
        y, turn = lay[n][1], lay[n][2]
        ms = []
        for x in xs[n]:
            dz, pt = bob(x)
            ms.append(Matrix.Translation((x, y, st.BZ + dz)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
                      @ Matrix.Rotation(math.radians(pt), 4, "Y"))
        C.bake_object(r, frames, ms)
    # the lacing seams ride with the belt; one comes into view only once it is round the nose pulley
    seam0 = lay["dawn_duffel"][0] + 0.58
    for i, ob in enumerate(st.LACING_OBS):
        x_mid = seam0 + (i - 1) * 7.1
        lx = [x_mid + V * (C.t_of(f) - t_mid) for f in frames]
        C.bake(ob, "location", frames, lx, index=0)
        vis = [tb + 0.02 < x < st.X1 - 0.3 for x in lx]
        C.bake(ob, "hide_render", frames, [0.0 if s else 1.0 for s in vis], interp="CONSTANT")
    n_links = belt_texture_run(st, frames)
    # focus rides with the bags it was set on
    fname = mod.CAM_FOCUS[cam]
    fo = bpy.data.objects[fname]
    f_mid = fo.location.copy()
    C.bake_vector(fo, "location", frames, [tuple(f_mid + Vector((V * (C.t_of(f) - t_mid), 0, 0))) for f in frames])

    # the strips over what pushes through them, frame by frame, with weight
    if cam == "curtain":
        sc = bpy.context.scene
        bag_meshes = [o for r in roots.values() for o in mod._meshes(r) if not o.name.startswith("tag_")]
        targets = {id(s["ob"]): [] for s in st.STRIPS}
        pushed = {id(s["ob"]): [] for s in st.STRIPS}
        rest = {}
        for s in st.STRIPS:
            st.hang(s, None)
            rest[id(s["ob"])] = [v.co.copy() for v in s["ob"].data.vertices]
        for f in frames:
            sc.frame_set(f)
            st.drape_strips(bag_meshes)
            for s in st.STRIPS:
                me = s["ob"].data
                pts = [tuple(v.co) for v in me.vertices]
                targets[id(s["ob"])].append(pts)
                pushed[id(s["ob"])].append([(Vector(p) - r0).length > 0.004 for p, r0 in zip(pts, rest[id(s["ob"])])])
        moved = 0
        for s in st.STRIPS:
            ob = s["ob"]
            seq = strip_dynamics(targets[id(ob)], pushed[id(ob)], C.FPS)
            if max((Vector(p) - r0).length for fr in seq for p, r0 in zip(fr, rest[id(ob)])) < 1e-4:
                continue
            moved += 1
            me = ob.data
            for v, p in zip(me.vertices, rest[id(ob)]):
                v.co = p
            ob.shape_key_add(name="rest", from_mix=False)
            for i, (f, pts) in enumerate(zip(frames, seq)):
                kb = ob.shape_key_add(name=f"f{f:04d}", from_mix=False)
                kb.data.foreach_set("co", [c for p in pts for c in p])
                vals = [1.0 if g == f else 0.0 for g in (f - 1, f, f + 1)]
                C.bake(me.shape_keys, f'key_blocks["{kb.name}"].value', [f - 1, f, f + 1], vals)
            print(f"ANIM B5 strip {ob.name}: {len(frames)} frame shapes", flush=True)
        sc.frame_set(frames[0])
        print(f"ANIM B5 curtain: {moved} of {len(st.STRIPS)} strips move", flush=True)

    # the camera: the plate's, moving
    m0 = cam_matrix(mod, cam)
    cfg = mod.CAMERAS[cam]
    d, speed = TRUCK[cam]
    if d is None:
        d = -(m0.to_3x3() @ Vector((0, 0, 1)))
    if cam == "curtain":
        d = (m0.translation - Vector(cfg["aim"])).normalized()      # straight back along its own axis
    n = len(frames)
    total = speed * C.BODY / C.FPS
    mats = []
    for i in range(n):
        u = C.cruise(i / (n - 1), ease=10 / n)
        m = m0.copy()
        m.translation = m0.translation + d * (total * (u - 0.5))
        mats.append(m)
    cam_data = bpy.data.cameras.new("anim_cam")
    camo = bpy.data.objects.new("anim_cam", cam_data)
    bpy.context.scene.collection.objects.link(camo)
    cam_data.lens, cam_data.sensor_width, cam_data.sensor_fit = cfg["lens"], 36.0, "HORIZONTAL"
    cam_data.clip_start, cam_data.clip_end = 0.02, 200.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = cfg.get("fstop", 4.0)
    cam_data.dof.aperture_blades = 7
    cam_data.dof.focus_object = fo
    C.bake_object(camo, frames, mats)
    bpy.context.scene.camera = camo
    C.film_settings(exposure=cfg.get("exposure", mod.EXPOSURE))
    sc = bpy.context.scene
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = mod.WORLD
    mod.render_settings()
    C.volumes_off_blur()

    # checks: the bags against each other and the guards (bags only on the belt)
    guards = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("guard_")
              and not o.name.startswith(("guard_roll", "guard_seams", "guard_screws", "guard_flanges"))]
    bag_objs = {k: [o for o in mod._meshes(r) if not o.name.startswith("tag_")] for k, r in roots.items()}
    ks = list(bag_objs)
    chk = frames[::6] + [frames[-1]]
    for i in range(len(ks)):
        C.clearance(bag_objs[ks[i]], guards, chk, f"B5 {ks[i]} vs the side guards")
    print(f"ANIM B5_{cam}: guards checked {sorted(o.name for o in guards)}; belt {V} m/s; bags {sorted(roots)}; texture links moved {n_links}; camera {speed} m/s; "
          f"frames {frames[0]}-{frames[-1]} (cut {C.CUT0}-{C.CUT1}); fingerprint "
          f"{C.fingerprint([camo] + list(roots.values()), (frames[0], frames[len(frames) // 2], frames[-1]))}",
          flush=True)
    return camo


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cam = argv[argv.index("--cam") + 1] if "--cam" in argv else "overhead"
    out = BC.out_path(f"B5_{cam}", argv)
    build(cam)
    C.save(out)
