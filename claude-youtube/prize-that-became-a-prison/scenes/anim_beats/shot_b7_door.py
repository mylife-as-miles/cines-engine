"""Beat B7: the cell door closing. The detention corridor's close-up cell door (the `door` plate) swings shut with
weight; the camera pushes in slowly and the shot ends on the plate's own composition, the barred window held still.

    <bpy python> -I scenes/anim_beats/shot_b7_door.py [--out out/anim_beats/blend/B7_door.blend]

The set is scenes/stages/detention_corridor.py exactly as the film's `door` plate uses it (its per-camera light trims
applied through its own apply_camera). The stage's cell door is a generated prop, a 1.1 m-deep block that cannot
swing, so for the close door only:
- the prop's block is taken out and a leaf is built in its place in the door's own metres (the stage's door-local
  frame): a 96 mm steel slab with the vision panel cut through, in the stage's own blue-grey door paint
  (detention_corridor_mats.door_steel, with its dents, chips, drips and the rubbed band round the window and lock),
  bevelled edges; a pressed-steel jamb either side and a head, in the frame steel;
- everything the stage hung on that leaf (window frame and weld, reveal liners, glass, the four round bars and their
  tie, hinge leaves and screws, deadlock, the closed food hatch and its fittings) is parented to a pivot on the hinge
  knuckles' axis; the frame-side hinge leaves, the knuckles, trims, liners and call point stay where they are;
- the cell door opens outward into the corridor (it stands 38 degrees ajar, its latch edge toward the lens side of
  the corridor), so the leaf's back face and latch edge are never toward the camera.

Motion: the door stands ajar for 0.9 s, then is pushed shut: a slow start that gathers speed (the leaf's mass), the
latch edge reaching the frame at about 0.6 m/s at 2.9 s; it strikes the stop, rebounds about half a degree twice
against the latch, and is still by 3.3 s. The cell's own night lights spill out through the gap while it is open.
Camera: the plate's camera, pushing in along its axis from 0.10 m behind the plate's position to 0.10 m in
front of it over the clip (about 2.6 % of the frame a second, eased only in the handles); f/5.6,
focused on the bars, the focus point riding with the leaf, so the window stays sharp as it swings toward the lens.
The corridor's haze is left out of this close-up (measured: invisible here, 28 % of the render time).
Frames 1-128 (4.5 s body, the cut uses 11-118).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beats_common as BC  # noqa: E402

C = BC.C
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

NAME = "B7_door"
OPEN = 38.0                    # deg ajar
T_PUSH, T_SHUT = 0.90, 2.90    # s from frame 1: the push starts, the leaf meets the stop
BOUNCE = (1.0, 0.11, 0.085)    # rebound amplitude (deg), arch period (s), decay (s)
PUSH = (-0.10, 0.10)           # m along the camera's axis from the plate's position: start, end
X_BACK = 0.205                 # door-local: the leaf's back face (its front is the stage's LEAF, 0.301)
LEAF_Y = 0.443                 # the leaf's half width (the knuckle axis is at y -0.447)
LEAF_Z = (0.012, 2.060)
JAMB_Y = 0.452                 # the latch jamb's inner face: clear of the leaf's back corner through the whole swing
AXIS = (0.3115, -0.447)        # door-local: the hinge knuckles' axis (stage: LEAF + 0.0105, y -0.447)

ON_LEAF = ("bar0", "bar1", "bar2", "bar3", "bar_tie", "win_frame", "weld", "rev_b", "rev_t", "rev_s", "glass",
           "deadlock", "lock_face", "hinge_leaf", "hscrew", "closed_flap", "flap_knuckles", "slide", "bolt_knob",
           "hatch_jamb", "hatch_head", "hatch_sill")


def door_angle(t):
    """Degrees ajar at time t (s from frame 1), plus BC.never_still's invisible drift (see there)."""
    if t <= T_PUSH:
        a = OPEN
    elif t < T_SHUT:
        u = (t - T_PUSH) / (T_SHUT - T_PUSH)
        e = u * u * (0.5 + 0.5 * u)          # starts from rest and is still gathering speed at the stop
        a = OPEN * (1.0 - e)
    else:
        a = BC.damped_bounce(t - T_SHUT, *BOUNCE)
    return a + BC.never_still(t, 0.004)


def slab_with_hole(name, ys, zs, x0, x1, mat):
    """A slab on a 3 x 3 grid (ys, zs: four lines each, door-local) with its centre cell open, front at x1 and back
    at x0, its outer edges and the hole's sides closed."""
    bm = bmesh.new()
    F = [[bm.verts.new((x1, y, z)) for z in zs] for y in ys]
    B = [[bm.verts.new((x0, y, z)) for z in zs] for y in ys]
    for i in range(3):
        for j in range(3):
            if (i, j) == (1, 1):
                continue
            bm.faces.new((F[i][j], F[i + 1][j], F[i + 1][j + 1], F[i][j + 1]))
            bm.faces.new((B[i][j + 1], B[i + 1][j + 1], B[i + 1][j], B[i][j]))
    outer = [(i, 0) for i in range(4)] + [(3, j) for j in range(1, 4)] + [(i, 3) for i in (2, 1, 0)] + [(0, j) for j in (2, 1)]
    hole = [(1, 1), (2, 1), (2, 2), (1, 2)]
    for loop in (outer, hole):
        for k in range(len(loop)):
            (a, b), (c, d) = loop[k], loop[(k + 1) % len(loop)]
            bm.faces.new((F[a][b], F[c][d], B[c][d], B[a][b]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.0025, 2, "ANGLE", math.radians(50)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    return ob


def build():
    BC.set_clock(108, 10)
    mod = C.stage("detention_corridor", cast=False)
    import detention_corridor_set as st
    import detention_corridor_mats as mt
    C.remove_stage_cameras()
    side, y = st.CLOSE
    idx = st.CELL_DOORS.index(st.CLOSE)
    xf, turn = st.door_xf(side, y)
    base = Vector(xf((0, 0, 0)))
    door_rot = Matrix.Rotation(turn, 4, "Z")
    door_m = Matrix.Translation(base) @ door_rot          # door-local -> world

    # the prop's block out (its mesh is shared with the other doors: only this object goes)
    holder = next(o for o in bpy.data.objects if o.type == "EMPTY" and o.name.startswith("cell-door")
                  and (o.matrix_world.translation - base).length < 1e-3)
    gone = [holder] + list(holder.children_recursive)
    for o in gone:
        bpy.data.objects.remove(o, do_unlink=True)

    # the leaf, in door-local metres, and the frame round it
    steel = mt.door_steel("B7 leaf steel", paint=st.DOOR_PAINT,
                          polish=((st.WIN_IY + st.WIN_FW, st.WIN_IZ + st.WIN_FW), (0.41, 1.72)))
    zc = 1.5
    leaf = slab_with_hole("B7 leaf", (-LEAF_Y, -st.WIN_IY, st.WIN_IY, LEAF_Y),
                          (LEAF_Z[0], zc - st.WIN_IZ, zc + st.WIN_IZ, LEAF_Z[1]), X_BACK, st.LEAF, steel)
    leaf.matrix_world = door_m
    frame_m = st.M["frame_steel"]
    jambs = []
    for nm, (ya, yb) in (("hinge", (-st.OPEN_W / 2, -0.459)), ("latch", (JAMB_Y, st.OPEN_W / 2))):
        jambs.append(st.box(f"B7 jamb {nm}", (0.288 - X_BACK, yb - ya, st.OPEN_H), xf(((0.288 + X_BACK) / 2, (ya + yb) / 2, st.OPEN_H / 2)),
                            frame_m, bevel=0.002, rot=(0, 0, turn)))
    jambs.append(st.box("B7 jamb head", (0.288 - X_BACK, st.OPEN_W, st.OPEN_H - LEAF_Z[1] - 0.004),
                        xf(((0.288 + X_BACK) / 2, 0.0, (st.OPEN_H + LEAF_Z[1] + 0.004) / 2)), frame_m, bevel=0.002,
                        rot=(0, 0, turn)))
    jambs.append(st.box("B7 threshold", (0.12, st.OPEN_W, 0.008), xf((0.25, 0.0, 0.004)), st.M["frame_steel"],
                        bevel=0.002, rot=(0, 0, turn)))

    # the hinge pivot; the leaf and all it carries turn about it
    pivot = bpy.data.objects.new("B7 hinge pivot", None)
    bpy.context.scene.collection.objects.link(pivot)
    pivot.matrix_world = Matrix.Translation(xf((AXIS[0], AXIS[1], 0.0))) @ door_rot
    bpy.context.view_layer.update()
    carried = [leaf] + [o for o in bpy.data.objects if o.name.startswith(f"cd{idx}_")
                        and o.name[len(f"cd{idx}_"):].split(".")[0].rstrip("0123456789") in
                        {n.rstrip("0123456789") for n in ON_LEAF}]
    # the focus point (the bars' plane) rides with the leaf: the focus follows the window as it swings
    fx = bpy.data.objects["fx_door"]
    carried.append(fx)
    print(f"ANIM B7 leaf carries {len(carried)} parts: {sorted(o.name for o in carried)}", flush=True)

    # Each carried part is keyed in world space, frame by frame (no parenting: Cycles' persistent data, which the box
    # renders keep between frames, missed the children's motion when they hung from an animated parent, and lit the
    # shut leaf with the shadow of the open one, measured here on 28 Nov).
    frames = C.FRAMES
    angles = [door_angle(C.t_of(f)) for f in frames]
    p0 = pivot.matrix_world.copy()
    swings = [Matrix.Translation(p0.translation) @ Matrix.Rotation(-math.radians(a), 4, "Z")
              @ Matrix.Translation(-p0.translation) for a in angles]
    for o in carried:
        rest = o.matrix_world.copy()
        sc_ = rest.to_scale()
        C.bake_object(o, frames, [s @ rest for s in swings])
        o.scale = sc_
    pivot.rotation_mode = "XYZ"
    C.bake(pivot, "rotation_euler", frames, [turn - math.radians(a) for a in angles], index=2)

    # the camera: the plate's, pushing in along its own axis
    cfg = mod.CAMERAS["door"]
    loc0, aim = Vector(cfg["loc"]), Vector(cfg["aim"])
    axis = (aim - loc0).normalized()
    n = len(frames)
    locs = [loc0 + axis * (PUSH[0] + (PUSH[1] - PUSH[0]) * C.cruise(i / (n - 1), ease=0.09)) for i in range(n)]
    cam = C.moving_camera("anim_cam", frames, locs, [aim] * n, cfg["lens"], cfg["fstop"], focus="fx_door")
    mod.apply_camera("door")
    cam.data.clip_start = cfg.get("clip", 0.02)
    C.film_settings(exposure=cfg.get("exposure", mod.EXPOSURE))
    sc = bpy.context.scene
    sc.cycles.sample_clamp_indirect = 6.0     # as the stage's apply_camera sets it
    sc.cycles.blur_glossy = 0.5
    sc.cycles.volume_step_rate = 2.0
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    C.volumes_off_blur()
    # The corridor's haze (and the visitation room's) left out of this close-up: rendered both ways on 28 Nov (frame
    # 120, 640x360, 32 spp, same seed) they differ by 1.0 level in 255 on average (99th percentile 8), and the haze
    # costs 28 % of the frame's sampling time. Nothing in this frame reads as haze.
    hazes = [o for o in bpy.data.objects if o.type == "MESH" and C.is_volume_only(o)]
    for o in hazes:
        o.hide_render = True
    print(f"ANIM B7 haze left out: {sorted(o.name for o in hazes)}", flush=True)

    # checks: the swinging leaf against the fixed frame, liners, wall and knuckles, through the swing
    bpy.context.view_layer.update()
    moving = [o for o in carried if o.type == "MESH"]
    fixed = jambs + [o for o in bpy.data.objects if o.type == "MESH" and (
        o.name.startswith(f"cd{idx}_liner") or o.name.startswith(f"cd{idx}_trim") or o.name.startswith(f"cd{idx}_head")
        or o.name.startswith(f"cd{idx}_hinge_frame") or o.name.startswith("wall_r"))]
    swing = [f for f in frames if 0.05 < angles[frames.index(f)] < OPEN - 0.05][::3] + \
        [f for f in frames if C.t_of(f) >= T_SHUT][:8] + [frames[-1]]
    C.clearance(moving, fixed, swing, "B7 leaf vs frame, jambs, liners, wall")
    t_end = max(C.t_of(f) for f, a in zip(frames, angles) if a > 0.01)
    print(f"ANIM {NAME}: {OPEN} deg ajar, pushed at {T_PUSH} s, shut at {T_SHUT} s, still from {t_end:.2f} s; "
          f"latch-edge speed at the stop {math.radians(OPEN) * 2.5 / (T_SHUT - T_PUSH) * 0.894:.2f} m/s; frames "
          f"{frames[0]}-{frames[-1]}; fingerprint {C.fingerprint([cam, pivot], (frames[0], 50, frames[-1]))}", flush=True)
    return cam


if __name__ == "__main__":
    out = BC.out_path(NAME)
    build()
    C.save(out)
