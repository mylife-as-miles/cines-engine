"""Camera `ear` of gamer_room.py (v2-06-08): the standing parent again, close and from behind, further down the same hallway:
the phone held tight at the ear, the hand round it, the hair pressed flat under it. The face is never in the picture.

The figure's own grip was made for a wide picture: at this distance the fingers ran through the phone and into the cheek. Here
the right hand has a grip of its own (HAND): each joint's turn was fitted to a slab of this size, fingertips on its far edge, the
thumb along the near one, no skin inside phone or head. The arm and the draped sleeve stay as they are. Everything this file changes
(joints, hair, where she stands, the far door) belongs to this camera and is put back for the others: `apply(on)`.
"""
import math

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector, kdtree

import gamer_room_mats as mt
import gamer_room_set as st
from gamer_room_mats import M, _bump, _link, _maprange, _math, _mix, _new, _noise, _obj, _remember, _scratches

AT, TURN = (0.005, -1.337), -54.0        # where she stands for this picture (beside the lamp, the window ahead), and which way she faces
DOOR = 180.0 + 84.0                      # the far door stands wide open: the window beyond it is the soft blue behind the hand
# the grip: joint -> (turn as a quaternion, shift of the hand in its sleeve, metres)
HAND = {
    "hand_r": ((0.82884, -0.01981, -0.55601, -0.05907), (0.00819, 0.00134, 0.0023)),
    "thumb_01_r": ((0.73484, 0.59039, -0.10635, -0.31646), None), "thumb_02_r": ((0.92947, 0.03097, 0.33406, 0.15342), None),
    "thumb_03_r": ((0.9976, 0.01038, 0.0286, -0.06225), None),
    "index_01_r": ((0.98518, -0.10355, -0.08281, 0.10879), None), "index_02_r": ((0.98053, -0.00152, 0.07925, 0.17964), None),
    "index_03_r": ((0.98282, 0.00332, 0.06912, 0.17108), None),
    "middle_01_r": ((0.98829, -0.05257, -0.04627, 0.13557), None), "middle_02_r": ((0.95703, 0.00034, 0.07549, 0.27999), None),
    "middle_03_r": ((0.95668, 0.00121, 0.06753, 0.28321), None),
    "ring_01_r": ((0.99072, 0.02354, 0.06037, 0.1195), None), "ring_02_r": ((0.96142, -1e-05, 0.05754, 0.269), None),
    "ring_03_r": ((0.9514, 0.00111, 0.05423, 0.30316), None),
    "pinky_01_r": ((0.98427, 0.09123, 0.1238, 0.08701), None), "pinky_02_r": ((0.99188, -0.00149, 0.02, 0.12555), None),
    "pinky_03_r": ((0.98711, 0.00092, 0.01914, 0.15891), None),
}
PHONE = (0.0672, 0.1385, 0.0078)         # an older phone, a hand's width
IN_HAND = ((-0.08441, -0.04504, 0.01074), (0.72355, 0.63847, -0.01185, 0.26208))      # the phone in the hand joint's own space
_S = {}


# ---------------------------------------------------------------- the phone
def worn_glass(name, rgb=(0.010, 0.012, 0.016)):
    """The back of a phone that lives in a bag: dark glass, greasy where fingers lie, hair scratches in every direction, dust."""
    m, nt, b = _new(name)
    o = _obj(nt)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    grease = _maprange(nt, _noise(nt, o, 46.0, 4.0, 0.62), 0.40, 0.68, 0.0, 1.0)
    wipe = _noise(nt, o, 60.0, 3.0, 0.6, mapping=(1.0, 0.18, 1.0))
    rough = _math(nt, "ADD", _maprange(nt, grease, 0.0, 1.0, 0.16, 0.36), _maprange(nt, wipe, 0.35, 0.7, -0.03, 0.08))
    sc = _math(nt, "MAXIMUM", _scratches(nt, o, 0.42, 0.10, (1.0, 300.0, 1.0)), _scratches(nt, o, 2.06, 0.07, (1.0, 260.0, 1.0)))
    _link(nt, _math(nt, "ADD", rough, _math(nt, "MULTIPLY", sc, 0.30)), b.inputs["Roughness"])
    dust = _maprange(nt, _noise(nt, o, 1500.0, 1.0, 0.5), 0.70, 0.76, 0.0, 0.5)
    _link(nt, _mix(nt, _math(nt, "MAXIMUM", dust, _math(nt, "MULTIPLY", sc, 0.35)), rgb, (0.16, 0.16, 0.17)), b.inputs["Base Color"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    _bump(nt, b, sc, 0.25, -0.00005)
    return _remember(name, m)


def worn_edge(name, rgb=(0.060, 0.066, 0.080)):
    """The phone's frame: dark anodised metal, the paint rubbed through to bright metal in dots and dashes."""
    m, nt, b = _new(name)
    o = _obj(nt)
    chips = _maprange(nt, _noise(nt, o, 260.0, 3.0, 0.7), 0.60, 0.66, 0.0, 1.0)
    where = _maprange(nt, _noise(nt, o, 34.0, 2.0, 0.5), 0.46, 0.62, 0.0, 1.0)
    bare = _math(nt, "MULTIPLY", chips, where)
    _link(nt, _mix(nt, bare, rgb, (0.46, 0.46, 0.47)), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.9
    _link(nt, _maprange(nt, _noise(nt, o, 420.0, 3.0, 0.6), 0.3, 0.7, 0.30, 0.48), b.inputs["Roughness"])
    return _remember(name, m)


def _slab(name, size, corner, m, parent, z=0.0, edge=0.0):
    ob = st.box(name, size, (0, 0, z), m, parent=parent)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    ed = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).z) > size[2] * 0.5]
    bmesh.ops.bevel(bm, geom=ed, offset=corner, segments=10, profile=0.5, affect="EDGES")
    bm.to_mesh(ob.data)
    bm.free()
    for md in list(ob.modifiers):
        ob.modifiers.remove(md)
    for p in ob.data.polygons:
        p.use_smooth = True
    if edge:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method, bv.angle_limit = edge, 4, "ANGLE", math.radians(50)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    return ob


def phone():
    """Local: long side along Y (top at +Y, at the ear), the back toward -Z, the near edge (the thumb's) at +X."""
    w, ln, t = PHONE
    worn_glass("e_glass")
    worn_edge("e_edge")
    h = st.holder("e_phone")
    _slab("e_phone_body", (w, ln, t), 0.0095, M["e_edge"], h, edge=0.0021)
    _slab("e_phone_back", (w - 0.0042, ln - 0.0042, 0.0006), 0.0078, M["e_glass"], h, z=-t / 2 - 0.0001, edge=0.00025)
    _slab("e_phone_face", (w - 0.0042, ln - 0.0042, 0.0006), 0.0078, M["e_glass"], h, z=t / 2 + 0.0001, edge=0.00025)
    x, y = w / 2 - 0.0125, ln / 2 - 0.0125
    st.cyl("e_phone_ring", 0.0058, 0.0013, (x, y, -t / 2 - 0.0006), M["e_edge"], verts=48, bevel=0.0004, parent=h)
    st.cyl("e_phone_lens", 0.0045, 0.0014, (x, y, -t / 2 - 0.0008), M["e_glass"], verts=48, parent=h)
    st.cyl("e_phone_spot", 0.0019, 0.0009, (x - 0.0105, y, -t / 2 - 0.0002), M["trim"], verts=24, parent=h)
    for i, (yy, ll) in enumerate(((0.030, 0.0095), (0.017, 0.0095))):
        st.box(f"e_phone_key{i}", (0.0012, ll, 0.0026), (w / 2 + 0.0003, yy, 0.0), M["e_edge"], bevel=0.0005, parent=h)
    return h


# ---------------------------------------------------------------- skin at this distance
def close_skin(src):
    """A copy of the figure's skin for this one picture: light gets a little way into it (warm at a finger's edge), pores and fine
    creases, redder over the knuckles and at the fingertips."""
    m = src.copy()
    m.name = "e_skin"
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    o = _obj(nt)
    b.inputs["Subsurface Weight"].default_value = 0.22
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.28, 0.14)
    b.inputs["Subsurface Scale"].default_value = 0.0055
    b.inputs["Specular IOR Level"].default_value = 0.42
    nrm = b.inputs["Normal"].links[0].from_socket
    pores = _noise(nt, o, 1150.0, 2.0, 0.55)
    lines = _noise(nt, o, 520.0, 3.0, 0.6, mapping=(1.0, 1.0, 0.30))
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.30, 0.00035
    _link(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", pores, 0.5), _math(nt, "MULTIPLY", lines, 0.8)), bp.inputs["Height"])
    _link(nt, nrm, bp.inputs["Normal"])
    _link(nt, bp.outputs["Normal"], b.inputs["Normal"])
    col = b.inputs["Base Color"].links[0].from_socket
    blotch = _maprange(nt, _noise(nt, o, 55.0, 3.0, 0.6), 0.38, 0.66, 0.0, 0.30)
    _link(nt, _mix(nt, blotch, col, (1.0, 0.72, 0.66), "MULTIPLY"), b.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- the hair under the phone
def _world(ob, co):
    A = np.array(ob.matrix_world)
    return co @ A[:3, :3].T + A[:3, 3]


def press_hair(root, body, coat, hair, slab):
    """The hair lies between phone and head, not round them: where phone, hand or cuff cover it (seen from her right) it is squeezed
    toward the head, all strands in their order, and swells back to its full depth over three centimetres round the hand."""
    Ri = root.matrix_world.inverted()

    def mine(ob, co):
        return _world(ob, co) @ np.array(Ri)[:3, :3].T + np.array(Ri)[:3, 3]
    hide = [m for m in body.modifiers if m.type == "MASK"]
    for m in hide:
        m.show_viewport = False
    bpy.context.view_layer.update()
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    B = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", B)
    B = mine(body, B.reshape(-1, 3))
    ev.to_mesh_clear()
    for m in hide:
        m.show_viewport = True
    names = {g.index: g.name for g in body.vertex_groups}
    keys = ("hand_r", "thumb_", "index_", "middle_", "ring_", "pinky_", "wrist_")
    is_hand = {i for i, n in names.items() if n.endswith("_r") and n.startswith(keys) and "toe" not in n}
    is_arm = {i for i, n in names.items() if n.endswith("_r") and n.startswith("lowerarm")}
    hand = np.array([sum(g.weight for g in v.groups if g.group in is_hand) > 0.5 for v in body.data.vertices])
    arm = np.array([sum(g.weight for g in v.groups if g.group in is_arm) > 0.4 for v in body.data.vertices])
    rig = body.parent
    wrist, elbow = (Ri @ rig.matrix_world @ rig.pose.bones[n].head for n in ("hand_r", "lowerarm_r"))
    C = np.empty(len(coat.data.vertices) * 3, np.float32)
    coat.data.vertices.foreach_get("co", C)
    C = mine(coat, C.reshape(-1, 3))
    ax = np.array((elbow - wrist).normalized())
    t = (C - np.array(wrist)) @ ax
    off = np.linalg.norm(C - np.array(wrist) - t[:, None] * ax, axis=1)
    C = C[(off < 0.052) & (t > -0.05) & (t < 0.13)]
    w, ln, th = PHONE
    g = np.stack(np.meshgrid(np.linspace(-w / 2, w / 2, 40), np.linspace(-ln / 2, ln / 2, 80), [th / 2]), -1).reshape(-1, 3)
    solid = np.vstack([B[hand], C, mine(slab, g)])
    head = B[~hand & ~arm & (B[:, 0] < -0.02) & (B[:, 2] > 1.36)]
    y0, z0, s = -0.20, 1.34, 0.002
    ny, nz = 200, 200

    def cell(P):
        i, j = ((P[:, 1] - y0) / s).astype(int), ((P[:, 2] - z0) / s).astype(int)
        ok = (i >= 0) & (i < ny) & (j >= 0) & (j < nz)
        return i, j, ok

    def spread(G, n, f):
        for _ in range(n):
            P = np.pad(G, 1, mode="edge")
            G = f.reduce([P[a:a + ny, c:c + nz] for a in range(3) for c in range(3)])
        return G
    inner = np.full((ny, nz), -9.0)
    i, j, ok = cell(solid)
    np.maximum.at(inner, (i[ok], j[ok]), solid[ok, 0])
    inner = spread(inner, 2, np.maximum)
    skin = np.full((ny, nz), 9.0)
    i, j, ok = cell(head)
    np.minimum.at(skin, (i[ok], j[ok]), head[ok, 0])
    skin = spread(skin, 5, np.minimum)
    skin = np.where(skin > 0, -0.060, np.minimum(skin, -0.060))
    on = np.argwhere(inner > -5)
    kd = kdtree.KDTree(len(on))
    for k, (a, c) in enumerate(on):
        kd.insert((a, c, 0.0), k)
    kd.balance()
    dist, near = np.zeros((ny, nz)), np.zeros((ny, nz))
    for a in range(ny):
        for c in range(nz):
            _, k, d = kd.find((a, c, 0.0))
            dist[a, c], near[a, c] = d * s, inner[tuple(on[k])]
    n = len(hair.data.points)
    H = np.empty(n * 3, np.float32)
    hair.data.points.foreach_get("position", H)
    L = H.reshape(-1, 3).copy()
    P = mine(hair, L).astype(np.float64)
    i, j, ok = cell(P)
    side = ok & (P[:, 0] < -0.03)
    outer = np.full((ny, nz), 0.0)
    np.minimum.at(outer, (i[side], j[side]), P[side, 0])
    outer = spread(outer, 3, np.minimum)
    i, j = i[side], j[side]
    d = dist[i, j]
    f = np.clip((0.034 - d) / 0.028, 0.0, 1.0)
    f = f * f * (3 - 2 * f)
    lay = near[i, j] + 0.0018                                        # the first strand lies on the phone's or the hand's inner side
    base = np.maximum(skin[i, j], lay + 0.007)
    x = P[side, 0]
    k = np.clip((lay - base) / np.minimum(outer[i, j] - base, -1e-4), 0.03, 1.0)
    new = np.where(x < base, base + (x - base) * k, x)
    Q = P.copy()
    Q[side, 0] = x + f * (new - x)
    W = np.array(root.matrix_world)
    A = np.array(hair.matrix_world.inverted())
    Q = Q @ W[:3, :3].T + W[:3, 3]
    Q = Q @ A[:3, :3].T + A[:3, 3]
    out = L.copy()
    out[side] = Q[side]
    print(f"GAMERROOM ear: hair pressed under the phone, {int((f > 0.01).sum())} of {n} points", flush=True)
    return H.copy(), out.astype(np.float32).ravel()


# ---------------------------------------------------------------- build and switch
def build(objects):
    """Once per build, after the hall and the standing parent are there."""
    _S.clear()
    if not objects:
        return
    ob = bpy.data.objects
    _S.update(rig=ob["parent_rig"], body=ob["parent_Fitted_body"], hair=ob["parent_hair"], coat=ob["parent_cardigan"], root=ob["parent"],
              props=[o for o in objects if o.get("cast_prop") and "phone" in o.name], on=False)
    _S["bones"] = {n: _S["rig"].pose.bones[n].matrix_basis.copy() for n in HAND}
    _S["stand"] = _S["root"].matrix_world.copy()
    with st.zone("ear"):
        _S["phone"] = phone()
        frame()
    _S["skin"] = _S["body"].material_slots[0].material
    _S["close"] = close_skin(_S["skin"])


def frame():
    """The door frame we look past: near the lens, dark and soft at the right edge."""
    st.box("e_frame", (0.09, 0.12, 2.2), (-0.262, -0.70, 1.1), M["door"], bevel=0.004)


def apply(on):
    """Give the standing parent this camera's grip, place and hair, or put everything back."""
    if not _S or _S["on"] == on:
        return
    rig, root, hair = _S["rig"], _S["root"], _S["hair"]
    for n, old in _S["bones"].items():
        q, shift = HAND[n]
        rig.pose.bones[n].matrix_basis = Matrix.LocRotScale(Vector(shift or (0, 0, 0)), Quaternion(q).normalized(), (1, 1, 1)) if on else old
    root.matrix_world = Matrix.Translation((*AT, _S["stand"].translation.z)) @ Matrix.Rotation(math.radians(TURN), 4, "Z") if on else _S["stand"]
    bpy.context.view_layer.update()
    _S["phone"].matrix_world = rig.matrix_world @ rig.pose.bones["hand_r"].matrix @ Matrix.LocRotScale(Vector(IN_HAND[0]), Quaternion(IN_HAND[1]).normalized(), (1, 1, 1))
    bpy.context.view_layer.update()
    if on and "flat" not in _S:
        _S["full"], _S["flat"] = press_hair(root, _S["body"], _S["coat"], hair, _S["phone"])
    if "flat" in _S:
        hair.data.points.foreach_set("position", _S["flat" if on else "full"])
        hair.data.update_tag()
    for o in _S["props"]:
        o.hide_render = o.hide_render or on
    _S["body"].material_slots[0].material = _S["close" if on else "skin"]
    piv = bpy.data.objects.get("h_enddoor_hinge")
    if piv is not None:
        _S.setdefault("door", piv.rotation_euler.z)
        piv.rotation_euler.z = math.radians(DOOR) if on else _S["door"]
    _S["on"] = on
    bpy.context.view_layer.update()


def grip():
    """The middle of the hand on the phone, in the world: what the camera holds."""
    return _S["phone"].matrix_world @ Vector((-0.012, 0.004, -0.012))


def lights():
    """The hall lamp beside her (low, from the right), the window ahead (blue, from beyond), a breath of night from behind."""
    if not _S:
        return
    h = Vector((-0.10, -1.30, 1.55))
    st.area("e_key", (-0.66, -1.20, 1.32), (0.17, 0.20), 1.0, st.GOLD, 180, aim=h)
    st.area("e_win", (-0.62, -3.22, 1.62), (0.50, 0.95), 1.0, st.NIGHT, 180, aim=h)
    st.area("e_shade", (0.40, -0.10, 2.25), (0.5, 0.9), 1.0, st.NIGHT, 180, aim=h)
    st.point("e_lamp", (st.HAL["x0"] + 0.135, -1.34, 1.145), 1.0, st.GOLD, 0.05)
    folk = [o for o in _S["root"].children_recursive if o.type in ("MESH", "CURVES")]
    st.link_light("e_key", folk + [o for o in st.ZONES["ear"] if o.name.startswith("e_phone")])
    st.no_shadow_from("e_lamp", [bpy.data.objects["h_lamp_shade"]])
