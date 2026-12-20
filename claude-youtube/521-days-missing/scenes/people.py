"""The cast of "521 Days Missing": the same people in every stage (continuity), built on the channel's noir kit.

Every builder returns the person's holder empty, built at the origin facing -Y, standing, with the soles on z = 0.
Pose it with a helper below (or rigged.pose_figure), THEN move or turn the holder (keep the z a seated solve set).
Never scale a rig; scale the holder if you must.

    import people
    t = people.teen()                         # the girl, standing (hood up). ONLY from behind or as a silhouette
    t = people.teen("TeenB", pose="sit_floor")  # seated on the floor, knees up, arms round the knees, head down
    t = people.teen("TeenC", pose="sit_edge", seat_z=0.45)  # hunched on a bed edge, hands in the lap
    a = people.agent("AgentA", 0)             # federal agents: 0 man 40s tall, 1 woman 30s, 2 man 50s heavier
    people.listen(a, seat_z=0.46)             #   seated leaning in to listen (forearms on thighs, hands loosely clasped)
    people.fold_arms(a)                       #   standing, arms folded
    sill = people.window(a)                   #   standing by a window, one hand up on the frame: returns the hand's
                                              #   rest point (world, holder at origin) for the frame/jamb you place
    p = people.parent_()                      # the other player's parent, home clothes (open casual jacket)
    ph = people.phone_call(p)                 #   phone held to the right ear; returns the phone object (on the hand)
    d = people.deputy("DeputyA", 0)           # county deputy / trooper: plain dark uniform shirt and trousers
    d = people.deputy("DeputyB", 1, cap=True) #   (variant 1 heavier, 50s; cap = the kit's peaked cap, dark)
    desk = people.at_desk(d, seat_z=0.47, desk_z=0.76)  # seated at a desk, forearms on it, reading; returns where
                                              #   the desk's near edge goes (holder-local y) so the forearms rest on it
    m = people.mother()                       # the mother, plain clothes: designed to be seen from behind
    people.porch(m)                           #   standing in a doorway / on a porch, arms wrapped round herself
    people.stand(x)                           # neutral standing (arms hang, elbows soft) for anyone
    ph = people.phone("Phone")                # a tiny generic slab phone (no brand); glow=... lights the screen amber

Seated helpers (teen sit poses, listen, at_desk) solve the legs so the seat rests on a surface at seat_z and the soles
on the floor, and lift the holder to that height: place the holder's x, y and turn afterwards and keep its z. The
seat surface is centred about 0.1 m behind the holder origin (the hips): put a chair's seat centre at holder-local
y = +0.05, a bed edge's front at local y = -0.12 or further forward.

Rules from the last film's critiques that this module keeps:
- the fabric rule: garment tones are written as the colour they should read and multiplied by FABRIC_VALUE, with
  fabric specular and roughness, so clothes never read as the stone skin (0.5);
- garments are tinted flat (no prints, no logos, no insignia, no text); no sneakers;
- no two people alike: variants differ in height, build, age, hair, suit tone and pose;
- every hand is placed by a two-bone arm solve to a real point (on a knee, a desk, a frame, a phone), the elbow bent
  toward a natural pole, so hands rest with their forearm and sleeve attached.

The teen (the survivor, a minor): her hood is modelled geometry, deformed by the head, neck and chest, deep enough that
its opening stands 4 cm in front of her nose and its sides hide the whole face from behind, beside and three-quarter
behind. As a second safeguard her face is a near-black matte (it reads as the shadow inside a hood) and she has no
statue eyes or hair. Still: never place a camera in front of her. She has no name in code; call her "Teen".
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "noir-kit"))
import bpy  # noqa: E402,F401
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import cast  # noqa: E402
import props  # noqa: E402
import rigged  # noqa: E402

CAP = os.path.join(props.PROPS, "peaked-cap.glb")  # generated with Tripo on the author's account: licence-clean
BLACK_SHOE = (0.045, 0.043, 0.042)

# Fabric (measured 26 Nov 2026): next to the stone skin (0.5), a garment at 0.09 shows as mid grey on screen (18 % of
# white is mid grey), and Blender's default specular (0.5) under big soft lights adds a grey sheen even to pure black.
# So every garment tone below is written as the colour it should *read*, and is multiplied by FABRIC_VALUE before use
# (0.075 becomes 0.03), with fabric-like specular and roughness. Shoes keep their own values.
FABRIC_VALUE = 0.4
FABRIC_SPEC, FABRIC_ROUGH = 0.2, 0.85


# ------------------------------------------------------------------------------------------------ dressing
def fabric(holder):
    """Give every garment of a dressed figure fabric-like specular and roughness (the builders below do it)."""
    for o in holder.children_recursive:
        if o.type != "MESH" or not o.name.startswith(holder.name + "_") or "_shoes" in o.name or "_body" in o.name:
            continue
        for slot in o.material_slots:
            if slot.material and slot.material.node_tree:
                b = next((n for n in slot.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if b:
                    b.inputs["Specular IOR Level"].default_value = FABRIC_SPEC
                    b.inputs["Roughness"].default_value = FABRIC_ROUGH


def _sculpt_hair(holder):
    """Soften the kit's carved-strand bump to sculpted stone (it reads as a knit beanie in close-up)."""
    hair = bpy.data.objects.get(holder["body"] + "_hair")
    if hair is not None:
        for face in hair.data.polygons:
            face.use_smooth = True
        smooth = hair.modifiers.new("soft scalp silhouette", "SUBSURF")
        smooth.levels = smooth.render_levels = 2
        hair.modifiers.move(len(hair.modifiers) - 1, 0)
        hair.modifiers["smooth"].levels = 1
        hair.modifiers["hug"].offset = 0.0005
        hair.modifiers["thickness"].thickness = 0.002
    bun = bpy.data.objects.get(holder["body"] + "_bun")
    if bun is not None:
        centre = sum((v.co for v in bun.data.vertices), Vector()) / len(bun.data.vertices)
        for v in bun.data.vertices:
            d = v.co - centre
            v.co = centre + Vector((d.x, 0.78 * d.y - 0.024, 0.84 * d.z - 0.004))
        bun.data.update()
    m = hair.active_material if hair is not None else None
    if not m:
        return
    for n in m.node_tree.nodes:
        if n.type == "BUMP":
            n.inputs["Strength"].default_value = 0.05
        elif n.type == "TEX_WAVE":
            n.inputs["Scale"].default_value = 22.0
            n.inputs["Distortion"].default_value = 4.0
            n.inputs["Detail"].default_value = 1.5
        elif n.type == "BSDF_PRINCIPLED":
            n.inputs["Roughness"].default_value = 0.62


def _mix_colour_socket(material):
    """The tint socket cast.dress adds (a MULTIPLY mix's colour B)."""
    for n in material.node_tree.nodes:
        if n.type == "MIX" and getattr(n, "blend_type", "") == "MULTIPLY":
            for s in n.inputs:
                if s.name == "B" and s.type == "RGBA" and s.enabled:
                    return s
    return None


def _plain(material):
    """Drop a garment material's normal map (prints and embossed stamps live there); keep it matt fabric."""
    b = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for link in list(b.inputs["Normal"].links):
        material.node_tree.links.remove(link)
    # a faint woven tooth in place of the print relief, so cloth still reads as cloth in close-up
    nt = material.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900.0
    nz.inputs["Detail"].default_value = 2.0
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    bp.inputs["Distance"].default_value = 0.0005
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])


def _islands(me):
    """Connected vertex islands of a mesh: a list of sets of vertex indices."""
    adj = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        adj[a].append(b)
        adj[b].append(a)
    seen, out = set(), []
    for i in range(len(me.vertices)):
        if i in seen:
            continue
        comp, stack = set([i]), [i]
        seen.add(i)
        while stack:
            for j in adj[stack.pop()]:
                if j not in seen:
                    seen.add(j)
                    comp.add(j)
                    stack.append(j)
        out.append(comp)
    return out


def split_tones(holder, garment, top, bottom, split_z=None):
    """Two plain tones on one stock outfit: the top piece(s) in `top`, the trousers in `bottom` (read colours, the
    fabric rule applied here). Pieces are the garment's own mesh islands, sorted by their centre height."""
    ob = bpy.data.objects[f"{holder.name}_{garment}"]
    me = ob.data
    if split_z is None:
        zs = [v.co.z for v in me.vertices]
        split_z = (min(zs) + max(zs)) / 2
    base = ob.material_slots[0].material
    up = base.copy()
    up.name = f"{holder.name} {garment} top"
    lo = base.copy()
    lo.name = f"{holder.name} {garment} trousers"
    for m, rgb in ((up, top), (lo, bottom)):
        s = _mix_colour_socket(m)
        if s is not None:
            s.default_value = (*(c * FABRIC_VALUE for c in rgb), 1)
        _plain(m)
    me.materials.clear()
    me.materials.append(up)
    me.materials.append(lo)
    upper = set()
    for comp in _islands(me):
        cz = sum(me.vertices[i].co.z for i in comp) / len(comp)
        if cz > split_z:
            upper |= comp
    for p in me.polygons:
        p.material_index = 0 if p.vertices[0] in upper else 1
    fabric(holder)


def _dress(h, items, tint, flat):
    _sculpt_hair(h)
    tint = {k: (v if k.startswith("shoes") else tuple(c * FABRIC_VALUE for c in v)) for k, v in tint.items()}
    out = cast.dress(h, items, tint=tint, flat=flat)
    for it in items:
        if it.startswith("shoes"):
            # plain leather: the stock shoe textures carry stitched logos and embossed stamps
            shoes = bpy.data.objects[f"{h.name}_{it}"]
            leather = cast.stone(f"{h.name} plain shoe leather", tint.get(it, BLACK_SHOE), 0.55)
            leather.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.2
            for slot in shoes.material_slots:
                slot.material = leather
    fabric(h)
    return out


def _elegant_suit_tones(holder, jacket, shirt, tie, tie_padding=0):
    """Use the CC0 suit atlas to separate the collar and cuffs from the striped tie and jacket (from the last film)."""
    import numpy as np

    suit = bpy.data.objects[f"{holder.name}_male_elegantsuit01"]
    mat = suit.material_slots[0].material
    tree = mat.node_tree
    original = next(n for n in tree.nodes if n.type == "TEX_IMAGE" and n.image)
    source = original.image
    width, height = source.size
    pixels = np.empty(width * height * 4, dtype=np.float32)
    source.pixels.foreach_get(pixels)
    rgb = pixels.reshape(height, width, 4)[..., :3]
    value = rgb.max(axis=2)
    shirt_mask = (value > 0.42) & (value - rgb.min(axis=2) < 0.15)
    y = slice(int(0.80 * height), int(0.94 * height))
    x = slice(int(0.35 * width), int(0.43 * width))
    detail = rgb[y, x]
    navy = (detail[..., 2] - detail[..., 0] > 0.06) & (value[y, x] > 0.12)
    window = np.lib.stride_tricks.sliding_window_view
    grow = max(1, round(7 * width / 2048))
    trim = max(1, round(4 * width / 2048))
    grown = window(np.pad(navy, grow), (2 * grow + 1,) * 2).any(axis=(-2, -1))
    tie_mask = window(np.pad(grown, trim), (2 * trim + 1,) * 2).all(axis=(-2, -1))
    padding = round(tie_padding * width / 2048)
    if padding > 0:
        tie_mask = window(np.pad(tie_mask, padding), (2 * padding + 1,) * 2).any(axis=(-2, -1))
    out = np.empty((height, width, 4), dtype=np.float32)
    out[..., 3] = 1
    colour = out[..., :3]
    colour[:] = np.asarray(jacket) * FABRIC_VALUE
    colour[shirt_mask] = np.asarray(shirt) * FABRIC_VALUE
    colour[y, x][tie_mask] = np.asarray(tie) * FABRIC_VALUE
    atlas = bpy.data.images.new(f"{holder.name} plain suit tones", width, height, alpha=False)
    atlas.colorspace_settings.name = "Non-Color"
    atlas.pixels.foreach_set(out.ravel())
    atlas.pack()
    plain = tree.nodes.new("ShaderNodeTexImage")
    plain.image = atlas
    if original.inputs["Vector"].is_linked:
        tree.links.new(original.inputs["Vector"].links[0].from_socket, plain.inputs["Vector"])
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    tree.links.new(plain.outputs["Color"], bsdf.inputs["Base Color"])


def man(name, height_cm=178, age=0.5, weight=0.55, suit="male_casualsuit05", tone=(0.12, 0.115, 0.11), shoes="shoes01",
        *, shirt_tone=None, tie_tone=None, tie_padding=0, muscle=0.5, hair_tone=cast.HAIR):
    """A generic man in a casual or elegant suit (background people). On male_elegantsuit01, shirt_tone and tie_tone
    set the shirt and tie apart from the jacket."""
    split = shirt_tone is not None or tie_tone is not None
    if split and suit != "male_elegantsuit01":
        raise ValueError("shirt_tone and tie_tone require male_elegantsuit01")
    h = cast.person(name, gender=1.0, height_cm=height_cm, age=age, weight=weight, muscle=muscle, hair="short",
                    hair_tone=hair_tone)
    _dress(h, [suit, shoes], tint={suit: tone, shoes: (0.05, 0.045, 0.04)}, flat=(suit, shoes))
    if split:
        _elegant_suit_tones(h, tone, tone if shirt_tone is None else shirt_tone,
                            tone if tie_tone is None else tie_tone, tie_padding)
    return h


def staff(name, variant=0):
    """Background staff in a plain dark suit, no cap. Variant 0 is a man, 1 a woman."""
    g, hcm, age, tone = [(1.0, 176, 0.56, (0.09, 0.095, 0.11)), (0.0, 165, 0.6, (0.1, 0.1, 0.12))][variant % 2]
    h = cast.person(name, gender=g, height_cm=hcm, age=age, hair="short" if g > 0.5 else "bun")
    suit = "male_elegantsuit01" if g > 0.5 else "female_elegantsuit01"
    _dress(h, [suit, "shoes04"], tint={suit: tone, "shoes04": BLACK_SHOE}, flat=(suit, "shoes04"))
    return h


# ------------------------------------------------------------------------------------------------ geometry helpers
def _ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _rest_points(obj, mask_off=True):
    """Evaluated vertex positions (world) with subdivision and masks off, so index i is mesh vertex i."""
    mods = [m for m in obj.modifiers if m.type in ("SUBSURF", "MASK") and m.show_viewport]
    if mask_off:
        for m in mods:
            m.show_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    pts = [ev.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    for m in mods:
        m.show_viewport = True
    return pts


def _eval_points(obj):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    pts = [ev.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    return pts


def _group_mask(body, prefixes, exact=(), min_w=0.3):
    """Per body vertex: weighted to one of these bones (helper geometry excluded)."""
    idx = {g.index for g in body.vertex_groups if g.name.startswith(prefixes) or g.name in exact}
    skin = body.vertex_groups["body"].index if "body" in body.vertex_groups else None
    return [any(e.group in idx and e.weight >= min_w for e in v.groups)
            and (skin is None or any(e.group == skin for e in v.groups)) for v in body.data.vertices]


def height_of(holder):
    """Top of the head above the soles, in metres (standing, unposed)."""
    body = bpy.data.objects[holder["body"]]
    skin = _group_mask(body, ("",), min_w=0.0)
    pts = [p for p, s in zip(_rest_points(body), skin) if s]
    return max(p.z for p in pts) - min(p.z for p in pts)


def _arm_bones(rig, k):
    return [f"upper_arm_fk.{k}", f"forearm_fk.{k}", f"hand_fk.{k}"]


def place_arm(holder, side, wrist, pole, hand_dir=None, palm=None):
    """Two-bone solve: the wrist to `wrist` (world), the elbow bent toward `pole` (a world direction), the hand along
    `hand_dir` (default: the forearm's line), its palm turned toward `palm` (a world direction) if given.
    side +1 is the character's left. Returns the distance by which the wrist missed (0 when it reaches)."""
    rig = rigged.rig_of(holder)
    pb = rig.pose.bones
    k = "L" if side > 0 else "R"
    up, fore, hand = _arm_bones(rig, k)
    inv = rig.matrix_world.inverted()
    inv3 = inv.to_3x3()
    bpy.context.view_layer.update()
    S = pb[up].head.copy()
    W = inv @ Vector(wrist)
    a = (pb[up].tail - pb[up].head).length
    b = (pb[fore].tail - pb[fore].head).length
    d_vec = W - S
    d = d_vec.length
    miss = max(0.0, d - (a + b) * 0.999)
    d = min(d, (a + b) * 0.999)
    d = max(d, abs(a - b) + 1e-4)
    u = d_vec.normalized()
    x = (a * a - b * b + d * d) / (2 * d)
    hgt = math.sqrt(max(0.0, a * a - x * x))
    p = inv3 @ Vector(pole)
    p = (p - u * p.dot(u))
    if p.length < 1e-6:
        p = Vector((0, 0, -1)) - u * u.z
    p.normalize()
    E = S + u * x + p * hgt
    Wr = S + u * d
    rigged._aim(rig, up, E - S)
    rigged._aim(rig, fore, Wr - E)
    rigged._aim(rig, hand, (inv3 @ Vector(hand_dir)) if hand_dir is not None else (Wr - E))
    if palm is not None:
        _roll_palm(holder, side, palm)
    return miss


def _roll_palm(holder, side, toward):
    """Turn the hand about its own length so the palm faces `toward` (world direction)."""
    rig = rigged.rig_of(holder)
    pb = rig.pose.bones
    k = "L" if side > 0 else "R"
    hb = pb[f"hand_fk.{k}"]
    bpy.context.view_layer.update()
    mw3 = rig.matrix_world.to_3x3()
    axis = (hb.tail - hb.head).normalized()
    # palm side: where the curled middle finger's tip falls off the hand's line
    tip = pb[f"DEF-f_middle.03.{k}"].tail - hb.head
    palm_dir = tip - axis * tip.dot(axis)
    if palm_dir.length < 1e-4:
        return
    want = mw3.inverted() @ Vector(toward)
    want = want - axis * want.dot(axis)
    if want.length < 1e-4:
        return
    palm_dir.normalize()
    want.normalize()
    ang = math.atan2(palm_dir.cross(want).dot(axis), palm_dir.dot(want))
    m = hb.matrix.copy()
    head = m.translation.copy()
    hb.matrix = Matrix.Translation(head) @ Matrix.Rotation(ang, 4, axis) @ Matrix.Translation(-head) @ m
    bpy.context.view_layer.update()


def bone_world(holder, bone, end="head"):
    rig = rigged.rig_of(holder)
    bpy.context.view_layer.update()
    b = rig.pose.bones[bone]
    return rig.matrix_world @ (b.head if end == "head" else b.tail)


def follow(holder, bone, rest_world):
    """Where a point given on the unposed figure (world, holder as built) is now, carried by `bone`."""
    rig = rigged.rig_of(holder)
    bpy.context.view_layer.update()
    b = rig.pose.bones[bone]
    m = rig.matrix_world @ b.matrix @ rig.data.bones[bone].matrix_local.inverted() @ rig.matrix_world.inverted()
    return m @ Vector(rest_world)


def _to_bone(objs, holder, bone):
    rig = rigged.rig_of(holder)
    bpy.context.view_layer.update()
    for o in objs:
        mw = o.matrix_world.copy()
        o.parent, o.parent_type, o.parent_bone = rig, "BONE", bone
        bpy.context.view_layer.update()
        o.matrix_world = mw


def _torso_front(holder, z0, z1, half=0.12):
    """Most forward (lowest y) point of the dressed body between heights z0 and z1, near the middle."""
    ys = []
    for o in [o for o in holder.children_recursive if o.type == "MESH"]:
        if "_eye" in o.name or "_hair" in o.name or "_bun" in o.name or "_shoes" in o.name:
            continue
        ys += [p.y for p in _eval_points(o) if z0 < p.z < z1 and abs(p.x - holder.location.x) < half]
    return min(ys) if ys else holder.location.y - 0.12


# ------------------------------------------------------------------------------------------------ seated solve
def sit_legs(holder, thigh, shin, knee_half=0.09, ankle_half=0.07):
    """Legs to FK, thighs swung forward `thigh` degrees from hanging (90 level, >90 knees up) and turned so the
    knees sit knee_half either side of the middle; shins `shin` degrees forward (negative: back toward the seat);
    feet flat and parallel. From the last film's departure gate."""
    rig = rigged.rig_of(holder)
    pb = rig.pose.bones
    for k in "LR":
        p = pb.get(f"thigh_parent.{k}")
        if p is not None and "IK_FK" in p.keys():
            p["IK_FK"] = 1.0
    bpy.context.view_layer.update()
    mw = rig.matrix_world
    rest = {}
    for k in "LR":
        f = (pb[f"foot_fk.{k}"].matrix.to_3x3() @ Vector((0, 1, 0)))
        f.x = 0.0
        rest[k] = f.normalized()
    mid = sum((mw @ pb[f"thigh_fk.{k}"].head for k in "LR"), Vector()) / 2
    for side, k in ((1, "L"), (-1, "R")):
        head, tail = mw @ pb[f"thigh_fk.{k}"].head, mw @ pb[f"thigh_fk.{k}"].tail
        lt = (tail - head).length
        reach = max(0.05, lt * abs(math.sin(math.radians(thigh))))
        yaw = math.asin(max(-0.5, min(0.5, (abs(head.x - mid.x) - knee_half) / reach)))
        d = Matrix.Rotation(-side * yaw, 3, "Z") @ Matrix.Rotation(-math.radians(thigh), 3, "X") @ Vector((0, 0, -1))
        rigged._aim(rig, f"thigh_fk.{k}", d)
        sh, stl = mw @ pb[f"shin_fk.{k}"].head, mw @ pb[f"shin_fk.{k}"].tail
        ls = (stl - sh).length
        out = math.degrees(math.asin(max(-0.3, min(0.3, (ankle_half - abs(sh.x - mid.x)) / ls))))
        rigged._aim(rig, f"shin_fk.{k}", rigged._dir(0, shin, side, out))
        rigged._aim(rig, f"foot_fk.{k}", rest[k])


def _seat_and_soles(holder):
    body = bpy.data.objects[holder["body"]]
    pts = _rest_points(body)
    seat_mask = _group_mask(body, ("DEF-pelvis", "DEF-thigh"), exact=("DEF-spine", "DEF-spine.001"))
    seat = min(p.z for p, s in zip(pts, seat_mask) if s)
    soles = []
    for o in holder.children_recursive:
        if o.type == "MESH" and "_shoes" in o.name:
            soles += [p.z for p in _eval_points(o)]
    if not soles:
        foot = _group_mask(body, ("DEF-foot", "DEF-toe"))
        soles = [p.z for p, f in zip(pts, foot) if f]
    return seat, min(soles)


def seat_solve(holder, seat_z, upper, thigh, shin, knee_half=0.09, ankle_half=0.07, arms=None, sink=0.012, tag=""):
    """Pose a figure (at the origin facing -Y) seated on a surface at seat_z with the soles on z = 0.
    `upper` is a rigged.pose_figure dict for the torso, chest, neck, head and fingers; `arms(holder)` places the arms
    after the legs (it may read knees with bone_world). Thigh and shin are corrected until the soles touch.
    Lifts the holder; returns (thigh, shin)."""
    holder.location.z = 0.0
    sign = -1.0 if shin < 0 else 1.0
    for it in range(12):
        rigged.pose_figure(holder, upper)
        sit_legs(holder, thigh, shin, knee_half, ankle_half)
        if arms:
            arms(holder)
        z_prev = holder.location.z
        seat, sole = _seat_and_soles(holder)
        dz = seat_z - sink - (seat - z_prev)
        holder.location.z = dz
        gap = sole - z_prev + dz
        if abs(gap) < 0.004:
            break
        if gap > 0 and abs(shin) < 2.0:
            thigh = max(76.0, thigh - math.degrees(gap / 0.42))
        else:
            c = math.cos(math.radians(shin)) + gap / 0.42
            shin = sign * math.degrees(math.acos(max(-1.0, min(1.0, c))))
    bpy.context.view_layer.update()
    print(f"CAST {holder.name}{tag} seated: thigh {thigh:.1f} shin {shin:.1f} lift {holder.location.z:+.3f} "
          f"soles {gap * 1000:+.1f} mm", flush=True)
    return thigh, shin


# ------------------------------------------------------------------------------------------------ poses
STAND = {"chest": (2, 0), "head": (4, 0), "l_arm": (5, 6, 12), "r_arm": (4, 7, 10), "fingers": 22}


def stand(holder, head=(4, 0)):
    """Neutral standing: arms hanging with soft elbows, fingers relaxed."""
    rigged.pose_figure(holder, {**STAND, "head": head})


def _shoulder_z(holder):
    return bone_world(holder, "upper_arm_fk.L").z


def fold_arms(holder, loose=False, head=(2, 0)):
    """Standing with the arms folded across the chest (loose=True: lower, hands holding the opposite upper arms, as
    someone cold on a porch). Forearms stacked, the right in front of the left."""
    rigged.pose_figure(holder, {"chest": (1, 0), "head": head, "fingers": 40})
    o = holder.location
    sz = _shoulder_z(holder)
    drop = 0.30 if loose else 0.25
    front = _torso_front(holder, sz - drop - 0.06, sz - drop + 0.06)
    miss = 0.0
    for side, lift, ahead in ((1, 0.0, 0.055), (-1, -0.025, 0.105)):
        sx = bone_world(holder, "upper_arm_fk.L" if side > 0 else "upper_arm_fk.R").x
        wrist = Vector((o.x - side * (0.12 if loose else 0.10), front - ahead, sz - drop + lift + 0.04))
        hand = Vector((-side * 0.75, 0.55, 0.25)) if loose else Vector((-side * 0.85, 0.45, 0.1))
        miss += place_arm(holder, side, wrist, pole=(side * 0.35, 0.25, -1.0), hand_dir=hand,
                          palm=(0, 1, 0))
    return miss


def window(holder, side=-1, head=(0, -18)):
    """Standing by a window: one hand (default the right) up on the window frame beside him at about shoulder height,
    the other arm hanging. Head turned toward the window. Returns the hand's rest point on the frame (world)."""
    rigged.pose_figure(holder, {"chest": (0, -6 * side), "head": head, "l_arm": (6, 4, 18), "r_arm": (6, 4, 18),
                                "fingers": 30})
    sz = _shoulder_z(holder)
    o = holder.location
    sx = bone_world(holder, "upper_arm_fk.R" if side < 0 else "upper_arm_fk.L").x
    wrist = Vector((sx + side * 0.30, o.y - 0.18, sz + 0.02))
    place_arm(holder, side, wrist, pole=(side * 0.4, 0.3, -1.0), hand_dir=(side * 0.15, -0.2, 1.0), palm=(side, 0, 0))
    rest = bone_world(holder, "hand_fk.R" if side < 0 else "hand_fk.L", "tail")
    return Vector((rest.x + side * 0.03, rest.y, rest.z))


def porch(holder):
    """The mother on a porch or in a doorway: standing, arms wrapped round herself, head a little down."""
    return fold_arms(holder, loose=True, head=(8, 0))


def phone(name="Phone", glow=0.0):
    """A tiny generic slab phone, 146 x 71 x 8 mm, no brand: dark graphite back and rounded sides, black glass face
    (`screen_<name>`, which faces the phone's local +Z). glow > 0 lights the screen amber (the film's signal colour).
    The phone's long axis is local Y, built at the origin."""
    body_m = bpy.data.materials.get("phone graphite") or cast.stone("phone graphite", (0.025, 0.026, 0.028), 0.42)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((0.071, 0.146, 0.008, 1)))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(body_m)
    bv = ob.modifiers.new("round corners", "BEVEL")
    bv.width, bv.segments = 0.0035, 5
    ob.modifiers.new("smooth", "WEIGHTED_NORMAL")
    for p in me.polygons:
        p.use_smooth = True
    sm = bpy.data.meshes.new(f"screen_{name}")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5, matrix=Matrix.Diagonal((0.066, 0.140, 1, 1)))
    bm.to_mesh(sm)
    bm.free()
    scr = bpy.data.objects.new(f"screen_{name}", sm)
    bpy.context.scene.collection.objects.link(scr)
    glass = bpy.data.materials.new(f"screen_{name}")
    glass.use_nodes = True
    b = glass.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.004, 0.004, 0.005, 1)
    b.inputs["Roughness"].default_value = 0.22
    if glow > 0:
        b.inputs["Emission Color"].default_value = (1.0, 0.55, 0.18, 1)
        b.inputs["Emission Strength"].default_value = glow
    scr.data.materials.append(glass)
    scr.parent = ob
    scr.location = (0, 0, 0.0041)
    return ob


def phone_call(holder, side=-1):
    """Phone held to the ear (default the right): the elbow down and forward, the forearm rising to the jaw, the palm
    against the phone's back, fingers curled round it toward the temple. Builds the phone, parents it to the hand,
    and returns it (named `<holder>_phone`)."""
    rigged.pose_figure(holder, {"chest": (2, 0), "head": (6, 8 * side), "l_arm": (6, 6, 14), "fingers": 32,
                                "hands": {("R" if side < 0 else "L"): {"f_index": (25, 30, 20), "f_middle": (30, 35, 20),
                                                                        "f_ring": (35, 40, 20), "f_pinky": (40, 40, 20),
                                                                        "thumb": (10, 15, 10)}}})
    body = bpy.data.objects[holder["body"]]
    fr = cast._head_frame(body)
    eye_z = sum(e[0].z for e in fr["eyes"]) / 2
    hc_y = (fr["lo"].y + fr["hi"].y) / 2
    half = (fr["hi"].x - fr["lo"].x) / 2
    mw = body.matrix_world
    ear = mw @ Vector((side * half, hc_y + 0.006, eye_z - 0.012))
    ear = follow(holder, "DEF-spine.006", ear)
    head_c = follow(holder, "DEF-spine.006", mw @ Vector((0, hc_y, eye_z)))
    out = (ear - head_c)
    out.z = 0
    out.normalize()
    fwd = Vector((0, -1, 0))
    # the phone lies along the jaw: from just above the ear toward the corner of the mouth
    along = (fwd * 0.62 + Vector((0, 0, -0.78))).normalized()
    centre = ear + out * 0.016 + along * 0.045
    wrist = centre + along * 0.085 + out * 0.035 + Vector((0, 0.01, 0))
    place_arm(holder, side, wrist, pole=(side * 0.45, -0.55, -0.7), hand_dir=(-along + out * 0.25), palm=-out)
    ph = phone(f"{holder.name}_phone")
    n = out  # the screen faces the cheek: local +Z toward the head, so the back (with the palm) faces out
    y_axis = (-along - n * (-along).dot(n)).normalized()
    x_axis = y_axis.cross(-n).normalized()
    rot = Matrix((x_axis, y_axis, -n)).transposed().to_4x4()
    ph.matrix_world = Matrix.Translation(centre) @ rot
    _to_bone([ph], holder, f"DEF-hand.{'R' if side < 0 else 'L'}")
    print(f"CAST {holder.name} phone: wrist {tuple(round(c, 3) for c in wrist)}, ear {tuple(round(c, 3) for c in ear)}",
          flush=True)
    return ph


def listen(holder, seat_z=0.46, lean=20, head=(-14, 0), knee_half=0.11):
    """Seated, leaning in to listen: torso forward, forearms resting on the thighs near the knees, hands loosely
    clasped between them, chin up toward the speaker. Lifts the holder; place x, y and turn after."""
    def arms(h):
        kl, kr = bone_world(h, "shin_fk.L"), bone_world(h, "shin_fk.R")
        mid = (kl + kr) / 2
        for side, kn in ((1, kl), (-1, kr)):
            wrist = Vector((mid.x + side * 0.035, mid.y - 0.02, mid.z + 0.035))
            place_arm(h, side, wrist, pole=(side * 0.35, 0.2, -1.0), hand_dir=(-side * 0.5, -0.8, -0.2),
                      palm=(-side, 0, 0))
    seat_solve(holder, seat_z, {"torso": (lean, 0), "chest": (6, 0), "neck": (-4, 0), "head": head, "fingers": 45},
               84.0, 6.0, knee_half, 0.09, arms=arms, tag=" listening")


def at_desk(holder, seat_z=0.47, desk_z=0.76, lean=10, head=(16, 0)):
    """Seated at a desk, seen from behind: forearms on the desk top, hands flat-ish near the middle, head bowed to the
    papers. Lifts the holder. Returns the desk's near edge as holder-local y (negative: in front of the holder)."""
    box = {}

    def arms(h):
        hip = (bone_world(h, "thigh_fk.L") + bone_world(h, "thigh_fk.R")) / 2
        edge = hip.y - 0.27
        box["edge"] = edge
        for side in (1, -1):
            wrist = Vector((hip.x + side * 0.15, edge - 0.17, desk_z + 0.03))
            place_arm(h, side, wrist, pole=(side * 0.6, 0.6, -0.5), hand_dir=(-side * 0.35, -1.0, -0.05),
                      palm=(0, 0, -1))
    # The wrist targets depend on the lift; solve the legs, then settle the arms on the lifted figure.
    seat_solve(holder, seat_z, {"torso": (lean, 0), "chest": (6, 0), "head": head, "fingers": 22},
               86.0, 4.0, 0.1, 0.08, arms=arms, tag=" at desk")
    arms(holder)
    return box["edge"] - holder.location.y


def _teen_floor(holder):
    def arms(h):
        kl, kr = bone_world(h, "shin_fk.L"), bone_world(h, "shin_fk.R")
        al, ar = bone_world(h, "shin_fk.L", "tail"), bone_world(h, "shin_fk.R", "tail")
        mid = (kl + kr) / 2
        low = mid + ((al + ar) / 2 - mid) * 0.32
        for side, ahead, lift in ((1, 0.075, 0.0), (-1, 0.11, -0.03)):
            wrist = Vector((mid.x - side * 0.05, low.y - ahead, low.z + lift))
            place_arm(h, side, wrist, pole=(side * 1.0, 0.1, -0.35), hand_dir=(-side * 0.9, 0.35, -0.1),
                      palm=(0, 1, 0))
    seat_solve(holder, 0.0, {"torso": (16, 0), "chest": (14, 0), "neck": (8, 0), "head": (16, 0), "fingers": 55},
               148.0, -58.0, 0.07, 0.07, arms=arms, sink=0.006, tag=" on the floor")


def _teen_edge(holder, seat_z):
    def arms(h):
        for side, k in ((1, "L"), (-1, "R")):
            hip, knee = bone_world(h, f"thigh_fk.{k}"), bone_world(h, f"shin_fk.{k}")
            p = hip + (knee - hip) * 0.62
            wrist = Vector((p.x - side * 0.03, p.y, p.z + 0.075))
            place_arm(h, side, wrist, pole=(side * 0.4, 0.5, -1.0), hand_dir=(-side * 0.45, -1.0, -0.25),
                      palm=(0, 0, -1))
    seat_solve(holder, seat_z, {"torso": (16, 0), "chest": (14, 0), "neck": (10, 0), "head": (20, 0), "fingers": 40},
               88.0, 6.0, 0.07, 0.07, arms=arms, tag=" on a bed edge")


# ------------------------------------------------------------------------------------------------ the teen
TEEN_TOP = (0.13, 0.135, 0.145)      # dark cold-grey hooded sweatshirt (read colour)
TEEN_TROUSERS = (0.06, 0.062, 0.068)  # darker plain trousers
TEEN_HEIGHT_ARG = 177  # cast.person's height argument for 1.63 m at age 0.30 (MakeHuman's height macro is not linear)
TEEN_SPINE = "DEF-spine.006", "DEF-spine.005", "DEF-spine.004"   # head, neck, upper chest


def _lerp_keys(keys, z):
    """Smoothly interpolate rows (z, a, b, ...) sorted by descending z at height z."""
    if z >= keys[0][0]:
        return keys[0][1:]
    for k0, k1 in zip(keys, keys[1:]):
        if z >= k1[0]:
            t = _ss(k1[0], k0[0], z)
            return tuple(b + (a - b) * t for a, b in zip(k0[1:], k1[1:]))
    return keys[-1][1:]


def _vg_weights(ob, names):
    idx = {ob.vertex_groups[n].index for n in names if n in ob.vertex_groups}
    return [sum(g.weight for g in v.groups if g.group in idx) for v in ob.data.vertices]


def _keep_verts(me, keep):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context="VERTS")
    bm.to_mesh(me)
    bm.free()


def _subdivide_keep_weights(me):
    """Split every edge once (finer cloth for folds). bmesh leaves the new vertices without bone weights, so each
    takes the mean weights of its weighted neighbours (edge midpoints first, then face centres)."""
    bm = bmesh.new()
    bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify()
    old = set(bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    todo = [v for v in bm.verts if v not in old and len(v[dl]) == 0]
    while todo:
        done = {}
        for v in todo:
            nb = [e.other_vert(v) for e in v.link_edges]
            nb = [u for u in nb if len(u[dl]) > 0]
            if not nb:
                continue
            acc = {}
            for u in nb:
                for g, w in u[dl].items():
                    acc[g] = acc.get(g, 0.0) + w / len(nb)
            done[v] = acc
        if not done:
            break
        for v, acc in done.items():
            for g, w in acc.items():
                v[dl][g] = w
        todo = [v for v in todo if v not in done]
    bm.to_mesh(me)
    bm.free()


def _set_attr(me, name, values):
    a = me.attributes.get(name) or me.attributes.new(name, "FLOAT", "POINT")
    a.data.foreach_set("value", values)


def fleece(name, rgb):
    """Brushed cotton fleece in a read colour (the fabric rule applied): matt, a soft sheen at grazing angles, a fine
    knit tooth everywhere, and 1x1 rib where the mesh's `rib` attribute is 1 (the phase comes from the `rib_c`,
    `rib_s` angle pair and the `rib_n` count, so the ribs run round a cuff or hem band without a seam)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*(c * FABRIC_VALUE for c in rgb), 1)
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = FABRIC_SPEC
    b.inputs["Sheen Weight"].default_value = 0.45
    b.inputs["Sheen Roughness"].default_value = 0.45
    b.inputs["Sheen Tint"].default_value = (0.55, 0.58, 0.64, 1)

    def attr(n):
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = n
        return a.outputs["Fac"]

    def op(kind, x, y=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = kind
        for i, v in enumerate((x, y)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    phase = op("MULTIPLY", op("ARCTAN2", attr("rib_s"), attr("rib_c")), attr("rib_n"))
    rib = op("MULTIPLY", op("POWER", op("ABSOLUTE", op("SINE", phase)), 0.6), attr("rib"))
    tc = nt.nodes.new("ShaderNodeTexCoord")
    knit = nt.nodes.new("ShaderNodeTexNoise")
    knit.inputs["Scale"].default_value = 650.0
    knit.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], knit.inputs["Vector"])
    pill = nt.nodes.new("ShaderNodeTexNoise")           # soft unevenness of brushed fleece
    pill.inputs["Scale"].default_value = 60.0
    pill.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], pill.inputs["Vector"])
    height = op("ADD", op("ADD", rib, op("MULTIPLY", knit.outputs["Fac"], 0.25)),
                op("MULTIPLY", pill.outputs["Fac"], 0.15))
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.32
    bp.inputs["Distance"].default_value = 0.0012
    nt.links.new(height, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def _split_top(holder, garment):
    """Separate a stock outfit's top (its upper mesh islands) into its own object `<holder>_hoodie`; the outfit keeps
    the trousers. Both keep the outfit's weights and rig."""
    g = bpy.data.objects[f"{holder.name}_{garment}"]
    me = g.data
    zs = [v.co.z for v in me.vertices]
    mid = (min(zs) + max(zs)) / 2
    upper = set()
    for comp in _islands(me):
        if sum(me.vertices[i].co.z for i in comp) / len(comp) > mid:
            upper |= comp
    top = g.copy()
    top.data = me.copy()
    top.name = top.data.name = f"{holder.name}_hoodie"
    for c in g.users_collection:
        c.objects.link(top)
    _keep_verts(top.data, upper)
    _keep_verts(me, set(range(len(me.vertices))) - upper)
    return top, g


def _hoodie(holder, garment="male_casualsuit02", rgb=TEEN_TOP):
    """Turn the stock long-sleeved tee into a loose fleece hooded sweatshirt (the hood is _hood): the cloth refined for
    folds, eased off the body (more toward the forearms and the hem), hung straight down from the bust, shoulder
    blades and armpits instead of following the waist, gathered into a rib hem band and rib cuffs that it blouses
    over, stacked folds above the cuffs and in the elbows, soft drape folds at the back and sides, the cuffs a little
    long over the backs of the hands, and a dropped shoulder seam. Returns the hoodie object."""
    top, trousers = _split_top(holder, garment)
    rig = rigged.rig_of(holder)
    me = top.data
    _subdivide_keep_weights(me)
    mw = top.matrix_world.copy()
    inv = mw.inverted()
    P = [mw @ v.co for v in me.vertices]
    n = len(P)
    bones = lambda k: [f"DEF-upper_arm.{k}", f"DEF-upper_arm.{k}.001", f"DEF-forearm.{k}", f"DEF-forearm.{k}.001",
                       f"DEF-hand.{k}", f"DEF-elbow-helper.{k}"]
    wl, wr = _vg_weights(top, bones("L")), _vg_weights(top, bones("R"))
    joints = {}
    for k in "LR":
        S, E, W = (rig.matrix_world @ rig.data.bones[b].head_local
                   for b in (f"DEF-upper_arm.{k}", f"DEF-forearm.{k}", f"DEF-hand.{k}"))
        joints[k] = (S, E, W)
    shoulder_z = joints["L"][0].z

    def on_arm(p, k):
        """The point's projection on the upper-arm and on the forearm line: [(arc length, foot, axis), ...]."""
        S, E, W = joints[k]
        out = []
        for a, b, s0, lo, hi in ((S, E, 0.0, -0.06, 0.04), (E, W, (E - S).length, -0.04, 0.12)):
            ab = b - a
            L = ab.length
            u = ab / L
            t = max(lo, min(L + hi, (p - a).dot(u)))
            out.append((s0 + t, a + u * t, u))
        return out

    # --- the sleeves' frame: arc length from the shoulder, the cuff's end, the angle round the arm
    wa = [max(a, b) for a, b in zip(wl, wr)]
    fore = lambda k: [f"DEF-forearm.{k}", f"DEF-forearm.{k}.001", f"DEF-hand.{k}"]
    wfl, wfr = _vg_weights(top, fore("L")), _vg_weights(top, fore("R"))
    side = ["L" if p.x > 0 else "R" for p in P]
    wf = [(fl if k == "L" else fr) / max(1e-6, w) for fl, fr, k, w in zip(wfl, wfr, side, wa)]
    arm = [on_arm(p, k) if w > 0.2 else None for p, k, w in zip(P, side, wa)]
    pick = lambda i: arm[i][1] if wf[i] > 0.5 else arm[i][0]
    s_end = {k: max((pick(i)[0] for i in range(n) if arm[i] and side[i] == k and wa[i] > 0.6), default=0.5)
             for k in "LR"}
    L_up = {k: (joints[k][1] - joints[k][0]).length for k in "LR"}

    # --- the torso's frame: a centre line per height, polar angle round it, and the straight hang
    torso = [i for i in range(n) if wa[i] < 0.2]
    hem = min(P[i].z for i in torso)
    neck = max(P[i].z for i in torso)
    zb = 0.02
    nzb, nab = int((neck - hem) / zb) + 2, 48
    ylo, yhi = [9.0] * nzb, [-9.0] * nzb
    for i in torso:
        j = int((P[i].z - hem) / zb)
        ylo[j], yhi[j] = min(ylo[j], P[i].y), max(yhi[j], P[i].y)
    cyz = [((a + b) / 2 if b > a else None) for a, b in zip(ylo, yhi)]
    for j in range(nzb):
        if cyz[j] is None:
            cyz[j] = next((c for c in cyz[j:] + cyz[::-1] if c is not None), 0.0)

    def cy_at(z):
        f = max(0.0, min(nzb - 1.001, (z - hem) / zb))
        j = int(f)
        return cyz[j] + (cyz[min(j + 1, nzb - 1)] - cyz[j]) * (f - j)

    def polar(p):
        cy = cy_at(p.z)
        return math.atan2(p.x, -(p.y - cy)), math.hypot(p.x, p.y - cy), cy

    rmax = [[0.0] * nab for _ in range(nzb)]
    for i in torso:
        a, r, _ = polar(P[i])
        j = int((P[i].z - hem) / zb)
        q = int(((a + math.pi) / (2 * math.pi)) * nab) % nab
        rmax[j][q] = max(rmax[j][q], r)
    for row in rmax:   # fill gaps round the ring, then smooth
        for _ in range(3):
            row[:] = [max(row[q], 0.5 * (row[q - 1] + row[(q + 1) % nab])) for q in range(nab)]
        row[:] = [(row[q - 1] + 2 * row[q] + row[(q + 1) % nab]) / 4 for q in range(nab)]
    z_hang = shoulder_z - 0.075                       # armpits: the cloth falls straight from here down
    jh = max(0, min(nzb - 1, int((z_hang - hem) / zb)))
    hang = [row[:] for row in rmax]
    for j in range(jh - 1, -1, -1):
        hang[j] = [max(rmax[j][q], hang[j + 1][q]) for q in range(nab)]

    def hang_at(a, z):
        j = max(0, min(nzb - 1, int((z - hem) / zb)))
        f = ((a + math.pi) / (2 * math.pi)) * nab - 0.5
        q0 = int(math.floor(f)) % nab
        t = f - math.floor(f)
        return hang[j][q0] * (1 - t) + hang[j][(q0 + 1) % nab] * t

    ease_keys = [(neck - 0.012, 0.004), (neck - 0.05, 0.010), (z_hang, 0.013), (z_hang - 0.15, 0.018), (hem, 0.021)]

    def torso_pos(p):
        a, r, cy = polar(p)
        z = p.z
        e = _lerp_keys(ease_keys, z)[0]
        k = 1.0 - 0.045 * max(0.0, min(1.0, (z_hang - z) / max(0.05, z_hang - hem)))
        rt = max(r + e, k * hang_at(a, z) + 0.6 * e) if z < z_hang else r + e
        h = z - hem
        band = 1 - _ss(0.056, 0.076, h)                  # the rib hem band, snug on the hips
        roll = 0.006 * math.exp(-((h - 0.088) / 0.014) ** 2)  # the cloth bloused over it
        amp = 0.0055 * (1 - _ss(0.11, z_hang - hem - 0.06, h))
        drape = amp * (max(0.0, math.sin(7 * a + 0.9 * math.sin(3 * a + 1.0) + 0.5)) ** 1.4 - 0.28)
        rn = (rt + roll + drape) * (1 - band) + (r + 0.0055) * band
        return Vector((rn * math.sin(a), cy - rn * math.cos(a), z)), band, a, rn

    rib = [0.0] * n
    rib_c, rib_s, rib_n = [1.0] * n, [0.0] * n, [240.0] * n   # 240 ribs round the hem band, 72 round a cuff (4 mm)
    hand_w = {k: [0.0] * n for k in "LR"}
    new = []
    for i, p in enumerate(P):
        b = _ss(0.25, 0.75, wa[i])
        q_t = None
        band = 0.0
        if b < 1.0:
            q_t, band, a, rn = torso_pos(p)
            rib_c[i], rib_s[i] = math.cos(a), math.sin(a)
        q_s = None
        cuff = 0.0
        if b > 0.0 and arm[i] is not None:
            k = side[i]
            L = s_end[k]
            qs = []
            for s, c, u in arm[i]:
                rv = p - c
                r = rv.length
                rh = rv / r if r > 1e-6 else Vector((0, 0, -1))
                f = Vector((0, -1, 0)) - u * (-u.y)
                f.normalize()
                phi = math.atan2(rh.dot(u.cross(f)), rh.dot(f))
                sc = L - s                               # distance from the cuff's edge
                ease = 0.017 + 0.010 * _ss(0.2 * L, 0.85 * L, s)
                cf = 1 - _ss(0.048, 0.072, sc)
                ease = ease * (1 - cf) + 0.0035 * cf
                stack = _ss(0.055, 0.085, sc) * (1 - _ss(0.15, 0.23, sc))
                ring = math.sin(2 * math.pi * s / 0.034 + 1.3 * math.sin(phi + 0.7) + 0.6 * math.sin(2 * phi))
                fold = 0.006 * stack * max(0.0, ring) ** 1.5
                crook = max(0.0, math.cos(phi - (0.6 if k == "L" else -0.6)))
                elbow = math.exp(-((s - L_up[k]) / 0.055) ** 2)
                fold += 0.0045 * elbow * crook * max(0.0, math.sin(2 * math.pi * s / 0.026 + 2.0 * phi)) ** 1.3
                fold += 0.0022 * math.sin(2 * math.pi * s / 0.085 + 2.0 * phi + 0.4) * _ss(0.05, 0.14, s) * (1 - cf)
                seam = -0.0016 * math.exp(-((s - 0.045) / 0.004) ** 2)  # dropped shoulder seam
                q = c + rh * (r + ease + fold + seam)
                if sc < 0.035:                           # cuffs a little long, over the backs of the hands
                    q += u * 0.016 * (1 - sc / 0.035)
                qs.append((q, cf, phi, sc))
            t = _ss(0.3, 0.7, wf[i])
            q_s = qs[0][0].lerp(qs[1][0], t)
            _, cuff, phi, sc = qs[1] if t > 0.5 else qs[0]
            cuff = qs[0][1] * (1 - t) + qs[1][1] * t
            hand_w[k][i] = 0.4 * (1 - _ss(0.0, 0.05, sc)) * b
            if b >= 0.5:
                rib_c[i], rib_s[i], rib_n[i] = math.cos(phi), math.sin(phi), 72.0
        rib[i] = band * (1 - b) + cuff * b
        if q_t is None:
            q = q_s
        elif q_s is None:
            q = q_t
        else:
            q = q_t.lerp(q_s, b)
        new.append(q)
    for v, q in zip(me.vertices, new):
        v.co = inv @ q
    for k in "LR":
        g = top.vertex_groups.get(f"DEF-hand.{k}") or top.vertex_groups.new(name=f"DEF-hand.{k}")
        for i, w in enumerate(hand_w[k]):
            if w > 0.001:
                g.add([i], w, "ADD")
        # the hem follows the hips, not the thighs: seated, thigh weights would drag it out into a skirt
        pel = top.vertex_groups.get(f"DEF-pelvis.{k}") or top.vertex_groups.new(name=f"DEF-pelvis.{k}")
        for gname in (f"DEF-thigh.{k}", f"DEF-thigh.{k}.001", f"DEF-knee-helper.{k}"):
            tg = top.vertex_groups.get(gname)
            if tg is None:
                continue
            for v in me.vertices:
                for e in v.groups:
                    if e.group == tg.index and e.weight > 0:
                        pel.add([v.index], e.weight, "ADD")
                        break
            top.vertex_groups.remove(tg)
    _set_attr(me, "rib", rib)
    _set_attr(me, "rib_c", rib_c)
    _set_attr(me, "rib_s", rib_s)
    _set_attr(me, "rib_n", rib_n)
    for p in me.polygons:
        p.use_smooth = True
    # materials: the hoodie in fleece, the trousers plain
    mat = fleece(f"{holder.name} fleece", rgb)
    me.materials.clear()
    me.materials.append(mat)
    tm = trousers.material_slots[0].material.copy()
    tm.name = f"{holder.name} trousers"
    s = _mix_colour_socket(tm)
    if s is not None:
        s.default_value = (*(c * FABRIC_VALUE for c in TEEN_TROUSERS), 1)
    _plain(tm)
    trousers.data.materials.clear()
    trousers.data.materials.append(tm)
    # modifiers: rig, a little thickness, then smooth. (No shrinkwrap onto the body: MPFB masks the skin under the
    # outfit away, so nothing can poke through, and a shrinkwrap would snap the cloth to the edges of those holes.)
    sub = next((m for m in top.modifiers if m.type == "SUBSURF"), None)
    so = top.modifiers.new("cloth", "SOLIDIFY")
    so.thickness, so.offset, so.use_rim, so.use_even_offset = 0.0045, -1.0, True, False
    if sub is not None:
        top.modifiers.move(top.modifiers.find(sub.name), len(top.modifiers) - 1)
        sub.levels, sub.render_levels = 1, 2
    fabric(holder)
    for slot in top.material_slots:   # fabric() set the generic values; fleece keeps its own
        bb = slot.material.node_tree.nodes["Principled BSDF"]
        bb.inputs["Roughness"].default_value = 0.92
    print(f"CAST {holder.name} hoodie: {len(me.vertices)} verts, hem {hem:.3f}, neck {neck:.3f}, "
          f"cuffs at {s_end['L']:.3f}/{s_end['R']:.3f} m", flush=True)
    return top


def _hood(holder, hoodie, mat):
    """Model the hood, up: two panels over the head with a centre seam, standing 2 to 4 cm off the skull, the sides
    falling from the temples onto the shoulders (the neck never shows), a pouch of cloth behind the nape that drapes
    over the hoodie's back in a U, the front edges crossing under the chin. The face opening is a curved cut that
    runs 2.5 to 4.5 cm in front of the brow, nose and chin, finished with a thick rolled hem. Skinned to the head,
    neck and upper chest, kept outside the body and the hoodie, the drape laid onto the hoodie. Returns the hood."""
    body = bpy.data.objects[holder["body"]]
    rig = rigged.rig_of(holder)
    fr = cast._head_frame(body)
    lo, hi = fr["lo"], fr["hi"]
    eye_z = sum(e[0].z for e in fr["eyes"]) / 2
    W = (hi.x - lo.x) / 2
    N, B = lo.y, hi.y
    cyh = (N + B) / 2
    crown = fr["crown"]
    pts = _rest_points(body)
    skin = _group_mask(body, ("",), min_w=0.0)
    jaw = _group_mask(body, ("DEF-chin", "DEF-jaw"), min_w=0.3)
    chin = min(p.z for p, s in zip(pts, jaw) if s)
    nk = [p for p, s in zip(pts, skin) if s and chin - 0.05 < p.z < chin - 0.01 and abs(p.x) < 0.025]
    throat, nape = min(p.y for p in nk), max(p.y for p in nk)
    hp = [hoodie.matrix_world @ v.co for v in hoodie.data.vertices]
    neckline = max(p.z for p in hp)

    def hoodie_back(z):
        c = [p.y for p in hp if abs(p.z - z) < 0.012 and abs(p.x) < 0.05]
        return max(c) if c else nape + 0.05

    zt = crown + 0.023
    ycap = cyh + 0.03                                   # the apex sits a little behind the crown
    z_eq = eye_z + 0.02                                 # the widest ring; above it a full dome
    z_neck = min(chin - 0.058, neckline - 0.03)
    keys = [  # z, half-width, front, widest at, back (descending z); the lower rings sit just inside the hoodie so
        # the keep-outside wrap lays them onto the shoulders and the upper back (the hood falls onto them)
        (z_eq, W + 0.025, N - 0.075, cyh - 0.008, B + 0.039),
        (eye_z - 0.035, W + 0.024, N - 0.075, cyh - 0.006, B + 0.041),
        (chin + 0.004, W + 0.019, N - 0.036, cyh - 0.002, B + 0.038),
        (chin - 0.028, W + 0.031, throat - 0.034, (throat + nape) / 2, nape + 0.05),
        (z_neck, W + 0.050, throat - 0.03, (throat + nape) / 2 + 0.01, hoodie_back(z_neck) + 0.002),
        (z_neck - 0.06, W + 0.075, throat - 0.03, (throat + nape) / 2 + 0.02, hoodie_back(z_neck - 0.06)),
    ]

    def ring_at(z):
        if z > z_eq:
            t = min(1.0, (z - z_eq) / (zt - z_eq))
            f = (1 - t ** 2.5) ** 0.4                   # a full dome, not a bucket
            rx, yf, ym, yb = keys[0][1:]
            return (rx * f, ycap - (ycap - yf) * f ** 3, ycap - (ycap - ym) * f, ycap + (yb - ycap) * f)
        return _lerp_keys(keys, z)

    zb_front, zb_side, zb_back = chin - 0.065, z_neck, z_neck - 0.058

    def z_bot(th):
        a = abs(th)
        return zb_front + (zb_side - zb_front) * _ss(0, math.pi / 2, a) + (zb_back - zb_side) * _ss(math.pi / 2, math.pi, a)

    S, R = 112, 76
    bm = bmesh.new()
    grid, drape_w, ths = [], {}, {}
    for i in range(1, R + 1):
        v = (i / R) ** 1.15
        row = []
        for j in range(S):
            th = 2 * math.pi * j / S - math.pi        # 0 = front, +-pi = back, +pi/2 = her left (+x)
            z = zt - (zt - z_bot(th)) * v
            rx, yf, ym, yb = ring_at(z)
            c, s = math.cos(th), math.sin(th)
            y = ym - (ym - yf) * c if c > 0 else ym - (yb - ym) * c
            vert = bm.verts.new((rx * s, y, z))
            drape_w[vert] = 1 - _ss(z_bot(th) + 0.004, z_bot(th) + 0.05, z)
            ths[vert] = th
            row.append(vert)
        grid.append(row)
    top = bm.verts.new((0, ycap, zt))
    drape_w[top], ths[top] = 0.0, math.pi
    for j in range(S):
        bm.faces.new((top, grid[0][j], grid[0][(j + 1) % S]))
    for i in range(R - 1):
        for j in range(S):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][(j + 1) % S], grid[i][(j + 1) % S]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    if top.normal.z < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.normal_update()
    # seam ridge, nape folds and side folds as small moves along the normal
    for vert in list(bm.verts):
        x, y, z = vert.co
        d = 0.0
        if y > N + 0.03:
            d += 0.0032 * math.exp(-(x / 0.0065) ** 2) - 0.0012 * math.exp(-((abs(x) - 0.011) / 0.004) ** 2)
        th = ths[vert]
        if abs(th) > 1.9:
            w = math.exp(-((z - (chin - 0.01)) / 0.045) ** 2)
            d += 0.0065 * w * (max(0.0, math.sin(6.5 * th + 1.1)) ** 1.4 - 0.25)
        vert.co += vert.normal * d
    # the face opening: the kept side of three planes, most forward at the nose (edge seen from the side: a C)
    planes = []
    for (z0, y0), slope in (((eye_z - 0.045, N - 0.043), 0.0), ((eye_z + 0.02, N - 0.040), 0.42),
                            ((chin + 0.02, N - 0.030), -0.62)):
        nrm = Vector((0, -1, slope)).normalized()
        planes.append((Vector((0, y0, z0)), nrm))
    for p0, nrm in planes:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p0, plane_no=nrm, clear_outer=True)
    bm.verts.index_update()
    drape = [drape_w.get(v, 0.0) for v in bm.verts]
    me = bpy.data.meshes.new(f"{holder.name}_hood")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    hood = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(hood)
    hood.matrix_world = body.matrix_world.copy()
    hood.parent = rig
    hood.matrix_parent_inverse = rig.matrix_world.inverted()
    head_g, neck_g, chest_g = (hood.vertex_groups.new(name=b) for b in TEEN_SPINE)
    rim_g = hood.vertex_groups.new(name="rim")
    drape_g = hood.vertex_groups.new(name="drape")
    skull_g = hood.vertex_groups.new(name="skull")
    for v in me.vertices:
        z = v.co.z
        wh = _ss(chin - 0.02, chin + 0.03, z)
        wc = 1 - _ss(neckline - 0.05, neckline - 0.005, z)
        wn = max(0.0, 1 - wh - wc)
        head_g.add([v.index], wh, "REPLACE")
        neck_g.add([v.index], wn, "REPLACE")
        chest_g.add([v.index], wc, "REPLACE")
        dist = -max(nrm.dot(v.co - p0) for p0, nrm in planes)
        rim_g.add([v.index], 1 - _ss(0.0, 0.026, dist), "REPLACE")
        drape_g.add([v.index], drape[v.index], "REPLACE")
        skull_g.add([v.index], _ss(chin - 0.03, chin, z), "REPLACE")
    am = hood.modifiers.new("rig", "ARMATURE")
    am.object = rig
    for target, off, group in ((hoodie, 0.004, ""), (body, 0.014, "skull")):
        sw = hood.modifiers.new("keep outside", "SHRINKWRAP")
        sw.target, sw.wrap_method, sw.wrap_mode, sw.offset = target, "NEAREST_SURFACEPOINT", "OUTSIDE", off
        sw.vertex_group = group   # the body only round the head: its skin under the outfit is masked away
    sm = hood.modifiers.new("ease", "SMOOTH")
    sm.factor, sm.iterations = 0.4, 2
    roll = hood.modifiers.new("rolled hem", "DISPLACE")
    roll.direction, roll.mid_level, roll.strength, roll.vertex_group = "NORMAL", 0.0, 0.003, "rim"
    so = hood.modifiers.new("cloth", "SOLIDIFY")
    so.thickness, so.offset, so.use_rim, so.use_even_offset = 0.013, -1.0, True, False
    so.vertex_group, so.thickness_vertex_group = "rim", 0.42
    sub = hood.modifiers.new("smooth", "SUBSURF")
    sub.levels, sub.render_levels = 1, 2
    hood.data.materials.append(mat)
    print(f"CAST {holder.name} hood: {len(me.vertices)} verts, chin {chin:.3f}, neckline {neckline:.3f}", flush=True)
    return hood


def _shadow_face(holder):
    """Second safeguard: the face (front of the head) a near-black matte, no statue eyes."""
    body = bpy.data.objects[holder["body"]]
    for i in (0, 1):
        eye = bpy.data.objects.get(f"{body.name}_eye{i}")
        if eye is not None:
            bpy.data.objects.remove(eye, do_unlink=True)
    fr = cast._head_frame(body)
    eye_z = sum(e[0].z for e in fr["eyes"]) / 2
    cy = (fr["lo"].y + fr["hi"].y) / 2
    dark = cast.stone(f"{holder.name} shadowed face", (0.012, 0.012, 0.013), 0.9)
    me = body.data
    me.materials.append(dark)
    mi = len(me.materials) - 1
    head = _group_mask(body, ("DEF-spine.006", "DEF-jaw", "DEF-chin", "DEF-lip", "DEF-nose", "DEF-cheek", "DEF-lid",
                              "DEF-brow", "DEF-forehead", "DEF-temple", "DEF-tongue", "DEF-teeth"), min_w=0.2)
    n = 0
    for p in me.polygons:
        c = p.center
        if c.z > eye_z - 0.14 and c.y < cy + 0.01 and all(head[v] for v in p.vertices):
            p.material_index = mi
            n += 1
    return n


def teen(name="Teen", pose="stand", seat_z=0.45):
    """The girl (163 cm, slight): a loose dark cold-grey fleece hooded sweatshirt with the hood up (modelled, with a
    rolled hem, centre seam and back drape), rib cuffs and hem band, plain dark trousers, plain dark shoes. Only ever
    from behind or as a silhouette. pose: "stand" (arms hanging, head a little down), "sit_floor" (on the floor,
    knees up, arms wrapped round the shins, head bowed onto them) or "sit_edge" (hunched on a bed edge or bench at
    seat_z, forearms on the thighs, hands in the lap hidden by her body). Seated poses lift the holder."""
    h = cast.person(name, gender=0.0, height_cm=TEEN_HEIGHT_ARG, age=0.30, weight=0.36, muscle=0.38,
                    proportions=0.55, hair=None)
    _dress(h, ["male_casualsuit02", "shoes02"], tint={"male_casualsuit02": TEEN_TOP, "shoes02": (0.03, 0.03, 0.033)},
           flat=("male_casualsuit02", "shoes02"))
    hoodie = _hoodie(h, "male_casualsuit02", TEEN_TOP)
    _shadow_face(h)
    _hood(h, hoodie, hoodie.material_slots[0].material)
    if pose == "stand":
        rigged.pose_figure(h, {"chest": (5, 0), "neck": (6, 0), "head": (12, 0), "l_arm": (7, 11, 18),
                               "r_arm": (5, 12, 15), "fingers": 34})
    elif pose == "sit_floor":
        _teen_floor(h)
    elif pose == "sit_edge":
        _teen_edge(h, seat_z)
    else:
        raise ValueError(pose)
    return h


# ------------------------------------------------------------------------------------------------ adults
# agents: (gender, height cm, age, weight, muscle, hair, hair tone, jacket, shirt, tie)
AGENTS = [
    (1.0, 181, 0.62, 0.55, 0.62, "short", (0.14, 0.135, 0.13), (0.085, 0.088, 0.095), (0.30, 0.31, 0.33), (0.05, 0.055, 0.065)),
    (0.0, 169.5, 0.57, 0.40, 0.45, "bun", (0.09, 0.085, 0.08), (0.075, 0.085, 0.10), (0.26, 0.27, 0.29), None),
    (1.0, 177, 0.74, 0.74, 0.45, "short", (0.33, 0.33, 0.33), (0.115, 0.11, 0.105), (0.24, 0.25, 0.27), (0.07, 0.07, 0.075)),
]


def agent(name, variant=0):
    """A federal agent in a plain dark suit, no insignia, no cap, no lanyard. variant 0: a tall man in his 40s,
    charcoal suit, pale shirt, dark tie; 1: a woman in her 30s, slate jacket and skirt, hair in a bun; 2: a heavier
    man in his 50s, grey hair, lighter brown-grey suit."""
    g, hcm, age, weight, muscle, hair, hair_tone, jacket, shirt, tie = AGENTS[variant % len(AGENTS)]
    h = cast.person(name, gender=g, height_cm=hcm, age=age, weight=weight, muscle=muscle, hair=hair,
                    hair_tone=hair_tone)
    if g > 0.5:
        _dress(h, ["male_elegantsuit01", "shoes03"], tint={"male_elegantsuit01": jacket, "shoes03": BLACK_SHOE},
               flat=("male_elegantsuit01", "shoes03"))
        _elegant_suit_tones(h, jacket, shirt, tie)
    else:
        _dress(h, ["female_elegantsuit01", "shoes04"], tint={"female_elegantsuit01": jacket, "shoes04": BLACK_SHOE},
               flat=("female_elegantsuit01", "shoes04"))
        for slot in bpy.data.objects[f"{name}_female_elegantsuit01"].material_slots:
            _plain(slot.material)   # the stock blouse's stripes live in the normal map too
    return h


def parent_(name="Parent"):
    """The other player's parent (an adult, never identified): a man in his 40s in plain home clothes, an open
    casual jacket over a shirt, dark trousers. Designed to be seen from behind or in silhouette."""
    h = cast.person(name, gender=1.0, height_cm=179, age=0.66, weight=0.62, muscle=0.45, hair="short",
                    hair_tone=(0.17, 0.16, 0.15))
    _dress(h, ["male_casualsuit05", "shoes01"], tint={"male_casualsuit05": (0.14, 0.14, 0.145),
                                                       "shoes01": (0.05, 0.045, 0.04)},
           flat=("male_casualsuit05", "shoes01"))
    split_tones(h, "male_casualsuit05", (0.15, 0.15, 0.155), (0.075, 0.078, 0.085))
    return h


# deputies: (height cm, age, weight, muscle, shirt, trousers)
DEPUTIES = [(180, 0.55, 0.55, 0.62, (0.075, 0.085, 0.10), (0.05, 0.055, 0.065)),
            (176, 0.70, 0.76, 0.5, (0.09, 0.092, 0.095), (0.06, 0.06, 0.065))]


def deputy(name, variant=0, cap=False):
    """A county deputy or state trooper: plain dark uniform shirt and trousers, no patches, no badge, no text.
    variant 0: 30s, fit; 1: 50s, heavier, a greyer shirt. cap=True adds the kit's peaked cap in a dark tone."""
    hcm, age, weight, muscle, shirt, trousers = DEPUTIES[variant % len(DEPUTIES)]
    h = cast.person(name, gender=1.0, height_cm=hcm, age=age, weight=weight, muscle=muscle, hair="short",
                    hair_tone=(0.12, 0.115, 0.11) if variant == 0 else (0.26, 0.26, 0.26))
    if cap:  # before dressing: the outfit's delete masks hide the eye helpers the hat is sized from
        cast.hat(h, CAP, rgb=(0.03, 0.035, 0.045))
        m = bpy.data.materials.get(f"hat_{name}")
        if m:
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Roughness"].default_value = 0.88
            b.inputs["Specular IOR Level"].default_value = FABRIC_SPEC
    _dress(h, ["male_casualsuit01", "shoes03"], tint={"male_casualsuit01": shirt, "shoes03": BLACK_SHOE},
           flat=("male_casualsuit01", "shoes03"))
    split_tones(h, "male_casualsuit01", shirt, trousers)
    return h


def mother(name="Mother"):
    """The mother: a woman in her 40s in plain clothes (a long-sleeved soft grey top, dark trousers), hair in a low
    bun. Designed to be seen from behind, standing in a doorway or on a porch (see porch)."""
    h = cast.person(name, gender=0.0, height_cm=168, age=0.65, weight=0.5, muscle=0.4, hair="bun",
                    hair_tone=(0.12, 0.11, 0.1))
    _dress(h, ["male_casualsuit03", "shoes04"], tint={"male_casualsuit03": (0.17, 0.17, 0.175), "shoes04": BLACK_SHOE},
           flat=("male_casualsuit03", "shoes04"))
    split_tones(h, "male_casualsuit03", (0.17, 0.17, 0.178), (0.065, 0.065, 0.07))
    return h
