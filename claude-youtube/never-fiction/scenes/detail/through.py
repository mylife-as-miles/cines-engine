"""Light inside things and through them, by how thick they really are; and what shiny things have to mirror (through_mirrors.py measures it).

No lamp and no glowing material is made here: only how cloth, linen and leaves let the lamps through that are there already. Every owner's
material stays as it is where light falls on its front; what is added is the light that comes from behind. So a cloth nobody stands a light
behind looks as before, and the brightness of the picture does not move.

Already true in the places, and left alone: the net, curtain and hospital sheets (plain_room, hospital_bay: weave, double hems, creases), the
hedges, leaves, petals and tape (pavement, drive_night), wax, flame, frost and lace (romania_table), the paper flakes on her window.
"""
import math

import bpy  # first

from drive_night_nodes import Mat, S


# ---------------------------------------------------------------- tools
def on(m):
    """The sums of drive_night_nodes, on a material that exists."""
    T = Mat.__new__(Mat)
    T.m, T.nt, T._c = m, m.node_tree, {}
    T.out = next(n for n in T.nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    T.b = next((n for n in T.nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    return T


def material(name):
    m = bpy.data.materials.get(name)
    if m is None:
        raise KeyError(f"through: no material '{name}' here")
    return m


def colour_of(T):
    i = T.b.inputs["Base Color"]
    return S(T, i.links[0].from_socket) if i.is_linked else tuple(i.default_value[:3])


def layers(one, n):
    """What comes through n cloths of which one lets through `one` (they send light back and forth between them)."""
    return one / (one + n * (1.0 - one))


def deepen(T, c, much=1.35):
    """Light that went through a dyed thing has more of its colour than light that came off it."""
    g = T.n("ShaderNodeGamma")
    T.put(g.inputs[0], c)
    g.inputs[1].default_value = much
    return S(T, g.outputs[0])


def from_behind(T, colour, skin=True):
    """Add light from the other side to a surface. skin: the cloth is a thin closed body (front, back, edges); a ray that is inside it goes on
    freely, so the cloth is crossed once, and its shadow stays whole."""
    tr = T.shader("ShaderNodeBsdfTranslucent", Color=colour)
    nm = T.b.inputs["Normal"]
    if nm.is_linked:
        T.nt.links.new(nm.links[0].from_socket, tr.node.inputs["Normal"])
    a = T.n("ShaderNodeAddShader")
    T.nt.links.new(T.out.inputs["Surface"].links[0].from_socket, a.inputs[0])
    T.nt.links.new(tr, a.inputs[1])
    last = a.outputs[0]
    if skin:
        last = T.blend(T.back(), last, T.shader("ShaderNodeBsdfTransparent", Color=(1.0, 1.0, 1.0)))
    T.surface(last)
    T.m["through"] = True


def cloth(name, one, w=None, h=None, hem=0.008, folds=3, body=1, foot=None, pitch=0.0011, uneven=0.30, slub=0.0):
    """A washed cotton with its own flat metres as UV. one: the share a single layer lets through; body: how many layers hang here; w, h: the
    size of the piece, its edges turned over `hem` wide (`foot`: the lower one) to so many layers. slub: how much darker the thick places in the thread
    are, some 4 mm wide and a hand long."""
    m = material(name)
    if m.get("through"):
        return
    T = on(m)
    uv = T.uv()
    u, v, _ = T.sep(uv)
    plain, turned = layers(one, body), layers(one, body - 1 + folds)
    yarn = T.noise(T.stretch(uv, (1 / pitch, 0.02 / pitch, 1.0)), 1.0, 2, 0.6) * 0.5 + T.noise(T.stretch(uv, (0.02 / pitch, 1 / pitch, 1.0)), 1.0, 2, 0.6) * 0.5      # thick and thin threads
    k = yarn.ramp(0.34, 0.66, 1.0 + uneven, 1.0 - uneven)
    if slub:
        k = k * (1.0 - T.noise(T.stretch(uv, (260.0, 7.0, 1.0)), 1.0, 1, 0.5).ramp(0.58, 0.70).max(T.noise(T.stretch(uv, (7.0, 260.0, 1.0)), 1.0, 1, 0.5).ramp(0.58, 0.70)) * slub)
    if w:
        edge = (u.min(w - u)).ramp(hem, hem + 0.0006, 1.0, 0.0).max(v.ramp(foot or hem, (foot or hem) + 0.0006, 1.0, 0.0)).max((h - v).ramp(hem, hem + 0.0006, 1.0, 0.0))
    else:
        edge = v.ramp(foot or hem, (foot or hem) + 0.0006, 1.0, 0.0)
    from_behind(T, T.times(deepen(T, colour_of(T)), k * T.fmix(edge, plain, turned)))


def leaf(name, one=0.34, yellow=(0.160, 0.260, 0.020), body=False):
    """A leaf against the light: yellower and brighter than from the front."""
    m = material(name)
    if m.get("through"):
        return
    T = on(m)
    from_behind(T, T.times(T.mix(0.62, colour_of(T), yellow), 2.0 * one), skin=body)


def sheet(name, one, skin=False, much=1.2):
    """Thin plastic: `one` of the light that falls on its back comes through. skin: a body drawn with its outside only (a full bottle)."""
    m = material(name)
    if m.get("through"):
        return
    T = on(m)
    from_behind(T, T.times(deepen(T, colour_of(T), much), one), skin=skin)


def shade(name, seam=35.0, hem=0.010, lap=0.012, uneven=0.10):
    """A linen lampshade with the lamp in it: threads of uneven thickness, the seam down one side where the cloth laps over itself, and the turned
    edges round its two rings. Measured from the shade's own mesh, whose axis is its z. seam: degrees round that axis."""
    o = bpy.data.objects[name]
    k = o.matrix_world.to_scale().z or 1.0                         # a small lamp is a big one made smaller: its thread and hem are not
    z = [v.co.z for v in o.data.vertices]
    r = [math.hypot(v.co.x, v.co.y) for v in o.data.vertices]
    lo, hi, mid = min(z), max(z), sum(r) / len(r)
    m = o.active_material.copy()
    o.data.materials[0] = m
    T = on(m)
    tr = next(n for n in T.nt.nodes if n.type == "BSDF_TRANSLUCENT")
    was = S(T, tr.inputs["Color"].links[0].from_socket)
    x, y, h = T.oxyz()
    a = T.math("ARCTAN2", y, x)
    flat = T.comb(a * (mid * k), h * k, 0.0)                       # the cloth laid out, metres
    warp = T.noise(T.stretch(flat, (1100.0, 16.0, 1.0)), 1.0, 2, 0.6)
    weft = T.noise(T.stretch(flat, (16.0, 1100.0, 1.0)), 1.0, 2, 0.6)
    thick = T.noise(T.stretch(flat, (420.0, 9.0, 1.0)), 1.0, 1, 0.5).ramp(0.62, 0.74) + T.noise(T.stretch(flat, (9.0, 420.0, 1.0)), 1.0, 1, 0.5).ramp(0.62, 0.74)      # a slub here and there
    c = (warp * 0.5 + weft * 0.5).ramp(0.36, 0.64, 1.0 + uneven, 1.0 - uneven) * (1.02 - thick * 0.10)
    two, three = math.sqrt(0.60), math.sqrt(0.46)                  # the light goes through the front and the back of the cloth, so each takes its root
    off = T.math("WRAP", a - math.radians(seam), math.pi)          # -pi .. pi from the seam
    off.s.node.inputs[2].default_value = -math.pi
    c = c * (off.abs() * (mid * k)).ramp(lap / 2, lap / 2 + 0.0008, two, 1.0)
    c = c * ((h - lo).min(hi - h) * k).ramp(hem, hem + 0.0010, three, 1.0)
    T.put(tr.inputs["Color"], T.times(was, c))
    m["through"] = True


# ---------------------------------------------------------------- what stands behind the camera
def mirrored(*obs):
    """Seen by mirrors only: no lens, no shadow, no light given back to the room. So nothing else in the picture changes."""
    for o in obs:
        o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = o.visible_volume_scatter = False
        o.visible_glossy = True
        o["mirrored"] = True


def dark_glass(name="night behind glass"):
    """A window seen from a lit room at night, when nobody looks through it: nearly black, smooth. It gives no light."""
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.004, 0.006, 0.011, 1)
        b.inputs["Roughness"].default_value = 0.03
    return m


def street_window(x0, x1, z0, z1, y, frame, curtain, across=3, up=2, drawn=0.34):
    """The other window of a room, on the wall behind us, which faces +y: frame, bars, night in the panes, curtains at its sides."""
    import numpy as np
    import romania_table_kit as k
    obs = [k.mesh("mirrored_panes", [(x0, y + 0.006, z0), (x1, y + 0.006, z0), (x1, y + 0.006, z1), (x0, y + 0.006, z1)], np.array([[3, 2, 1, 0]]), dark_glass(), False)]
    f = 0.055
    for xx, zz in (((x0 - f, x0), (z0 - 0.03, z1 + f)), ((x1, x1 + f), (z0 - 0.03, z1 + f)), ((x0, x1), (z1, z1 + f)), ((x0 - 0.12, x1 + 0.12), (z0 - 0.045, z0))):
        obs.append(k.span("mirrored_frame", xx, (y, y + 0.032), zz, frame, 0.004))
    for i in range(1, across):
        x = x0 + (x1 - x0) * i / across
        obs.append(k.span("mirrored_bar", (x - 0.012, x + 0.012), (y, y + 0.022), (z0, z1), frame, 0.003))
    for i in range(1, up):
        z = z0 + (z1 - z0) * i / up
        obs.append(k.span("mirrored_bar", (x0, x1), (y, y + 0.024), (z - 0.018, z + 0.018), frame, 0.003))
    t, v = np.meshgrid(np.linspace(0, 1, 90), np.linspace(0, 1, 5))
    for s, x in ((1, x0 - 0.16), (-1, x1 + 0.16)):
        V = np.stack([x + s * drawn * t, y + 0.075 + 0.028 * np.sin(t * 17 * math.pi) * (0.7 + 0.3 * v), 0.06 + (z1 + 0.12 - 0.06) * v], -1).reshape(-1, 3)
        obs.append(k.mesh("mirrored_curtain", V, k.grid_faces(90, 5), curtain, uv=np.stack([t * 0.9, v * 2.1], -1).reshape(-1, 2)))
    mirrored(*obs)
    for o in obs:
        o["plane"] = "room"


# ---------------------------------------------------------------- the places
def her_kitchen(cam):
    """The lamp over the table, and the tea towel, which hangs half before the window. It hangs over her head too, so gently. The pillowcase and the
    shirt were tried: nobody would see it. The mugs are thick earthenware and the phone is shut: no light goes through them. Nothing shiny mirrors
    emptiness here: the room is closed on all sides, and the street is there."""
    shade("pendant_shade", seam=-62.0)
    cloth("tea towel", 0.13, 0.45, 0.33, hem=0.009, foot=0.014, uneven=0.40, slub=0.30)


def friend_room(cam):
    """The standing lamp's linen; honesty's paper-thin coins beside it. In the dark panes the room stands a second time, and the wall behind us was
    bare there: now it has the window on the street by which the passing car lights the room (friend_room's own sweep_window)."""
    shade("f_shade", seam=-118.0)
    leaf("honesty", one=0.30, yellow=(0.62, 0.55, 0.38), body=True)
    M = __import__("romania_table_kit").M
    street_window(-1.00, 0.55, 0.80, 2.10, -2.30 + 0.006, M["room gloss"], M["curtain"])


def romania_table(cam):
    """The homespun over the warm bowl, with her candle behind it: where it hangs free of the bowl the flame shines through. The lace at the window lets
    the evening through its threads already (romania_table_room.lace_mat), the wax and the frost are true too."""
    import romania_table_soft as soft
    cloth("cover", 0.20, soft.COVER, soft.COVER, hem=0.009, uneven=0.35, slub=0.25)


def suitcase_hall(cam):
    """The small lamp on the shelf."""
    shade("lamp_shade", seam=-150.0)


def teaching_lab(cam):
    """Milky wash bottles under the windows; the vinyl dust covers, each over a microscope: a darker shape inside where the day comes through."""
    for n in ("bottle blue", "bottle pink", "bottle clear"):
        sheet(n, 0.42, skin=True)
    sheet("cover vinyl", 0.34)
    import teaching_lab_scope as sc
    first = next((o for o in bpy.data.objects if o.name.startswith("scope") and o.type == "EMPTY" and o.parent is None), None)
    for o in [o for o in bpy.data.objects if o.name.startswith("dust cover")] if first else []:
        was = set(bpy.data.objects)
        sc.copy(first, tuple(o.location), math.degrees(o.rotation_euler.z), head=0)
        for q in set(bpy.data.objects) - was:
            q.visible_camera = q.visible_glossy = False            # only its shade on the inside of the vinyl


class Places(dict):
    """A place that is not in here needs nothing of this part: say so and go on."""
    def get(self, place, other=None):
        return super().get(place, other) or (lambda cam: print(f"DETAIL through: nothing to do in {place}", flush=True))


PLACES = Places({"her_kitchen": her_kitchen, "friend_room": friend_room, "romania_table": romania_table, "suitcase_hall": suitcase_hall, "teaching_lab": teaching_lab})
