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
TEEN_TOP = (0.13, 0.135, 0.145)      # dark cold grey sweatshirt (read colour)
TEEN_TROUSERS = (0.06, 0.062, 0.068)  # darker plain trousers


def _hood(holder, rgb):
    """Model the hood: a deep shell over the head that narrows at the neck and flares onto the shoulders, cut by an
    opening plane 4 cm in front of the nose (tilted so the brim leads), skinned to the head, neck and chest bones, and
    kept outside the body and the sweatshirt. Returns the hood object."""
    body = bpy.data.objects[holder["body"]]
    rig = rigged.rig_of(holder)
    fr = cast._head_frame(body)
    lo, hi = fr["lo"], fr["hi"]
    eye_z = sum(e[0].z for e in fr["eyes"]) / 2
    crown = fr["crown"]
    base = fr["base"]
    hx = (hi.x - lo.x) / 2
    hy = (hi.y - lo.y) / 2
    cy = (lo.y + hi.y) / 2
    nose_y = lo.y
    neck_z = base.z - 0.035                       # the narrowest point, under the jaw
    collar_z = base.z - 0.125                     # where the hood meets the shoulders
    cz = eye_z + 0.005
    Rx, Ry = hx + 0.042, hy + 0.045
    Rup = crown - cz + 0.035
    ring_y0 = cy + 0.006                          # the shell's centre line (the brim is added by the cut)

    def profile(z):
        """Half-width, half-depth and centre y of the ring at height z."""
        if z >= cz:
            t = (z - cz) / Rup
            f = math.sqrt(max(0.0, 1 - t * t))
            return Rx * f, Ry * f, ring_y0
        if z >= neck_z:
            t = _ss(neck_z, cz, z)
            return (hx + 0.03) + (Rx - hx - 0.03) * t, (hy + 0.03) + (Ry - hy - 0.03) * t, ring_y0 + 0.01 * (1 - t)
        t = _ss(collar_z, neck_z, z)
        return 0.15 + (hx + 0.03 - 0.15) * t, 0.12 + (hy + 0.03 - 0.12) * t, ring_y0 + 0.03 + (0.01 - 0.03) * t

    segs, rings = 72, 46
    zs = []
    for i in range(rings):
        s = i / (rings - 1)
        if s < 0.5:     # cap: even in angle
            a = (s / 0.5) * (math.pi / 2)
            zs.append(cz + Rup * math.cos(a) * 0.999)
        else:
            zs.append(cz + (collar_z - cz) * (s - 0.5) / 0.5)
    bm = bmesh.new()
    grid = []
    for z in zs:
        rx, ry, yc = profile(z)
        row = []
        for j in range(segs):
            th = 2 * math.pi * j / segs
            row.append(bm.verts.new((rx * math.sin(th), yc - ry * math.cos(th), z)))
        grid.append(row)
    top = bm.verts.new((0, ring_y0, cz + Rup))
    for j in range(segs):
        bm.faces.new((top, grid[0][(j + 1) % segs], grid[0][j]))
    for i in range(rings - 1):
        for j in range(segs):
            bm.faces.new((grid[i][j], grid[i][(j + 1) % segs], grid[i + 1][(j + 1) % segs], grid[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # the opening: a plane 4 cm in front of the nose, leaning 10 deg so the brim leads
    t = math.radians(10)
    n = Vector((0, -math.cos(t), -math.sin(t)))
    p0 = Vector((0, nose_y - 0.04, eye_z))
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p0, plane_no=n, clear_outer=True)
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
    head_g = hood.vertex_groups.new(name="DEF-spine.006")
    neck_g = hood.vertex_groups.new(name="DEF-spine.004")
    chest_g = hood.vertex_groups.new(name="DEF-spine.003")
    for v in me.vertices:
        wh = _ss(neck_z - 0.01, base.z + 0.03, v.co.z)
        wc = 1 - _ss(collar_z, collar_z + 0.07, v.co.z)
        wn = max(0.0, 1 - wh - wc)
        head_g.add([v.index], wh, "REPLACE")
        neck_g.add([v.index], wn, "REPLACE")
        chest_g.add([v.index], wc, "REPLACE")
    am = hood.modifiers.new("rig", "ARMATURE")
    am.object = rig
    for target, off in ((bpy.data.objects.get(f"{holder.name}_male_casualsuit02"), 0.006), (body, 0.016)):
        if target is None:
            continue
        sw = hood.modifiers.new("keep outside", "SHRINKWRAP")
        sw.target, sw.wrap_method, sw.wrap_mode, sw.offset = target, "NEAREST_SURFACEPOINT", "OUTSIDE", off
    sm = hood.modifiers.new("ease", "SMOOTH")
    sm.factor, sm.iterations = 0.5, 4
    so = hood.modifiers.new("cloth", "SOLIDIFY")
    so.thickness, so.offset, so.use_rim = 0.009, 1.0, True
    sub = hood.modifiers.new("smooth", "SUBSURF")
    sub.levels, sub.render_levels = 1, 2
    m = bpy.data.objects[f"{holder.name}_male_casualsuit02"].material_slots[0].material
    hood.data.materials.append(m)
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
    """The girl (163 cm, slight): dark cold-grey hooded sweatshirt with the hood up (modelled), plain dark trousers,
    plain dark shoes. Only ever from behind or as a silhouette. pose: "stand" (arms hanging, head a little down),
    "sit_floor" (on the floor, knees up, arms round the knees, head bowed onto them) or "sit_edge" (hunched on a bed
    edge or bench at seat_z, hands in the lap hidden by her body). Seated poses lift the holder."""
    h = cast.person(name, gender=0.0, height_cm=TEEN_HEIGHT_ARG, age=0.30, weight=0.36, muscle=0.38,
                    proportions=0.55, hair=None)
    _dress(h, ["male_casualsuit02", "shoes02"], tint={"male_casualsuit02": TEEN_TOP, "shoes02": (0.03, 0.03, 0.033)},
           flat=("male_casualsuit02", "shoes02"))
    split_tones(h, "male_casualsuit02", TEEN_TOP, TEEN_TROUSERS)
    _shadow_face(h)
    _hood(h, TEEN_TOP)
    if pose == "stand":
        rigged.pose_figure(h, {"chest": (4, 0), "neck": (4, 0), "head": (10, 0), "l_arm": (6, 5, 16),
                               "r_arm": (5, 6, 14), "fingers": 30})
    elif pose == "sit_floor":
        _teen_floor(h)
    elif pose == "sit_edge":
        _teen_edge(h, seat_z)
    else:
        raise ValueError(pose)
    return h


TEEN_HEIGHT_ARG = 177  # cast.person's height argument for 1.63 m at age 0.30 (MakeHuman's height macro is not linear)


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
