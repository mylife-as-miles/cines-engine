"""Geometry for the game table: the round table, the turned pawns, the plain block, the pendant lamp, the blank
cards, and the shadow-only "ghost" that gives the hidden-role pawn its wrong-way shadow.

All sizes in metres, table top at TOP. Pawns are lathe-turned from one profile (a flared base, a tapered body, a
small collar and a sphere head, 5 cm tall at scale 1).
"""
import math

import bpy  # noqa: F401  (first)
import bmesh
from mathutils import Matrix, Vector

TOP = 0.74           # table top height
R_TABLE = 0.46       # table radius (0.92 m across: its rim sits at the end of the lamp's falloff)
T_TOP = 0.034        # top thickness

# the pawn profile (radius, z) in metres, bottom to the start of the head sphere
HEAD_C, HEAD_R = 0.0418, 0.0080
PROFILE = [
    (0.0, 0.0), (0.0104, 0.0), (0.0113, 0.0003), (0.0118, 0.0010), (0.0120, 0.0020), (0.0119, 0.0029),
    (0.0115, 0.0037), (0.0108, 0.0043), (0.0099, 0.0047), (0.0093, 0.0053), (0.0090, 0.0064), (0.0084, 0.0095),
    (0.0076, 0.0135), (0.0067, 0.0180), (0.0058, 0.0225), (0.0050, 0.0270), (0.0047, 0.0290), (0.0049, 0.0300),
    (0.0055, 0.0306), (0.0060, 0.0313), (0.0061, 0.0320), (0.0059, 0.0327), (0.0053, 0.0332), (0.0043, 0.0336),
    (0.0036, 0.0340),
]


def _profile():
    pts = list(PROFILE)
    z0 = 0.03456
    phi0 = math.asin((z0 - HEAD_C) / HEAD_R)
    for i in range(0, 15):
        phi = phi0 + (math.pi / 2 - phi0) * i / 14
        pts.append((HEAD_R * math.cos(phi), HEAD_C + HEAD_R * math.sin(phi)))
    pts[-1] = (0.0, HEAD_C + HEAD_R)
    return pts


def lathe(name, pts, m, segs=48, sharp_deg=50.0):
    """Spin a (radius, z) profile about Z into a closed smooth solid; edges sharper than sharp_deg stay sharp."""
    bm = bmesh.new()
    verts = [bm.verts.new((r, 0.0, z)) for r, z in pts]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
    bmesh.ops.spin(bm, geom=verts + edges, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=segs,
                   use_merge=True, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if e.is_manifold and len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) < math.radians(sharp_deg)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(m)
    return ob


def pawn(name, loc, m, scale=1.0, turn_deg=0.0, lean_deg=0.0, lean_to=None):
    """A turned pawn standing at loc (x, y). With lean_deg it tips toward the point lean_to (x, y), rocked onto
    the rounded rim of its base: the lowest point of the tilted solid is set on the table, so it never floats or
    sinks."""
    pts = [(r * scale, z * scale) for r, z in _profile()]
    ob = lathe(name, pts, m)
    rot = Matrix.Rotation(math.radians(turn_deg), 3, "Z")
    if lean_deg and lean_to is not None:
        d = Vector((lean_to[0] - loc[0], lean_to[1] - loc[1], 0.0)).normalized()
        axis = Vector((0.0, 0.0, 1.0)).cross(d)
        rot = Matrix.Rotation(math.radians(lean_deg), 3, axis) @ rot
    zmin = min((rot @ v.co).z for v in ob.data.vertices)
    ob.rotation_euler = rot.to_euler()
    ob.location = (loc[0], loc[1], TOP - 0.00015 - zmin)
    ob["height"] = (HEAD_C + HEAD_R) * scale
    ob["base_r"] = 0.0120 * scale
    ob["head_c"] = HEAD_C * scale
    return ob


def block(name, loc, m, size=(0.034, 0.034, 0.064), turn_deg=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 0.5 * size[2])) @ Matrix.Diagonal((*size, 1)))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (loc[0], loc[1], TOP - 0.00015)
    ob.rotation_euler = (0.0, 0.0, math.radians(turn_deg))
    ob.data.materials.append(m)
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = 0.0022, 4
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    for p in me.polygons:
        p.use_smooth = True
    ob["height"] = size[2]
    ob["base_r"] = 0.5 * size[0]
    return ob


def _disc(bm, r, z, segs):
    return bmesh.ops.create_circle(bm, cap_ends=True, segments=segs, radius=r,
                                   matrix=Matrix.Translation((0, 0, z)))


def table(wood, leg, floor):
    """A round top with a softly rounded edge on a dark apron ring, one turned pedestal and a cross foot; a dark
    floor far below in the void."""
    segs = 160
    me = bpy.data.meshes.new("table_top")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=R_TABLE, radius2=R_TABLE, depth=T_TOP)
    bm.to_mesh(me)
    bm.free()
    top = bpy.data.objects.new("table_top", me)
    bpy.context.scene.collection.objects.link(top)
    top.location = (0.0, 0.0, TOP - T_TOP / 2)
    top.data.materials.append(wood)
    bv = top.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = 0.004, 4, "ANGLE"
    bv.angle_limit = math.radians(40)
    bv.profile = 0.5
    top.modifiers.new("wn", "WEIGHTED_NORMAL")
    for p in me.polygons:
        p.use_smooth = True
    parts = [top]
    apron = lathe("table_apron", [(0.0, 0.0), (0.46, 0.0), (0.465, 0.004), (0.465, 0.066), (0.46, 0.07), (0.0, 0.07)],
                  leg, segs=96, sharp_deg=35)
    apron.location = (0.0, 0.0, TOP - T_TOP - 0.07)
    col = lathe("table_pedestal", [(0.0, 0.0), (0.085, 0.0), (0.085, 0.02), (0.06, 0.05), (0.052, 0.2), (0.05, 0.45),
                                   (0.058, 0.52), (0.07, 0.56), (0.07, 0.6), (0.0, 0.6)], leg, segs=48, sharp_deg=35)
    col.location = (0.0, 0.0, 0.03)
    parts += [apron, col]
    for i in range(4):
        a = math.radians(45 + 90 * i)
        ft = bpy.data.objects.new(f"table_foot_{i}", bpy.data.meshes.new(f"table_foot_{i}"))
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((0.36, 0.07, 0.05, 1)))
        bm.to_mesh(ft.data)
        bm.free()
        bpy.context.scene.collection.objects.link(ft)
        ft.location = (0.18 * math.cos(a), 0.18 * math.sin(a), 0.025)
        ft.rotation_euler = (0, 0, a)
        ft.data.materials.append(leg)
        ft.modifiers.new("bevel", "BEVEL").width = 0.006
        parts.append(ft)
    fl = bpy.data.objects.new("floor", bpy.data.meshes.new("floor"))
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=4.0)
    bm.to_mesh(fl.data)
    bm.free()
    bpy.context.scene.collection.objects.link(fl)
    fl.data.materials.append(floor)
    parts.append(fl)
    return top, parts


def lamp(bulb_z, outer_m, inner_m, socket_m, cord_m, bulb_m, mouth_r=0.074, depth=0.10, bulb_above_mouth=-0.004):
    """An industrial pendant over the table centre: a spun steel cone shade (dark paint outside, pale enamel inside,
    a rolled lip), a socket cap, a frosted globe bulb hanging just below the mouth (so it is seen glowing from a
    camera level with the shade), a fabric cord rising out of the dark. Returns (meshes, bulb location)."""
    mouth_z = bulb_z - bulb_above_mouth
    top_z = mouth_z + depth
    top_r = 0.021
    # outer skin: from the top collar out and down to the lip, slightly domed
    outer = []
    for i in range(13):
        t = i / 12
        r = top_r + (mouth_r - top_r) * (t ** 0.85)
        z = top_z - depth * (t ** 1.15)
        outer.append((r, z))
    lip = [(mouth_r + 0.0018 * math.sin(math.pi * k / 6), mouth_z - 0.0018 * (1 - math.cos(math.pi * k / 6)))
           for k in range(1, 7)]
    prof = [(0.0, top_z + 0.0002)] + outer + lip
    inner = [(r - 0.0014, z + 0.0006) for r, z in outer[1:]][::-1]
    shade_out = lathe("lamp_shade_outer", prof + [(mouth_r - 0.0014, mouth_z + 0.0006)], outer_m, segs=96, sharp_deg=70)
    # the inner skin as its own object (pale enamel), so a light can be linked to it alone
    ins = [(mouth_r - 0.0016, mouth_z + 0.0004)] + [(r - 0.0002, z) for r, z in inner[1:]] + [(0.0, top_z - 0.0012)]
    shade_in = lathe("lamp_shade_inner", ins, inner_m, segs=96, sharp_deg=70)
    for ob in (shade_out, shade_in):
        ob.location = (0.0, 0.0, 0.0)
    socket = lathe("lamp_socket", [(0.0, 0.0), (0.017, 0.0), (0.0175, 0.002), (0.0175, 0.036), (0.014, 0.042),
                                   (0.006, 0.046), (0.0, 0.046)], socket_m, segs=40, sharp_deg=40)
    socket.location = (0.0, 0.0, top_z - 0.004)
    neck_h = top_z - (bulb_z + 0.011) - 0.001
    neck = lathe("lamp_bulb_neck", [(0.0, 0.0), (0.0105, 0.0), (0.0108, 0.004), (0.0108, neck_h - 0.004),
                                    (0.0095, neck_h), (0.0, neck_h)], socket_m, segs=32)
    neck.location = (0.0, 0.0, bulb_z + 0.011)
    cord = lathe("lamp_cord", [(0.0, 0.0), (0.0034, 0.0), (0.0034, 2.2), (0.0, 2.2)], cord_m, segs=16)
    cord.location = (0.0, 0.0, top_z + 0.04)
    me = bpy.data.meshes.new("lamp_bulb")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.0145)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    bulb = bpy.data.objects.new("lamp_bulb", me)
    bpy.context.scene.collection.objects.link(bulb)
    bulb.location = (0.0, 0.0, bulb_z)
    bulb.data.materials.append(bulb_m)
    bulb.visible_shadow = False        # the lamp's lights sit inside the globe: it must not shadow them
    # seen by the camera only: as a tiny unsampled emitter it would only add fireflies to diffuse and glossy bounces
    # (the spots carry the lamp's light and its highlights)
    bulb.visible_diffuse = False
    bulb.visible_glossy = False
    bulb.visible_volume_scatter = False
    return [shade_out, shade_in, socket, neck, cord, bulb], (0.0, 0.0, bulb_z), mouth_z, top_z


def card(name, loc, turn_deg, m, thick=0.0004, size=(0.057, 0.089)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, thick / 2)) @ Matrix.Diagonal((*size, thick, 1)))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (loc[0], loc[1], loc[2] if len(loc) > 2 else TOP)
    ob.rotation_euler = (0, 0, math.radians(turn_deg))
    ob.data.materials.append(m)
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = min(0.0015, thick * 0.45), 2
    return ob


def cards(m, at, turn_deg):
    """A squared deck of plain face-down cards and two dealt face down beside it: hidden information, nothing
    printed on any of them."""
    obs = [card("cards_deck", (at[0], at[1], TOP), turn_deg, m, thick=0.0145)]
    obs[0].modifiers["bevel"].width = 0.0016
    obs[0].modifiers["bevel"].segments = 3
    a = math.radians(turn_deg)
    fwd = Vector((-math.sin(a), math.cos(a)))
    side = Vector((math.cos(a), math.sin(a)))
    for i, (ds, df, dt) in enumerate(((0.072, 0.012, 9.0), (0.128, -0.006, -5.0))):
        p = Vector((at[0], at[1])) + side * ds + fwd * df
        obs.append(card(f"cards_dealt_{i}", (p.x, p.y, TOP + 0.00005), turn_deg + dt, m))
    return obs


def ghost(odd, lamp_pos, mirror_pos):
    """The hidden role's shadow: a copy of the odd pawn's surface, remapped so that, seen from the lamp, it covers
    exactly where the pawn's shadow would fall if the light came from mirror_pos (the lamp reflected through the
    pawn's axis). Each point keeps its own height, so the penumbra widens along the shadow as a real one does. It
    is seen only by shadow rays, and only the lamp's table light is blocked by it (light linking in the stage)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = odd.evaluated_get(dg)
    mw = ev.matrix_world
    P, Q = Vector(lamp_pos), Vector(mirror_pos)
    H = P.z - TOP
    me = ev.to_mesh().copy()
    for v in me.vertices:
        w = mw @ v.co
        zr = max(w.z - TOP, 0.0)
        t = (Q.z - TOP) / max(Q.z - w.z, 1e-6)
        s = Q + (w - Q) * t
        s.z = TOP + 0.00002
        o = s + (P - s) * (zr / H)
        v.co = o
    ev.to_mesh_clear()
    me.name = "hidden_role_shadow"
    ob = bpy.data.objects.new("hidden_role_shadow", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_camera = False
    ob.visible_diffuse = False
    ob.visible_glossy = False
    ob.visible_transmission = False
    ob.visible_volume_scatter = False
    ob.visible_shadow = True
    return ob
