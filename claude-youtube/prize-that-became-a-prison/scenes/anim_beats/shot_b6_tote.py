"""Beat B6: the officer lifts the tote off the inspection bench (the `handbags_touch` insert: the three handbags on
the bench, his right hand closed on the tote's handles from the top of frame).

    <bpy python> -I scenes/anim_beats/shot_b6_tote.py [--out out/anim_beats/blend/B6_tote.blend]

The set, the props, the cast and the officer's grip are scenes/stages/inspection_room.py exactly as its
`handbags_touch` camera has them (layout "three bags", pose "bag_touch": the arm solved onto the handles, the forearm
rolled palm down, the fingers and thumb closed round them). The stage shows the tote already 22 mm up; here it starts
resting on the bench, and the officer raises it:
- the rest: the tote on the bench (0.5 mm clear), the arm solved down onto it as two bones on the rig's own lengths
  (shoulder where the stage posed it, the elbow in the plane of the stage's pose, the hand turning with the forearm
  about the handle in its fist), the fingers in the stage's grip;
- the lift: from 1.0 s to 3.3 s the arm, as posed at rest, and the tote in its closed hand rise together by 7 cm
  (eased in and out: the weight comes on slowly), overshoot 3.5 mm and settle by 4 s, then creep 3 mm more to the
  end. Nothing changes between the arm, the hand and the tote, so the grip and every contact stay exactly the
  stage's; the officer's shoulder rises with the arm (he straightens; it is out of frame). Tried first and rejected
  on 28 Nov, measured: (1) the hand rising 10-13 cm with the shoulder fixed and the tote hanging from it: the elbow
  rose a third as much and the forearm, which lies just over the tote's back edge, sank into the bag (the sleeve's
  intersections grew from the stage's own 84 triangle pairs to 400); (2) the arm and tote turning together about the
  shoulder: the contacts held, but the tote's base swung into the satchel beside it;
- nothing else in the cast moves;
- the camera is the plate's: its aim point rises 0.06 m (about 3 degrees of tilt) with the lift, eased, so the tote
  stays in frame while the satchel and the shoulder bag sink toward the bottom edge; f/4 focused on the tote's front
  seam, the focus point riding with the tote.
Frames 1-128 (4.5 s body, the cut uses 11-118).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beats_common as BC  # noqa: E402

C = BC.C
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

NAME = "B6_tote"
CAM = "handbags_touch"
T_LIFT = (1.0, 3.3)       # s: the lift
RISE = 0.07               # m the hand and the tote rise
OVERSHOOT = 0.05          # of RISE, settling over about 0.7 s
CREEP = 0.003             # m more over the rest of the clip
TILT = 0.06               # m the camera's aim point rises
REST_Z_GAP = 0.0005       # m between the tote's base and the bench top at rest


def lift_rise(t):
    """Metres the hand (and the tote in it) have risen at time t."""
    u = (t - T_LIFT[0]) / (T_LIFT[1] - T_LIFT[0])
    a = RISE * C.smoother(u)
    if t > T_LIFT[1]:
        dt = t - T_LIFT[1]
        a += RISE * OVERSHOOT * math.exp(-dt / 0.25) * math.sin(math.pi * dt / 0.7)
        a += CREEP * C.smooth(dt / (C.t_of(C.F1) - T_LIFT[1]))
    return a + BC.never_still(t, 0.0002)


def two_bone(S, W, L1, L2, pole):
    """Elbow position for shoulder S, wrist W, bone lengths, elbow on the side of `pole` (a direction)."""
    d = (W - S).length
    d = min(d, 0.999 * (L1 + L2))
    u = (W - S).normalized()
    along = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, L1 * L1 - along * along))
    n = (pole - u * pole.dot(u)).normalized()
    return S + u * along + n * h


def aimed(ref, head, direction):
    """Bone matrix `ref` (armature space) turned about its own head by the smallest rotation that points its Y
    axis along `direction`, then moved so its head is at `head`."""
    y = (ref.to_3x3() @ Vector((0, 1, 0))).normalized()
    r = y.rotation_difference(direction.normalized()).to_matrix()
    m = (r @ ref.to_3x3()).to_4x4()
    m.translation = head
    return m


def build():
    BC.set_clock(108, 10)
    mod = C.stage("inspection_room", cast=True)
    import rigged
    cfg = mod.CAMERAS[CAM]
    C.remove_stage_cameras()
    probe = C.moving_camera("probe", [1], [Vector(cfg["loc"])], [Vector(cfg["aim"])], cfg["lens"], cfg["fstop"])
    probe["stage_camera"] = CAM
    mod.apply_camera(CAM)                     # layout, tote 22 mm up, cast blocked and posed for this insert
    bpy.data.objects.remove(probe, do_unlink=True)
    S_ = mod._STATE
    tote = S_["props"]["handbag-tote"]
    officer = S_["holders"]["OfficerA"]
    rig = rigged.rig_of(officer)
    pb = rig.pose.bones
    bpy.context.view_layer.update()
    names = ("upper_arm_fk.R", "forearm_fk.R", "hand_fk.R")
    ref = {n: pb[n].matrix.copy() for n in names}             # armature space, as the stage posed them
    Sh = ref["upper_arm_fk.R"].translation.copy()
    E0 = ref["forearm_fk.R"].translation.copy()
    W0 = ref["hand_fk.R"].translation.copy()
    L1, L2 = pb["upper_arm_fk.R"].length, pb["forearm_fk.R"].length
    pole = E0 - Sh
    rw = rig.matrix_world.copy()
    rw_inv = rw.inverted()

    # the tote's world placement at the stage's 22 mm, and where it rests
    mesh = [o for o in tote.children_recursive if o.type == "MESH" and o.name != "tote front hem"]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in mesh for v in o.data.vertices]
    base_z = min(p.z for p in pts)
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    drop = (mod.TOP + REST_Z_GAP) - base_z                    # negative: down onto the bench
    tote_ref = tote.matrix_world.copy()
    crown = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z))   # the handles' crown, in the closed hand
    frames = C.FRAMES
    times = [C.t_of(f) for f in frames]

    # the rest: the tote on the bench, the arm solved down onto it (the hand turning with the forearm about the
    # handle in the fist; the grip point G is the crown)
    rest_off = Vector((0, 0, drop))
    G0 = rw_inv @ crown
    f0 = (W0 - E0).normalized()
    G = G0 + rw_inv.to_3x3() @ rest_off
    W = W0 + rw_inv.to_3x3() @ rest_off
    for _ in range(5):
        E = two_bone(Sh, W, L1, L2, pole)
        Rf = f0.rotation_difference((W - E).normalized()).to_matrix()
        W = G - Rf @ (G0 - W0)
    E = two_bone(Sh, W, L1, L2, pole)
    Rf = f0.rotation_difference((W - E).normalized()).to_matrix()
    hand_rest = (Rf @ ref["hand_fk.R"].to_3x3()).to_4x4()
    hand_rest.translation = W
    rest = {"upper_arm_fk.R": aimed(ref["upper_arm_fk.R"], Sh, E - Sh),
            "forearm_fk.R": aimed(ref["forearm_fk.R"], E, W - E), "hand_fk.R": hand_rest}
    grip_rest_err = ((rw @ (W + Rf @ (G0 - W0))) - (crown + rest_off)).length
    tote_rest = Matrix.Translation(rest_off) @ tote_ref

    # the lift: the arm as posed at rest and the tote in its hand rise together, unchanged (the officer straightens
    # and his shoulder comes up with them; it is out of frame)
    rises = [lift_rise(t) for t in times]
    up_a = rw_inv.to_3x3() @ Vector((0, 0, 1))
    tote_m, arm = [], {n: [] for n in names}
    for r in rises:
        tote_m.append(Matrix.Translation((0, 0, r)) @ tote_rest)
        for n in names:
            arm[n].append(Matrix.Translation(up_a * r) @ rest[n])
    if tote.parent is not None:                        # keyed in the parent's space
        pm = (tote.parent.matrix_world @ tote.matrix_parent_inverse).inverted()
        C.bake_object(tote, frames, [pm @ m for m in tote_m])
    else:
        C.bake_object(tote, frames, tote_m)
    for n in names:
        p = pb[n]
        p.rotation_mode = "QUATERNION"
    quats = {n: [] for n in names}
    locs = {n: [] for n in names}
    for i, f in enumerate(frames):
        for n in names:                                   # parent first: each child's basis depends on it
            pb[n].matrix = arm[n][i]
            bpy.context.view_layer.update()
            q = pb[n].rotation_quaternion.copy()
            if quats[n] and Vector(quats[n][-1]).dot(Vector(q)) < 0:
                q.negate()
            quats[n].append(tuple(q))
            locs[n].append(tuple(pb[n].location))
    for n in names:
        C.bake_vector(rig, f'pose.bones["{n}"].rotation_quaternion', frames, quats[n], group=n)
        C.bake_vector(rig, f'pose.bones["{n}"].location', frames, locs[n], group=n)

    # camera: the plate's, its aim rising with the lift; the focus point rides on the tote's front seam
    fx = bpy.data.objects[cfg["focus"]]
    fx_ref = fx.matrix_world.copy()
    C.bake_object(fx, frames, [m @ tote_ref.inverted() @ fx_ref for m in tote_m])
    loc0, aim0 = Vector(cfg["loc"]), Vector(cfg["aim"])
    aims = [aim0 + Vector((0, 0, TILT * C.smoother((t - T_LIFT[0] + 0.25) / (T_LIFT[1] - T_LIFT[0] + 0.6))))
            for t in times]
    cam = C.moving_camera("anim_cam", frames, [loc0] * len(frames), aims, cfg["lens"], cfg["fstop"],
                          focus=cfg["focus"])
    cam["stage_camera"] = CAM
    cam.data.shift_x, cam.data.shift_y = cfg.get("shift", (0.0, 0.0))
    C.film_settings(exposure=cfg.get("exposure", mod.EXPOSURE))
    sc = bpy.context.scene
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = mod.WORLD
    sc.cycles.sample_clamp_indirect = 3.0      # as the stage's apply_camera sets it
    sc.cycles.blur_glossy = 0.6
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH"),
                 ("denoising_input_passes", "RGB_ALBEDO_NORMAL")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    C.volumes_off_blur()

    # checks
    bench = [bpy.data.objects["bench_top"]]
    others = [o for k in ("handbag-satchel", "handbag-shoulder") for o in S_["props"][k].children_recursive if o.type == "MESH"]
    body = [o for o in officer.children_recursive if o.type == "MESH" and not o.name.endswith(("eye0", "eye1"))]
    check = frames[::4] + [frames[-1]]
    C.clearance(mesh, bench, [f for f in check if C.t_of(f) > T_LIFT[0] + 0.05], "B6 tote vs bench (lifted)")
    C.clearance(mesh, others, check, "B6 tote vs the other two bags")
    suit = [o for o in officer.children_recursive if o.type == "MESH" and "suit" in o.name]
    # (the stage's own grip already has the cuff touching the near handle: compare the counts with frame 1's)
    C.clearance(mesh, suit, check, "B6 tote vs the officer's sleeve (frame 1 is the stage's own grip)")
    sc.frame_set(frames[0])
    bpy.context.view_layer.update()
    z0 = min((o.matrix_world @ v.co).z for o in mesh for v in o.data.vertices)
    g_end = rw @ pb["hand_fk.R"].matrix.translation
    sc.frame_set(frames[-1])
    bpy.context.view_layer.update()
    g_end = (rw @ pb["hand_fk.R"].matrix.translation) - g_end
    sc.frame_set(C.F0)
    print(f"ANIM B6 rest: tote base {1000 * (z0 - mod.TOP):.1f} mm over the bench, grip on the crown within "
          f"{1000 * grip_rest_err:.2f} mm; lift over {T_LIFT} s: the wrist rises "
          f"{1000 * g_end.z:.0f} mm and moves {1000 * Vector((g_end.x, g_end.y, 0)).length:.0f} mm across; "
          f"body meshes {len(body)}", flush=True)
    print(f"ANIM {NAME}: frames {frames[0]}-{frames[-1]}; fingerprint "
          f"{C.fingerprint([cam, tote, rig], (frames[0], 64, frames[-1]))}", flush=True)
    return cam


if __name__ == "__main__":
    out = BC.out_path(NAME)
    build()
    C.save(out)
