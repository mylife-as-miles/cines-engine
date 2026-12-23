"""Finish each cast pose on the rig, after the editor's preset (relaxed, sitting or contrapposto), and add the
plain props the pose rests on: a seat, a table and a closed-looking laptop, a desk, a bed edge, a door frame, and
the parent's phone parented to her hand bone. Props carry no text, logos or screens with content.

Directions: the characters face -Y; +X is their left. All targets are measured on the body in its bind pose
(the editor pose at export), then the rig is turned joint to joint (beyond_rig).
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector

import beyond_rig as br

FWD = Vector((0, -1, 0))
LEFT = Vector((1, 0, 0))
UP = Vector((0, 0, 1))


# ------------------------------------------------------------------------------------------------ props
def _mat(name, rgb, rough=0.7, metal=0.0, emit=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*emit[0], 1)
        p.inputs["Emission Strength"].default_value = emit[1]
    m["cast_kind"] = "prop"
    return m


def prop_box(holder, name, center, size, material, bevel=0.004):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = Vector(center)
    me.materials.append(material)
    if bevel:
        b = ob.modifiers.new("Bevel", "BEVEL")
        b.width = min(bevel, min(size) * 0.45)
        b.segments = 2
    for p in me.polygons:
        p.use_smooth = False
    ob.parent = holder
    ob.matrix_parent_inverse = holder.matrix_world.inverted()
    ob["cast_prop"] = True
    return ob


def body_points(body_obj):
    return np.array([p[:] for p in br.eval_points(body_obj)])


def seat_height(body_obj, arm, objs):
    """The underside of the seated figure: the lowest garment or skin point near the pelvis."""
    pel = br.bone_head(arm, "pelvis")
    zs = []
    for o in objs:
        P = np.array([p[:] for p in br.eval_points(o)])
        near = (np.abs(P[:, 0] - pel.x) < 0.17) & (np.abs(P[:, 1] - pel.y) < 0.16) & (P[:, 2] < pel.z)
        if near.any():
            zs.append(P[near, 2].min())
    return float(min(zs))


def floor_z(body_obj):
    return float(body_points(body_obj)[:, 2].min())


def stool(holder, cid, seat_z, center_xy, width=0.46, depth=0.42, legs_to=None):
    wood = _mat("prop seat", (0.09, 0.085, 0.08), 0.55)
    obs = [prop_box(holder, f"prop_{cid}_seat", (center_xy[0], center_xy[1], seat_z - 0.02), (width, depth, 0.04), wood)]
    if legs_to is not None:
        h = seat_z - 0.04 - legs_to
        for sx in (-1, 1):
            for sy in (-1, 1):
                obs.append(prop_box(holder, f"prop_{cid}_seat_leg{sx}{sy}",
                                    (center_xy[0] + sx * (width / 2 - 0.03), center_xy[1] + sy * (depth / 2 - 0.03),
                                     legs_to + h / 2), (0.03, 0.03, h), wood, bevel=0.002))
    return obs


def table(holder, cid, top_z, center_xy, width=1.2, depth=0.7, floor=None, name="table"):
    wood = _mat("prop table", (0.12, 0.11, 0.1), 0.5)
    obs = [prop_box(holder, f"prop_{cid}_{name}", (center_xy[0], center_xy[1], top_z - 0.015),
                    (width, depth, 0.03), wood)]
    if floor is not None:
        h = top_z - 0.03 - floor
        for sx in (-1, 1):
            for sy in (-1, 1):
                obs.append(prop_box(holder, f"prop_{cid}_{name}_leg{sx}{sy}",
                                    (center_xy[0] + sx * (width / 2 - 0.04), center_xy[1] + sy * (depth / 2 - 0.04),
                                     floor + h / 2), (0.04, 0.04, h), wood, bevel=0.003))
    return obs


def laptop(holder, cid, top_z, center_xy):
    """A plain laptop, open, its screen a dark blank (no interface, no text) facing the sitter."""
    shell = _mat("prop laptop", (0.06, 0.06, 0.065), 0.35, 0.3)
    screen = _mat("prop laptop screen", (0.01, 0.012, 0.015), 0.2, emit=((0.35, 0.4, 0.45), 0.15))
    base = prop_box(holder, f"prop_{cid}_laptop_base", (center_xy[0], center_xy[1], top_z + 0.009), (0.32, 0.22, 0.018), shell, 0.003)
    lid = prop_box(holder, f"prop_{cid}_laptop_lid", (center_xy[0], center_xy[1] - 0.115, top_z + 0.12), (0.32, 0.008, 0.215), shell, 0.003)
    lid.rotation_euler = (math.radians(-12), 0, 0)
    pane = prop_box(holder, f"prop_{cid}_laptop_screen", (center_xy[0], center_xy[1] - 0.109, top_z + 0.122), (0.29, 0.002, 0.18), screen, 0)
    pane.rotation_euler = (math.radians(-12), 0, 0)
    return [base, lid, pane]


# ------------------------------------------------------------------------------------------------ arm helpers
def place_arm(arm, side, elbow, forearm_dir, at_height=False):
    """Upper arm toward an elbow point (kept at its length), forearm along a world direction. at_height: put the
    elbow exactly at the target's height (a forearm resting on a table), as far out horizontally as needed."""
    s = br.bone_head(arm, f"upperarm_{side}")
    a = (br.bone_head(arm, f"lowerarm_{side}") - s).length
    elbow = Vector(elbow)
    if at_height:
        dz = elbow.z - s.z
        hor = Vector((elbow.x - s.x, elbow.y - s.y, 0))
        if abs(dz) < a * 0.98 and hor.length > 1e-6:
            hor = hor.normalized() * math.sqrt(a * a - dz * dz)
            elbow = Vector((s.x + hor.x, s.y + hor.y, elbow.z))
    e = s + (elbow - s).normalized() * a
    br.aim(arm, f"upperarm_{side}", e - s)
    br.aim(arm, f"lowerarm_{side}", Vector(forearm_dir))
    return br.bone_head(arm, f"hand_{side}")


def palm_to(arm, side, want, steps=3):
    """Roll the forearm (and a little of the hand) so the palm faces a world direction."""
    for _ in range(steps):
        fwd, _, n = br.palm_frame(arm, side)
        axis = br.limb_dir(arm, f"lowerarm_{side}")
        a = n - axis * n.dot(axis)
        b = Vector(want) - axis * Vector(want).dot(axis)
        if a.length < 1e-6 or b.length < 1e-6:
            return
        ang = math.degrees(a.angle(b))
        if a.cross(b).dot(axis) < 0:
            ang = -ang
        br.twist(arm, f"lowerarm_{side}", ang)


def hand_dir(arm, side, want):
    """Bend the wrist so the hand points along a world direction."""
    br.aim(arm, f"hand_{side}", Vector(want))


def hang_hand(arm, side, more=0.0):
    """A hand hanging with nothing to do: from the editor's nearly straight, fanned fingers, each one a little more
    bent than the one before it from the first to the last, lying close together, the thumb resting beside them."""
    bend = {"index": (1, 5, 4), "middle": (6, 9, 5), "ring": (9, 12, 6), "pinky": (9, 14, 7)}
    close = {"index": 7.0, "middle": 5.0, "ring": -1.5, "pinky": -6.5}
    for f, deg in bend.items():
        _, across, normal = br.palm_frame(arm, side)
        n = f"{f}_01_{side}"
        fwd = br.limb_dir(arm, n)
        toward = fwd.cross(across)                             # turns the finger toward the last finger's side
        br.rot_world(arm, n, toward.normalized(), close[f])
        for i, d in enumerate(deg, 1):
            n = f"{f}_0{i}_{side}"
            br.rot_world(arm, n, br.limb_dir(arm, n).cross(br.palm_frame(arm, side)[2]).normalized(), d + more)
    fwd = br.palm_frame(arm, side)[0]
    for i, d in enumerate((20, 10, 2), 1):                      # the thumb falls in beside the first finger
        n = f"thumb_0{i}_{side}"
        br.rot_world(arm, n, br.limb_dir(arm, n).cross(fwd).normalized(), d)


def head_look(arm, want_fwd, amount=1.0, bones=("neck_01", "neck_02", "head")):
    """Turn the head (spread over the neck) so the face looks along want_fwd."""
    share = amount / len(bones)
    for b in bones:
        M = (arm.matrix_world @ arm.pose.bones["head"].matrix).to_3x3()
        cur = -M.col[1]
        want = Vector(want_fwd).normalized()
        ang = math.degrees(cur.angle(want)) * share
        ax = cur.cross(want)
        if ax.length > 1e-6 and ang > 0.05:
            br.rot_world(arm, b, ax.normalized(), ang)


def lean(arm, deg, bones=("spine_02", "spine_03", "spine_04")):
    for b in bones:
        br.rot_world(arm, b, LEFT, deg / len(bones))


def ear(arm, side_sign):
    """World point just outside the ear: side_sign -1 = the character's right."""
    M = (arm.matrix_world @ arm.pose.bones["head"].matrix).to_3x3()
    up, fwd = M.col[0].normalized(), -M.col[1].normalized()
    right = fwd.cross(up)
    hj = br.bone_head(arm, "head")
    return hj + up * 0.075 + fwd * 0.005 + right * (-side_sign) * 0.085, up, fwd, right


# ------------------------------------------------------------------------------------------------ poses
def flat_feet(arm, body_obj):
    """Put both soles flat: the editor's sitting pose stands on its toes. Each foot turns at the ankle until the heel
    and the ball of the foot are level."""
    groups = {g.index: g.name for g in body_obj.vertex_groups}
    for s in "lr":
        idx = [v.index for v in body_obj.data.vertices if any(groups[g.group] == f"foot_{s}" and g.weight > 0.5 for g in v.groups)]
        for _ in range(3):
            P = br.eval_points(body_obj)
            an, ball = br.bone_head(arm, f"foot_{s}"), br.bone_head(arm, f"ball_{s}")
            h = Vector((ball.x - an.x, ball.y - an.y, 0))
            L = h.length
            h.normalize()
            U = [((P[i] - an).dot(h), P[i].z) for i in idx]
            u0, z0 = min((q for q in U if q[0] < 0.0), key=lambda q: q[1])
            u1, z1 = min((q for q in U if q[0] > 0.6 * L), key=lambda q: q[1])
            pitch = math.degrees(math.atan2(z0 - z1, u1 - u0))      # + : the heel is up
            br.rot_world(arm, f"foot_{s}", h.cross(Vector((0, 0, 1))), pitch)
            if abs(pitch) < 0.4:
                break


SEAT_PRESS = 0.034                                             # how far a seat sinks into itself on a hard floor
BOOT_SOLE = 0.0315                                             # the editor's lace-up boots, under the bare foot


def floor_under(P, pelvis):
    """Height of the floor for somebody sitting on it: a little above the lowest point of the round seat, which the
    floor presses flat (press_seat)."""
    near = np.hypot(P[:, 0] - pelvis[0], P[:, 1] - pelvis[1]) < 0.2
    return float(P[near, 2].min()) + SEAT_PRESS


def press_seat(P, pelvis, floor, gap=0.004, reach=0.30):
    """A seat on the floor: what would go through it lies flat on it (gap: the cloth between), and the flesh beside it
    swells out a little."""
    P = np.array(P, float)
    h, v = P[:, 2] - floor - gap, P[:, :2] - np.array([pelvis[0], pelvis[1]])
    r = np.maximum(np.linalg.norm(v, axis=1), 1e-6)
    near = np.clip((reach - r) / 0.06, 0, 1)
    out = 0.011 * near * np.clip(r / 0.06, 0, 1) * np.exp(-(np.maximum(h, 0) / 0.035) ** 2)
    P[:, :2] += v / r[:, None] * out[:, None]
    soft = 0.006                                               # no hard rim where the flat begins
    P[:, 2] += near * (soft * np.logaddexp(0, h / soft) - h) * (h < 6 * soft)
    return P


UPRIGHT = {"foot": Vector((0.9995, 0.032, 0.0)), "ball": Vector((-0.032, 0.9995, 0.0))}    # each bone's own up on a standing left foot


def stand_foot(arm, body_obj, side, out_deg=0.0):
    """Set a foot flat with its toes straight, turned outward by out_deg; returns the ankle's height over the sole."""
    sg = 1 if side == "l" else -1
    for b in ("foot", "ball"):
        n = f"{b}_{side}"
        up = ((arm.matrix_world @ arm.pose.bones[n].matrix).to_3x3() @ (UPRIGHT[b] * sg)).normalized()
        z = Vector((0, 0, 1))
        if up.angle(z) > 1e-4:
            br.rot_world(arm, n, up.cross(z).normalized(), math.degrees(up.angle(z)))
    if out_deg:
        br.rot_world(arm, f"foot_{side}", Vector((0, 0, 1)), sg * out_deg)
    g = {v.index for v in body_obj.vertex_groups if v.name in (f"foot_{side}", f"ball_{side}")}
    P = br.eval_points(body_obj)
    sole = min(P[v.index].z for v in body_obj.data.vertices if any(q.group in g and q.weight > 0.5 for q in v.groups))
    return br.bone_head(arm, f"foot_{side}").z - sole


def _seated_props(holder, arm, body_obj, cid, garments, with_legs=True):
    seat_z = seat_height(body_obj, arm, garments + [body_obj])
    fz = floor_z(body_obj)
    pel = br.bone_head(arm, "pelvis")
    return seat_z, fz, stool(holder, cid, seat_z, (pel.x, pel.y + 0.04), legs_to=fz if with_legs else None)


def agent_a_seated(holder, arm, body_obj, garments):
    flat_feet(arm, body_obj)
    head_look(arm, Vector((0, -1, -0.45)), 1.0)
    lean(arm, 14)
    seat_z, fz, props = _seated_props(holder, arm, body_obj, "agent_a", garments)
    top = seat_z + 0.29
    sh = {s: br.bone_head(arm, f"upperarm_{s}") for s in "lr"}
    for s, sg in (("l", 1), ("r", -1)):
        elbow = Vector((sh[s].x + sg * 0.05, sh[s].y - 0.16, top + 0.070))                   # the forearm's own thickness and its sleeve
        wrist = place_arm(arm, s, elbow, Vector((-sg * 0.42, -0.9, 0.0)), at_height=True)
        el = br.bone_head(arm, f"lowerarm_{s}")
        reach = (wrist - el).length
        drop = (el.z - (top + 0.088)) / reach                      # both wrists at the keyboard's height, fingers on the keys
        br.aim(arm, f"lowerarm_{s}", Vector((-sg * 0.42, -0.9, 0.0)).normalized() * math.sqrt(1 - drop * drop) - Vector((0, 0, drop)))
        palm_to(arm, s, Vector((0, 0, -1)))
        hand_dir(arm, s, Vector((-sg * 0.3, -0.95, -0.02)))
        br.curl(arm, s, (12, 18, 10), (5, 8, 5))
    chest = br.bone_head(arm, "spine_04")
    t_y = chest.y - 0.36
    props += table(holder, "agent_a", top, (chest.x, t_y - 0.165), 1.3, 0.75, floor=fz)
    props += laptop(holder, "agent_a", top, (chest.x, t_y - 0.2))
    return props


def deputy_seated(holder, arm, body_obj, garments):
    flat_feet(arm, body_obj)
    head_look(arm, Vector((0, -1, -0.25)), 1.0)
    lean(arm, 5)
    seat_z, fz, props = _seated_props(holder, arm, body_obj, "deputy", garments)
    top = seat_z + 0.335                                          # its hand lies on the desk
    sh = br.bone_head(arm, "upperarm_r")
    place_arm(arm, "r", Vector((sh.x - 0.06, sh.y - 0.12, top + 0.011)), Vector((0.25, -0.96, 0.0)), at_height=True)
    palm_to(arm, "r", Vector((0, 0, -1)))
    hand_dir(arm, "r", Vector((0.2, -0.97, -0.1)))
    br.curl(arm, "r", (10, 15, 8), (5, 8, 5))
    # the other hand rests on the thigh, above the cloth
    kn = br.bone_head(arm, "calf_l")
    th = br.bone_head(arm, "thigh_l")
    br.reach(arm, "l", th.lerp(kn, 0.60) + Vector((0.0, 0.0, 0.128)), br.bone_head(arm, "upperarm_l") + Vector((0.3, 0.1, -0.3)))
    palm_to(arm, "l", Vector((0, 0, -1)))
    hand_dir(arm, "l", (kn - th).normalized() + Vector((-0.12, 0.0, -0.10)))
    br.curl(arm, "l", (12, 14, 8), (5, 8, 5))
    chest = br.bone_head(arm, "spine_04")
    props += table(holder, "deputy", top, (chest.x, chest.y - 0.62), 1.4, 0.75, floor=fz, name="desk")
    return props


def agent_b_stand(holder, arm, body_obj, garments):
    """Arms folded: the left forearm lies across the waist with its hand under the right elbow; the right forearm
    lies above and before it, its hand resting on the left upper arm."""
    sh = {s: br.bone_head(arm, f"upperarm_{s}") for s in "lr"}
    z = sh["l"].z - 0.165                                        # forearms' height: the lower one under the bust
    place_arm(arm, "l", Vector((sh["l"].x + 0.002, -0.128, z - 0.022)), Vector((-0.955, -0.30, 0.0)))
    place_arm(arm, "r", Vector((sh["r"].x - 0.012, -0.158, z + 0.045)), Vector((0.955, -0.27, 0.19)))
    palm_to(arm, "l", Vector((0, 0.45, 1)))
    palm_to(arm, "r", Vector((0, 1, -0.25)))
    hand_dir(arm, "l", Vector((-0.93, 0.30, 0.10)))
    hand_dir(arm, "r", Vector((0.90, 0.37, -0.03)))
    br.curl(arm, "l", (18, 24, 14), (8, 14, 8))
    br.curl(arm, "r", (12, 16, 10), (6, 12, 8))
    head_look(arm, Vector((0, -1, 0.05)), 0.6)
    return []


def agent_c_stand(holder, arm, body_obj, garments):
    """Both arms hanging, the right a little bent. (A hand in the trouser pocket has to lift the front of a buttoned
    jacket out of its way, which the draped jacket cannot follow: the hand came through the cloth.)"""
    wl, sh = br.bone_head(arm, "hand_l"), br.bone_head(arm, "upperarm_r")
    mid = br.bone_head(arm, "pelvis").x
    br.reach(arm, "r", Vector((2 * mid - wl.x - 0.030, wl.y - 0.035, wl.z + 0.020)), sh + Vector((-0.20, 0.4, -0.3)))
    palm_to(arm, "r", Vector((1, 0.35, 0)))
    hand_dir(arm, "r", Vector((0.02, -0.10, -0.99)))
    hand_dir(arm, "l", Vector((0.19, -0.10, -0.97)))
    inward = Vector((-1, -0.22, 0))
    fwd, _, n = br.palm_frame(arm, "l")                         # the palm toward the thigh; the forearm stays as it was draped
    br.rot_world(arm, "hand_l", fwd, math.degrees(math.atan2(n.cross(inward).dot(fwd), n.dot(inward))))
    hang_hand(arm, "r", 2.0)
    hang_hand(arm, "l")
    head_look(arm, Vector((0.25, -1, 0)), 0.7)
    return []


def parent_stand(holder, arm, body_obj, garments):
    """Phone at the right ear, held in the right hand."""
    e, up, fwd, right = ear(arm, -1)
    sh = br.bone_head(arm, "upperarm_r")
    wrist = e - up * 0.105 + fwd * 0.04 + right * 0.035
    br.reach(arm, "r", wrist, sh + right * 0.2 + fwd * 0.25 - up * 0.35)
    palm_to(arm, "r", -right)
    hand_dir(arm, "r", (up * 0.9 + fwd * 0.25 - right * 0.15))
    br.curl(arm, "r", (28, 32, 20), (15, 20, 10))
    wl, sl = br.bone_head(arm, "hand_l"), br.bone_head(arm, "upperarm_l")     # the other arm clear of the hip, for its sleeve
    br.reach(arm, "l", wl + Vector((0.050, -0.010, 0.014)), sl + Vector((0.20, 0.4, -0.3)))
    # the phone: a plain dark slab in the palm, against the ear, parented to the hand bone
    hf, across, n = br.palm_frame(arm, "r")
    w = br.bone_head(arm, "hand_r")
    c = w + hf * 0.075 + n * 0.016
    case = _mat("prop phone", (0.025, 0.025, 0.028), 0.35, 0.2)
    ph = prop_box(holder, "prop_parent_phone", c, (0.072, 0.008, 0.148), case, 0.003)
    # orient: long side along the hand toward the ear, thin side along the palm normal
    from mathutils import Matrix
    zax = (e - c).normalized()
    yax = n - zax * n.dot(zax)
    yax.normalize()
    xax = yax.cross(zax)
    ph.matrix_world = Matrix.Translation(c) @ Matrix((xax, yax, zax)).transposed().to_4x4()
    mw = ph.matrix_world.copy()
    ph.parent = arm
    ph.parent_type = "BONE"
    ph.parent_bone = "hand_r"
    ph.matrix_world = mw
    head_look(arm, Vector((-0.15, -1, -0.15)), 0.5)
    return [ph]


def mother_stand(holder, arm, body_obj, garments):
    """Standing still in a doorway: a plain frame round her."""
    pel = br.bone_head(arm, "pelvis")
    fz = floor_z(body_obj)
    paint = _mat("prop door frame", (0.32, 0.31, 0.29), 0.6)
    y = pel.y + 0.02
    obs = []
    for sx in (-1, 1):
        obs.append(prop_box(holder, f"prop_mother_jamb{sx}", (pel.x + sx * 0.5, y, fz + 1.05), (0.08, 0.14, 2.1), paint))
    obs.append(prop_box(holder, "prop_mother_header", (pel.x, y, fz + 2.14), (1.08, 0.14, 0.08), paint))
    return obs


def teen_stand(holder, arm, body_obj, garments):
    """Standing at a window, looking out, her hands empty. The editor's standing figure holds its feet apart and its arms off its sides like a
    tailor's dummy: here her feet stand under her hips, the left one a little ahead, and her arms hang straight down, close by her, the hands
    turned to her thighs and the fingers loose. Her back and head stay as they were made, so the figure stays even (23 Dec 2026)."""
    for s, sg, ahead, out in (("l", 1, -0.028, 9.0), ("r", -1, 0.010, 6.0)):
        th, kn, an = (br.bone_head(arm, f"{b}_{s}") for b in ("thigh", "calf", "foot"))
        br.reach_chain(arm, f"thigh_{s}", f"calf_{s}", f"foot_{s}", Vector((th.x - sg * 0.006, an.y + ahead, an.z)), kn + Vector((0, -0.5, 0)))
        stand_foot(arm, body_obj, s, out_deg=out)
    for s, sg, ahead in (("l", 1, -0.050), ("r", -1, -0.034)):
        sh, el, wr = (br.bone_head(arm, f"{b}_{s}") for b in ("upperarm", "lowerarm", "hand"))
        span = 0.993 * ((el - sh).length + (wr - el).length)       # all but straight: the elbow keeps a little give
        side = sg * 0.020
        down = math.sqrt(span * span - side * side - ahead * ahead)
        br.reach(arm, s, sh + Vector((side, ahead, -down)), sh + Vector((0.0, 0.45, -0.2)))
        hand_dir(arm, s, Vector((-sg * 0.04, -0.14, -1.0)))
        palm_to(arm, s, Vector((-sg, 0.0, 0.0)))
        br.curl(arm, s, (24, 30, 22), (10, 16, 10))
    return []


def teen_sit_edge(holder, arm, body_obj, garments):
    seat_z = seat_height(body_obj, arm, garments + [body_obj])
    fz = floor_z(body_obj)
    pel = br.bone_head(arm, "pelvis")
    cloth = _mat("prop bed", (0.2, 0.2, 0.21), 0.9)
    frame = _mat("prop bed frame", (0.1, 0.095, 0.09), 0.6)
    kn = br.bone_head(arm, "calf_l")
    front = kn.y + 0.12
    depth = 2.0
    obs = [prop_box(holder, "prop_teen_mattress", (pel.x, front + depth / 2, seat_z - 0.1), (1.4, depth, 0.2), cloth, 0.03),
           prop_box(holder, "prop_teen_bedbase", (pel.x, front + depth / 2 + 0.03, (seat_z - 0.2 + fz) / 2),
                    (1.42, depth, seat_z - 0.2 - fz), frame, 0.005)]
    head_look(arm, Vector((0, -1, -0.35)), 0.8)
    return obs


def _phone(holder, arm, name, centre, face_to, up_hint, parent_bone):
    """A plain dark slab phone (no screen content) at centre, its screen facing face_to, long side along up_hint,
    parented to a hand bone so hand and phone stay together."""
    from mathutils import Matrix
    case = _mat("prop phone", (0.025, 0.025, 0.028), 0.35, 0.2)
    ph = prop_box(holder, name, centre, (0.072, 0.008, 0.148), case, 0.003)
    yax = -(Vector(face_to) - Vector(centre)).normalized()        # the slab's thin axis; -Y face is the screen
    zax = Vector(up_hint) - yax * Vector(up_hint).dot(yax)
    zax.normalize()
    xax = yax.cross(zax)
    ph.matrix_world = Matrix.Translation(Vector(centre)) @ Matrix((xax, yax, zax)).transposed().to_4x4()
    mw = ph.matrix_world.copy()
    ph.parent = arm
    ph.parent_type = "BONE"
    ph.parent_bone = parent_bone
    ph.matrix_world = mw
    return ph


def _both_hands_hold(arm, centre, toward, up_hint, width=0.075, back=0.035):
    """Both wrists on either side of a held slab at centre: palms facing each other round its edges."""
    toward = Vector(toward).normalized()
    side = toward.cross(Vector(up_hint)).normalized()            # character's left when facing the slab
    for s, sg in (("l", -1), ("r", 1)):
        sh = br.bone_head(arm, f"upperarm_{s}")
        wrist = Vector(centre) + side * (sg * -1) * width - Vector(up_hint).normalized() * 0.055 + toward * back
        br.reach(arm, s, wrist, sh + side * (sg * -1) * 0.35 - Vector((0, 0, 0.45)))
        hand_dir(arm, s, (Vector(up_hint).normalized() * 0.8 - side * (sg * -1) * 0.5 - toward * 0.2))
        palm_to(arm, s, side * sg)
        br.curl(arm, s, (35, 40, 25), (15, 25, 15))


def teen_sit_floor(holder, arm, body_obj, garments):
    """On the floor, knees drawn up, both boots flat on it, forearms on the knees, a phone held low in both hands, its
    screen toward her (its back away from a camera behind her is hidden by her body anyway)."""
    pel = br.bone_head(arm, "pelvis")
    lean(arm, 8)
    high = {"l": 0.075, "r": 0.075}
    for _ in range(3):                                         # the thighs' fold moves the lowest point of the seat a little
        floor = floor_under(body_points(body_obj), pel)
        for s, sg in (("l", 1), ("r", -1)):
            th = br.bone_head(arm, f"thigh_{s}")
            ankle = Vector((th.x + sg * 0.04, pel.y - 0.56, floor + high[s] + BOOT_SOLE))
            br.reach_chain(arm, f"thigh_{s}", f"calf_{s}", f"foot_{s}", ankle, th + Vector((sg * 0.1, -0.4, 0.6)))
            high[s] = stand_foot(arm, body_obj, s)
    print("SIT_FLOOR floor", round(floor, 4), "after", round(floor_under(body_points(body_obj), pel), 4))
    knees = (br.bone_head(arm, "calf_l") + br.bone_head(arm, "calf_r")) / 2
    hj = br.bone_head(arm, "head")
    centre = Vector((pel.x, (knees.y + hj.y) / 2 - 0.02, knees.z + 0.02))
    up_hint = (hj - centre).normalized()
    _both_hands_hold(arm, centre, Vector((0, 1, 0)) * 0 + (hj - centre), up_hint)
    head_look(arm, (centre - hj).normalized(), 0.9)
    _, _, n = br.palm_frame(arm, "r")
    hl, hr = br.bone_head(arm, "hand_l"), br.bone_head(arm, "hand_r")
    c = (hl + hr) / 2 + up_hint * 0.06
    return [_phone(holder, arm, "prop_teen_phone", c, br.bone_head(arm, "head"), up_hint, "hand_r")]


def teen_sit_bed(holder, arm, body_obj, garments):
    """On the edge of a bed, at ease, made from the standing figure so that nothing in it leans to one side: the pelvis
    rolled back a little as on a soft seat, the back gently rounded, thighs level, shins down, both soles flat, the
    upper arms by her sides, a phone in both hands over her lap, her head a little bowed to it. Made for a camera
    behind her: her hair lies down her back, over the hood."""
    br.rot_world(arm, "pelvis", LEFT, -9)
    for b, d in (("spine_01", 5), ("spine_02", 5), ("spine_03", 5), ("spine_04", 4), ("spine_05", 3)):
        br.rot_world(arm, b, LEFT, d)
    for s, sg in (("l", 1), ("r", -1)):
        th = br.bone_head(arm, f"thigh_{s}")
        a = (br.bone_head(arm, f"calf_{s}") - th).length
        b = (br.bone_head(arm, f"foot_{s}") - br.bone_head(arm, f"calf_{s}")).length
        knee = th + Vector((sg * 0.07, -1.0, -0.06)).normalized() * a
        ankle = knee + Vector((sg * 0.015, 0.06, -1.0)).normalized() * b
        br.reach_chain(arm, f"thigh_{s}", f"calf_{s}", f"foot_{s}", ankle, knee + Vector((0, -0.4, 0.4)))
        stand_foot(arm, body_obj, s, out_deg=5)
    sh = {s: br.bone_head(arm, f"upperarm_{s}") for s in "lr"}
    hip = (br.bone_head(arm, "thigh_l") + br.bone_head(arm, "thigh_r")) / 2
    knees = (br.bone_head(arm, "calf_l") + br.bone_head(arm, "calf_r")) / 2
    centre = Vector((hip.x, hip.y + (knees.y - hip.y) * 0.42, hip.z + 0.175))       # the phone's middle, over her lap
    up_hint = Vector((0, -0.62, 0.78)).normalized()              # its long side, tipped back toward her
    for s, sg in (("l", 1), ("r", -1)):
        wrist = centre + Vector((sg * 0.050, 0.035, -0.085))
        br.reach(arm, s, wrist, sh[s] + Vector((sg * 0.22, 0.22, -0.30)))
        hand_dir(arm, s, up_hint * 0.8 + Vector((-sg * 0.45, -0.25, 0)))
        palm_to(arm, s, Vector((-sg, 0.15, 0.2)))
        br.curl(arm, s, (32, 38, 24), (14, 22, 14))
    for b, d in (("neck_01", 6), ("neck_02", 6), ("head", 9)):
        br.rot_world(arm, b, LEFT, d)
    hj = br.bone_head(arm, "head")
    seat_z = seat_height(body_obj, arm, [body_obj])
    pel, kn = br.bone_head(arm, "pelvis"), br.bone_head(arm, "calf_l")
    hl, hr = br.bone_head(arm, "hand_l"), br.bone_head(arm, "hand_r")
    c = (hl + hr) / 2 + up_hint * 0.068
    front, depth = kn.y + 0.12, 0.9
    return [prop_box(holder, "prop_teen_seat", (pel.x, front + depth / 2, seat_z - 0.10), (1.3, depth, 0.20), _mat("prop bed", (0.2, 0.2, 0.21), 0.9), 0.02),
            _phone(holder, arm, "prop_teen_phone", c, hj + Vector((0, -0.09, 0.02)), up_hint, "hand_r")]


def parent_call_hold(holder, arm, body_obj, garments):
    """Seated at a kitchen table, elbows on it, a phone held up in both hands in front of her face for a video
    call (hidden by her head from behind)."""
    flat_feet(arm, body_obj)
    head_look(arm, Vector((0, -1, 0.0)), 1.0)
    lean(arm, 6)
    seat_z, fz, props = _seated_props(holder, arm, body_obj, "parent", garments)
    top = seat_z + 0.29
    hj = br.bone_head(arm, "head")
    M = (arm.matrix_world @ arm.pose.bones["head"].matrix).to_3x3()
    fwd = -M.col[1].normalized()
    eye = hj + M.col[0].normalized() * 0.07
    centre = eye + Vector((0, -1, 0)) * 0.32 - Vector((0, 0, 0.025))
    sh = {s: br.bone_head(arm, f"upperarm_{s}") for s in "lr"}
    for s, sg in (("l", 1), ("r", -1)):
        # elbow on the table, forearm rising to a wrist beside the phone's lower half
        wrist = centre + Vector((sg * 0.06, 0.03, -0.06))
        elbow = Vector((sh[s].x + sg * 0.02, wrist.y + 0.06, top + 0.035))
        place_arm(arm, s, elbow, wrist - elbow, at_height=True)
        e = br.bone_head(arm, f"lowerarm_{s}")
        br.aim(arm, f"lowerarm_{s}", wrist - e)
        hand_dir(arm, s, Vector((-sg * 0.35, -0.25, 0.9)))
        palm_to(arm, s, Vector((-sg * 0.8, -0.5, 0.0)))
        br.curl(arm, s, (30, 35, 25), (15, 25, 15))
    hl, hr = br.bone_head(arm, "hand_l"), br.bone_head(arm, "hand_r")
    ml, mr = br.bone_head(arm, "middle_01_l"), br.bone_head(arm, "middle_01_r")
    c = (hl + hr + ml + mr) / 4 + Vector((0, 0, 0.045))
    ph = _phone(holder, arm, "prop_parent_phone", c, eye, Vector((0, 0.15, 1)), "hand_r")
    # she looks at the call, not past it
    bpy.context.view_layer.update()
    M = (arm.matrix_world @ arm.pose.bones["head"].matrix).to_3x3()
    eye_now = br.bone_head(arm, "head") + M.col[0].normalized() * 0.07
    head_look(arm, ph.matrix_world.translation - eye_now, 0.85)
    chest = br.bone_head(arm, "spine_04")
    props += table(holder, "parent", top, (chest.x, chest.y - 0.55), 1.2, 0.8, floor=fz)
    return props + [ph]


POSES = {("agent_a", "seated"): agent_a_seated, ("deputy", "seated"): deputy_seated,
         ("agent_b", "stand"): agent_b_stand, ("agent_c", "stand"): agent_c_stand,
         ("parent", "stand"): parent_stand, ("mother", "stand"): mother_stand,
         ("teen", "stand"): teen_stand, ("teen", "sit_edge"): teen_sit_edge, ("teen", "sit_floor"): teen_sit_floor, ("teen", "sit_bed"): teen_sit_bed,
         ("parent", "call_hold"): parent_call_hold}


def apply(cid, pose, holder, arm, body, garments=()):
    f = POSES.get((cid, pose))
    if f is None:
        return []
    return f(holder, arm, body.obj, list(garments)) or []
