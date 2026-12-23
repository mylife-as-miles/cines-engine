"""Stage: the evidence table (chapters 01, 02, 03, 04, 08, 09 and 10: the public records, the FBI's and the Justice
Department's releases and the court steps).

The channel's record desk, brought over from the last film (prize-that-became-a-prison/scenes/stages/
evidence_table.py) with every one of that film's props taken off it. IN COLOUR since 22 Dec 2026: an oiled walnut table, a
pale-gold desk lamp, the blue evening of a window off to the right in every shade, cream A4 pages, a blue-green
folder, a red lacquer pen with brass trims; for the page camera a green blotter in oxblood leather and a brass lamp with
a green glass shade at the frame's top-left corner (evidence_table_desk.py). Nothing on this table wears the signal's
orange. Every paper face is blank: the typeset text of a public record is composited onto `page_main` later, with a
pale mark drawn under a phrase as the narrator says it. No people.

    <bpy python> -I scenes/shoot.py -- evidence_table <cam> out.png --nocast

Cameras (each a beat of the shot plan):

    page        a single blank page close and nearly square-on under the lamp, room for a typeset record; the light
                falls off across it from the lamp's side; a pen at its right. Returns page_main's corners.
    page_foot   the lower part of the same page and the table's front edge falling to the dark: the record's last
                lines and the edge of the desk, a pencil lying soft in the foreground. Returns page_main's corners.
    overhead    straight down on the desk: the lamp's head reaching in from the top-left corner, page_main in its
                pool, the pen and a pencil, a paper-clipped page beside the record, a closed grey folder (its worn spine
                to the pool) with a handled page fanned over it, a clipped stack at the far edge, a mug in the dark
                at the right, the front edge and the dark floor along
                the bottom (where the legal steps rise). Returns the corners of all three pages.

A final_<cam>.png or color_<cam>.png also writes (the same names, at the delivered size) final_<cam>.corners.json (top-left pixel origin; corner order top_left, top_right,
bottom_right, bottom_left of each sheet as the record reads, i.e. the sheet's own +y is the top of the record) and,
for page and page_foot, final_<cam>.mask.png (an antialiased matte of page_main alone). No environment dials.

Materials: evidence_table_mats.py; paper and small things: evidence_table_paper.py (both cut down from the last
film's helpers). Before every render the stage hides what that camera does not show and sets the lamp (its mark and
level), the haze and the bounce for it, by wrapping setkit.render for this process only (as the last film's stage
does). Dressing is per camera: "layout" (the overhead's desk), "pagecam" (a stack whose corner enters the page
camera's top right), "foot" (page_foot's foreground pencil).

Fix round 1 (critique of 20 Dec): sheets are single surfaces resting on the wood (no modelled edge, which rendered as
a dark band), with a resting cockle, an old tri-fold and a coarser tooth on the record; the lamp sits further back
with a softer, wider cone so the page falls off from its top-left; the wood's figure is stretched along the boards,
each board its own tone, with micro pores and scratches and no streaks; the desk is dressed (stack and binder clip,
pencil, folder, mug) and the overhead re-framed with the lamp's head entering from the corner.
"""
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402

import props  # noqa: E402
import setkit as sk  # noqa: E402
import evidence_table_mats as mt  # noqa: E402
import evidence_table_paper as pp  # noqa: E402
import evidence_table_desk as dk  # noqa: E402

TOP = pp.TOP                       # table top height
TL, TW, TT = 2.2, 1.05, 0.045      # table length (x), depth (y), top thickness
EXPOSURE = -1.4
LAMP_RGB = (1.0, 0.83, 0.60)       # the lamp: pale gold (never the signal's orange)
NIGHT_RGB = (0.27, 0.47, 1.0)      # the blue evening the room stands in: every shade, and the window off to the right
WOOD_RGB = (1.0, 0.72, 0.48)       # the lamp's light coming back off the wood and the wall behind it

# The desk lamp (desk-lamp.glb at 0.55 m, turn 0, base centred on the origin): its shade looks along +Y and down. A
# ray probe of the shade's cavity puts the bulb about here and the reflector's axis 47 degrees below horizontal
# (measured on the last film).
BULB = Vector((0.0, 0.072, 0.408))
AXIS = Vector((0.0, 0.68, -0.73)).normalized()
# the lamp's mark: base (x, y) on the table and turn (degrees; the light falls along (-sin t, cos t)). Behind and to
# the left of the page, on the line of its diagonal: the axis lands near the record's top-left corner and the light
# falls off along the page to its bottom-right corner (about 0.3 of the top-left, linear), the pool's sides soft.
LAMP = (-0.33, 0.25, -145.0)
SPOT = (60.0, 0.85)                # the reflector's cone (full angle, blend): a pool whose edge grades over ~15 cm

# page_main: the record. Flat on bare wood (it bridges the board joints rather than following them), so a corner pin
# of the typeset page is exact. Centre (x, y), turn in degrees.
PAGE = (0.03, -0.27, -4.0)
A4 = (0.210, 0.297)


def _orbit(aim, dist, elev_deg, yaw_deg):
    """A camera position `dist` from `aim`, `elev_deg` above the table, swung `yaw_deg` from straight in front (-y)
    toward +x."""
    e, y = math.radians(elev_deg), math.radians(yaw_deg)
    return tuple(round(a + dist * d, 4) for a, d in zip(aim, (math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e),
                                                             math.sin(e))))


_PAGE_AIM = (0.038, -0.279, TOP)
_FOOT_AIM = (0.035, -0.432, TOP - 0.004)
_FOOT_LOOK = (0.035, -0.432, TOP + 0.024)     # aimed ~3 degrees higher than the orbit's centre
CAMERAS = {
    # the record close: 72 degrees down, swung 3 degrees left, filling ~75% of the height; the lamp's light falling off
    # from its upper left; the pen in the right third.
    # DO NOT MOVE: this is the camera that made final_page.corners.json and final_page.mask.png, which place the typeset
    # record in the film. (On 21 Dec it had been swung to aim x 0.062, yaw +1.5 without re-rendering those, so the code
    # and the film's corners no longer agreed; put back on 22 Dec.)
    "page": dict(loc=_orbit(_PAGE_AIM, 0.94, 72.0, -3.0), aim=_PAGE_AIM, lens=50, focus="fx_page", fstop=7.1,
                 hide=("layout", "foot"), haze=0.0, cone=False, level=1.70, hide_lamp=True, exposure=-1.4,
                 bounce=9.0, table_return=5.0, window=9.0),
    # two photographs the FBI published, as prints on the bare blotter, a little closer, the same lamp and light as "page".
    # The files stay outside Git (archive/media/photos/); the pictures themselves are never changed
    "photos": dict(loc=_orbit((0.036, -0.2645, TOP), 0.372, 72.0, 3.0), aim=(0.036, -0.2645, TOP), lens=50, focus="fx_photos", fstop=8.0,
                   hide=("layout", "foot", "record", "pen"), haze=0.0, cone=False, level=1.70, hide_lamp=True, exposure=-1.4,
                   bounce=9.0, table_return=5.0, window=9.0),
    # the foot of the page and the desk's front edge: low from the front right, the last lines of the page across
    # the middle, the worn front edge low in the lower-left (front face and dark under it at most the bottom 15%),
    # a pencil soft in the foreground
    "page_foot": dict(loc=_orbit(_FOOT_AIM, 0.56, 36.0, 8.0), aim=_FOOT_LOOK, lens=60, focus="fx_page_foot",
                      fstop=11.0, hide=("layout", "pen", "pagecam", "desk"), haze=0.0, cone=False, level=1.6, exposure=-1.2,
                      lamp=(-0.42, 0.02, -130.0), spot=(66.0, 0.82)),
    # straight down, long lens, high: a flat graphic plan of the desk, the lamp's head entering from the top-left
    # corner (its base out of frame), its glow in the air under the shade
    "overhead": dict(loc=(0.16, -0.28, TOP + 2.6), aim=(0.16, -0.2795, TOP), lens=75, focus="fx_page", fstop=8.0,
                     hide=("pagecam", "foot", "desk"), haze=0.006, cone=True, cone_density=0.09, lamp=(-0.43, 0.07, -126.7),
                     spot=(64.0, 0.82), level=1.7, rim=6.0, arris=1.0, dressing=3.0, exposure=-1.35),
}

M = {}
G = {}                 # group name -> objects
_STATE = {}


def group(name, obs):
    G.setdefault(name, []).extend([o for o in (obs if isinstance(obs, (list, tuple)) else [obs]) if o is not None])
    return obs


def materials():
    if M:
        return M
    M.update(
        # the same worn boards as the last film, oiled walnut
        # the figure stretched along the boards (long arches, not short ellipses) at half the ring contrast, each
        # board its own tone, a slow roughness drift, micro pores and scratches for grazing views, no streaks
        wood=mt.worn_wood("table wood", TW / 4, -TW / 2, light=(0.240, 0.112, 0.048), dark=(0.066, 0.025, 0.010),
                          rough=0.52, rings=((0.585, -0.33, 0.041), (-0.62, 0.30, 0.04)), front_y=-TW / 2,
                          scratches=0.35, streaks=0.0, ring_contrast=0.45, pore_contrast=0.2, stretch=2.2,
                          board_tint=0.14, rough_drift=0.11, fine=0.02, ring_freq=150.0, pore_len=110.0,
                          ring_wobble=0.02),
        leg=mt.worn_wood("table leg wood", 0.08, -0.04, light=(0.15, 0.068, 0.029), dark=(0.046, 0.018, 0.008),
                         rough=0.55),
        floor=mt.worn_wood("floorboards", 0.14, -4.0, light=(0.115, 0.055, 0.026), dark=(0.040, 0.018, 0.009),
                           rough=0.7, scratches=0.4, ring_contrast=0.3, stretch=2.2, pore_len=110.0, board_tint=0.08,
                           ring_wobble=0.012),
        wall=mt.plaster("wall plaster", (0.040, 0.105, 0.115)),
        # the record: matt bond, barely warm, no smudges (the typeset text sits on it): a coarser tooth, a slow
        # +-4 % drift (albedo 0.76-0.82) and an old tri-fold (ridge at +h/6, valley at -h/6)
        record=mt.paper("record paper", (0.87, 0.80, 0.66), 0.88, fibre=0.045, smudge=0.0, translucency=0.10,
                        tooth=0.022, drift=0.04, creases=((A4[1] / 6, 1), (-A4[1] / 6, -1))),
        # the other pages: a little greyer, handled, the edges toned
        paper=mt.paper("handled paper", (0.78, 0.70, 0.54), 0.87, 0.05, 0.035, translucency=0.12,
                       edge_tone=A4, tooth=0.02, drift=0.04),
        stack=mt.paper("stack paper", (0.80, 0.72, 0.56), 0.87, 0.05, 0.02, translucency=0.10, edge_tone=A4,
                       tooth=0.02, drift=0.035),
        # blue-green pressboard, the fold and the edges rubbed paler
        board=mt.board("folder board", (0.055, 0.150, 0.170), 0.86, size=(0.24, 0.315), spine="x-"),
        box=mt.board("box board", (0.22, 0.13, 0.06), 0.82),
        pen=mt.plastic("pen lacquer", (0.190, 0.010, 0.016), 0.24, 0.5, 0.10),
        chrome=mt.brass("pen brass", rough=0.2),
        clip=mt.satin_metal("clip wire", (0.6, 0.61, 0.62), 0.24),
        binder=mt.plastic("binder clip enamel", (0.008, 0.008, 0.009), 0.3, 0.5, 0.08),
        pencil=mt.plastic("pencil lacquer", (0.62, 0.42, 0.035), 0.38, 0.5, 0.06),
        pencil_wood=mt.matte("pencil wood", (0.50, 0.33, 0.18), 0.75),
        graphite=mt.satin_metal("pencil lead", (0.07, 0.07, 0.075), 0.42),
        glaze=mt.plastic("mug glaze", (0.050, 0.110, 0.300), 0.6, 0.5, 0.04),
        clay=mt.matte("mug foot clay", (0.40, 0.22, 0.13), 0.9),
        enamel=mt.plastic("lamp reflector enamel", (0.76, 0.70, 0.56), 0.36, 0.5, 0.05),
        bulb=mt.glow("lamp bulb", LAMP_RGB, 12.0),
    )
    return M


# ---------------------------------------------------------------- the room and the table

def mesh_obj(name, bm, m, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(m)
    return ob


def bevelled(ob, width, segs=3, angle=40):
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = width, segs, "ANGLE"
    bv.angle_limit = math.radians(angle)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    return ob


def add_box(bm, size, loc):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((*size, 1)))


def table():
    """A heavy old table: four boards along X with hairline joints and rounded arrises, an apron, square legs."""
    m = materials()
    bm = bmesh.new()
    gap = 0.0012
    pw = TW / 4
    for i in range(4):
        y = -TW / 2 + pw * (i + 0.5)
        joint = (-0.48, 0.54, -0.60, 0.69)[i]
        for x0, x1 in ((-TL / 2, joint - gap / 2), (joint + gap / 2, TL / 2)):
            add_box(bm, (x1 - x0, pw - gap, TT), ((x0 + x1) / 2, y, 0.0))
    bw = bm.edges.layers.float.new("bevel_weight_edge")
    n_front = 0
    for e in bm.edges:
        if all(abs(v.co.y - (-TW / 2 + gap / 2)) < 1e-5 and abs(v.co.z - TT / 2) < 1e-5 for v in e.verts):
            e[bw] = 1.0
            n_front += 1
    print(f"EVIDENCE table front arris edges {n_front}", flush=True)
    top = mesh_obj("table_top", bm, m["wood"])
    worn = top.modifiers.new("worn front arris", "BEVEL")
    worn.limit_method, worn.width, worn.segments, worn.profile = "WEIGHT", 0.006, 6, 0.5
    top = bevelled(top, 0.0028, 3)
    top.location = (0.0, 0.0, TOP - TT / 2)
    bm = bmesh.new()
    ins, ah, at = 0.07, 0.1, 0.024
    add_box(bm, (TL - 2 * ins, at, ah), (0.0, -TW / 2 + ins, -ah / 2))
    add_box(bm, (TL - 2 * ins, at, ah), (0.0, TW / 2 - ins, -ah / 2))
    add_box(bm, (at, TW - 2 * ins, ah), (-TL / 2 + ins, 0.0, -ah / 2))
    add_box(bm, (at, TW - 2 * ins, ah), (TL / 2 - ins, 0.0, -ah / 2))
    lw = 0.085
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_box(bm, (lw, lw, TOP - TT), (sx * (TL / 2 - ins), sy * (TW / 2 - ins), -(TOP - TT) / 2))
    frame = bevelled(mesh_obj("table_frame", bm, m["leg"]), 0.003, 2)
    frame.location = (0.0, 0.0, TOP - TT)
    sk.box("floor", (8.0, 8.0, 0.02), (0.0, 0.0, -0.01), m["floor"])
    pp.SUPPORT[:] = [top]
    return top


def room():
    """The room the table stands in, lit by nothing but the lamp's bounce: three walls of old dark plaster about a
    metre and a half off the table, up to a 2.7 m ceiling height, so nothing ends in a void."""
    m = materials()
    H = 2.7
    walls = (((-2.0, 1.35), (2.0, 1.35)), ((-1.9, -2.0), (-1.9, 1.35)), ((1.9, 1.35), (1.9, -2.0)))
    bm = bmesh.new()
    for (x0, y0), (x1, y1) in walls:
        vs = [bm.verts.new(p) for p in ((x0, y0, 0.0), (x1, y1, 0.0), (x1, y1, H), (x0, y0, H))]
        bm.faces.new(vs)
    ob = mesh_obj("room_walls", bm, m["wall"], smooth=False)
    so = ob.modifiers.new("t", "SOLIDIFY")
    so.thickness = 0.1
    return ob


# ---------------------------------------------------------------- the lamp

def lamp():
    """The desk-lamp prop, its shade's inside finished as a pale reflector, a bulb in it, and its light: a spot along
    the reflector's axis (the cone) and a small sphere at the bulb for the spill round the rim and the glow inside
    the shade; a faint rim that only the lamp sees, so its shape reads against the dark. Built at the origin; the
    parts are kept with their local matrices and moved to the mark by set_lamp."""
    m = materials()
    # The generated material is mostly bare metal, which mirrored the black room; it is finished as painted enamel
    # (metallic capped at 0.12, satin roughness), as on the last film.
    h = props.load("desk-lamp", size=0.55, axis="z", loc=(0, 0, 0), turn_deg=0, sat=0.25, val=0.22, rough_add=0.0)
    bpy.context.view_layer.update()
    n_in = 0
    for o in [c for c in h.children_recursive if c.type == "MESH"]:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted().transposed()
        o.data.materials.append(m["enamel"])
        idx = len(o.data.materials) - 1
        for p in o.data.polygons:
            c = mw @ p.center
            n = (nm @ p.normal).normalized()
            d = BULB - c
            if d.length < 0.115 and n.dot(d) > 0.2 * d.length and (c - BULB).dot(AXIS) > -0.02:
                p.material_index = idx
                n_in += 1
    print(f"EVIDENCE lamp reflector faces {n_in}", flush=True)
    for mat in {s.material for o in h.children_recursive if o.type == "MESH" for s in o.material_slots if s.material}:
        if mat is m["enamel"]:
            continue
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            continue
        for sock, op, k, add in (("Roughness", "MULTIPLY_ADD", 0.2, 0.26), ("Metallic", "MINIMUM", 0.12, None)):
            inp = bsdf.inputs[sock]
            mm = nt.nodes.new("ShaderNodeMath")
            mm.operation = op
            mm.inputs[1].default_value = k
            if add is not None:
                mm.inputs[2].default_value = add
            if inp.is_linked:
                nt.links.new(inp.links[0].from_socket, mm.inputs[0])
            else:
                mm.inputs[0].default_value = inp.default_value
            nt.links.new(mm.outputs[0], inp)
        bsdf.inputs["Specular IOR Level"].default_value = 0.5
    parts = []
    bulb = sk.sphere("lamp_bulb", 0.019, tuple(BULB), m["bulb"], segs=24)
    bulb.visible_shadow = False
    bulb.visible_diffuse = False
    bulb.visible_volume_scatter = False
    parts.append(bulb)
    li = bpy.data.lights.new("lamp_spot", "SPOT")
    li.energy, li.color = 46.0, LAMP_RGB
    li.spot_size, li.spot_blend = math.radians(SPOT[0]), SPOT[1]
    li.shadow_soft_size = 0.04
    spot = bpy.data.objects.new("lamp_spot", li)
    bpy.context.scene.collection.objects.link(spot)
    spot.matrix_world = Matrix.Translation(BULB) @ AXIS.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    parts.append(spot)
    pl = bpy.data.lights.new("lamp_glow", "POINT")
    pl.energy, pl.color, pl.shadow_soft_size = 0.26, LAMP_RGB, 0.012
    glow = bpy.data.objects.new("lamp_glow", pl)
    bpy.context.scene.collection.objects.link(glow)
    glow.location = BULB - AXIS * 0.004
    parts.append(glow)
    recv = bpy.data.collections.new("lamp_rim_receivers")
    for o in h.children_recursive:
        if o.type == "MESH":
            recv.objects.link(o)
    # a small cold rim from behind and above the head that only the lamp itself sees (light linking): the shade's
    # outer edge and the arm get a thin highlight against the dark, and from above the shade reads as a shape
    rim_at = Vector((0.0, BULB.y - 0.13, BULB.z + 0.18))
    rim = sk.area_light("lamp_rim", tuple(rim_at), (0.10, 0.10), 0.8, NIGHT_RGB, spread_deg=120)
    aim = (BULB + Vector((0.0, -0.04, 0.02))) - rim_at
    rim.matrix_world = Matrix.Translation(rim_at) @ aim.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    rim.visible_camera = False
    rim.visible_volume_scatter = False
    rim.light_linking.receiver_collection = recv
    parts.append(rim)
    arm_at = Vector((-0.24, -0.18, 0.43))
    arm = sk.area_light("lamp arm edge", tuple(arm_at), (0.12, 0.34), 2.4, LAMP_RGB)
    arm.rotation_euler = (Vector((0, -0.03, 0.21)) - arm_at).to_track_quat("-Z", "Y").to_euler()
    arm.visible_volume_scatter = False
    arm.light_linking.receiver_collection = recv
    bpy.context.view_layer.update()
    parts.extend((arm, cone_haze(density=0.05)))
    _STATE["cone_density"] = next(n for n in bpy.data.materials["cone haze"].node_tree.nodes if n.type == "MAP_RANGE")
    bpy.context.view_layer.update()
    for o in (spot, glow, rim, arm):
        o["energy0"] = o.data.energy
    _STATE["lamp"] = h
    _STATE["lamp_meshes"] = [ob for ob in h.children_recursive if ob.type == "MESH" and not ob.hide_render]
    _STATE["lamp_parts"] = [(o, o.matrix_world.copy()) for o in parts]
    return h


def cone_haze(density=0.035, size=(0.6, 0.62, 0.44)):
    """Denser air under the shade only, so the lamp's cone has a shape: a box in the lamp's own frame, its density
    fading out smoothly toward the box's faces (an ellipsoid falloff) so no edge of the box shows."""
    sx, sy, sz = size
    c = Vector((0.0, BULB.y + 0.2, 0.004 + sz / 2))
    m = bpy.data.materials.new("cone haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.86, 0.88, 0.9, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.0 / sx, 2.0 / sy, 2.0 / sz)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(mp.outputs["Vector"], ln.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 1.0, 0.45
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.0, density
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], pv.inputs["Density"])
    nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    ob = sk.box("cone_haze", size, tuple(c), m)
    ob.visible_shadow = False
    return ob


def set_lamp(mark=None, level=1.0, spot=None):
    """Put the lamp on its mark (or a camera's own (x, y, turn)) at `level` of its output."""
    x, y, t = mark or LAMP
    fr = Matrix.Translation((x, y, TOP)) @ Matrix.Rotation(math.radians(t), 4, "Z")
    h = _STATE["lamp"]
    h.location = (x, y, TOP)
    h.rotation_euler = (0, 0, math.radians(t))
    for o, local in _STATE["lamp_parts"]:
        o.matrix_world = fr @ local
        if o.type == "LIGHT":
            o.data.energy = o.get("energy0", o.data.energy) * level
            if o.data.type == "SPOT":
                deg, blend = spot or SPOT
                o.data.spot_size, o.data.spot_blend = math.radians(deg), blend
    bpy.context.view_layer.update()


# ---------------------------------------------------------------- what lies on the table

def layout():
    """The desk laid for reading records, bottom to top (each item drops onto what is already there).

    overhead ("layout"): a closed folder of grey board at the right, its worn spine turned to the pool, with a
    handled page fanned over its far half and off it onto the wood; a second handled page (paper-clipped) beside the
    record, a pencil lying below that page's foot, a short stack held by a black binder clip at the far edge, a mug in
    the dark at the right. (An archive box was tried at the top right and dropped: it crowded that corner.) Then the record itself,
    flat in the lamp's pool, and the pen at its right (seen by page and overhead).
    page ("pagecam"): a stack on bare wood whose corner just enters the frame's top right.
    page_foot ("foot"): a pencil lying in the foreground below the record's foot."""
    m = materials()
    wood = list(pp.SUPPORT)
    group("layout", pp.closed_folder("folder", m["board"], m["paper"], 0.60, -0.215, -6.0, sheets=4))
    group("layout", pp.sheet("page_c", m["paper"], *A4, 0.70, -0.15, 16.0,
                             shape=pp.sheet_shape(*A4, 21, corners=(0.0, 0.0, 0.0, 0.006), wave=0.0009,
                                                  cockle=0.0012)))
    group("layout", pp.sheet("page_b", m["paper"], *A4, 0.32, -0.235, 4.0,
                             shape=pp.sheet_shape(*A4, 7, corners=(0.0, 0.011, 0.0, 0.0), wave=0.0011,
                                                  cockle=0.0012)))
    group("layout", pp.paper_clip("clip_b", m["clip"], 0.226, -0.093, 93.0))
    group("layout", pp.pencil("pencil", m["pencil"], m["pencil_wood"], m["graphite"], 0.262, -0.405, 93.0))
    # the stack lies turned round (its clipped edge toward the front), its far half running out of the frame top
    st = pp.stack("stack", m["stack"], 0.20, 0.075, 173.0, n=4)
    group("layout", st)
    t = math.radians(173.0)
    cx, cy = 0.03, A4[1] / 2 + 0.0003
    group("layout", pp.binder_clip("binder", m["binder"], m["clip"], 0.20 + cx * math.cos(t) - cy * math.sin(t),
                                   0.075 + cx * math.sin(t) + cy * math.cos(t), 173.0))
    group("layout", pp.mug("mug", m["glaze"], m["clay"], 0.67, -0.458, 200.0))
    # the page camera's own stack, on bare wood (nothing of "layout" under it)
    pp.SUPPORT[:] = list(wood)
    group("pagecam", pp.stack("stack_p", m["stack"], 0.50, 0.035, -13.0, n=4, seed=33))
    # the foreground pencil of page_foot, on bare wood in front of the record's foot
    pp.SUPPORT[:] = list(wood)
    group("foot", pp.pencil("pencil_f", m["pencil"], m["pencil_wood"], m["graphite"], -0.06, -0.487, 12.0))
    # the record: a flat A4 on bare wood (no support under it but the table plane), 0.2 mm above it, a resting
    # cockle, an old tri-fold and one corner lifted, so a corner pin of the typeset page stays exact to a pixel
    pp.SUPPORT.clear()
    x, y, t = PAGE
    page = pp.sheet("page_main", m["record"], *A4, x, y, t, step=0.006, stiff=0, gap=0.0002,
                    shape=pp.sheet_shape(*A4, 3, corners=(0.0, 0.0028, 0.0, 0.0), wave=0.0, cockle=0.002,
                                         cockle_wl=0.07, folds=0.0007))
    page.pass_index = 1
    pp.SUPPORT[:] = wood + [page]
    group("record", page)
    group("pen", pp.pen("pen", m["pen"], m["chrome"], m["chrome"], 0.205, -0.35, 77.0))
    # focus marks: the record's centre, and a line 3 cm up from its foot
    pw = page.matrix_world
    empty("fx_page", pw @ Vector((0.0, 0.0, 0.0003)))
    empty("fx_page_foot", pw @ Vector((0.0, -A4[1] / 2 + 0.03, 0.0003)))
    return page


def prints():
    """The two photographs, each on its own print: white border, a touch of curl, the surface of ordinary photo paper."""
    d = os.path.join(HERE, "..", "..", "archive", "media", "photos")
    under, pp.SUPPORT[:] = list(pp.SUPPORT), []
    for k, (name, w, h, x, y, turn, lift) in enumerate((("harmel_1", 0.0915, 0.1064, -0.0155, -0.2625, 2.2, (0.0004, 0.0, 0.0016, 0.0002)),
                                                        ("harmel_2", 0.0915, 0.1127, 0.0870, -0.2660, -2.8, (0.0, 0.0014, 0.0003, 0.0008)))):
        path = os.path.join(d, name + "_print.png")
        if not os.path.exists(path):
            continue
        m = bpy.data.materials.new(name + " print")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        co, mp, im = (nt.nodes.new(f"ShaderNode{n}") for n in ("TexCoord", "Mapping", "TexImage"))
        mp.inputs["Scale"].default_value = (1 / w, 1 / h, 1)
        mp.inputs["Location"].default_value = (0.5, 0.5, 0)
        im.image, im.extension, im.interpolation = bpy.data.images.load(path), "EXTEND", "Cubic"
        nt.links.new(co.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
        nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.34
        b.inputs["Specular IOR Level"].default_value = 0.38
        group("prints", pp.sheet(name, m, w, h, x, y, turn, step=0.004, stiff=0, gap=0.0004,
                                 shape=pp.sheet_shape(w, h, 41 + k, corners=lift, wave=0.0, bow=0.0004)))
    pp.SUPPORT[:] = under
    empty("fx_photos", (0.036, -0.265, TOP + 0.003))


def empty(name, loc):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    return e


# ---------------------------------------------------------------- light that is not the lamp

def room_bounce(power=3.0):
    """The lamp's own light coming back off a dark ceiling: a broad, very weak cold panel high over the table that
    only diffuse rays see. Without it the table beyond the pool and the lamp's top vanish into a void; with it they
    are deep but readable shadow."""
    li = sk.area_light("room_bounce", (0.0, 0.05, TOP + 1.6), (2.4, 1.6), power, NIGHT_RGB, spread_deg=170)
    li.visible_camera = False
    li.visible_glossy = False
    li.visible_transmission = False
    li.visible_volume_scatter = False
    _STATE["bounce"] = li
    return li


def floor_spill(power=30.0):
    """What of the lamp's light passes the table's front edge and lands on the floorboards: a weak, cold panel over
    the floor in front of the table, off to the lamp's side, that only the floor sees (light linking). It falls off
    from left to right (about 0.3 to 0.05 across the overhead's bottom band). Without it the floor under the edge
    renders pure black; with it the dark below the edge still reads as a room."""
    li = sk.area_light("floor spill", (-1.05, -0.95, 1.25), (0.9, 0.8), power, NIGHT_RGB, spread_deg=120)
    li.rotation_euler = (Vector((-0.3, -0.75, 0.0)) - Vector(li.location)).to_track_quat("-Z", "Y").to_euler()
    recv = bpy.data.collections.new("floor receivers")
    recv.objects.link(bpy.data.objects["floor"])
    li.light_linking.receiver_collection = recv
    li.visible_camera = li.visible_glossy = li.visible_volume_scatter = False
    _STATE["floor spill"] = li
    return li


def front_arris(power=0.0):
    """A long, thin, cold strip low in front of the table, a little below the top's height, that only the top
    sees (light linking): it catches the worn front arris and the front face and cannot reach the top surface (which
    faces away from it), so from above the front edge reads as a thin lit edge over the floor, not a slab. Off
    unless a camera asks for it."""
    at = Vector((0.15, -0.95, TOP - 0.06))
    li = sk.area_light("front arris", tuple(at), (2.2, 0.04), power, NIGHT_RGB)
    li.rotation_euler = (Vector((0.15, -TW / 2, TOP - 0.012)) - at).to_track_quat("-Z", "Y").to_euler()
    recv = bpy.data.collections.new("arris receivers")
    recv.objects.link(bpy.data.objects["table_top"])
    li.light_linking.receiver_collection = recv
    li.visible_camera = li.visible_glossy = li.visible_volume_scatter = False
    li["energy0"] = 1.0
    _STATE["arris"] = li
    return li


def dressing_fill(power=0.0):
    """What comes back off the room's right-hand wall onto the desk's dark half: a broad, weak, cold panel high to
    the right that only the dressing in the dark sees (light linking: the folder, the mug, the
    clipped stack and the handled pages), so those things read as shapes in the shadow without the wood around them
    lifting (the island stays an island). Off unless a camera asks for it."""
    at = Vector((0.85, 0.15, TOP + 1.1))
    li = sk.area_light("dressing fill", tuple(at), (1.0, 0.9), power, NIGHT_RGB, spread_deg=140)
    li.rotation_euler = (Vector((0.55, -0.2, TOP)) - at).to_track_quat("-Z", "Y").to_euler()
    recv = bpy.data.collections.new("dressing receivers")
    for ob in G.get("layout", []):
        if ob.type in ("MESH", "CURVE") and not ob.name.startswith(("page_b", "clip_b", "pencil")):
            recv.objects.link(ob)
    li.light_linking.receiver_collection = recv
    li.visible_camera = li.visible_glossy = li.visible_volume_scatter = False
    _STATE["dressing"] = li
    return li


def table_return(power=3.0):
    """Low, broad spill on the boards only (light linking), so the grain outside the pool opens a little without
    lifting the papers: the island stays an island."""
    edge = sk.area_light("table edge return", (0.54, 0.0, TOP + 0.85), (1.4, 0.85), power, WOOD_RGB)
    recv = bpy.data.collections.new("table surface receivers")
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH" and ob.data.materials and ob.data.materials[0] in (M["wood"], M["leg"]):
            recv.objects.link(ob)
    edge.light_linking.receiver_collection = recv
    edge.visible_glossy = False
    edge.visible_volume_scatter = False
    _STATE["table return"] = edge
    return edge


def window_light(power=0.0):
    """The evening outside a tall window off to the right: a soft blue panel low over the desk's right-hand side. It
    colours the shade side of everything and lays a blue sheen on the oiled walnut. Off unless a camera asks for it."""
    at = Vector((1.25, -0.10, TOP + 0.62))
    li = sk.area_light("blue window", tuple(at), (0.5, 0.9), power, NIGHT_RGB, spread_deg=140)
    li.rotation_euler = (Vector((0.18, -0.28, TOP)) - at).to_track_quat("-Z", "Y").to_euler()
    li.visible_camera = li.visible_volume_scatter = False
    _STATE["window"] = li
    return li


# ---------------------------------------------------------------- cameras

def fit_mask(path, size):
    """shoot.py --deliver enlarges the picture after the render: bring the mask written beside it to the same size with
    the same filter (Lanczos, unsharpened), so that the two still lie on each other."""
    tmp = path + ".tmp.png"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf",
                    f"scale={size[0]}:{size[1]}:flags=lanczos,format=gray", tmp], check=True)
    os.replace(tmp, path)


def frame_metadata(name, scene, resolution):
    """Corner pixels (top-left origin) of each record sheet the camera frames, with their depths and whether each
    corner is inside the frame: page and page_foot give page_main; overhead gives all three pages."""
    names = {"page": ("page_main",), "page_foot": ("page_main",), "overhead": ("page_main", "page_b", "page_c")}
    if name not in names:
        return None
    pages = []
    width, height = resolution
    dg = bpy.context.evaluated_depsgraph_get()
    meta = sk.plate_optics(name, scene, resolution)
    for sheet_name in names[name]:
        sheet = bpy.data.objects[sheet_name].evaluated_get(dg)
        corners, depths, inside = {}, {}, {}
        xmax = max(v.co.x for v in sheet.data.vertices)
        ymax = max(v.co.y for v in sheet.data.vertices)
        for label, x, y in (("top_left", -xmax, ymax), ("top_right", xmax, ymax),
                            ("bottom_right", xmax, -ymax), ("bottom_left", -xmax, -ymax)):
            vertex = min(sheet.data.vertices, key=lambda v: ((v.co.x - x) ** 2 + (v.co.y - y) ** 2, -v.co.z))
            p = world_to_camera_view(scene, scene.camera, sheet.matrix_world @ vertex.co)
            corners[label] = [round(p.x * width, 3), round((1 - p.y) * height, 3)]
            depths[label] = round(p.z, 6)  # distance along the optical axis, in metres
            inside[label] = p.z > 0 and 0 <= p.x <= 1 and 0 <= p.y <= 1
        pages.append({"sheet": sheet_name, "corners": corners, "depth_m": depths, "in_frame": inside})
    if len(pages) == 1:
        mask = _STATE.pop("mask", None)
        if mask:
            fit_mask(mask, resolution)
        return {**meta, "sheet": pages[0]["sheet"], "corners": pages[0]["corners"], "depth_m": pages[0]["depth_m"],
                "in_frame": pages[0]["in_frame"], "matte": os.path.basename(mask or f"final_{name}.mask.png"), "pages": pages}
    return {**meta, "pages": pages}


def which_camera():
    cam = bpy.context.scene.camera
    if cam is None:
        return None
    if cam.get("stage_camera") in CAMERAS:
        return cam["stage_camera"]
    for n, c in CAMERAS.items():
        if (cam.location - Vector(c["loc"])).length < 1e-3:
            return n
    return None


def _in_frame_report(name):
    """Print where the lamp's meshes and page_main's corners fall in the frame (a check, not a fix)."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    pts = []
    for ob in _STATE["lamp_meshes"]:
        pts += [world_to_camera_view(sc, sc.camera, ob.matrix_world @ Vector(c)) for c in ob.bound_box]
    seen = [p for p in pts if p.z > 0 and 0 <= p.x <= 1 and 0 <= p.y <= 1]
    print(f"EVIDENCE {name}: lamp bound-box corners in frame {len(seen)}/{len(pts)}", flush=True)
    page = bpy.data.objects["page_main"]
    xs = []
    for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1)):
        p = world_to_camera_view(sc, sc.camera, page.matrix_world @ Vector((x * A4[0] / 2, y * A4[1] / 2, 0.0)))
        xs.append(f"({p.x:.3f}, {1 - p.y:.3f})")
    print(f"EVIDENCE {name}: page_main corners TL TR BR BL (frame fractions, top-left origin) " + " ".join(xs),
          flush=True)
    edge = [world_to_camera_view(sc, sc.camera, Vector((x, -TW / 2, TOP))) for x in (-0.1, 0.03, 0.15)]
    print(f"EVIDENCE {name}: table front edge at frame y " + " ".join(f"{1 - p.y:.3f}" for p in edge), flush=True)


def apply_camera(name):
    cfg = CAMERAS.get(name, {})
    hidden = set(cfg.get("hide", ())) | (set() if name == "photos" else {"prints"})
    for gname, obs in G.items():
        for o in obs:
            o.hide_render = gname in hidden
    set_lamp(cfg.get("lamp"), cfg.get("level", 1.0), cfg.get("spot"))
    rim = bpy.data.objects["lamp_rim"]
    rim.data.energy = rim["energy0"] * cfg.get("level", 1.0) * cfg.get("rim", 1.0)
    for ob in _STATE["lamp_meshes"] + [bpy.data.objects["lamp_bulb"]]:
        ob.hide_render = cfg.get("hide_lamp", False)
    air = bpy.data.objects["table air"]
    density = cfg.get("haze", 0.006)
    air.hide_render = density <= 0.0
    volume = next(n for n in air.data.materials[0].node_tree.nodes if n.type == "PRINCIPLED_VOLUME")
    volume.inputs["Density"].default_value = max(density, 0.0)
    bpy.data.objects["cone_haze"].hide_render = not cfg.get("cone", True)
    _STATE["cone_density"].inputs["To Max"].default_value = cfg.get("cone_density", 0.05)
    _STATE["arris"].data.energy = 9.0 * cfg.get("arris", 0.0)
    _STATE["dressing"].data.energy = cfg.get("dressing", 0.0)
    _STATE["window"].data.energy = cfg.get("window", 0.0)
    _STATE["floor spill"].data.energy = cfg.get("floor", 30.0)
    _STATE["bounce"].data.energy = cfg.get("bounce", 3.0)
    _STATE["table return"].data.energy = cfg.get("table_return", 3.0)
    sc = bpy.context.scene
    sc.cycles.sample_clamp_indirect = 6.0
    sc.cycles.blur_glossy = 0.5
    sc.cycles.max_bounces = 8
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    print(f"EVIDENCE camera {name or '?'}: hidden {sorted(hidden)}, haze {density}", flush=True)
    if sc.camera is not None:
        _in_frame_report(name)


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(*args, **kw):
        name = which_camera()
        apply_camera(name)
        if name in ("page", "page_foot") and os.path.basename(args[0]).startswith(("final", "color")):
            _STATE["mask"] = os.path.splitext(args[0])[0] + ".mask.png"
            return sk.render_object_mask(orig, args[0], 1, *args[1:], **kw)
        return orig(*args, **kw)
    render._orig = orig
    sk.render = render


def build(cast=True):
    """The table, the lamp, the room and the records. No people on this stage (cast is ignored)."""
    M.clear()
    G.clear()
    _STATE.clear()
    materials()
    table()
    lamp()
    set_lamp()
    layout()
    # lamp-lit air over the table only, so the cone has a shape from above (denser under the shade: cone_haze)
    hz = sk.haze((2.6, 1.6, 1.0), (0.0, 0.0, TOP + 0.5), 0.006, colour=(0.86, 0.88, 0.9))
    hz.name = "table air"
    hz.visible_shadow = False
    room()
    room_bounce()
    table_return()
    floor_spill()
    front_arris()
    dressing_fill()
    window_light()
    # the page camera's desk in colour: the blotter under the record, the brass and green-glass lamp at its left
    group("desk", dk.blotter())
    prints()
    green = group("desk", dk.lamp(LAMP_RGB))
    dk.no_shadow_from(bpy.data.objects["lamp_spot"], green)
    install_hook()
