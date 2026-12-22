"""Stage: the call room (V2 01.02, 06.05, 07.01, 07.03, 07.05): a generic government meeting room at night, where three
agents listen to a call.

Teal walls, a navy carpet and a long cherry table under the one light left on: a brass pendant, low over the wood, that
makes a warm island of the table, the papers and the faces and sends its light up the walls. Behind the agents a long
window with its blinds half shut; the blue of the city night comes through the slats, in stripes down the far end of the
table and as edges on hair and shoulders. A second warm accent is the corridor, through the glass in the door, thrown low
on the far wall. The laptop's face is a plain soft glow and carries nothing, ever; a round conference speakerphone lies on
the table with one small lamp. Those two are the signal, the film's deep orange, and nothing else has that colour: the
pendant and the corridor are pale gold. Oxblood chairs, a yellow pad, a blue folder. No text, seal, flag, badge, logo, pen
or blade anywhere.

People (scenes/cast_link.py): agent_a seated, leaning in, forearms on the table and hands on the laptop: the table's
height, the seat's top and the laptop's base are the ones he was draped against (who.furniture; build() checks them and
prints the differences). agent_b stands at his right shoulder with folded arms. agent_c stands by the blinds.

Cameras:
  wide           01.02, 07.01: low, from across the table's near corner. The three of them right of the middle, the
                 blinds at the right, the plain wall top left for the date super and the chapter title
  listen         01.02, 07.03: closer, from over the laptop's lid: agent_a leaning in under the lamp, the laptop's glow low on
                 his chin and hands; agent_b beside him; agent_c soft by the blinds
  over           07.05: from where agent_b stands, over agent_a's shoulder and down to the laptop's face, the far side of the
                 table and the empty chairs beyond (agent_b is beside the camera, out of frame: his arms made no shape there)
  speaker        06.05: close on the speakerphone, its lamp lit, the frame's only orange (the laptop is out of frame and its
                 light is off in this frame, so nothing on the table is tinted by it)
  speaker_unlit  the same frame with the lamp out: gfx/speaker_light.html asks for this plate, because the page draws the
                 lamp and its spill itself. Developed from the speaker frame's own layers, so the two register to the
                 pixel; ask for it with speaker in one run (alone, it renders)

frame_metadata: over gives the laptop's corners (screen_laptop); speaker and speaker_unlit give `speaker_light` in the
words of the page's PLAN: at [x, y], r, top {c, rx, ry, rot}, lens [r, g, b], in the frame's own pixels.

Every light is a light group of its own (call_room_layers.py), and a frame is mixed from them (MIX), so a light can be
trimmed for a camera without another render. LAYERS_DIR=<dir> keeps the groups.

    <bpy python> -I scenes/shoot.py -- call_room wide,listen,over,speaker,speaker_unlit out/stages/call_room/color.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080

The set is in call_room_set.py, its materials in call_room_mats.py.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import call_room_layers as ly  # noqa: E402
import call_room_set as st  # noqa: E402

EXPOSURE = -1.5
TOP = st.TOP

# who, pose, where, turn
CAST = (("agent_a", "seated", (0.0, 0.0, 0.0), 0.0),
        ("agent_b", "stand", (-0.74, 0.20, 0.0), 24.0),
        ("agent_c", "stand", (0.92, 1.80, 0.0), -34.0))
FOCUS = {"fx_a": (0.17, -0.28, 1.12), "fx_ab": (-0.10, -0.16, 1.20), "fx_screen": (0.046, -0.77, 0.80),
         "fx_speaker": (st.SPK[0] + 0.012, st.SPK[1] - 0.045, TOP + 0.046)}


def _level(loc, az_deg, lens, **kw):
    """A camera held level (its verticals stay vertical), looking along az_deg (0 = +X, 90 = +Y), framed by shift."""
    a = math.radians(az_deg)
    return dict(loc=loc, aim=(loc[0] + 4 * math.cos(a), loc[1] + 4 * math.sin(a), loc[2]), lens=lens, **kw)


CAMERAS = {
    "wide": _level((2.40, -2.58, 1.14), 133.5, 28.5, shift_y=-0.034, focus="fx_a", fstop=2.8, beat="01.02, 07.01"),
    "listen": dict(loc=(0.44, -2.25, 1.06), aim=(0.03, 0.0, 1.133), lens=38.8, focus="fx_ab", fstop=2.8, beat="01.02, 07.03",
                   hide=("cupb", "folder")),
    "over": dict(loc=(-0.40, 0.60, 1.60), aim=(-0.042, -0.72, 0.88), lens=40, focus="fx_screen", fstop=2.8, beat="07.05"),
    "speaker": dict(loc=(1.32, -1.50, 0.862), aim=(0.913, -0.586, 0.703), lens=52, focus="fx_speaker", fstop=5.0, beat="06.05",
                    hide=("agent_c", "pad")),
}
CAMERAS["speaker_unlit"] = dict(CAMERAS["speaker"], layers_of="speaker", beat="06.05, the lamp out (speaker_light's plate)")

# the mix: gains on the built energies (what goes through the view transform), and the signal's own, laid over it
MIX = {
    "wide": (dict(street=0.6, street_people=1.2, window=1.8, down=2.2, pend=1.0, hall=9.0, slash=0.8, key=3.7, rim=3.0, rim_c=2.0, room=18.0, lap_light=0.24), dict(lap_face=1.0, lamp=2.5)),
    "listen": (dict(street=0.6, window=1.4, down=2.1, pend=1.0, hall=6.0, slash=1.0, key=4.4, rim=4.0, rim_c=2.5, room=12.0, lap_light=0.15), dict(lap_face=1.0, lamp=1.0)),
    "over": (dict(street=0.8, street_people=0.05, window=2.2, down=1.1, pend=1.0, hall=7.5, slash=1.0, key=1.0, rim=1.7, room=6.3, lap_light=0.75), dict(lap_face=0.8, lamp=1.0)),
    "speaker": (dict(street=0.3, window=1.5, down=1.0, pend=1.0, hall=5.0, slash=1.0, rim=1.0, rim_c=1.0, room=4.0), dict(lamp=6.0)),
}
MIX["speaker_unlit"] = (MIX["speaker"][0], {})
HAZE = 0.006
TIE = "#17506e"
PROPS = ("cupb_", "cupc_", "cupl_", "pad_", "folder_")     # what a camera may hide
S = {}


def cast_people():
    import cast_link
    # agent_a's tie is crimson in cast_spec.json; under this lamp, beside the laptop, that reads as the signal's orange.
    # Here it is a deep blue-green (the lead, 22 Dec 2026). In memory only: the cast's file is not touched.
    cast_link._sheet().SPEC["agent_a"]["color"]["tie"] = TIE
    who = {}
    for cid, pose, loc, turn in CAST:
        w = cast_link.place(cid, pose, loc=loc, turn_deg=turn)
        who[cid] = w
        for o in w.objects:
            o["call_room_cast"] = cid
            o["cast_off"] = bool(o.hide_render)
    F = who["agent_a"].furniture                              # what his clothes and hands were fitted to
    lo, hi = F["prop_agent_a_table"]
    print(f"CALLROOM table top {TOP:.3f} against the cast's {hi[2]:.3f}; its edge {st.TAB['y1']:.3f} against {hi[1]:.3f}", flush=True)
    slo, shi = F["prop_agent_a_seat"]
    print(f"CALLROOM seat top {st.SEAT_A:.3f} against {shi[2]:.3f}", flush=True)
    blo, bhi = F["prop_agent_a_laptop_base"]
    L = st.LAP
    mine = (L["x"] - L["w"] / 2, L["y"] - L["d"] / 2, L["x"] + L["w"] / 2, L["y"] + L["d"] / 2, TOP + L["h"])
    print(f"CALLROOM laptop base {[round(v, 3) for v in mine]} against {[blo[0], blo[1], bhi[0], bhi[1], bhi[2]]}", flush=True)
    S["who"] = who


def build(cast=True):
    S.clear()
    st.LIGHTS.clear()
    st.materials()
    st.shell()
    st.window()
    sky = st.outside()
    st.table()
    st.chairs()
    st.cabinet()
    face, normal = st.laptop()
    st.speakerphone()
    opal = st.pendant()
    st.dressing()
    groups = st.lights(face, normal)
    R = st.R
    hz = sk.haze((R["x1"] - R["x0"] - 0.02, R["y1"] - R["y0"] - 0.02, R["h"] - 0.03),
                 ((R["x0"] + R["x1"]) / 2, (R["y0"] + R["y1"]) / 2, R["h"] / 2), HAZE, colour=(0.86, 0.9, 0.96))
    hz.name = "room_haze"
    groups["window"] += sky
    groups["hall"].append(bpy.data.objects["door_glass"])
    groups["lap_face"] = [face]
    groups["pend"] = [opal]
    groups["lamp"].append(bpy.data.objects["spk_lamp"])
    for n, obs in groups.items():
        ly.group(n, *obs)
    for n, p in FOCUS.items():
        st.empty(n, p)
    if cast:
        cast_people()
    link_people()
    install_hook()


def link_people():
    """The lights that fall on the people alone (light linking): a face or a sleeve can be lifted and the room stay dark,
    and the street's stripes can lie on the table and not on a suit."""
    who = {}
    for o in bpy.context.scene.objects:
        if o.get("call_room_cast"):
            who.setdefault(o["call_room_cast"], []).append(o)
    everyone = ("agent_a", "agent_b", "agent_c")

    def link(light, people, state="INCLUDE"):
        col = bpy.data.collections.new(f"{light} {state.lower()}")
        for o in (o for p in people for o in who.get(p, ())):
            col.objects.link(o)
        for c in col.collection_objects:
            c.light_linking.link_state = state
        st.LIGHTS[light].light_linking.receiver_collection = col
    # agent_c's jacket stands off his chest at the armpit and the street would shine through it: no direct street on him
    link("street_people", ("agent_a", "agent_b"))
    link("key_b", ("agent_b", "agent_c"))
    link("key_c", ("agent_b", "agent_c"))
    link("rim_ab", ("agent_a", "agent_b"))
    link("rim_c0", ("agent_c",))
    link("rim_c1", ("agent_c",))
    if who:
        link("street", everyone, "EXCLUDE")
        link("lap_light", ("agent_b", "agent_c"), "EXCLUDE")      # the two who stand are the lamp's, not the laptop's


# ---------------------------------------------------------------- render: one pass, every light apart, then the mix
def which_camera():
    cam = bpy.context.scene.camera
    return cam.get("stage_camera") if cam is not None else None


def mix(name, layers, exposure, path):
    cold, signal = MIX[name]
    d = ly.develop(layers, cold, exposure, path, signal=signal)
    S.setdefault("display", {})[name] = d
    return d


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(path, *args, **kw):
        sc = bpy.context.scene
        name = which_camera()
        cfg = CAMERAS.get(name, {})
        sc.camera.data.shift_x, sc.camera.data.shift_y = cfg.get("shift_x", 0.0), cfg.get("shift_y", 0.0)
        gone = cfg.get("hide", ())                             # what would only be a scrap at this frame's edge
        for o in sc.objects:
            who = o.get("call_room_cast")
            if who is None:
                if o.name.startswith(PROPS):
                    o.hide_render = bool(gone) and o.name.startswith(tuple(f"{g}_" for g in gone))
            elif not o.get("cast_off"):
                o.hide_render = who in gone
        exposure = kw.get("exposure", EXPOSURE)
        src = cfg.get("layers_of", name)
        res = args[1] if len(args) > 1 else kw.get("res", (1920, 1080))
        kept = S.get("layers")
        if not (kept and kept[0] == src and kept[1] == tuple(res)):
            sc.cycles.sample_clamp_indirect = 6.0
            sc.cycles.use_light_tree = True
            sc.cycles.seed = 7
            layers = ly.render_layers(orig, *args, keep=f"call_room_{src}" if src in os.environ.get("LAYERS_FOR", src).split(",") else None, **kw)
            S["layers"] = kept = (src, tuple(res), layers)
        mix(name, kept[2], exposure, path)
    render._orig = orig
    sk.render = render


# ---------------------------------------------------------------- the graphics' coordinates
def _px(scene, p, res):
    v = world_to_camera_view(scene, scene.camera, Vector(p))
    return (v.x * res[0], (1 - v.y) * res[1])


def _ellipse(points):
    """The ellipse through projected circle points, as a canvas draws it: centre, half axes, turn in degrees."""
    P = np.array(points, float)
    m, k = P.mean(axis=0), np.abs(P - P.mean(axis=0)).max()
    x, y = ((P - m) / k).T
    A = np.stack([x * x, x * y, y * y, x, y], axis=1)
    a, b, c, d, e = np.linalg.lstsq(A, np.ones(len(x)), rcond=None)[0]
    Q = np.array([[a, b / 2], [b / 2, c]])
    cen = np.linalg.solve(2 * Q, -np.array([d, e]))
    f = 1 + cen @ Q @ cen
    w, V = np.linalg.eigh(Q / f)
    r = 1 / np.sqrt(w)                                         # ascending w: the long axis first
    ax = V[:, 0]
    rot = math.degrees(math.atan2(ax[1], ax[0]))
    rot = (rot + 90) % 180 - 90
    return (cen * k + m), r[0] * k, r[1] * k, rot


def speaker_light(name, scene, res):
    spk = bpy.data.objects["speaker"].matrix_world
    lamp = bpy.data.objects["spk_lamp"].matrix_world
    at = _px(scene, lamp @ Vector((0, 0, 0.0004)), res)
    cam = scene.camera.matrix_world
    side = cam.to_3x3() @ Vector((1, 0, 0))
    edge = _px(scene, lamp @ Vector((0, 0, 0.0002)) + side * st.LAMP_SIZE, res)
    r, z = st.SPK_RIM
    ring = [_px(scene, spk @ Vector((r * math.cos(a), r * math.sin(a), z)), res) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    c, rx, ry, rot = _ellipse(ring)
    out = {"at": [round(at[0], 1), round(at[1], 1)], "r": round(math.hypot(edge[0] - at[0], edge[1] - at[1]), 1),
           "top": {"c": [round(float(c[0]), 1), round(float(c[1]), 1)], "rx": round(float(rx), 1), "ry": round(float(ry), 1), "rot": round(rot, 2)},
           "in_frame": 0 <= at[0] <= res[0] and 0 <= at[1] <= res[1]}
    d = S.get("display", {}).get("speaker_unlit")
    if d is None and S.get("layers", ("",))[0] == "speaker":
        d = _develop_quiet("speaker_unlit")
    if d is not None and out["in_frame"]:
        k = d.shape[1] / res[0]                                # the layers may be smaller than the delivered frame
        x, y, q = int(at[0] * k), int(at[1] * k), max(1, int(out["r"] * 0.5 * k))
        rgb = lambda a: [int(round(v)) for v in a[y - q:y + q + 1, x - q:x + q + 1].reshape(-1, 3).mean(axis=0)]  # noqa: E731
        out["lens"] = rgb(np.clip(d, 0, 1) * 255.0)
        g = _graded(d)
        if g is not None:
            out["lens_graded"] = rgb(g)
    return out


def _develop_quiet(name):
    import tempfile
    fd, tmp = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    try:
        return mix(name, S["layers"][2], CAMERAS[name].get("exposure", EXPOSURE), tmp)
    finally:
        os.unlink(tmp)


def _graded(d):
    """The film's grade on a display array (shoot.py's own filter, when this runs under it)."""
    import subprocess
    grade = getattr(sys.modules.get("__main__"), "GRADE", None)
    if grade is None:
        return None
    h, w, _ = d.shape
    data = np.clip(np.round(d * 255.0), 0, 255).astype(np.uint8).tobytes()
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", "-vf", grade,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], input=data, check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float32)


def frame_metadata(name, scene, resolution):
    if name == "over":
        return sk.screen_frame_metadata(name, scene, resolution, bpy.data.objects["screen_laptop"])
    if name in ("speaker", "speaker_unlit"):
        return {**sk.plate_optics(name, scene, resolution), "speaker_light": speaker_light(name, scene, resolution),
                "note": "speaker_light: gfx/speaker_light.html's PLAN keys, in this frame's pixels before any move. The page draws "
                        "the lamp itself: lay it over speaker_unlit (speaker carries the lamp lit, with its spill)."}
    return None
