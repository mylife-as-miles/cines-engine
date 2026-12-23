"""Stage: a bare basement at night (V2 01.02, 03.04, 05.02-05.03, 07.03-07.07).

Poured concrete in damp green-blue and dry ochre-grey, one wall under old mint-green paint that flakes off it, a worn
trowelled slab, joists, one rusted drain pipe, and one small high window: the same frosted ground-level window as
house_exterior.window, seen from inside. The window is the only light. The moon outside is blue-green; its light falls
through the panes as one soft patch, and the rimed glass glows. The room holds a low pine crate and a folded ochre wool
blanket with a dull red stripe. The room is nearly one colour: she and the blanket are the exceptions. Nothing in it stages harm: no bed, no restraint, no lock, nothing blade- or
pen-shaped. The film's orange (AMBER) only from her phone, in call and call_wide; the phone camera's lit screen glows neutral white because
gfx/phone_status.html is laid on it.

Dial (environment):
  PHONE=dark (default) | on | signal    the camera `phone` only: black glass, or the display an even neutral white with its spill
                               on the wool. Camera, lens, seed and every other light are the same, so the two register.

Cameras (beat):
  phone       05.02, 05.03: the slab phone face up on the folded blanket, the display's centre at frame point (0.50, 0.56)
              at the size of the river phone in canyon_river.water_close (same lens and distance), but square to the
              frame, its top up, so the glyph of phone_status stands upright. Outputs color_phone_dark, _on, _signal;
              corners in color_phone_*.corners.json
  phone_dark, phone_on, phone_signal   the same camera with the state in its name, so one build renders all; phone_signal is
              phone_on with the light on the wool in the film's orange (the display itself stays white for the compositor)
  phone_close_dark, phone_close_on, phone_close_signal   05.02: the same phone and wool from near, low and oblique, for the
              sign that stands up out of the glass (gfx3/shots_phone.py mixes the three pixel by pixel): the phone turned a
              little, its display 0.40 of the frame's width; the display and its halo are those of phone_on and phone_signal. One
              camera, seed and set-up for all three (basement_room_close.py); corners in color_phone_close_*.corners.json
  call        01.02, 07.03, 07.06, and the right half of split_frame "ends": she sits on the slab, seen from behind over
              her right shoulder, 0.30 of the frame's height, hood down, head bowed over the phone her body hides. Its
              orange edges her hair, shoulder, sleeve and knee and just reaches the slab and the crate before her. Output color_call
  call_wide   07.04: further back and lower, the bare room round her. Output color_call_wide
  wall        03.04: the empty corner, the folded blanket on the slab with one corner turned back, the window's two panes of
              moonlight lying across it; no figure, no phone, no crate, nothing orange. Output color_wall

    <bpy python> -I scenes/shoot.py -- basement_room phone_dark,phone_on,phone_signal,call,call_wide,wall out/stages/basement_room/color.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080
    python3 tools/room_queue.py add 1 basement_room phone_close_dark,phone_close_on,phone_close_signal out/stages/basement_room/color.png --res 2560x1440 --spp 24 --noise-threshold 0.03

The teen is cast_link's ("teen", "sit_floor"), never re-posed; both cameras that see her are about 150 degrees off her
front, checked in build(). The moon stands where each frame wants its patch (LIGHT), so call and wall are different hours of
the night. Geometry: basement_room_set.py; materials: basement_room_mats.py; the close camera's own set-up: basement_room_close.py.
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
import basement_room_close as cl  # noqa: E402
import basement_room_low as lo  # noqa: E402
import basement_room_mats as mt  # noqa: E402
import basement_room_night as ni  # noqa: E402
import basement_room_set as st  # noqa: E402
import basement_room_share as sh  # noqa: E402

PHONE = os.environ.get("PHONE", "dark").strip().lower()
if PHONE not in ("dark", "on", "signal"):
    raise ValueError(f"basement_room: PHONE must be dark, on or signal, not {PHONE!r}")

EXPOSURE = -0.75
MOON_RGB = (0.60, 0.86, 0.93)      # blue-green
GLOW_RGB = (0.54, 0.84, 0.91)
RAKE_RGB = (0.84, 0.93, 0.86)      # the phone frame's key: the same light off the dry ochre wall, so the wool and the slab stay warm
AMBER = (1.0, 0.30, 0.03)          # the film's reserved orange (design/COLOR_V2.md): the phone's, and nothing else's here
# the same orange as it must fall on her so that it still looks orange there: plum takes the green out of it, denim the red
AMBER_ON = {"hair": (1.0, 0.36, 0.045), "hoodie": (1.0, 0.85, 0.12), "denim": (1.0, 0.20, 0.012)}
ROOM_RGB, WOOL_RGB = (0.52, 0.86, 0.84), (0.78, 0.90, 0.90)
BACK_RGB = (0.90, 0.92, 1.0)       # the room's own light on her back: near white, so her clothes keep their colours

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
_cl, _ca = cl.camera(st.blanket_world(*st.PHONE_LOCAL, st.DISPLAY_Z))
_close = dict(loc=_cl, aim=_ca, lens=cl.LENS, focus="screen_phone", fstop=16.0, exposure=-0.6, close=True)
CAMERAS = {
    "phone": dict(_phone, state=PHONE, beat="05.02, 05.03 at the PHONE dial"),
    "phone_dark": dict(_phone, state="dark", beat="05.03: black glass"),
    "phone_on": dict(_phone, state="on", beat="05.02: lit, no signal yet: a white glow, for gfx/phone_status.html noservice"),
    "phone_signal": dict(_phone, state="signal", beat="05.02: the signal is there: its orange on the wool, for phone_status connected"),
    "phone_close_dark": dict(_close, state="dark", beat="05.02: black glass, the window in it"),
    "phone_close_on": dict(_close, state="on", beat="05.02: a white display, a cool light on the wool"),
    "phone_close_signal": dict(_close, state="signal", beat="05.02: a white display, the film's orange on the wool"),
    "phone_low": dict(lo.camera(), state="dark", beat="05.02: the other phone, dark, from low beside the blanket"),
    "phone_low_lit": dict(lo.camera(), state="lit", beat="05.02: the same picture, its screen lit in the signal's orange"),
    "call": dict(loc=behind(210, 4.4, 0.95), aim=(-0.42, -0.2, 0.93), lens=35, focus="focus_teen", fstop=2.8,
                 beat="01.02, 07.03, 07.06, 07.07 (split right)"),
    "call_lit": dict(loc=behind(210, 4.4, 0.95), aim=(-0.42, -0.2, 0.93), lens=35, focus="focus_teen", fstop=2.8, light_only=True,
                     beat="01.05: the finished call, the phone in her hands lit (to be rendered without --deliver)"),
    "play_night": dict(loc=behind(208, 2.62, 0.56), aim=(-0.225, 0.073, 0.62), lens=32, focus="focus_teen", fstop=2.4, exposure=ni.PLAY_EXPOSURE, night="none",
                       beat="01.02: the trace of night from the window alone"),
    "call_wide": dict(loc=behind(211, 5.5, 0.45), aim=(-0.55, -0.2, 0.80), lens=27, focus="focus_teen", fstop=4.0, beat="07.04"),
    "wall": dict(loc=(-0.35, 1.0, 0.85), aim=(-2.55, -1.45, 0.92), lens=22.5, focus="focus_wall", fstop=5.6, beat="03.04"),
}

for _k, _w in (("on", "lit"), ("off", "dark"), ("signal", "in the film's orange (09.03)")):    # basement_room_share.py: over her shoulder, the page in her hand
    CAMERAS["share" if _k == "on" else "share_" + _k] = dict(sh.camera(TURN), share=_k, beat="06.04: the page, " + _w)
for _k in ni.COLOR:
    CAMERAS[f"play_night_s_{_k}"] = dict(CAMERAS["play_night"], night=_k, beat=f"01.02: the same, and the phone's light in {_k}")

# per camera: the moon's way through the window (azimuth the light travels, from +Y toward +X; elevation), its strength;
# lift: how far the opening the moon comes through is raised at its top, so the pool on the slab has some depth; the
# window's own glow (W) and what it sheds on its own wall; rim: the same window on her alone, from behind; the haze and the moon's strength in it; what is in the room
LIGHT = {
    "phone": dict(moon=(-32.0, 52.0), sun=0.0, glow=95.0, spill=0.0, haze=0.0, rake=175.0, edge=5.0, show=("phone", "fibres", "card")),
    "call": dict(moon=(30.0, 38.0), sun=15.0, lift=0.12, glow=225.0, spill=85.0, spill_x=0.75, rim=620.0, back=150.0, room=38.0, wool=80.0, haze=0.013, air=185.0,
                 show=("crate", "teen"), amber=1.0),
    "call_wide": dict(moon=(30.0, 38.0), sun=19.0, lift=0.12, glow=310.0, spill=112.0, spill_x=0.75, rim=720.0, back=180.0, room=50.0, wool=110.0, haze=0.0125, air=195.0,
                      show=("crate", "teen", "column"), amber=1.15),
    "wall": dict(moon=(-32.0, 57.0), sun=12.0, lift=0.34, glow=168.0, spill=84.0, room=20.0, haze=0.011, air=170.0, show=()),
}
for _k in ("phone_dark", "phone_on", "phone_signal"):
    LIGHT[_k] = LIGHT["phone"]
for _k in ("phone_close_dark", "phone_close_on", "phone_close_signal"):
    LIGHT[_k] = dict(LIGHT["phone"], rake=0.0, edge=0.0, show=("phone",))      # its lamps are basement_room_close's
for _k in ("phone_low", "phone_low_lit"):          # looking away from the window; the rest of its lamps are basement_room_low's
    LIGHT[_k] = dict(moon=(10.0, 35.0), sun=14.0, lift=0.10, glow=60.0, spill=0.0, room=14.0, haze=0.0125, air=170.0, edge=1.5, show=("crate", "column", "phone"))
LIGHT["call_lit"] = dict(moon=(30.0, 38.0), sun=0.0, glow=0.0, spill=0.0, haze=0.0, pane=0.0, show=("crate", "teen"), amber=1.0)
LIGHT["play_night"] = dict(moon=(30.0, 38.0), sun=0.0, glow=30.0, spill=10.0, spill_x=0.75, rim=60.0, back=9.0, room=5.0, wool=6.0, haze=0.0, pane=0.16, tone=ni.NIGHT,
                           show=("crate", "teen"))
for _k in ni.COLOR:
    LIGHT[f"play_night_s_{_k}"] = LIGHT["play_night"]
LIGHT["share"] = LIGHT["share_off"] = LIGHT["share_signal"] = LIGHT["play_night"]
LOW_SCREEN = (0.35, 0.30)                        # there the lit display as a lamp, and its halo (W), white: laid on in the signal's orange
SCREEN_ON = 1.5                                  # the lit display's emission: always neutral white (the compositor multiplies it by the status page)
SPILL = {"on": (0.30, (0.93, 0.97, 1.0)), "signal": (0.85, AMBER)}        # the light it throws on the wool (W, colour)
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
                colour=(0.80, 1.0, 0.98))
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
    s["x0"] = s.location.x
    _linked(s, "receiver", "window wall", [o for o in bpy.data.objects if o.name.startswith("wall_win")])
    G["spill"] = s
    # the window on her alone, from a little further round than the opening itself, so that it draws an edge the camera can
    # see; a third as much from the other side, off the bare wall; and the room itself on her back (its own strength, `back`)
    G["rim"] = []
    for nm, at, share, size in (("window_rim", (-2.3, -1.3, 2.2), 1.0, 0.16), ("wall_rim", (2.3, -1.3, 2.1), 0.28, 0.30), ("room_fill", (2.0, 2.8, 2.3), 0.0, 0.5)):
        q = _light(nm, "POINT", at, BACK_RGB if nm == "room_fill" else GLOW_RGB, shadow_soft_size=size)
        q.visible_glossy = False
        q["share"] = share
        G["rim"].append(q)
    # what the window's light becomes after it has been round the room: one wide weak source high behind the camera
    m = _light("room_bounce", "AREA", (0.3, 3.4, 2.25), ROOM_RGB, shape="RECTANGLE", size=4.2, size_y=3.0)
    _aim(m, (-0.10, -0.80, -0.60))
    m.visible_glossy = m.visible_volume_scatter = False
    G["room"] = m
    # the window on the blanket alone, where it lies under the sill out of the moon: enough to see its two colours
    w = _light("window_on_wool", "POINT", (xm + 0.15, st.WY + 0.55, 1.9), WOOL_RGB, shadow_soft_size=0.22)
    w.visible_glossy = w.visible_volume_scatter = False
    _linked(w, "receiver", "wool only", [st.OBJ["blanket"]])
    G["wool"] = w
    # the phone frame's key: the window's light coming in low across the wool, from the frame's upper left
    at = st.blanket_world(*st.PHONE_LOCAL, 0.0)
    d = Vector((0.66, -0.75, 0.0)).normalized()
    r = _light("window_rake", "SPOT", at + d * 1.28 + Vector((0, 0, 0.82)), RAKE_RGB, spot_size=math.radians(33), spot_blend=0.85, shadow_soft_size=0.05)
    _aim(r, at + Vector((0.05, -0.05, 0.05)) - r.location)
    G["rake"] = r
    # a strip low on the window's side, only for the phone's metal band: the line of light along its edge
    e = _light("phone_edge", "AREA", at + Vector((0.45, -0.95, 0.52)), GLOW_RGB, shape="RECTANGLE", size=0.90, size_y=0.12)
    _aim(e, at + Vector((0, 0, 0.09)) - e.location)
    _linked(e, "receiver", "phone band", [o for o in st.OBJ["phone"] if o.name != "screen_phone"])
    G["edge"] = e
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
    a["watts"] = 1.5
    G["amber"] = [a]
    # the same glow where it leaves her: under the bowed head; as an edge along her hair, shoulder, sleeve and knee; and past
    # her shins on the slab and the crate (each a small lamp nobody sees, lighting only what it is named for). None of the edge
    # lamps lights her skin: a lit ear or cheek would be the one feature in the frame
    f = who.front()
    right, up = Vector((f.y, -f.x, 0.0)), Vector((0, 0, 1))
    on = {"hair": [o for o in who.objects if o.type == "CURVES" or "scalp" in o.name], "hoodie": [o for o in who.objects if "hoodie" in o.name],
          "denim": [o for o in who.objects if "trousers" in o.name or "shoes" in o.name],
          "slab": [o for o in bpy.data.objects if o.name in ("floor", "grit")], "crate": st.OBJ["crate"]}
    for nm, k, ahead, side, high, watts in (("face_hair", "hair", 0.10, 0.0, 0.08, 6.0), ("face_cloth", "hoodie", 0.10, 0.0, 0.08, 9.0), ("face_denim", "denim", 0.10, 0.0, 0.08, 9.0),
                                            ("edge_hair", "hair", 0.26, 0.30, 0.26, 12.0), ("edge_sleeve", "hoodie", 0.10, 0.46, 0.14, 20.0),
                                            ("edge_sleeve_far", "hoodie", 0.30, -0.38, 0.10, 12.0), ("edge_knee", "denim", 0.22, 0.30, -0.02, 14.0),
                                            ("floor", "slab", 0.42, 0.0, -0.10, 28.0), ("crate", "crate", 0.42, 0.0, -0.02, 8.0)):
        q = _light("amber_" + nm, "POINT", c + f * ahead + right * side + up * high, AMBER_ON.get(k, AMBER), shadow_soft_size=0.05)
        q.visible_glossy = q.visible_volume_scatter = False      # (in the haze their orange would only grey the blue-green)
        q["watts"] = watts
        _linked(q, "receiver", q.name + " on", on[k])
        G["amber"].append(q)
    G["teen"], G["who"] = who.objects, who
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
    G["spill"].location.x = G["spill"].get("x0", G["spill"].location.x) + L.get("spill_x", 0.0)
    G["room"].data.energy = L.get("room", 0.0)
    G["edge"].data.energy = L.get("edge", 0.0)
    G["wool"].data.energy = L.get("wool", 0.0)
    G["glow"].data.energy = L["glow"]
    G["rake"].data.energy = L.get("rake", 0.0)
    tone = L.get("tone")                                    # without a moon the window is a deeper blue
    for o, rgb in ((G["glow"], GLOW_RGB), (G["spill"], GLOW_RGB), (G["room"], ROOM_RGB), (G["wool"], WOOL_RGB), *((q, BACK_RGB if q.name == "room_fill" else GLOW_RGB) for q in G["rim"])):
        o.data.color = tone or rgb
    for o in G["rim"]:
        o.data.energy = (L.get("back", 0.0) if o.name == "room_fill" else o["share"] * L.get("rim", 0.0)) if G.get("teen") else 0.0
    st.OBJ["gobo_top"].location.z = st.OBJ["gobo_top"].get("z0", st.OBJ["gobo_top"].location.z) + L.get("lift", 0.0)
    G["haze"].hide_render = L["haze"] <= 0
    G["haze"].active_material.node_tree.nodes["Principled Volume"].inputs["Density"].default_value = L["haze"]
    mt.M["window glass"].node_tree.nodes["glow"].outputs[0].default_value = L.get("pane", 1.5)
    show = L["show"]
    for key, obs in (("crate", st.OBJ["crate"]), ("column", st.OBJ["column"]), ("phone", st.OBJ["phone"]), ("fibres", [st.OBJ["fibres"]]), ("card", [G["card"]]),
                     ("teen", G.get("teen", []))):
        for o in obs:
            o.hide_render = key not in show
    spill, tint = SPILL.get(cam.get("state"), (0.0, (1.0, 1.0, 1.0)))
    on = spill > 0.0
    mt.M["phone screen"].node_tree.nodes["screen_strength"].outputs[0].default_value = SCREEN_ON if on else 0.0
    close, low = cam.get("close", False), cam.get("low", False)
    if low and not lo.OBJ:
        lo.build(_light, _linked, _aim)
    if close and not cl.OBJ:
        cl.build(st.blanket_world(*st.PHONE_LOCAL)[:2], st.OBJ, _light, _linked, GLOW_RGB, RAKE_RGB)
    cl.show(close)
    mt.M["phone screen"].node_tree.nodes["corner_cut"].outputs[0].default_value = float(close)
    st.OBJ["blanket"].hide_render = close or low           # (the close camera has it yarn by yarn)
    bpy.data.objects["phone"].rotation_euler.z = P_YAW + (math.radians(cl.HEAD) if close else 0.0)
    lo.show(low)
    st.OBJ["phone_light"].data.energy, G["halo"].data.energy = LOW_SCREEN if low else (0.25 * spill, spill)
    st.OBJ["phone_light"].data.color = G["halo"].data.color = tint
    for o in G.get("amber", []):
        o.data.energy = o["watts"] * L.get("amber", 0.0) if "teen" in show else 0.0
    for o in [G["moon"], G["air"], G["glow"], G["spill"], G["room"], G["rake"], G["edge"], G["wool"], *G["rim"], G["halo"], st.OBJ["phone_light"], *G.get("amber", [])]:
        o.hide_render = o.data.energy <= 0.0
    if low:
        on = lambda *k: [o for o in (G[n] for n in k) if not o.hide_render]                                    # noqa: E731
        lo.groups(dict(shaft=on("moon", "air"), key=on("edge"), room=[*on("glow", "room"), st.OBJ["glass"]]), G["halo"], st.OBJ["phone_light"])
    night, only = cam.get("night"), cam.get("light_only", False)
    if night and not ni.G:
        ni.build(G["who"], st.WY, _light, _linked, _aim)
    ni.show(bool(night))
    if night:
        ni.play_groups(G["glow"], [o for o in (G["spill"], G["room"], G["wool"], *G["rim"]) if not o.hide_render], st.OBJ["glass"])
    if cam.get("share") and not sh.G:
        sh.build(G["who"], TURN, _light, _linked, _aim)
    sh.show(bool(cam.get("share")))
    sc = bpy.context.scene
    sc.cycles.seed, sc.cycles.use_animated_seed = 7, False
    sc.cycles.sample_clamp_indirect = 4.0
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH"), ("denoising_input_passes", "RGB_ALBEDO_NORMAL")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    if "teen" in show and G.get("teen") and not cam.get("share"):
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
        name = which_camera()
        apply_camera(name)
        if CAMERAS.get(name, {}).get("low"):                       # (one render in light layers for its two states)
            return lo.render(CAMERAS[name]["state"], *args, **kw)
        if CAMERAS.get(name, {}).get("share"):
            return sh.render(CAMERAS[name]["share"], G["glow"], [o for o in (G["spill"], G["room"], G["wool"], *G["rim"]) if not o.hide_render], st.OBJ["glass"], *args, **kw)
        if CAMERAS.get(name, {}).get("night"):
            return ni.play(CAMERAS[name]["night"], *args, **kw)
        if CAMERAS.get(name, {}).get("light_only"):
            return ni.call_lit(G["amber"], os.path.join(HERE, "..", "..", "out", "stages", "basement_room", "color_call.png"), *args, **kw)
        return orig(*args, **kw)
    render._orig = orig
    sk.render = render


def build(cast=True):
    st.build(P_YAW)
    st.fibres(st.blanket_world(*st.PHONE_LOCAL))
    lights()
    if cast:
        teen()
    for nm, at in (("focus_teen", (0.06, 0.02, 0.60)), ("focus_wall", (-2.45, -0.95, 0.10)), ("focus_low", lo.focus_at()), ("focus_page", sh.world(TURN, sh.PHONE))):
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
