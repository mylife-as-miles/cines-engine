"""Stage: the relay void (Ch 11 "What the game did, and did not, do", 11.03-11.06): the means of the chain, four
objects in the dark.

The last film's void grammar: black space, a black-painted hardboard stage floor fading into the dark, hard top spots
from high above with a feathered haze column round each cone and a very thin haze through the whole space. Four objects
at real size, each alone in its own pool, the pools along a receding diagonal 1.2 m apart:

    pool 1  a generic slab phone face up, a satin metal band, a black bezel, its display amber, a warm halo round it (GIRL)
    pool 2  an over-ear headset standing on its cushions                                                  (OTHER PLAYER)
    pool 3  a household cordless handset lying face down, its empty charging base beyond it               (PARENT)
    pool 4  an open laptop, its screen a blank cold glow, turned away down the line                       (FBI)

A thin line of amber light (a flat LED-neon strip lying on the floor, rounded tips) joins the lit pools. No door frame,
no people (`cast` is ignored), no text, no logos. Amber only on the signal: the phone's display, its halo and its breath
in the haze, the line, the band of light it lays on the floor and the edges of the objects it reaches. The emitters
(and only they) get a soft fog glow in the compositor from the render's emission pass. Their strengths are kept where
AgX and the film's grade leave them orange (see relay_void_set.AMBER): a brighter emitter only goes cream.

Dial (environment): LIT, a four-digit mask, one digit per pool (default 1111) for the `line` camera. A lit pool has its
spot on (and its haze); a dark pool keeps a faint standby glow (4 %), so its object is only a shape in the dark. The
phone's display is on while pool 1 is lit; the laptop's screen while pool 4 is lit. Line segment k (pool k to k+1) is
lit when pools 1..k are all lit and either pool k+1 is lit or a later pool is (the signal runs on into a dark pool and
stops there: "the line broken after it"):

    1000  the phone alone                 1100  phone - headset          1110  phone - headset - handset
    1111  all four joined                 1101  phone - headset - (dark handset); the laptop lit but cut off

    <bpy python> -I scenes/shoot.py -- relay_void <cam|a,b|all> out.png [--res 1280x720 --spp 64]

Cameras (beat; mask):
  line, line_<mask>  11.03-11.06: low (0.5 m) and long (55 mm) from behind the phone's shoulder, up the diagonal: the
                     phone large in the lower left, the headset left of centre, the handset and its base beyond, the
                     laptop on the upper third line at about 70 % across, the pools overlapping in depth and the haze
                     columns filling the top. Identical framing for every mask; line_1000/1100/1110/1111/1101 carry
                     their own mask, `line` reads LIT. A final render writes the word positions (frame pixels, with
                     each object's keep-out box and each word's room) to out/stages/relay_void/word_positions.json and
                     a .words.json beside the frame. The words are story typography written as the narration speaks
                     them (SHOTPLAN chain_words), never a standing label on the objects.
  headset (1100)     11.03 'another young person believed the warning': close and low beyond the headset, looking back
                     down the line to the phone's amber in the dark.
  handset (1110)     11.03 'a parent involved the FBI': close on the face-down handset and its empty base; the headset's
                     pool and the phone behind; the dark link to the laptop leaves the frame low, right of centre.
  laptop (1111)      11.03 'investigators verified crucial details': close on the open laptop's blank cold screen, the
                     whole lit line receding behind it. Its screen corners are written (screen_laptop).

Files: relay_void_set.py (floor, spots, haze, light linking, shared materials; floor and lights copied from the last
film's void_stage_set.py), relay_void_props.py (the four objects and the line). A wrapper on setkit.render sets each
camera's mask (and the glow) before it renders.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import relay_void_set as st  # noqa: E402
import relay_void_props as rp  # noqa: E402

EXPOSURE = -1.5
OUT_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "out", "stages", "relay_void"))

_ENV_LIT = os.environ.get("LIT", "").strip() or "1111"
if len(_ENV_LIT) != 4 or set(_ENV_LIT) - {"0", "1"}:
    raise ValueError(f"relay_void: LIT must be four digits of 0 and 1, not {_ENV_LIT!r}")

SPACING = 1.2
POOLS = [(SPACING * i, 0.0) for i in range(4)]
WORDS = ("GIRL", "OTHER PLAYER", "PARENT", "FBI")

# the top spots: height, offset of the lamp away from the line camera (+y: the objects' near faces fall a little
# darker, their tops and far edges take the light), pool radius on the floor, watts (about 16 W/m2 at the centre),
# blend, and the soft hotspot (fraction of the cone, gain) so a pool is brighter at its centre than at its edge
SPOT = dict(h=4.6, back=0.28, pool=0.50, watts=4300.0, blend=0.52, hot=(0.58, 0.40))
STANDBY = 0.04      # a dark pool: its lamp at 4 %, the object a shape in the dark
HAZE = 0.030        # the beam a ghost, not a slab (0.011 and 0.018 barely showed in previews 1 and 2)
HAZE_TOP = 0.25     # the haze column's radius under the lamp (0.05 drew hard walls like hanging curtains)
ROOM_HAZE = 0.0015  # a very thin even haze through the whole space, so the air between the pools is not dead
# where the line stops short of each object (metres from the pool centre: arriving, leaving)
ENDS = [(None, 0.105), (0.052, 0.052), (0.118, 0.13), (0.205, None)]
KICK_W = 0.30       # a small amber point at each lit end, so the object the line reaches takes a visible amber edge
GLOW_W = 2.5        # the line's spill, watts per metre: a thin area light 16 mm over each lit strip, facing down,
                    # lighting the floor and the objects beside it (never the strip itself): about 46 W/m2 at 1 cm,
                    # 8 at 3 cm, so a warm band 3-4 cm wide shows either side (0.6 was invisible in the round 1 wides)
GLOW_H = 0.016
# the phone: its display's strength (centre; 0.72 of it at the edge) and the two lights a lit display throws. Kept in
# the band where AgX and the grade leave it orange (see relay_void_set.AMBER): a brighter display only goes cream
SCREEN_ON = 1.5         # about 2.6 with the glow added back (preview 2's 2.4 showed about 4.5: cream, graded R-B 32;
                        # preview 3's 1.3 graded orange, (121, 94, 75), but dimmer than the floor round it)
PHONE_LIGHT_W = 8.0     # an area the size of the display facing up: its breath in the haze above the phone
PHONE_HALO_W = 10.0     # a soft point 3 cm over the display: the warm ring it throws on the floor round the phone
                        # (3 W was lost in the lit pool in preview 1)
# the glow: the emitters alone (the render's emission pass) blurred into a soft halo and added back, as a lens and the
# haze bloom a light source; the lit pools never bloom, only the line, the phone's display and the laptop's screen
GLOW = dict(threshold=0.2, strength=0.6, size=0.42)

# the objects' marks (x, y offset from the pool centre, turn)
PHONE_AT = (0.0, 0.0, -30.0)       # long axis three-quarter to the line camera, so its face shows as a screen, not a sliver
HEADSET_AT = (0.0, 0.0, 82.0)           # cups across the line: the arch reads three-quarter from both cameras;
                                        # the boom off the line, toward the near side (at 100 it hung over the line)
HANDSET_AT = (-0.02, -0.035, -50.0)     # long axis 40 deg off the line
BASE_AT = (0.30, 0.11, 40.0)             # beyond the handset: clear of the headset's arch in the line frame
LAPTOP_AT = (0.03, 0.0, 90.0)           # the screen faces -y, across the line: the line camera sees the open laptop in
                                        # profile (lid, base, the screen's lit edge) with its cold wash on the floor in
                                        # front; the close camera sees the screen three-quarter, turned toward the chain.
                                        # Round 1's 185 showed the line camera only the back of the lid, a black box
LAPTOP_GLOW = 1.9                       # a cold backlight (4.2 graded a paper-grey lightbox, about 205; 2.6 still 180;
                                        # 2.2 with the glow added back about 175: blank and cold, still a little pale)
LAPTOP_LIGHT = dict(w=40.0, spread=130.0)   # a cold wash on the deck, the floor in front and the haze round the lid

FOCUS = {
    "fx_line": (0.7, 0.0, 0.05),
    "fx_headset": (POOLS[1][0], POOLS[1][1], 0.10),
    "fx_handset": (POOLS[2][0] - 0.02, POOLS[2][1] - 0.03, 0.02),
    "fx_laptop": (POOLS[3][0] + 0.06, POOLS[3][1] - 0.02, 0.09),
}

# the line: low and long up the diagonal from behind the phone's shoulder, the pools overlapping in depth: the phone
# large in the lower left, the headset left of centre, the handset beyond it, the laptop on the upper third line at
# two thirds across, the haze columns filling the top (round 1: 35 mm from 2.5 m, 0.55 m up read as a toy diorama;
# preview 2: 55 mm from 1.95 m, 0.50 m up still left the phone small, 130 px of 1280; now 1.55 m, 0.34 m up, 170 px).
# f/16 focused 2.2 m out keeps both the phone and the laptop within about 2 px of sharp
LINE = dict(loc=(-1.365, -0.663, 0.34), aim=(2.3, 0.35, -0.1), lens=55, focus="fx_line", fstop=16.0)
MASKS = ("1000", "1100", "1110", "1111", "1101")
CAMERAS = {"line": dict(LINE, lit=None, beat="11.03-11.06 the chain (LIT)")}
for _m in MASKS:
    CAMERAS[f"line_{_m}"] = dict(LINE, lit=_m, beat=f"11.03-11.06 the chain, LIT={_m}")
CAMERAS.update({
    "headset": dict(loc=(2.1, -0.45, 0.22), aim=(0.7, 0.12, 0.06), lens=50, focus="fx_headset", fstop=4.0,
                    lit="1100", beat="11.03 'another young person believed the warning'"),
    "handset": dict(loc=(3.3, -0.38, 0.40), aim=(2.3, 0.14, 0.03), lens=38, focus="fx_handset", fstop=4.0,
                    lit="1110", beat="11.03 'a parent involved the FBI'"),
    "laptop": dict(loc=(4.48, -0.72, 0.30), aim=(3.09, 0.08, 0.08), lens=36, focus="fx_laptop", fstop=5.0,
                   lit="1111", beat="11.03 'investigators verified crucial details'"),
})

# a preview run may render only some cameras: RELAY_CAMS="line_1111,headset" (shoot.py's `all` walks CAMERAS)
if os.environ.get("RELAY_CAMS"):
    CAMERAS = {k: v for k, v in CAMERAS.items() if k in os.environ["RELAY_CAMS"].split(",")}

S = {}


def seg_lit(mask, k):
    """Segment k (pool k to k+1): lit when pools 1..k+1 are lit, or when pools 1..k are lit, pool k+1 is dark and a
    later pool is lit (the signal runs into the dark pool and stops: the break is after it)."""
    if not all(c == "1" for c in mask[:k + 1]):
        return False
    return mask[k + 1] == "1" or "1" in mask[k + 2:]


def _p(i, dx=0.0, dy=0.0):
    return (POOLS[i][0] + dx, POOLS[i][1] + dy, 0.0)


# ---------------------------------------------------------------- build

def pools():
    S["spots"], S["haze"] = [], []
    for i, (x, y) in enumerate(POOLS):
        lamp = (x, y + SPOT["back"], SPOT["h"])
        aim = (x, y, 0.0)
        reach = math.dist(lamp, aim)
        size = 2 * math.degrees(math.atan(SPOT["pool"] / reach))
        main = st.spot(f"spot_{i}", lamp, aim, SPOT["watts"], size, SPOT["blend"], radius=0.07)
        hot = st.hotspot(main, *SPOT["hot"])
        S["spots"].append([(main, main.data.energy), (hot, hot.data.energy)])
        S["haze"].append(st.haze_cone(f"haze_{i}", lamp, aim, SPOT["pool"] + 0.35, HAZE_TOP, HAZE, drift=0.7))
    room = st.haze_room("haze_room", (1.8, 0.0, 2.6), (16.0, 12.0, 5.4), ROOM_HAZE)
    # haze is seen, never mirrored: the bright beam above the phone washed its glossy display to tan (preview 1)
    for h in S["haze"] + [room]:
        h.visible_glossy = False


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
    S["phone"], S["screen_phone"], S["phone_light"], S["phone_halo"] = rp.phone(_p(0, *PHONE_AT[:2]), PHONE_AT[2])
    hs = rp.headset(_p(1, *HEADSET_AT[:2]), HEADSET_AT[2])
    ground(hs)
    hn = rp.handset(_p(2, *HANDSET_AT[:2]), HANDSET_AT[2])
    base, cord = rp.charging_base(_p(2, *BASE_AT[:2]), BASE_AT[2], cord_to=_p(2, 0.85, 1.6))
    h, scr, li, parts = rp.laptop(_p(3, *LAPTOP_AT[:2]), LAPTOP_AT[2], LAPTOP_GLOW)
    S["screen_laptop"], S["laptop_light"] = scr, li
    li.data.energy = LAPTOP_LIGHT["w"]
    li.data.spread = math.radians(LAPTOP_LIGHT["spread"])
    S["laptop_light_w"] = li.data.energy
    # each pool's object, for the word placement's keep-out boxes (the cord runs off into the dark: not counted)
    S["pool_objs"] = [_meshes(S["phone"]), _meshes(hs), _meshes(hn) + _meshes(base),
                      _meshes(h) + [o for o in parts if o.type == "MESH"]]


def line():
    S["segments"], S["kicks"] = [], []
    for k in range(3):
        a = POOLS[k][0] + ENDS[k][1]
        b = POOLS[k + 1][0] - ENDS[k + 1][0]
        y = POOLS[k][1]
        seg = rp.line_segment(f"line_{k}", (a, y), (b, y))
        S["segments"].append(seg)
        # the ends: a little stronger and just past the strip's end, so the object it reaches takes an amber edge
        kicks = [st.point(f"line_{k}_kick_a", (a - 0.008, y, 0.014), KICK_W, st.AMBER_LIGHT, radius=0.006),
                 st.point(f"line_{k}_kick_b", (b + 0.008, y, 0.014), KICK_W, st.AMBER_LIGHT, radius=0.006)]
        L = b - a - 0.01
        strip = st.area(f"line_{k}_glow", ((a + b) / 2, y, GLOW_H), ((a + b) / 2, y, 0.0), (L, 0.006), GLOW_W * L,
                        st.AMBER_LIGHT)
        kicks.append(strip)
        seg.visible_shadow = False      # a 4.5 mm strip: its own shadow under the spill light would only cut the band
        S["kicks"].append(kicks)
    # the spill lights the floor and the objects, never the strip (it is its own light)
    st.link_lights([kk for ks in S["kicks"] for kk in ks], exclude=S["segments"], tag="line_spill")


def backlight():
    """The far dark: one large, weak, cold source far behind the line and high, seen only as a faint sheen on the
    floor toward the horizon and a thin rim on the objects' far edges, so the void has depth and the dark pools'
    objects keep a shape."""
    # 900 W drew a hard bright horizon across the wide (preview 1): now only a faint gradient into the black
    li = st.area("far_sheen", (2.2, 16.0, 3.2), (1.8, 0.0, 0.0), (6.0, 2.4), 260.0, (0.80, 0.87, 1.0))
    li.visible_glossy = True
    S["far"] = li


def set_lit(mask):
    for i in range(4):
        on = mask[i] == "1"
        for li, e0 in S["spots"][i]:
            li.data.energy = e0 * (1.0 if on else STANDBY)
        S["haze"][i].hide_render = not on
    on = mask[0] == "1"
    m = S["screen_phone"].data.materials[0]
    m.node_tree.nodes["screen_strength"].outputs[0].default_value = SCREEN_ON if on else 0.0
    S["phone_light"].data.energy = PHONE_LIGHT_W if on else 0.0
    S["phone_halo"].data.energy = PHONE_HALO_W if on else 0.0
    on = mask[3] == "1"
    m = S["screen_laptop"].data.materials[0]
    m.node_tree.nodes["screen_strength"].outputs[0].default_value = LAPTOP_GLOW if on else 0.0
    S["laptop_light"].data.energy = S["laptop_light_w"] if on else 0.0
    for k, seg in enumerate(S["segments"]):
        lit = seg_lit(mask, k)
        seg.data.materials[0] = st.M["line lit"] if lit else st.M["line dark"]
        for kk in S["kicks"][k]:
            kk.hide_render = not lit
    print(f"RELAY LIT={mask}: segments {[seg_lit(mask, k) for k in range(3)]}", flush=True)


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


def apply_camera(name):
    cfg = CAMERAS.get(name, {})
    mask = cfg.get("lit") or _ENV_LIT
    set_lit(mask)
    sc = bpy.context.scene
    cam = sc.camera
    if cam is not None:
        cam.data.clip_start, cam.data.clip_end = 0.02, 200.0
        sx, sy = cfg.get("shift", (0.0, 0.0))
        cam.data.shift_x, cam.data.shift_y = sx, sy
    glow(sc)
    sc.cycles.sample_clamp_indirect = 3.0
    sc.cycles.blur_glossy = 0.5
    sc.cycles.seed = 7
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH"),
                 ("denoising_input_passes", "RGB_ALBEDO_NORMAL")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    bpy.context.view_layer.update()
    print(f"RELAY camera {name or '?'}: LIT={mask}", flush=True)


def glow(sc):
    """The emitters' soft halo in the compositor: the emission pass through a fog glow, added to the image."""
    try:
        bpy.context.view_layer.use_pass_emit = True
        tree = bpy.data.node_groups.get("relay glow")
        if tree is None:
            tree = bpy.data.node_groups.new("relay glow", "CompositorNodeTree")
            tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            rl = tree.nodes.new("CompositorNodeRLayers")
            rl.scene = sc
            gl = tree.nodes.new("CompositorNodeGlare")
            gl.name = "glare"
            gl.inputs["Type"].default_value = "Fog Glow"
            gl.inputs["Quality"].default_value = "High"
            gl.inputs["Threshold"].default_value = GLOW["threshold"]
            gl.inputs["Strength"].default_value = GLOW["strength"]
            gl.inputs["Size"].default_value = GLOW["size"]
            gl.inputs["Saturation"].default_value = 1.0
            add = tree.nodes.new("ShaderNodeMix")
            add.data_type, add.blend_type = "RGBA", "ADD"
            st._in(add, "Factor").default_value = 1.0
            out = tree.nodes.new("NodeGroupOutput")
            tree.links.new(rl.outputs["Emission"], gl.inputs["Image"])
            tree.links.new(rl.outputs["Image"], st._in(add, "A"))
            tree.links.new(gl.outputs["Glare"], st._in(add, "B"))
            tree.links.new(st._out(add, "Result"), out.inputs["Image"])
        sc.compositing_node_group = tree
        sc.render.use_compositing = True
    except Exception as e:  # never let the glow stop a render
        print(f"RELAY glow skipped: {e!r}", flush=True)


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(*args, **kw):
        apply_camera(which_camera())
        kw.setdefault("world", 0.0)
        return orig(*args, **kw)
    render._orig = orig
    sk.render = render


def build(cast=True):
    S.clear()
    st.LIGHTS.clear()
    st.materials()
    st.floor()
    pools()
    objects()
    line()
    backlight()
    for n, p in FOCUS.items():
        e = bpy.data.objects.new(n, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = p
    set_lit(_ENV_LIT)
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


def frame_metadata(name, scene, resolution):
    if name.startswith("line"):
        w = words(scene, resolution)
        try:
            os.makedirs(OUT_DIR, exist_ok=True)
            with open(os.path.join(OUT_DIR, "word_positions.json"), "w") as f:
                json.dump({**w, "cameras": [n for n in CAMERAS if n.startswith("line")],
                           "note": "identical framing for every line_<mask> render"}, f, indent=2)
                f.write("\n")
        except OSError as e:
            print(f"RELAY word positions not written: {e}", flush=True)
        meta = sk.screen_frame_metadata(name, scene, resolution, bpy.data.objects["screen_phone"])
        meta["sidecars"] = {"words": w}
        return meta
    if name == "laptop":
        return sk.screen_frame_metadata(name, scene, resolution, bpy.data.objects["screen_laptop"])
    return None
