"""Stage: a bare basement at night (V2 01.02, 03.04, 05.02-05.03, 07.03-07.07).

Poured concrete walls, a worn trowelled slab, joists, one drain pipe under them, and one small high window: the
same frosted ground-level window as house_exterior.window, seen from inside. The window is the only light. Outside is a
cold moon; its light falls through the panes as one soft patch, and the rimed glass glows. The room holds a low wooden
crate and a thin grey blanket, folded. Nothing in it stages harm: no bed, no restraint, no lock, nothing blade- or
pen-shaped. AMBER only from her phone, in call and call_wide; the phone camera's lit screen glows neutral white because
gfx/phone_status.html is laid on it.

Dial (environment):
  PHONE=dark (default) | on    the camera `phone` only: black glass, or the display an even neutral white with its spill
                               on the wool. Camera, lens, seed and every other light are the same, so the two register.

Cameras (beat):
  phone       05.02, 05.03: the slab phone face up on the folded blanket, the display's centre at frame point (0.50, 0.56)
              at the size of the river phone in canyon_river.water_close (same lens and distance), but square to the
              frame, its top up, so the glyph of phone_status stands upright. Outputs final_phone_dark, final_phone_on;
              corners in final_phone_*.corners.json
  phone_dark, phone_on   the same camera with the state in its name, so one build renders both
  call        01.02, 07.03, 07.06, and the right half of split_frame "ends": she sits on the slab, seen from behind over
              her right shoulder, 0.30 of the frame's height, hood down, head bowed over the phone her body hides. Its
              amber edges her hair, shoulder, sleeve and knee and just reaches the slab and the crate before her. Output final_call
  call_wide   07.04: further back and lower, the bare room round her. Output final_call_wide
  wall        03.04: the empty corner, the folded blanket on the slab with one corner turned back, the window's two panes of
              moonlight lying across it; no figure, no phone, no crate, nothing amber. Output final_wall

    <bpy python> -I scenes/shoot.py -- basement_room phone_dark,phone_on,call,call_wide,wall out/stages/basement_room/final.png --res 1920x1080 --spp 96

The teen is cast_link's ("teen", "sit_floor"), never re-posed; both cameras that see her are about 150 degrees off her
front, checked in build(). The moon stands where each frame wants its patch (LIGHT), so call and wall are different hours of
the night. Geometry: basement_room_set.py; materials: basement_room_mats.py.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import basement_room_mats as mt  # noqa: E402
import basement_room_set as st  # noqa: E402

PHONE = os.environ.get("PHONE", "dark").strip().lower()
if PHONE not in ("dark", "on"):
    raise ValueError(f"basement_room: PHONE must be dark or on, not {PHONE!r}")

EXPOSURE = -0.75
MOON_RGB = (0.66, 0.80, 1.0)
GLOW_RGB = (0.60, 0.77, 1.0)
AMBER = (1.0, 0.19, 0.0)          # deep: AgX and the grade pull it back to the film's amber

# ---------------------------------------------------------------- cameras
TURN = -46.0                       # she faces the window's corner of the room, a little away from the crate


def behind(yaw, dist, height):
    """A camera `yaw` degrees round from her front (180 is straight behind; 210 is over her right shoulder, where the head
    sits over the shoulders and the drawn-up knees show)."""
    a = math.radians(yaw + TURN)
    return (round(math.sin(a) * dist, 5), round(-math.cos(a) * dist, 5), height)


# the phone camera: the river phone's camera (canyon_river.water_close: 50 mm, and the distance and elevation solved from
# its corners), so the two phones are the same size in frame; this one lies square to the frame, its top up
P_DIST, P_ELEV, P_YAW, P_AT = 1.061977, math.radians(68.43128), math.pi, (0.50, 0.56)


def _phone_camera():
    at = st.blanket_world(*st.PHONE_LOCAL, st.DISPLAY_Z)
    back = Vector((0.0, math.cos(P_ELEV), math.sin(P_ELEV)))
    f = -back
    up = (Vector((0, 0, 1)) - f.z * f).normalized()
    a = math.atan((P_AT[1] - 0.5) * 20.25 / 50.0)
    loc = at + back * P_DIST
    aim = loc + (f * math.cos(a) + up * math.sin(a)) * P_DIST
    return loc, aim


_pl, _pa = _phone_camera()
_phone = dict(loc=tuple(_pl), aim=tuple(_pa), lens=50, focus="screen_phone", fstop=5.6, exposure=-0.6)
CAMERAS = {
    "phone": dict(_phone, state=PHONE, beat="05.02, 05.03 at the PHONE dial"),
    "phone_dark": dict(_phone, state="dark", beat="05.03: black glass"),
    "phone_on": dict(_phone, state="on", beat="05.02: lit, for gfx/phone_status.html"),
    "call": dict(loc=behind(210, 4.4, 0.95), aim=(-0.42, -0.2, 0.93), lens=35, focus="focus_teen", fstop=2.8,
                 beat="01.02, 07.03, 07.06, 07.07 (split right)"),
    "call_wide": dict(loc=behind(211, 5.5, 0.45), aim=(-0.55, -0.2, 0.80), lens=27, focus="focus_teen", fstop=4.0, beat="07.04"),
    "wall": dict(loc=(-0.35, 1.0, 0.85), aim=(-2.55, -1.45, 0.92), lens=22.5, focus="focus_wall", fstop=5.6, beat="03.04"),
}

# per camera: the moon's way through the window (azimuth the light travels, from +Y toward +X; elevation), its strength;
# lift: how far the opening the moon comes through is raised at its top, so the pool on the slab has some depth; the
# window's own glow (W) and what it sheds on its own wall; rim: the same window on her alone, from behind; the haze and the moon's strength in it; what is in the room
LIGHT = {
    "phone": dict(moon=(-32.0, 52.0), sun=0.0, glow=95.0, spill=0.0, haze=0.0, rake=150.0, show=("phone", "fibres", "card")),
    "call": dict(moon=(30.0, 38.0), sun=17.0, lift=0.12, glow=210.0, spill=54.0, rim=330.0, haze=0.018, air=140.0, show=("crate", "teen"), amber=1.0),
    "call_wide": dict(moon=(30.0, 38.0), sun=17.0, lift=0.12, glow=235.0, spill=60.0, rim=360.0, haze=0.017, air=140.0,
                      show=("crate", "teen", "column"), amber=1.15),
    "wall": dict(moon=(-32.0, 57.0), sun=7.0, lift=0.34, glow=165.0, spill=54.0, haze=0.018, air=120.0, show=()),
}
for _k in ("phone_dark", "phone_on"):
    LIGHT[_k] = LIGHT["phone"]
SCREEN_ON, SCREEN_SPILL = 1.5, 0.30             # the lit display's emission, and the light it throws on the wool (W)
G = {}


def _light(name, kind, loc, rgb, **kw):
    li = bpy.data.lights.new(name, kind)
    li.color = rgb
    li.energy = 0.0
    for k, v in kw.items():
        setattr(li, k, v)
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.visible_camera = False
    return ob


def _aim(ob, d):
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector(d).normalized().to_track_quat("-Z", "Y")


def _linked(light, kind, name, objects):
    """Restrict a light: `receiver` objects are the only ones it lights, `blocker` objects the only ones that stop it."""
    coll = bpy.data.collections.new(name)
    for o in objects:
        coll.objects.link(o)
    setattr(light.light_linking, f"{kind}_collection", coll)
    return coll


def lights():
    x0, x1, z0, z1 = st.WIN
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
    h = sk.haze((st.WX1 - st.WX0 - 0.02, st.YB - st.WY - 0.02, st.TOP - 0.02), ((st.WX0 + st.WX1) / 2, (st.WY + st.YB) / 2, st.TOP / 2), 0.016,
                colour=(0.86, 0.92, 1.0))
    h.active_material.node_tree.nodes["Principled Volume"].inputs["Anisotropy"].default_value = 0.45
    G["haze"] = h
    # the moon, and the same moon in the air alone (a shaft that shows without burning the patch)
    stop = st.OBJ["gobo"] + st.OBJ["crate"] + st.OBJ["phone"] + st.OBJ["column"] + st.OBJ["pipe"] + [st.OBJ["blanket"]]
    G["moon"] = _light("moon", "SUN", (0, -6, 6), MOON_RGB, angle=math.radians(2.6))
    st.OBJ["gobo_top"]["z0"] = st.OBJ["gobo_top"].location.z
    G["stop"] = [_linked(G["moon"], "blocker", "moon stops", stop)]
    G["air"] = _light("moon_air", "SUN", (0, -6, 7), MOON_RGB, angle=math.radians(2.6))
    G["stop"].append(_linked(G["air"], "blocker", "moon air stops", stop))
    _linked(G["air"], "receiver", "air only", [h])
    g = _light("window_glow", "AREA", (xm, st.WY - st.GLASS_IN + 0.03, zm), GLOW_RGB, shape="RECTANGLE", size=x1 - x0 - 0.08, size_y=z1 - z0 - 0.08)
    _aim(g, (0.0, 1.0, -0.30))
    g.visible_glossy = False                     # reflections see the pane itself
    G["glow"] = g
    # what the glow sheds back on its own wall, brightest round the opening
    s = _light("window_spill", "POINT", (xm + 0.25, st.WY + 1.55, 1.95), GLOW_RGB, shadow_soft_size=0.28)
    s.visible_glossy = False
    _linked(s, "receiver", "window wall", [o for o in bpy.data.objects if o.name.startswith("wall_win")])
    G["spill"] = s
    # the window on her alone, from a little further round than the opening itself, so that it draws an edge the camera can
    # see; a third as much from the other side, off the bare wall; and a breath of the room on her back
    G["rim"] = []
    for nm, at, share, size in (("window_rim", (-2.3, -1.3, 2.2), 1.0, 0.16), ("wall_rim", (2.3, -1.3, 2.1), 0.33, 0.30), ("room_fill", (2.0, 2.8, 2.3), 0.065, 0.5)):
        q = _light(nm, "POINT", at, GLOW_RGB, shadow_soft_size=size)
        q.visible_glossy = False
        q["share"] = share
        G["rim"].append(q)
    # the phone frame's key: the window's light coming in low across the wool, from the frame's upper left
    at = st.blanket_world(*st.PHONE_LOCAL, 0.0)
    d = Vector((0.66, -0.75, 0.0)).normalized()
    r = _light("window_rake", "SPOT", at + d * 1.28 + Vector((0, 0, 0.82)), MOON_RGB, spot_size=math.radians(33), spot_blend=0.85, shadow_soft_size=0.05)
    _aim(r, at + Vector((0.05, -0.05, 0.05)) - r.location)
    G["rake"] = r
    # the lit display's halo on the wool: a small soft source just over the glass (the display itself only faces up)
    p = _light("phone_halo", "POINT", at + Vector((0, 0, st.DISPLAY_Z + 0.055)), (0.93, 0.97, 1.0), shadow_soft_size=0.03)
    p.visible_glossy = False
    G["halo"] = p
    # what the black glass mirrors (seen by reflections only)
    eye = Vector(CAMERAS["phone"]["loc"])
    top = st.blanket_world(*st.PHONE_LOCAL, st.DISPLAY_Z)
    out = top - eye
    out.z = -out.z                                                             # the mirrored line of sight
    c = sk.box("glass_card", (0.70, 0.80, 0.002), top + out * ((2.05 - top.z) / out.z), mt.reflection_card())
    for k in ("camera", "diffuse", "transmission", "volume_scatter", "shadow"):
        setattr(c, f"visible_{k}", False)
    G["card"] = c


def teen():
    import cast_link
    who = cast_link.place("teen", "sit_floor", loc=(0, 0, 0), turn_deg=TURN)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    low = min((o.matrix_world @ v.co).z for o in (o.evaluated_get(dg) for o in who.objects) if o.type == "MESH" and "trousers" in o.name for v in o.data.vertices)
    print(f"BASEMENT teen_trousers lowest point z = {low:.4f} m" + ("" if low <= 0.01 else "  ** STILL ABOVE THE FLOOR **"), flush=True)
    for n in ("call", "call_wide"):
        print(f"BASEMENT {n}: {cast_link.check_teen(who, CAMERAS[n]['loc']):.0f} degrees off her front", flush=True)
    c, nrm, (w, l) = who.screen_world()
    a = _light("phone_amber", "AREA", c + nrm * 0.004, AMBER, shape="RECTANGLE", size=w, size_y=l)
    _aim(a, nrm)
    a["watts"] = 0.6
    G["amber"] = [a]
    # the same glow where it leaves her: under the bowed head; round both shoulders, as an edge only; and past her shins on
    # the slab and the crate (each a small lamp nobody sees, lighting only what it is named for)
    f = who.front()
    right, up = Vector((f.y, -f.x, 0.0)), Vector((0, 0, 1))
    room = [o for o in bpy.data.objects if o.name in ("floor", "grit")] + st.OBJ["crate"]
    for nm, at, watts, on in (("amber_face", c + f * 0.10 + up * 0.08, 2.4, who.objects), ("amber_right", c + f * 0.02 + right * 0.40 + up * 0.22, 2.4, who.objects),
                              ("amber_left", c + f * 0.05 - right * 0.40 + up * 0.18, 2.0, who.objects), ("amber_floor", c + f * 0.42 - up * 0.10, 4.5, room)):
        q = _light(nm, "POINT", at, AMBER, shadow_soft_size=0.05)
        q.visible_glossy = False
        q["watts"] = watts
        _linked(q, "receiver", nm + " on", on)
        G["amber"].append(q)
    G["teen"] = who.objects
    for q in G["rim"]:
        _linked(q, "receiver", q.name + " on her", who.objects)
    for coll in G["stop"]:
        for o in who.objects:
            coll.objects.link(o)
    return who


def which_camera():
    cam = bpy.context.scene.camera
    return cam.get("stage_camera") if cam is not None else None


def apply_camera(name):
    if name not in LIGHT:
        return
    L, cam = LIGHT[name], CAMERAS[name]
    az, el = (math.radians(v) for v in L["moon"])
    _aim(G["moon"], (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), -math.sin(el)))
    _aim(G["air"], (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), -math.sin(el)))
    G["moon"].data.energy = L["sun"]
    G["air"].data.energy = L.get("air", 0.0)
    G["spill"].data.energy = L["spill"]
    G["glow"].data.energy = L["glow"]
    G["rake"].data.energy = L.get("rake", 0.0)
    for o in G["rim"]:
        o.data.energy = o["share"] * L.get("rim", 0.0) if G.get("teen") else 0.0
    st.OBJ["gobo_top"].location.z = st.OBJ["gobo_top"].get("z0", st.OBJ["gobo_top"].location.z) + L.get("lift", 0.0)
    G["haze"].hide_render = L["haze"] <= 0
    G["haze"].active_material.node_tree.nodes["Principled Volume"].inputs["Density"].default_value = L["haze"]
    mt.M["window glass"].node_tree.nodes["glow"].outputs[0].default_value = L.get("pane", 1.5)
    show = L["show"]
    for key, obs in (("crate", st.OBJ["crate"]), ("column", st.OBJ["column"]), ("phone", st.OBJ["phone"]), ("fibres", [st.OBJ["fibres"]]), ("card", [G["card"]]),
                     ("teen", G.get("teen", []))):
        for o in obs:
            o.hide_render = key not in show
    on = cam.get("state") == "on"
    mt.M["phone screen"].node_tree.nodes["screen_strength"].outputs[0].default_value = SCREEN_ON if on else 0.0
    st.OBJ["phone_light"].data.energy = 0.25 * SCREEN_SPILL if on else 0.0
    G["halo"].data.energy = SCREEN_SPILL if on else 0.0
    for o in G.get("amber", []):
        o.data.energy = o["watts"] * L.get("amber", 0.0) if "teen" in show else 0.0
    for o in [G["moon"], G["air"], G["glow"], G["spill"], G["rake"], *G["rim"], G["halo"], st.OBJ["phone_light"], *G.get("amber", [])]:
        o.hide_render = o.data.energy <= 0.0
    sc = bpy.context.scene
    sc.cycles.seed, sc.cycles.use_animated_seed = 7, False
    sc.cycles.sample_clamp_indirect = 4.0
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH"), ("denoising_input_passes", "RGB_ALBEDO_NORMAL")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    if "teen" in show and G.get("teen"):
        figure_box(name)


def figure_box(name):
    """Print where she sits in the frame (fractions, from the top left), for the split crop and the size limit."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    q, dg = [], bpy.context.evaluated_depsgraph_get()
    for o in (o.evaluated_get(dg) for o in G["teen"]):                 # as posed: the stored body is not
        pts, step = ([v.co for v in o.data.vertices], 23) if o.type == "MESH" else ([p.position for p in o.data.points], 97) if o.type == "CURVES" else ([], 1)
        q += [world_to_camera_view(sc, sc.camera, o.matrix_world @ Vector(p)) for p in pts[::step]]
    x, y = [p.x for p in q], [1 - p.y for p in q]
    print(f"BASEMENT {name}: figure x {min(x):.3f}-{max(x):.3f}, y {min(y):.3f}-{max(y):.3f}, height {max(y) - min(y):.3f} of the frame", flush=True)


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(*args, **kw):
        apply_camera(which_camera())
        kw["noise_threshold"] = min(kw.get("noise_threshold", 0.03), 0.02)
        return orig(*args, **kw)
    render._orig = orig
    sk.render = render


def build(cast=True):
    st.build(P_YAW)
    st.fibres(st.blanket_world(*st.PHONE_LOCAL))
    lights()
    if cast:
        teen()
    for nm, at in (("focus_teen", (0.06, 0.02, 0.60)), ("focus_wall", (-2.45, -0.95, 0.10))):
        e = bpy.data.objects.new(nm, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = at
    install_hook()


def frame_metadata(name, scene, res):
    if not name.startswith("phone"):
        return None
    out = sk.screen_frame_metadata(name, scene, res, st.OBJ["screen"])
    out.pop("matte"), out.pop("glass")
    c = out["corners"]
    q = world_to_camera_view(scene, scene.camera, st.OBJ["screen"].matrix_world.translation)
    out["screen_centre"] = [round(q.x, 4), round(1 - q.y, 4)]
    out["state"] = CAMERAS[name]["state"]
    return out
