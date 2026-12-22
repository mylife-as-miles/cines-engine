"""Stage: the relay void: the means of the chain, and the two phones, alone in the dark.

A dark that runs from midnight blue to violet, a painted stage floor of the same two blues buffed to a satin that mirrors
what stands on it, hard top spots from high above with a feathered haze column round each. In colour since 22 Dec
(design/COLOR_V2.md): nearly one colour, so the place stays lonely, and each object has its own: coral and cobalt phone
cases, a sea-green headset, a deep red household phone, a violet-silver laptop. The one orange is the signal. Three sets share the floor:

  chain      four objects in their own pools, a receding diagonal 1.2 m apart: a slab phone face up, an over-ear
             headset, a household cordless handset standing in its base, an open laptop (blank cold screen); the last
             two larger than life (FAR_SCALE). A slim strip of amber light on the floor joins the lit ones.
  phones     two of the slab phones standing upright side by side, square to the camera, their dark glass against a
             column of lit haze: the first phone (left, coral) and the second (right, cobalt).
  phone_one  the first phone alone in its pool, turned edge-on, nothing on its face to read.

No people (`cast` is ignored), no text, no logos. Amber only on the signal.

Light layers (light_layers.py, relay_void_mix.py): every light is its own light group, a frame is rendered once and its
states are mixed from the layers, so the states of a frame register to the pixel, and the amber is laid on in display
space, where the film's grade leaves it amber. With LAYERS_DIR=<dir> the layers of each frame are kept there: the frame's
other states, in this process or a later one, are developed from them (as long as no file of the stage has changed), and a
new balance (relay_void_mix.MIX) costs no render. The edit runs from one state to the next inside a shot.

Dials (environment): PHONES=00|01, PHONE1=on|off and LIT=<mask> choose the state of the cameras `phones`, `phone_one` and
`line`; the cameras named with a state carry their own. LIT is a digit per pool; a dark pool keeps a trace of light, so its
object is a shape in the dark. A segment of the line is lit when every pool up to its far end is:
    1100  phone - headset, the rest dark          1101  the laptop lights too, the gap before it stays dark
    1110  phone - headset - handset               1111  all four joined               (1000  the phone alone)

    <bpy python> -I scenes/shoot.py -- relay_void phones_00,phones_01 out/stages/relay_void/color.png --res 1600x900 --spp 24

Cameras (V2 shots):
  phones_00, phones_01          v2-01-09, v2-01-10, v2-05-02: both dark; the second phone lit, the first still dark
  phone_one_on, phone_one_off   v2-02-04, v2-02-05, v2-02-12. A color_ or final_ picture writes .corners.json: the phone's box and the plain
                                area above it for the story type
  phone_one_on_word, phone_one_off_word   the same two with the time standing on the floor behind the phone, "9:44 PM" and
                                "10:37 PM", lit by the phone, or by what light is left. The rest of the frame is the plain one's
  line_1100, line_1101, line_1110, line_1111   v2-01-08, v2-06-08, v2-06-09: low and long up the diagonal from behind the
                                phone's shoulder (line_1000 and `line` too)

Files: relay_void_set.py (floor, spots, haze, materials), relay_void_props.py (the objects and the line), relay_void_mix.py (the
balance of the layers, the colour of the dark, developing), words.py (the letters).
"""
import glob
import math
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import relay_void_set as st  # noqa: E402
import relay_void_props as rp  # noqa: E402
import relay_void_mix as mx  # noqa: E402
import words as lettering  # noqa: E402
import light_layers as ll  # noqa: E402

EXPOSURE = -1.5

_ENV_LIT = os.environ.get("LIT", "").strip() or "1111"
if len(_ENV_LIT) != 4 or set(_ENV_LIT) - {"0", "1"}:
    raise ValueError(f"relay_void: LIT must be four digits of 0 and 1, not {_ENV_LIT!r}")

_ENV_PHONES = os.environ.get("PHONES", "").strip() or "00"
_ENV_PHONE1 = os.environ.get("PHONE1", "").strip() or "on"
if _ENV_PHONES not in ("00", "01") or _ENV_PHONE1 not in ("on", "off"):
    raise ValueError(f"relay_void: PHONES must be 00 or 01 and PHONE1 on or off, not {_ENV_PHONES!r}, {_ENV_PHONE1!r}")

SPACING = 1.2
POOLS = [(SPACING * i, 0.0) for i in range(4)]
WORDS = ("GIRL", "OTHER PLAYER", "PARENT", "FBI")

# the chain's top spots: height, offset of the lamp away from the line camera (+y: the objects' near faces fall a little
# darker, their tops and far edges take the light), pool radius on the floor, watts (about 16 W/m2 at the centre),
# blend, and the soft hotspot (fraction of the cone, gain) so a pool is brighter at its centre than at its edge
SPOT = dict(h=4.6, back=0.55, pool=0.46, watts=4300.0, blend=0.62, hot=(0.55, 0.8))
HAZE = 0.030        # the beam a ghost, not a slab
HAZE_TOP = 0.25     # the haze column's radius under the lamp (0.05 drew hard walls like hanging curtains)
ROOM_HAZE = 0.0015  # a very thin even haze through the whole space, so the air between the pools is not dead
# where the line stops short of each object (metres from the pool centre: arriving, leaving)
ENDS = [(None, 0.105), (0.052, 0.052), (0.125, 0.135), (0.10, None)]
# the line's spill: thin area lights over each strip, facing down (never on the strip): (height m, watts per metre). The low
# one is the hot band beside it, the high one the wash that reaches a hand's breadth over the boards
GLOW = ((0.016, 2.5), (0.075, 2.6))

# the objects' marks (x, y offset from the pool centre, turn)
PHONE_AT = (0.0, 0.0, -30.0)       # long axis three-quarter to the line camera, so its face shows as a screen, not a sliver
HEADSET_AT = (0.0, 0.0, 82.0)           # cups across the line: the arch reads three-quarter from both cameras;
                                        # the boom off the line, toward the near side (at 100 it hung over the line)
HANDSET_AT = (0.0, 0.0, -50.0)          # standing in its base, the keypad three-quarter to the line camera
LAPTOP_AT = (0.08, -0.10, 50.0)         # its lit screen three-quarter to the line camera, clear of the handset
FAR_SCALE = 1.3     # the handset and the laptop are built larger than life: at 4-5 m a true one was too small to name on a
                    # phone (the last two pools are judged only from the line camera)
LAPTOP_GLOW = 1.9
LAPTOP_LIGHT = dict(w=40.0, spread=130.0)   # a cold wash on the deck, the floor in front and the haze round the lid

# the two phones: their marks, 28 cm apart, the second on the right
DUO_X = 0.14
# the phone alone: turned so its face looks away to the right of the lens, 60 deg off it
SOLO_TURN = 60.0
# the time beside it: solid letters on the floor behind the phone, the figures to its left, PM to its right, each half turned a
# little toward it. size: the capitals' height; back: how far behind the phone their inner ends stand; depth, bevel: in capitals
CLOCK = dict(size=0.0765, back=0.20, gap=0.120, toe=8.0, depth=0.42, bevel=0.022)
TIMES = dict(on="9:44", off="10:37")

FOCUS = {
    "fx_line": (0.7, 0.0, 0.05),
    "fx_phones": (0.0, -0.004, 0.08),
}

# the line: low and long up the diagonal from behind the phone's shoulder, the pools overlapping in depth: the phone
# large in the lower left, the headset left of centre, the handset beyond it, the laptop on the upper third line at
# two thirds across, the haze columns filling the top (round 1: 35 mm from 2.5 m, 0.55 m up read as a toy diorama)
LINE = dict(loc=(-1.365, -0.663, 0.34), aim=(2.3, 0.35, -0.1), lens=55, focus="fx_line", fstop=16.0, frame="chain")
PHONES = dict(loc=(0.0, -1.02, 0.135), aim=(0.0, 0.0, 0.099), lens=50, focus="fx_phones", fstop=5.6, frame="phones")
PHONE1 = dict(loc=(0.0, -1.23, 0.17), aim=(0.0, 0.0, 0.19), lens=50, focus="fx_phones", fstop=5.6, frame="phone_one")
MASKS = ("1000", "1100", "1101", "1110", "1111")
CAMERAS = {"phones": dict(PHONES, state=None), "phone_one": dict(PHONE1, state=None), "line": dict(LINE, state=None)}
CAMERAS.update({f"phones_{m}": dict(PHONES, state=m) for m in ("00", "01")})
CAMERAS.update({f"phone_one_{m}": dict(PHONE1, state=m) for m in ("on", "off")})
CAMERAS.update({f"phone_one_{m}_word": dict(PHONE1, state=m, word=True) for m in ("on", "off")})
CAMERAS.update({f"line_{m}": dict(LINE, state=m) for m in MASKS})

# what a frame's layers depend on: a change in any of these files means a new render (relay_void_mix.py is not one of them)
SOURCES = [os.path.join(HERE, f) for f in ("relay_void.py", "relay_void_set.py", "relay_void_props.py", "words.py", "house_exterior_word.py",
                                          "word_glyphs.json")]
SOURCE_MARK = mx.source_mark(SOURCES)           # taken now, with the code that will build the frame

S = {}
CACHE = {}


def beams(*lamps):
    """The lamps' twins that light only the haze, so that a pool on the floor and the beam over it are two layers, each with
    its own colour; the lamps themselves then light only what is solid."""
    out = []
    for lamp in lamps:
        tw = lamp.copy()
        tw.data, tw.name = lamp.data.copy(), lamp.name + "_beam"
        bpy.context.scene.collection.objects.link(tw)
        tw.visible_diffuse = tw.visible_glossy = tw.visible_transmission = tw.visible_camera = False
        lamp.visible_volume_scatter = False
        out.append(tw)
    return out


def _p(i, dx=0.0, dy=0.0):
    return (POOLS[i][0] + dx, POOLS[i][1] + dy, 0.0)


# ---------------------------------------------------------------- build: the chain

def pools():
    S["spots"], S["beams"], S["haze"] = [], [], []
    for i, (x, y) in enumerate(POOLS):
        lamp = (x, y + SPOT["back"], SPOT["h"])
        aim = (x, y, 0.0)
        reach = math.dist(lamp, aim)
        size = 2 * math.degrees(math.atan(SPOT["pool"] / reach))
        main = st.spot(f"spot_{i}", lamp, aim, SPOT["watts"], size, SPOT["blend"], radius=0.07)
        hot = st.hotspot(main, *SPOT["hot"])
        S["spots"].append([main, hot])
        S["beams"].append(beams(main, hot))
        S["haze"].append(st.haze_cone(f"haze_{i}", lamp, aim, SPOT["pool"] + 0.35, HAZE_TOP, HAZE, drift=0.7))


def ground(holder, floor_z=-0.0005):
    """Sit an object on the floor: its lowest evaluated point at floor_z (soft parts press in half a millimetre)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    lo = 1e9
    for o in holder.children_recursive:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        lo = min([lo] + [(o.matrix_world @ v.co).z for v in me.vertices])
        ev.to_mesh_clear()
    holder.location.z += floor_z - lo
    bpy.context.view_layer.update()
    print(f"RELAY {holder.name} grounded by {(floor_z - lo) * 1000:+.1f} mm", flush=True)


def _meshes(holder):
    return [o for o in [holder] + list(holder.children_recursive) if o.type == "MESH"]


def objects():
    S["phone"], S["display"], S["phone_light"], S["phone_halo"] = rp.phone(_p(0, *PHONE_AT[:2]), PHONE_AT[2])
    S["phone_light"].data.energy, S["phone_halo"].data.energy = 8.0, 10.0
    for o in (S["phone_light"], S["phone_halo"]):
        o.visible_volume_scatter = False                # so close to the haze they rendered as orange speckle
    hs = rp.headset(_p(1, *HEADSET_AT[:2]), HEADSET_AT[2])
    ground(hs)
    hn, S["handset_display"] = rp.handset(_p(2, *HANDSET_AT[:2]), HANDSET_AT[2], FAR_SCALE)
    base, cord = rp.charging_base(_p(2, *HANDSET_AT[:2]), HANDSET_AT[2], cord_to=_p(2, 0.85, 1.6), scale=FAR_SCALE)
    h, scr, li, parts = rp.laptop(_p(3, *LAPTOP_AT[:2]), LAPTOP_AT[2], LAPTOP_GLOW, 1.2)
    S["screen_laptop"], S["laptop_light"] = scr, li
    li.data.energy = LAPTOP_LIGHT["w"]
    li.data.spread = math.radians(LAPTOP_LIGHT["spread"])
    # each pool's object, for the word placement's keep-out boxes (the cord runs off into the dark: not counted)
    S["pool_objs"] = [_meshes(S["phone"]), _meshes(hs), _meshes(hn) + _meshes(base),
                      _meshes(h) + [o for o in parts if o.type == "MESH"]]


def line():
    S["segments"], S["kicks"], S["edges"] = [], [], []
    for k in range(3):
        a = POOLS[k][0] + ENDS[k][1]
        b = POOLS[k + 1][0] - ENDS[k + 1][0]
        y = POOLS[k][1]
        seg = rp.line_segment(f"line_{k}", (a, y), (b, y))
        S["segments"].append(seg)
        # the ends: just past the strip's end, so the floor there and the foot of what it reaches take the light
        kicks = [st.point(f"line_{k}_kick_a", (a - 0.008, y, 0.014), 0.30, st.SIGNAL, radius=0.006),
                 st.point(f"line_{k}_kick_b", (b + 0.008, y, 0.014), 0.30, st.SIGNAL, radius=0.006)]
        L = b - a - 0.01
        kicks += [st.area(f"line_{k}_glow{i}", ((a + b) / 2, y, h), ((a + b) / 2, y, 0.0), (L, 0.006), watts * L, st.SIGNAL)
                  for i, (h, watts) in enumerate(GLOW)]
        seg.visible_shadow = False      # a 4.5 mm strip: its own shadow under the spill light would only cut the band
        S["kicks"].append(kicks)
        # the edge it gives the object it reaches, and a weaker one the object it leaves: what the lit strip throws on it, as a
        # low soft light 10 cm before it, on that object alone
        S["edges"].append([_soft(f"line_{k}_edge{i}", (x, y, 0.035), (ox, y, top), (0.16, 0.05), watts, S["pool_objs"][n], fall=1.5)
                           for i, (n, x, ox, top, watts) in enumerate(((k + 1, b - 0.10, POOLS[k + 1][0], 0.12, 1.6),
                                                                        (k, a + 0.10, POOLS[k][0], 0.08, 0.7)))])
    # the spill lights the floor and the objects, never the strip (it is its own light)
    st.link_lights([kk for ks in S["kicks"] for kk in ks], exclude=S["segments"], tag="line_spill")


def backlight():
    """The far dark: one large, weak, cold source far behind the line and high, seen only as a sheen on the satin floor
    toward the horizon and a thin rim on the objects' far edges, so the void has depth and the dark pool's object keeps
    a shape."""
    li = st.area("far_sheen", (2.2, 16.0, 3.2), (1.8, 0.0, 0.0), (6.0, 2.4), 260.0, st.WHITE)
    li.visible_glossy = True
    S["far"] = li


# ---------------------------------------------------------------- build: the phones

def _soft(name, loc, aim, size, energy, receivers, colour=st.WHITE, spread=180.0, fall=2.0, feather=1.0):
    """A soft source that shapes only `receivers` and is seen in their gloss, never in the haze or by the camera."""
    li = st.area(name, loc, aim, size, energy, colour, spread_deg=spread)
    li.visible_glossy = True
    li.visible_volume_scatter = False
    st.soften_light(li, fall, feather=feather)
    st.link_lights([li], receivers=receivers, tag=name)
    return li


def two_phones():
    """Two phones standing square to the lens, black against a column of lit haze that falls behind them (its lamp just
    out of frame), the boards behind them lit and mirroring it, a thin cold rim along each edge."""
    first, _, _ = rp.standing_phone("first", (-DUO_X, 0.0, 0.0), 0.0, lit=False)
    second, disp, spill = rp.standing_phone("second", (DUO_X, 0.0, 0.0), 0.0, colour="case cobalt")
    slabs = _meshes(first) + _meshes(second)
    spill.data.energy = 20.0
    lamp, aim = (0.0, 1.15, 3.0), (0.0, 0.90, 0.0)
    col = st.spot("duo_column", lamp, aim, 9000.0, 2 * math.degrees(math.atan(0.56 / 3.0)), 1.0, radius=0.05)
    hz = st.haze_cone("duo_haze", lamp, aim, 1.15, 0.6, 0.15, drift=2.2, clear=0.0, vary=0.75)
    air = st.haze_room("duo_air", (0.0, -0.25, 0.4), (3.0, 1.4, 0.9), 0.02)
    # the first phone, still dark, catches a little of the second's light on the edge that faces it
    catch = _soft("duo_catch", (0.06, -0.10, 0.05), (-DUO_X + 0.035, -0.002, 0.07), (0.05, 0.12), 1.2, _meshes(first))
    # the edges: a tall strip behind and outside each phone and one across the back above, seen in the case's round edge, and a
    # soft page from the front left on its lip. Each phone has its own set: coral wants a warm light, cobalt a blue one
    edges, faces = {}, {}
    for who, objs in (("first", _meshes(first)), ("second", _meshes(second))):
        edges[who] = [_soft(f"duo_{who}_l", (-0.85, 0.55, 0.34), (0.0, 0.0, 0.08), (0.10, 0.75), 260.0, objs),
                      _soft(f"duo_{who}_r", (0.85, 0.55, 0.34), (0.0, 0.0, 0.08), (0.10, 0.75), 260.0, objs),
                      _soft(f"duo_{who}_t", (0.0, 0.55, 0.75), (0.0, 0.0, 0.15), (0.9, 0.08), 170.0, objs)]
        faces[who] = [_soft(f"duo_{who}_face", (-0.95, -2.3, 0.75), (0.0, 0.0, 0.10), (0.9, 1.2), 240.0, objs)]
    gleam = _soft("duo_gleam", (0.0, 1.9, 0.42), (0.0, -0.2, 0.0), (1.95, 0.6), 12.0, [bpy.data.objects["stage_floor"]], feather=2.2)
    beam, veil = beams(col), beams(spill)
    S["fog"] += [hz, air]
    S["phones_set"] = slabs + [spill, col, hz, air, gleam, catch] + beam + veil + [o for d in (edges, faces) for v in d.values() for o in v]
    S["phones_groups"] = dict(column=[col], haze=beam, edge_l=edges["first"], edge_r=edges["second"], face_l=faces["first"],
                              face_r=faces["second"], gleam=[gleam], display=[disp], spill=[spill], veil=veil, catch=[catch])


def one_phone():
    """The first phone alone in its pool, edge-on: the metal band toward the lens, its face turned away to the right,
    the haze of its own beam behind it."""
    ph, disp, spill = rp.standing_phone("alone", (0.0, 0.0, 0.0), SOLO_TURN)
    slab = _meshes(ph)
    lamp, aim = (0.0, 0.62, 3.6), (0.0, 0.08, 0.0)
    size = 2 * math.degrees(math.atan(0.36 / 3.6))
    top = st.spot("solo_pool", lamp, aim, 3600.0, size, 0.75, radius=0.05)
    hot = st.hotspot(top, 0.5, 0.8)
    hz = st.haze_cone("solo_haze", lamp, aim, 0.75, 0.5, 0.10, drift=2.2, vary=0.7)
    air = st.haze_room("solo_air", (0.0, -0.05, 0.4), (3.0, 1.2, 0.9), 0.02)
    # the lens sees the band (its normal toward the lens and left) mirror what is at the front left, and the glass
    # mirror what is behind on the right (azimuth 30 deg from +Y): a strip for the one, a soft page for the other
    a = math.radians(SOLO_TURN)
    band = (-math.sin(2 * a), math.cos(2 * a))              # mirror direction of the band
    glass = (math.sin(2 * a), -math.cos(2 * a))             # mirror direction of the glass
    rims = [_soft("solo_rim_l", (-0.70, 0.60, 0.40), (0.0, 0.0, 0.08), (0.12, 0.8), 120.0, slab),
            _soft("solo_rim_t", (0.05, 0.65, 0.80), (0.0, 0.0, 0.15), (0.5, 0.08), 60.0, slab),
            _soft("solo_band", (band[0] * 1.5, band[1] * 1.5, 0.30), (0.0, 0.0, 0.08), (0.16, 0.9), 40.0, slab)]
    floor = [bpy.data.objects["stage_floor"]]
    gleam = _soft("solo_gleam", (0.0, 2.2, 0.55), (0.0, -0.2, 0.0), (2.4, 0.68), 16.0, floor, feather=2.2)
    face = _soft("solo_face", (glass[0] * 1.6, glass[1] * 1.6, 0.62), (0.0, 0.0, 0.08), (0.9, 1.0), 10.0, slab, fall=1.0)
    spill.data.energy = 20.0
    beam, veil = beams(top, hot), beams(spill)
    S["fog"] += [hz, air]
    S["phone_one_set"] = slab + [spill, top, hot, hz, air, gleam, face] + rims + beam + veil
    S["phone_one_groups"] = dict(pool=[top, hot], haze=beam, rim=rims, gleam=[gleam], face=[face], display=[disp], spill=[spill], veil=veil)
    S["alone"] = slab
    clock(spill)


def clock(spill):
    """The two times as solid letters on the floor behind the phone, and the lights that are theirs alone. They stand in the
    frames named `_word` only. The lights: the lit boards at their feet, a strip along each half (the feet are brightest and
    the faces fall off upward); the phone's own glow, strongest on the letters next to it; a weak even page from the front, so
    that every letter reads; and a thin light over their tops from behind."""
    C, lac = CLOCK, st.lacquer()
    a, h = math.radians(C["toe"]), C["size"]

    def at(side, along, before):
        """A floor point of a half: `along` metres out from its inner end, `before` metres in front of its faces."""
        d = before + C["depth"] * h / 2
        return (side * (C["gap"] / 2 + along * math.cos(a) - d * math.sin(a)), C["back"] - along * math.sin(a) - d * math.cos(a))

    def half(name, text, side):
        w = lettering.width(text, h)
        centre = (side * (C["gap"] / 2 + w / 2 * math.cos(a)), C["back"] - w / 2 * math.sin(a))
        return lettering.standing(f"clock_{name}", [(text, h, 0.0)], centre, -side * C["toe"], lambda x, y: 0.0, depth=C["depth"],
                                  bevel=C["bevel"], material=lac, sink=0.005, tilt=0.5)
    S["clock"] = dict({k: half(k, t, -1) for k, t in TIMES.items()}, pm=half("pm", "PM", 1))
    letters = [o for ps in S["clock"].values() for o in ps]
    # the display faces to the front right: straight from it only the outer half of the last letter would be lit
    st.link_lights([spill], exclude=letters, tag="solo_spill")

    def strip(name, side, length, wide, watts):
        x, y = at(side, length / 2, 0.004 + wide / 2)
        li = _soft(name, (x, y, 0.0015), (x, y, 1.0), (length, wide), watts, letters)
        li.rotation_euler = (math.pi, 0.0, -side * a)
        return li
    y = C["back"] - C["depth"] * h / 2
    S["clock_groups"] = dict(
        w_foot=[strip("clock_foot_l", -1, 0.34, 0.036, 0.9), strip("clock_foot_r", 1, 0.22, 0.036, 0.6)],
        w_glow=[_soft("clock_glow", (0.0, y - 0.050, 0.030), (0.0, y, 0.030), (0.07, 0.06), 0.35, letters)],
        w_face=[_soft("clock_face", (0.0, -0.90, 0.25), (0.0, y, 0.03), (0.9, 0.25), 17.0, letters)],
        w_rim=[_soft("clock_rim", (0.0, 0.62, 0.42), (0.0, y, 0.05), (1.0, 0.10), 60.0, letters)])


# ---------------------------------------------------------------- frames, layers, states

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


def set_frame(frame, word=None):
    """Show one set, hide the others, and put each of its lights in its light group. `word`: the time that stands in the
    frame ("on", "off" or None)."""
    vl = bpy.context.view_layer
    for grp in list(vl.lightgroups):
        vl.lightgroups.remove(grp)
    for f in ("chain", "phones", "phone_one"):
        for o in S[f"{f}_set"]:
            o.hide_render = f != frame or o.name == "screen_phone"
    for k, parts in S["clock"].items():
        lettering.show(parts, word is not None and k in (word, "pm"))
    for lamps in S["clock_groups"].values():
        for li in lamps:
            li.hide_render = word is None
    for n, objs in {**S[f"{frame}_groups"], **(S["clock_groups"] if word else {})}.items():
        ll.group(n, *objs)
    vl.update()


def apply_camera(name):
    cfg = CAMERAS[name]
    sc = bpy.context.scene
    set_frame(cfg["frame"])
    cam = sc.camera
    cam.data.clip_start, cam.data.clip_end = 0.02, 200.0
    cam.data.shift_x, cam.data.shift_y = cfg.get("shift", (0.0, 0.0))
    bpy.context.view_layer.update()


def state_of(name):
    cfg = CAMERAS[name]
    env = {"chain": _ENV_LIT, "phones": _ENV_PHONES, "phone_one": _ENV_PHONE1}
    return cfg["state"] or env[cfg["frame"]]


def _render(out, samples=64, res=(1920, 1080), exposure=EXPOSURE, world=0.0, noise_threshold=0.03):
    """setkit.render with this stage's sampling (the layers are denoised one by one, by light_layers)."""
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new("void")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = world
    cy = sc.cycles
    cy.device, cy.samples, cy.seed = "CPU", samples, 7
    cy.use_adaptive_sampling, cy.adaptive_threshold = True, noise_threshold
    cy.use_denoising = False
    cy.max_bounces, cy.volume_bounces = 6, 0
    cy.sample_clamp_indirect, cy.blur_glossy = 3.0, 0.4
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = out
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {res[0]}x{res[1]} {samples} samples: {time.time() - t0:.1f} s", flush=True)


def distance(res, samples=24):
    """How far everything the lens sees is, 0..1 over mx.MIST_M: by it relay_void_mix lays the colour of the dark. A quick
    render of its own with the haze left out, because light scattered in it leaves the pass noisy. None if it fails."""
    sc, vl = bpy.context.scene, bpy.context.view_layer
    cy, ms = sc.cycles, sc.world.mist_settings
    ms.start, ms.depth, ms.falloff = 0.0, mx.MIST_M, "LINEAR"
    blank = bpy.data.materials.new("no light")          # nothing to shade and nothing to light: only the rays from the lens
    blank.use_nodes = True
    nt = blank.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 0.0
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    fog = [o for o in S["fog"] if not o.hide_render]
    before = sc.compositing_node_group, cy.samples, cy.use_adaptive_sampling, vl.cycles.denoising_store_passes
    tmp = tempfile.mkdtemp(prefix="mist_", dir=os.environ.get("LAYERS_TMP") or None)
    tree = bpy.data.node_groups.new("distance", "CompositorNodeTree")
    t0 = time.time()
    try:
        for o in fog:
            o.hide_render = True
        vl.material_override, vl.cycles.denoising_store_passes = blank, False
        cy.samples, cy.use_adaptive_sampling = samples, False
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = tree.nodes.new("CompositorNodeRLayers")
        rl.scene = sc
        tree.links.new(rl.outputs["Image"], tree.nodes.new("NodeGroupOutput").inputs["Image"])
        wr = tree.nodes.new("CompositorNodeOutputFile")
        wr.format.media_type = "IMAGE"
        wr.format.file_format, wr.format.color_mode, wr.format.color_depth = "OPEN_EXR", "RGB", "16"
        wr.file_output_items.clear()
        wr.directory, wr.file_name = tmp, "m_"
        tree.links.new(rl.outputs["Mist"], wr.inputs[wr.file_output_items.new("RGBA", "mist").name])
        sc.compositing_node_group = tree
        sc.render.filepath = os.path.join(tmp, "plate.png")
        bpy.ops.render.render(write_still=True)
        exr = [os.path.join(d, f) for d, _, fs in os.walk(tmp) for f in fs if f.endswith(".exr")]
        if len(exr) != 1:
            print(f"RELAY no distance pass ({exr}): the dark is laid by height in the frame instead", flush=True)
            return None
        print(f"RELAY distances in {time.time() - t0:.1f} s", flush=True)
        return np.clip(np.nan_to_num(ll._exr_to_array(exr[0], res), nan=1.0), 0.0, 1.0)[..., :1]
    finally:
        for o in fog:
            o.hide_render = False
        vl.material_override = None
        sc.compositing_node_group, cy.samples, cy.use_adaptive_sampling, vl.cycles.denoising_store_passes = before
        bpy.data.node_groups.remove(tree)
        bpy.data.materials.remove(blank)
        shutil.rmtree(tmp, ignore_errors=True)


def _share(objs, res):
    """The box round some objects in the frame, as fractions of it."""
    b = _bbox_px(bpy.context.scene, objs, res)
    return np.array((b[0] / res[0], b[1] / res[1], b[2] / res[0], b[3] / res[1]), np.float32)


def layers_of(frame, word, samples, res, exposure, noise):
    """A frame's layers: from this process, from LAYERS_DIR, or rendered now (and kept in both)."""
    key = (frame, word, samples, tuple(res), noise)
    if key in CACHE:
        return CACHE[key]
    stem, path = f"relay_void_{frame}{'_' + word if word else ''}_{res[0]}_", None
    if os.environ.get("LAYERS_DIR"):
        path = os.path.join(os.environ["LAYERS_DIR"], stem + mx.signature(SOURCE_MARK, samples, tuple(res), noise) + ".npz")
        if os.path.exists(path):
            print(f"RELAY the layers of {os.path.basename(path)}: no render", flush=True)
            CACHE[key] = mx.kept(path)
            return CACHE[key]
    set_frame(frame, word)
    layers = ll.render_layers(_render, samples, res, exposure=exposure, noise_threshold=noise)
    far = distance(res)
    if far is not None:
        layers["mist"] = far
    if word:
        layers["_letters"] = _share(S["clock"][word] + S["clock"]["pm"], res)
        layers["_phone"] = _share(S["alone"], res)
    CACHE[key] = mx.half(layers)
    if path:
        for old in glob.glob(os.path.join(os.environ["LAYERS_DIR"], stem + "*.npz")):       # of an earlier build: of no use now
            if len(os.path.basename(old)) == len(os.path.basename(path)):
                os.remove(old)
        mx.keep(path, layers)
    return CACHE[key]


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(out, samples=64, res=(1920, 1080), exposure=EXPOSURE, noise_threshold=None, **kw):
        name = which_camera()
        cfg, state = CAMERAS[name], state_of(name)
        noise = (0.015 if res[0] >= 1280 else 0.03) if noise_threshold is None else noise_threshold
        apply_camera(name)
        for key in [k for k in CACHE if k[0] != cfg["frame"]]:
            del CACHE[key]
        layers, word = layers_of(cfg["frame"], None, samples, res, exposure, noise), None
        if cfg.get("word"):
            word = state
            layers = mx.stand(layers, layers_of(cfg["frame"], word, samples, res, exposure, noise))
        set_frame(cfg["frame"], word)           # the scene as the picture shows it, for frame_metadata
        mx.develop(layers, cfg["frame"], state, word, out, exposure, mx.horizon(cfg, res))
    render._orig = orig
    sk.render = render


def build(cast=True):
    S.clear()
    CACHE.clear()
    st.LIGHTS.clear()
    st.materials()
    floor = st.floor()
    first = set(bpy.data.objects)
    pools()
    objects()
    line()
    backlight()
    room = st.haze_room("haze_room", (1.8, 0.0, 2.6), (16.0, 12.0, 5.4), ROOM_HAZE)
    # haze is seen, never mirrored: the bright beam above the phone washed its glossy display to tan (V1 preview 1)
    for h in S["haze"] + [room]:
        h.visible_glossy = False
    S["fog"] = S["haze"] + [room]
    S["chain_set"] = [o for o in bpy.data.objects if o not in first and o is not floor]
    S["chain_groups"] = dict({f"pool{i}": S["spots"][i] for i in range(4)}, **{f"haze{i}": S["beams"][i] for i in range(4)},
                             far=[S["far"]], display=[S["display"]], halo=[S["phone_light"], S["phone_halo"]],
                             dial=[S["handset_display"]], laptop=[S["screen_laptop"], S["laptop_light"]],
                             **{f"strip{k}": [S["segments"][k]] for k in range(3)}, **{f"spill{k}": S["kicks"][k] for k in range(3)},
                             **{f"edge{k}": S["edges"][k] for k in range(3)})
    two_phones()
    one_phone()
    for n, p in FOCUS.items():
        e = bpy.data.objects.new(n, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = p
    bpy.context.view_layer.use_pass_mist = True
    install_hook()


# ---------------------------------------------------------------- the graphics' coordinates

def _px(scene, p, res):
    v = world_to_camera_view(scene, scene.camera, Vector(p))
    return [round(v.x * res[0], 1), round((1 - v.y) * res[1], 1)], v.z


def _bbox_px(scene, objs, res):
    dg = bpy.context.evaluated_depsgraph_get()
    xs, ys = [], []
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        for v in list(me.vertices)[::5]:
            p, _ = _px(scene, o.matrix_world @ v.co, res)
            xs.append(p[0])
            ys.append(p[1])
        ev.to_mesh_clear()
    return [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)]


def words(scene, res):
    """Where the four chain words go in the line frame, for the graphics (never anything drawn in 3D). Each word sits
    on the floor of its own pool, in front of its object and to the right of the line (which runs lower left to upper
    right through the objects): a floor point 0.24 m toward the camera and 0.15 m to its right of the pool's centre,
    pushed down if needed to clear the object's box by a margin. `object_box_px` (x0, y0, x1, y1) lets the graphics
    keep clear of every object; `max_width_px` keeps a word clear of its neighbours. Also the pool centres and the
    line's ends, in frame pixels."""
    cam = scene.camera.matrix_world
    cpos = cam.translation
    right = (cam.to_3x3() @ Vector((1.0, 0.0, 0.0)))
    right = Vector((right.x, right.y, 0.0)).normalized()
    out = []
    margin = 0.030 * res[1]
    boxes = [_bbox_px(scene, objs, res) for objs in S["pool_objs"]]
    for i, (x, y) in enumerate(POOLS):
        centre, depth = _px(scene, (x, y, 0.0), res)
        toward = Vector((cpos.x - x, cpos.y - y, 0.0)).normalized()
        rim, _ = _px(scene, (x + toward.x * SPOT["pool"], y + toward.y * SPOT["pool"], 0.0), res)
        p = Vector((x, y, 0.0)) + toward * 0.24 + right * 0.15
        wp, _ = _px(scene, tuple(p), res)
        wp[1] = max(wp[1], boxes[i][3] + margin)
        out.append(dict(word=WORDS[i], pool=i + 1, pool_centre_px=centre, near_rim_px=rim, depth_m=round(depth, 3),
                        object_box_px=boxes[i], word_px=[round(wp[0], 1), round(wp[1], 1)]))
    # the room each word has: the widest box centred on word_px, one cap height tall, that touches no object, no part
    # of the line and no neighbouring word's half of the gap, and keeps 16 px inside the frame
    cap = 0.032 * res[1]
    line_pts = []
    for k in range(3):
        a = Vector((POOLS[k][0] + ENDS[k][1], POOLS[k][1], 0.004))
        b = Vector((POOLS[k + 1][0] - ENDS[k + 1][0], POOLS[k + 1][1], 0.004))
        line_pts += [_px(scene, tuple(a.lerp(b, t / 40)), res)[0] for t in range(41)]
    for i, w in enumerate(out):
        x, y = w["word_px"]
        room = min(x - 16, res[0] - 16 - x)
        for b in boxes:
            if b[1] - cap / 2 <= y <= b[3] + cap / 2:
                room = min(room, x - b[2] if b[2] <= x else (b[0] - x if b[0] >= x else 0.0))
        for p in line_pts:
            if abs(p[1] - y) <= cap / 2 + 3:
                room = min(room, abs(p[0] - x) - 3)
        for j, o in enumerate(out):
            if j != i and abs(o["word_px"][1] - y) <= cap * 1.2:
                room = min(room, abs(o["word_px"][0] - x) / 2)
        w["max_width_px"] = round(max(0.0, 2 * room), 1)
        w["cap_height_px"] = round(cap, 1)
        w["in_frame"] = 0 <= x <= res[0] and 0 <= y <= res[1]
        w["clear_of_objects"] = not any(b[0] <= w["word_px"][0] <= b[2] and b[1] <= w["word_px"][1] <= b[3]
                                        for b in boxes)
    ends = []
    for k in range(3):
        a = (POOLS[k][0] + ENDS[k][1], POOLS[k][1], 0.004)
        b = (POOLS[k + 1][0] - ENDS[k + 1][0], POOLS[k + 1][1], 0.004)
        ends.append(dict(segment=f"{k + 1}-{k + 2}", from_px=_px(scene, a, res)[0], to_px=_px(scene, b, res)[0]))
    return {**sk.plate_optics(scene.camera.get("stage_camera", "line"), scene, res),
            "anchor": "word_px is the centre of the word's cap height, top-left origin, frame pixels",
            "use": "story typography written as the narration speaks it (SHOTPLAN chain_words), never a standing "
                   "label or tag on the objects",
            "words": out, "line_px": ends}


def clear_area(scene, res):
    """The phone's box in the phone_one frame and the plain area over it, where the story type goes."""
    box = _bbox_px(scene, S["alone"], res)
    top = round(box[1] - 0.035 * res[1], 1)
    return {**sk.plate_optics("phone_one", scene, res), "phone_box_px": box,
            "clear_px": [round(0.10 * res[0], 1), round(0.07 * res[1], 1), round(0.90 * res[0], 1), top],
            "use": "one line of story type, centred, anywhere inside clear_px; identical in both states"}


def frame_metadata(name, scene, resolution):
    if name.startswith("phone_one"):
        meta = clear_area(scene, resolution)
        if CAMERAS[name].get("word"):
            meta["word"] = TIMES[state_of(name)] + " PM"
            meta["word_box_px"] = _bbox_px(scene, S["clock"][state_of(name)] + S["clock"]["pm"], resolution)
        return meta
    if name.startswith("line"):
        w = words(scene, resolution)
        meta = sk.screen_frame_metadata(name, scene, resolution, bpy.data.objects["screen_phone"])
        meta["sidecars"] = {"words": w}
        return meta
    if name == "laptop":
        return sk.screen_frame_metadata(name, scene, resolution, bpy.data.objects["screen_laptop"])
    return None
