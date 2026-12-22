"""Stage: the other family's home at night (Ch 01 "One call", Ch 06 "The Other Player"): a parent on the phone, and the
other player's desk with nobody at it.

An ordinary house, lived in and impossible to place: no window shows an outside, no pictures, no names, no words, no badges.
The other player is a child and is never in any frame, nor is a trace of who they are: an empty chair and a lit
screen stand for them. The parent is an adult seen only from behind (cast_link). Nobody here is accused of anything.

Full colour (design/COLOR_V2.md). Kitchen: sage cabinets, cream and blue-green tile, honey oak, a red kettle; pale-gold light
under the wall cabinets, blue night at the window over the sink. Hallway: terracotta-pink walls, a blue and red runner, a green
jacket and a mustard scarf on low pegs; a pale-gold lamp, a blue window beyond the far door. Den: indigo, a violet-to-cyan strip along the desk,
nothing orange. The signal's deep orange is on the phone only: the call's glow on the parent's hair, shoulders and the
table (parent_call), and the hair of light under the phone lying face down (table).

Cameras (beat):
  parent_call  v2-01-06, v2-07-03, v2-07-11 (left half of the split screen): from the hall through the doorway, seated eye line:
               the parent at the kitchen table from behind, the phone in both hands hidden by the head, its amber on the
               hair's edge, the shoulders and the table; the lit tiles behind the head, the blue window to the right
  table        v2-06-04: the same table, nobody, from the worktop's side: the phone face down in the near third, a thin amber line under it;
               the chair pushed back and turned, against the light from the hall
  parent       v2-06-07: the hallway: the parent standing with the slab phone at the ear, a lamp beyond
  screen       v2-06-01: the desk: the monitor (`screen_monitor`) with a soft picture of nothing on it, the office chair
               pulled out and turned aside, empty; the light strip along the desk

    <bpy python> -I scenes/shoot.py -- gamer_room <cam|a,b|all> out.png [--res 960x540 --spp 24] [--nocast]

Three small sets share the origin (gamer_room_set.py); a wrapper on setkit.render shows one of them per camera with its
people, light levels and haze. The parent's two poses are two placements of cast_link: the seated one is
renamed after it is placed so that the standing one can follow. The kitchen's chair and table are built to the sizes the
seated clothes were draped against. color_screen.png gets color_screen.corners.json (the monitor's corners; shoot.py
writes it for names that start with final_ or color_, and it holds for any render of that camera).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import cast_link  # noqa: E402
import gamer_room_set as st  # noqa: E402
import gamer_room_props as pr  # noqa: E402
import gamer_room_ear as er  # noqa: E402

EXPOSURE = -1.2
# the furniture the seated figure was draped against: (min, max) of the table's top and of the seat, metres
TABLE = ((-0.562, -0.994, 0.627), (0.638, -0.194, 0.657))
SEAT = ((-0.23, -0.191, 0.327), (0.23, 0.229, 0.367))
PHONE_DOWN = (0.04, -0.56, 24.0)             # the phone on the table: x, y, turn
CHAIR_BACK = (0.13, 0.66, 180.0 - 34.0)      # the chair pushed back from the table (camera `table`)
CHAIR_IN = (0.0, 0.019, 180.0)               # the same chair with the parent on it

STAND_TURN = -8.0         # the head hides the phone hand; sleeve and elbow alone say "on a call". Past -14 the grip shows, past +12 the arm is lost

CAMERAS = {
    "parent_call": dict(zone="kitchen", loc=(0.34, 2.72, 1.15), aim=(0.035, -0.10, 0.93), lens=64, focus="fx_hair", fstop=2.8,
                        beat="v2-01-06, v2-07-03, v2-07-11", who="call"),
    "table": dict(zone="kitchen", loc=(-0.56, -1.50, 1.22), aim=(0.035, 0.02, 0.635), lens=46, focus="fx_phone", fstop=4.0,
                  beat="v2-06-04", who=None),
    "parent": dict(zone="hall", loc=(-0.34, 2.95, 1.42), aim=(-0.20, 0.0, 1.17), lens=47, focus="fx_stand", fstop=2.8,
                   beat="v2-06-07", who="stand"),
    "ear": dict(zone="hall", also=("ear",), loc=(0.00, -0.355, 1.60), aim=(-0.125, -1.30, 1.545), lens=85, focus="fx_ear", fstop=3.2,
                beat="v2-06-08", who="stand"),
    "screen": dict(zone="den", loc=(0.05, -3.45, 0.96), aim=(0.135, 0.80, 0.765), lens=78, focus="fx_screen", fstop=5.6,
                   beat="v2-06-01", who=None),
}
# where the small things on the table stand, per camera (x, y, turn)
SPOTS = {"k_mug": {"parent_call": (0.545, -0.47, 150), "table": (0.37, -0.29, 205)},
         "k_post": {"parent_call": (-0.38, -0.50, 14), "table": (-0.34, -0.38, 24)}}
# watts per light and camera; a light that is not listed for a camera is off
WATTS = {
    "parent_call": {"k_under0": 7.5, "k_under1": 4.6, "k_win": 18.0, "k_side": 38.0, "k_open": 7.5, "k_hair": 7.0, "k_thru": 1.3, "k_fill": 9.0, "k_amb_face": 2.5, "k_amb_rim": 12.0, "k_amb_cloth": 170.0, "k_amb_pool": 66.0},
    "table": {"k_under0": 2.6, "k_under1": 1.4, "k_win": 62.0, "k_chair": 24.0, "k_hall": 125.0, "k_hallwall": 14.0, "k_fill": 14.0, "k_leak": 0.085},
    "parent": {"h_lamp": 48.0, "h_end": 60.0, "h_back": 34.0, "h_fill": 9.0, "h_top": 13.0, "h_rim": 60.0, "h_hair": 9.0, "h_hand": 0.5, "h_pegs": 9.0},
    "ear": {"e_key": 16.0, "e_win": 45.0, "e_shade": 4.0, "e_lamp": 8.0},
    "screen": {"d_hall": 260.0, "d_fill": 18.0, "d_chair": 20.0, "d_books": 3.0, "d_up": 2.0, "d_dn": 1.3, "d_glow": 1.8},
}
HAZE = {"kitchen": (0.004, (0.80, 0.86, 1.0)), "hall": (0.006, (1.0, 0.86, 0.76)), "den": (0.004, (0.70, 0.62, 1.0))}
_CAST = {}


# ---------------------------------------------------------------- people
def people():
    """The seated parent, renamed out of the way, then the standing one."""
    call = cast_link.place("parent", "call_hold")
    screen, normal, size = call.screen_world()
    f = call.furniture
    print(f"GAMERROOM furniture of the seated parent: {f}", flush=True)
    for want, key in ((TABLE, "table"), (SEAT, "seat")):
        got = [v for k, v in f.items() if key in k.lower() and "leg" not in k.lower()]
        if got and max(abs(a - b) for p, q in zip(want, got[0]) for a, b in zip(p, q)) > 0.004:
            raise ValueError(f"the {key} is {want}, but the clothes were draped against {got[0]}")
    _CAST["call"] = dict(objects=list(call.objects), screen=(screen, normal, size), phones=[o.name for o in call.phones])
    mats = {s.material for o in call.objects for s in o.material_slots if s.material}
    for o in call.objects:
        o.name = "call " + o.name
    for m in mats:
        m.name = "call " + m.name
    c = bpy.data.collections.get("cast parent")
    if c:
        c.name = "cast parent call"
    who = cast_link.place("parent", "stand", turn_deg=STAND_TURN)
    _CAST["stand"] = dict(objects=list(who.objects), screen=who.screen_world())


# ---------------------------------------------------------------- lights (watts are set per camera)
def lights():
    G, N, B, A = st.GOLD, st.NIGHT, st.SHADE, st.AMBER
    u, k = st.UP, st.KIT
    # the strips under the wall cabinets, one each side of the window; the window's own light
    for i, (x0, x1) in enumerate(((st.SLOT[1], st.CTR["x1"]), (st.CTR["x0"], st.SLOT[0]))):
        st.area(f"k_under{i}", ((x0 + x1) / 2, u["y"] - 0.045, u["z0"] - 0.014), (x1 - x0 - 0.12, 0.03), 1.0, G, 170, aim=((x0 + x1) / 2, u["y"] - 0.21, 0.90))
    wx = (st.KWIN["x0"] + st.KWIN["x1"]) / 2
    st.area("k_win", (wx, k["y0"] + 0.05, 1.32), (0.56, 0.44), 1.0, N, 180, aim=(wx + 0.25, 0.6, 0.75))
    st.area("k_side", (1.80, 0.70, 1.80), (0.5, 1.0), 1.0, (0.50, 0.70, 1.0), 120, aim=(0.05, 0.0, 0.90))
    # the same side light again for the fridge and the cabinets at frame left only: half a stop more, so they stay readable
    st.area("k_open", (1.80, 0.70, 1.80), (0.5, 1.0), 1.0, (0.70, 0.84, 1.0), 150, aim=(1.0, -1.3, 0.90))
    st.link_light("k_open", [o for o in st.ZONES["kitchen"] if o.type in ("MESH", "CURVE") and (o.name.startswith("k_fr_") or (
        o.name.startswith(("k_dw", "k_bd", "k_ud")) and sum(c[0] for c in o.bound_box) / 8 + o.matrix_world.translation.x > 0.35))])
    st.area("k_fill", (-0.2, -0.4, 2.40), (2.6, 2.6), 1.0, N, 180, aim=(-0.2, -0.4, 0.0))
    st.area("k_hall", (0.10, 2.25, 2.32), (0.34, 0.34), 1.0, G, 180, aim=(0.08, 0.6, 0.4))
    # the hall's light on the pushed-back chair's near side, so its posts and rail have an edge
    st.area("k_chair", (-0.62, 1.22, 1.45), (0.25, 0.7), 1.0, G, 150, aim=(CHAIR_BACK[0], CHAIR_BACK[1], 0.62))
    st.link_light("k_chair", [o for o in st.ZONES["kitchen"] if o.name.startswith("k_chair") and o.type == "MESH"])
    st.area("k_hallwall", (0.10, 2.0, 2.36), (0.5, 0.3), 1.0, G, 160, aim=(0.10, 2.86, 1.1))
    # hallway
    lx, ly = st.HAL["x0"] + 0.135, -1.34
    st.point("h_lamp", (lx, ly, 1.145), 1.0, G, 0.045)
    st.area("h_end", (-0.86, -4.70, 1.55), (0.8, 1.0), 1.0, N, 180, aim=(-0.55, -3.3, 0.9))        # the far window's light
    st.area("h_back", (0.40, 3.1, 2.0), (0.5, 0.9), 1.0, N, 130, aim=(0.0, 0.0, 1.15))
    st.area("h_fill", (-0.15, 0.2, 2.40), (1.0, 4.5), 1.0, N, 180, aim=(-0.15, 0.2, 0.0))
    # the hall's ceiling light, out of frame just beyond the parent: it tops the hair and shoulders; the lamp's own rim on the raised arm
    st.area("h_top", (-0.12, -0.75, 2.40), (0.34, 0.34), 1.0, G, 170, aim=(-0.10, -0.35, 0.0))
    st.area("h_rim", (lx + 0.03, ly + 0.10, 1.28), (0.16, 0.22), 1.0, G, 180, aim=(-0.05, 0.0, 1.25))
    if "stand" in _CAST:
        folk_ = [o for o in _CAST["stand"]["objects"] if o.type != "EMPTY"]
        st.link_light("h_rim", folk_)
        st.area("h_hair", (0.44, 0.95, 2.20), (0.25, 0.5), 1.0, G, 120, aim=(-0.03, 0.02, 1.52))       # a sheen on the crown
        st.link_light("h_hair", [o for o in folk_ if "hair" in o.name.lower()])
        # warm light on the back of the raised hand (skin only, a narrow beam along the camera's line): it lay in blue shade and ran into the hair
        st.area("h_hand", (-0.26, 1.05, 1.50), (0.10, 0.10), 1.0, G, 20, aim=(-0.135, -0.05, 1.52))
        st.link_light("h_hand", [o for o in folk_ if "body" in o.name.lower()])
        for n in ("h_lamp", "h_top"):            # the parent's shadow on the wall read as a second person in the hall
            st.no_shadow_from(n, folk_)
    er.lights()
    # the lamp's light come back off the opposite wall, on the pegs only
    st.area("h_pegs", (0.40, 0.75, 1.55), (0.3, 0.9), 1.0, (1.0, 0.80, 0.56), 120, aim=(st.HAL["x0"], 0.42, 0.95))
    st.link_light("h_pegs", [o for o in st.ZONES["hall"] if o.name.startswith(("h_jacket", "h_scarf", "h_bag", "h_peg", "h_rail")) and o.type in ("MESH", "CURVE")])
    # den: moonlight through a door left ajar behind the camera (a real slit, so its edges are a door's), a blue-violet ambient
    st.point("d_hall", (-0.95, -3.55, 1.70), 1.0, (0.42, 0.50, 1.0), 0.012)
    st.area("d_fill", (0.0, -0.6, 2.40), (2.6, 2.6), 1.0, (0.34, 0.36, 1.0), 180, aim=(0.0, -0.6, 0.0))
    # the light strip along the desk's back edge: short lamps in its own colours, half of them washing up the wall, half down behind the desk
    d, wall = st.DESK, st.DEN["y1"]
    for i in range(6):
        t = (i + 0.5) / 6
        x = d["x0"] + 0.06 + t * (d["x1"] - d["x0"] - 0.12)
        c = tuple(a + (b - a) * t for a, b in zip(*st.WASH))
        st.area(f"d_up{i}", (x, d["y1"] - 0.035, d["top"] + 0.030), (0.25, 0.012), 1.0, c, 180, aim=(x, wall + 0.05, d["top"] + 0.40))
        st.area(f"d_dn{i}", (x, d["y1"] - 0.035, d["top"] - 0.085), (0.25, 0.012), 1.0, c, 180, aim=(x, wall + 0.04, 0.25))
    st.area("d_books", (0.10, -0.10, 1.75), (0.4, 0.3), 1.0, (0.86, 0.88, 1.0), 120, aim=(0.52, 1.0, 1.12))
    st.link_light("d_books", [o for o in st.ZONES["den"] if o.name.startswith(("d_book", "d_shelf")) and o.type == "MESH"])
    st.area("d_chair", (-1.25, -1.10, 1.55), (0.4, 0.9), 1.0, (0.72, 0.80, 1.0), 110, aim=(0.42, 0.06, 0.72))
    st.link_light("d_chair", [o for o in st.ZONES["den"] if o.name.startswith("d_chair") and o.type in ("MESH", "CURVE")])
    sc = bpy.data.objects["screen_monitor"]
    bpy.context.view_layer.update()
    n = (sc.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    c = sc.matrix_world.translation
    st.area("d_glow", c + n * 0.01, pr.SCREEN, 1.0, (0.46, 0.46, 1.0), 180, aim=c + n)          # a little more of the picture's light on the keys and the chair
    # the call's amber (parent_call): the phone's own screen, a rim from just beyond the head, a pool on the table
    if "call" in _CAST:
        s, n, size = _CAST["call"]["screen"]
        folk = _CAST["call"]["objects"]
    else:
        s, n, size, folk = Vector((0.12, -0.33, 0.99)), Vector((0, 0.86, 0.5)), (0.07, 0.14), []
    st.area("k_amb_face", s + n * 0.004, (size[0] * 0.92, size[1] * 0.92), 1.0, A, 180, aim=s + n)
    # the edge glow: light that gets past the head, so it has to come from either side of it, not from behind it
    for i, dx in enumerate((0.31, -0.31)):
        # a narrow beam aimed at the shoulders: at full spread it slid past the table's edge and lit a flame-shaped patch on the hem
        st.area(f"k_amb_rim{i}", (s.x + dx, s.y - 0.14, s.z + 0.10), (0.10, 0.22), 1.0, A, 76, aim=(s.x, 0.0, s.z + 0.12))
        # the same glow for the teal cardigan alone: teal sends back no red, so the true orange came off it green
        st.area(f"k_amb_cloth{i}", (s.x + dx, s.y - 0.14, s.z + 0.10), (0.10, 0.22), 1.0, (1.0, 0.070, 0.0), 76, aim=(s.x, 0.0, s.z + 0.12))
    st.point("k_amb_pool", (s.x, s.y - 0.10, s.z - 0.02), 1.0, A, 0.05)
    if folk:
        solid = [o for o in folk if o.type != "EMPTY"]
        teal = [o for o in solid if "cardigan" in o.name.lower()]
        for i in (0, 1):
            st.link_light(f"k_amb_rim{i}", [o for o in solid if o not in teal])
            st.link_light(f"k_amb_cloth{i}", teal)
        # her hair has to read the same light brown-blonde as in the hallway. There most of it is the table lamp shining through the
        # strands (h_lamp takes no shadow from her); here a low gold light in front does the same, for the hair alone, and a weak
        # one from behind shows the crown
        hair = [o for o in solid if "hair" in o.name.lower()]
        P = [o.matrix_world @ Vector(c) for o in hair for c in o.bound_box]
        hc = Vector([(min(p[k] for p in P) + max(p[k] for p in P)) / 2 for k in range(3)])
        st.area("k_hair", hc + Vector((0.47, 0.93, 0.66)), (0.25, 0.5), 1.0, G, 120, aim=hc)
        st.link_light("k_hair", hair)
        st.area("k_thru", hc + Vector((0.0, -1.144, -0.242)), (0.3, 0.3), 1.0, G, 120, aim=hc)
        st.link_light("k_thru", hair)
        st.no_shadow_from("k_thru", solid)
    table = [o for o in st.ZONES["kitchen"] if o.name.startswith(("k_table", "k_mug", "k_post", "k_salt"))]
    st.link_light("k_amb_pool", table)
    # the face-down phone's leak on the wood: a short strip along each edge, touching only the table
    px, py, turn = PHONE_DOWN
    a = math.radians(turn)
    tz = TABLE[1][2]
    for i, (dx, dy, ln) in enumerate(((0.0385, 0, 0.135), (-0.0385, 0, 0.135), (0, 0.0768, 0.058), (0, -0.0768, 0.058))):
        x, y = px + dx * math.cos(a) - dy * math.sin(a), py + dx * math.sin(a) + dy * math.cos(a)
        nm = f"k_leak{i}"
        sz = (0.003, ln) if dx else (ln, 0.003)
        li = st.area(nm, (x, y, tz + 0.0075), sz, 1.0, A, 180)
        li.rotation_euler = (0, 0, a)
        st.link_light(nm, [bpy.data.objects["k_table_top"]])


# ---------------------------------------------------------------- per-camera hook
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


def _show(o, on):
    o.hide_render = not on
    o.hide_viewport = not on


def apply_camera(name):
    cfg = CAMERAS[name]
    sc = bpy.context.scene
    if sc.camera is not None:
        sc.camera.data.clip_start, sc.camera.data.clip_end = 0.03, 60.0
    for z, obs in st.ZONES.items():
        for o in obs:
            _show(o, z == cfg["zone"] or z in cfg.get("also", ()))
    for key, c in _CAST.items():
        for o in c["objects"]:
            o.hide_render = cfg["who"] != key
    er.apply(name == "ear")                             # the standing parent's close grip, place and hair, for that camera only
    if name == "ear" and er._S:
        for o in er._S["props"]:                        # the wide picture's phone
            o.hide_render = True
        bpy.data.objects["fx_ear"].location = er.grip()
    for o in st.ZONES["kitchen"]:                      # things that are on the table in one shot only
        if o.name.startswith("k_phone"):
            _show(o, name == "table")
    for n, spots in SPOTS.items():
        x, y, turn = spots.get(name, spots["parent_call"])
        bpy.data.objects[n].location = (x, y, TABLE[1][2])
        bpy.data.objects[n].rotation_euler = (0, 0, math.radians(turn))
    ch = bpy.data.objects["k_chair"]
    x, y, turn = CHAIR_BACK if name == "table" else CHAIR_IN
    ch.location, ch.rotation_euler = (x, y, 0.0), (0, 0, math.radians(turn))
    watts = WATTS[name]
    for n, ob in st.LIGHTS.items():
        w = watts.get(n, watts.get(n.rstrip("0123456789"), 0.0))
        ob.data.energy = w
        ob.hide_render = w <= 0.0
    bpy.context.view_layer.update()
    print(f"GAMERROOM camera {name}: beat {cfg['beat']}, set {cfg['zone']}", flush=True)


def _render(out, samples=64, res=(1920, 1080), exposure=-0.2, world=0.0, noise_threshold=None):
    """setkit.render with this stage's sampling: the denoiser fed albedo and normals with an accurate prefilter, eight
    bounces, indirect light clamped, a tighter adaptive threshold for finals."""
    import time
    sc = bpy.context.scene
    w = bpy.data.worlds.new("world")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = world
    final = res[0] >= 1280
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU"
    cy.samples = samples
    cy.seed = 5
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = (0.015 if final else 0.03) if noise_threshold is None else noise_threshold
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    cy.denoising_prefilter = "ACCURATE"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 8, 4, 3, 6
    cy.transparent_max_bounces, cy.volume_bounces = 24, 0
    cy.sample_clamp_indirect, cy.blur_glossy = 3.0, 0.5
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"
    looks = [lk.identifier for lk in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items]
    sc.view_settings.look = "AgX - Base Contrast" if "AgX - Base Contrast" in looks else "None"
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = out
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {res[0]}x{res[1]} {samples} samples: {time.time() - t0:.1f} s", flush=True)


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(out, samples=64, res=(1920, 1080), exposure=-0.2, world=0.0, noise_threshold=None):
        name = which_camera()
        apply_camera(name)
        report_camera(name, res)
        return _render(out, samples, res, exposure, world, noise_threshold)
    render._orig = orig
    sk.render = render


def frame_metadata(name, scene, resolution):
    """The monitor's corners for the compositor (camera `screen` only; the others need no sidecar)."""
    if name != "screen":
        return None
    return sk.screen_frame_metadata(name, scene, resolution, bpy.data.objects["screen_monitor"])


# ---------------------------------------------------------------- framing report (no render needed)
def marks(name):
    ob = bpy.data.objects
    if name == "screen":
        s = ob["screen_monitor"]
        return {f"screen {i}": s.matrix_world @ v.co for i, v in enumerate(s.data.vertices)} | {
            "chair back top": ob["d_chair_back"].matrix_world @ Vector((0, 0, 0.26)), "chair seat": ob["d_chair_seat"].matrix_world.translation}
    if name == "table":
        p = ob["k_phone"].matrix_world
        return {"phone": p.translation, "phone tip": p @ Vector((0, 0.075, 0)), "phone foot": p @ Vector((0, -0.075, 0)),
                "chair rail": ob["k_chair_toprail"].matrix_world.translation, "table far L": Vector((TABLE[0][0], TABLE[1][1], TABLE[1][2])),
                "table far R": Vector(TABLE[1]), "table near R": Vector((TABLE[1][0], TABLE[0][1], TABLE[1][2]))}
    if name == "parent_call":
        return {"table L": Vector(TABLE[1]), "table R": Vector((TABLE[0][0], TABLE[1][1], TABLE[1][2])),
                "phone": _CAST["call"]["screen"][0] if "call" in _CAST else Vector((0.12, -0.33, 0.99)),
                "cabinet foot L": Vector((st.CTR["x1"], st.UP["y"], st.UP["z0"])), "chair rail": ob["k_chair_toprail"].matrix_world.translation}
    return {"lamp": Vector((st.HAL["x0"] + 0.135, -1.34, 1.14)), "end door L": Vector((st.HEND["x1"], st.HAL["y0"], 1.0)),
            "end door R": Vector((st.HEND["x0"], st.HAL["y0"], 1.0)), "phone": _CAST["stand"]["screen"][0] if "stand" in _CAST else Vector((0, 0, 1.5))}


def report_camera(name, res):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    rows = []
    for k, p in marks(name).items():
        v = world_to_camera_view(sc, sc.camera, p)
        inside = v.z > 0 and 0 <= v.x <= 1 and 0 <= v.y <= 1
        rows.append(f"{k} {v.x:.3f},{1 - v.y:.3f}{'' if inside else ' OUT'}")
    print(f"GAMERROOM frame {name} (x right, y down): " + "; ".join(rows), flush=True)


# ---------------------------------------------------------------- build
def build(cast=True):
    import time
    t0 = time.time()
    st.LIGHTS.clear()
    st.ZONES.clear()
    _CAST.clear()
    if cast:
        people()
    t1 = time.time()
    st.materials()
    with st.zone("kitchen"):
        st.kitchen_shell()
        st.kitchen_units()
        st.fridge()
        st.table(TABLE)
        (sx0, sy0, sz0), (sx1, sy1, sz1) = SEAT
        pr.kitchen_chair("k_chair", (sx1 - sx0, sy1 - sy0, sz0, sz1), (*CHAIR_IN[:2], 0.0), CHAIR_IN[2])
        pr.counter_things()
        z = TABLE[1][2]
        pr.phone_down((PHONE_DOWN[0], PHONE_DOWN[1], z), PHONE_DOWN[2])
        pr.mug("k_mug", (0.46, -0.44, z), 150, st.M["mug"])
        pr.post((-0.38, -0.50, z), 14)
        k = st.KIT
        sk.haze((k["x1"] - k["x0"], 5.4, 2.4), ((k["x0"] + k["x1"]) / 2, 0.15, 1.2), HAZE["kitchen"][0], colour=HAZE["kitchen"][1]).name = "k_haze"
    with st.zone("hall"):
        st.hall_shell()
        pr.hall_things()
        bpy.data.objects["h_lamp_shade"].visible_shadow = False
        sk.haze((1.28, 6.6, 2.4), (-0.15, 0.05, 1.2), HAZE["hall"][0], colour=HAZE["hall"][1]).name = "h_haze"
    er.build(_CAST["stand"]["objects"] if "stand" in _CAST else [])
    with st.zone("den"):
        st.den_shell()
        st.desk()
        pr.monitor((-0.30, 0.86, st.DESK["top"]), 5.0)
        pr.keyboard((-0.24, st.DESK["y0"] + 0.13, st.DESK["top"] + 0.003), 4)
        pr.headset((0.235, st.DESK["y0"] + 0.40, st.DESK["top"]), 28)
        pr.office_chair((0.42, 0.06, 0.0), 122, 0.475)
        pr.den_things()
        for i, xs in enumerate(((-1.74, -0.759), (-0.644, 1.74))):   # the door ajar behind the camera: two leaves of dark, a gap
            b = st.span(f"d_gobo{i}", xs, (-2.91, -2.90), (0.0, 2.43), st.M["plastic_black"])
            b.visible_camera = b.visible_glossy = False
        sk.haze((3.4, 4.7, 2.4), (0.0, -1.3, 1.2), HAZE["den"][0], colour=HAZE["den"][1]).name = "d_haze"
    for n, p in {"fx_hair": (0.12, 0.02, 1.0), "fx_phone": (PHONE_DOWN[0], PHONE_DOWN[1], TABLE[1][2] + 0.01), "fx_stand": (-0.05, 0.10, 1.4), "fx_ear": (-0.10, -1.26, 1.55)}.items():
        e = bpy.data.objects.new(n, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = p
    e = bpy.data.objects.new("fx_screen", None)
    bpy.context.scene.collection.objects.link(e)
    bpy.context.view_layer.update()
    e.location = bpy.data.objects["screen_monitor"].matrix_world.translation
    lights()
    install_hook()
    print(f"GAMERROOM build: people {t1 - t0:.1f} s, sets {time.time() - t1:.1f} s, "
          f"{ {z: len(o) for z, o in st.ZONES.items()} } objects", flush=True)
