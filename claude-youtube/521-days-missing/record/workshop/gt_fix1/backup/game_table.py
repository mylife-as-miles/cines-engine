"""Stage: the game table (Ch 06 "The Stranger in Among Us", Ch 07 "The Person Who Listened", Ch 11 "What the Game
Did"; also cut into chapters 01, 04, 05 and 10 by the shot plan).

An abstract picture of "a game built around hidden information", copied from no real game: a round dark wooden
table in black space under one low industrial pendant (spun steel shade, pale enamel inside, a frosted globe, a
fabric cord rising into the dark), and ten plain turned pawns (a sphere on a tapered body, 5 cm tall, matte paint in
ten quiet desaturated tones) standing in a ring in the lamp's pool. A squared deck of plain face-down cards and two
dealt cards wait at the edge of the light (nothing printed on them). One pawn (the teal-grey one, slot 4) is the
same as the others, but its shadow falls the other way, toward the centre: the hidden role. No people, ever.

The chain (the people who passed the warning on) is the same table with the ring cleared and the pendant off: four
pieces in a line left to right, well apart (the girl: a small sage pawn; the other player: a small stone pawn; the
parent: a taller pawn; the FBI: a plain dark block), each with its own small cold pool from above and an AMBER rim
from behind (the film's signal colour, here and nowhere else in this stage). The table in front of each piece is
left clear for the word the graphics write under it.

Dial (environment):
  LIT=4 (default) | 0..4 | a four-digit mask such as 0001
            for the camera `chain` only: how many pieces are lit, from the left (or which, as a mask). The shot plan
            renders only chain_0 and chain_4 and composites the rest with the matte passes.

Cameras (beat):
  ring         01-07, 06-01 (+ chapter super), 10-08, 11-01: three-quarter view of the ring of ten in the pool,
               the pendant whole in frame, black space on the left for the super
  ring_out     04-07 'she reportedly believed the police were no longer looking': one pawn (the girl's sage pawn,
               out of its slot) alone just outside the pool at the edge of the dark, the ring soft in the light
               behind; low, 50 mm f/2, three-quarter, never square-on
  shadow       01-09, 06-02, 11-03: close on the hidden-role pawn, its shadow falling toward the centre while its
               neighbours' (soft, before and behind it) fall outward
  two          06-03, 06-05, 10-09, 11-04 (+ table_thread): the girl's and the other player's pawns a little way out
               of the ring (their two slots empty behind them), close together, the table clear between them for the
               amber thread; writes two_positions.json (base positions in frame pixels)
  top          05-16, 11-02: straight down on the ring, a graphic circle (the pendant hidden from this camera only)
  pair         01-08 (added: the shot plan's 'two pawns close, their lamp shadows long' insert, which it meant to
               crop from a 2560 ring plate): two neighbours in the ring, close, from the side
  chain_0      06-08, 07-05: the four pieces unlit (LIT=0)
  chain_4      07-09, 07-13: all four lit (LIT=4); LIT=1, 2, 3 and 0001 are composited from chain_0 + chain_4 with
  chain_matte_1 .. chain_matte_4   one matte per piece (its pool and rim, white on black, direct light only;
               the piece itself white, the other three pieces black), registered to chain_0 / chain_4; use the raw
               PNG (a _graded copy of a matte is useless: delete it if the mattes rode in a graded run)
  chain        the same framing at the LIT dial, if a composite reads false and a state must be rendered
  The chain cameras write chain_positions.json (each piece's base, top and a word anchor on the table in front).

    <bpy python> -I scenes/shoot.py -- game_table ring,ring_out,shadow,two,top,pair,chain_0,chain_4 out/stages/game_table/final.png --res 1280x720 --spp 64 --nocast
    <bpy python> -I scenes/shoot.py -- game_table chain_matte_1,chain_matte_2,chain_matte_3,chain_matte_4 out/stages/game_table/final.png --res 1280x720 --spp 64 --nocast --nograde

Every camera shows a different arrangement of the same table (which pawns stand where, lamp on or off), so a
wrapper on setkit.render sets the arrangement, the lights and the passes for the camera about to render (as the
last film's evidence_table.py does). The seed is fixed. Geometry: game_table_set.py; materials: game_table_mats.py.
"""
import json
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
import game_table_mats as mt  # noqa: E402
import game_table_set as st  # noqa: E402

OUT_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "out", "stages", "game_table"))

TOP = st.TOP
EXPOSURE = -1.5
RING_R = 0.17                     # ring radius (pawn centres)
N = 10
ODD = 4                           # the hidden role's slot
H_BULB = 0.27                     # bulb centre above the table top
BULB = Vector((0.0, 0.0, TOP + H_BULB))
POOL_R = 0.36                     # where the pendant's cone is cut off on the table
LAMP_RGB = (0.86, 0.92, 1.0)      # cold white: no lamp is ever amber
FILL_RGB = (0.80, 0.87, 0.97)
AMBER = (1.0, 0.50, 0.13)         # the signal: the chain's rims only (the film's amber)
RIM_RGB = (1.0, 0.36, 0.045)      # the rim light's own colour: deeper than AMBER, because AgX and the grade's s=0.55
#                                   pull a lit edge back toward tan; measured on the graded frame
LAMP_W = 30.0                     # the pendant's spot (W)

# ten quiet desaturated tones, by slot (linear RGB); slot 6 is the girl's pawn, slot 7 the other player's
TONES = [
    (0.105, 0.125, 0.155),   # 0 slate blue
    (0.100, 0.106, 0.080),   # 1 moss
    (0.205, 0.198, 0.182),   # 2 putty
    (0.058, 0.062, 0.068),   # 3 charcoal
    (0.088, 0.128, 0.130),   # 4 teal grey: the hidden role
    (0.128, 0.108, 0.125),   # 5 dusty plum
    (0.115, 0.135, 0.112),   # 6 sage: the girl
    (0.165, 0.158, 0.146),   # 7 stone: the other player
    (0.150, 0.126, 0.128),   # 8 rose grey
    (0.285, 0.282, 0.268),   # 9 bone
]
PARENT_RGB = (0.128, 0.134, 0.142)  # pewter
SLOT_DEG = [36.0 * i for i in range(N)]


def polar(r, deg, z=0.0):
    a = math.radians(deg)
    return Vector((r * math.cos(a), r * math.sin(a), z))


def slot(i, z=0.0):
    return polar(RING_R, SLOT_DEG[i], z)


GIRL, OTHER = 6, 7
LONER_AT = polar(0.372, 213.0)                     # just outside the pool's edge (cut off at POOL_R)
PAIR_C = polar(0.285, 236.0)                       # the two, a little way out of the ring by their own slots
_t = Vector((-math.sin(math.radians(236.0)), math.cos(math.radians(236.0)), 0.0))
PAIR_AT = (PAIR_C - 0.047 * _t, PAIR_C + 0.047 * _t)   # girl first (toward slot 6's side), then the other player
INSERT = (0, 1)                                    # the pair insert's two neighbours
INSERT_MID = (slot(0) + slot(1)) / 2

CHAIN_Y = -0.02
CHAIN_X = (-0.195, -0.065, 0.065, 0.195)
CHAIN_WORDS = ("GIRL", "OTHER PLAYER", "PARENT", "FBI")
POOL_SMALL_R = 0.056


def _lit_from_env():
    v = os.environ.get("LIT", "4").strip()
    if len(v) == 4 and set(v) <= {"0", "1"}:
        return tuple(c == "1" for c in v)
    n = int(v)
    if not 0 <= n <= 4:
        raise ValueError(f"game_table: LIT must be 0..4 or a four-digit mask, not {v!r}")
    return tuple(i < n for i in range(4))


LIT = _lit_from_env()


def _v(p, z):
    return (round(p.x, 5), round(p.y, 5), round(TOP + z, 5))


def _cams():
    c = {}
    # ring: level camera with a lens shift down, so the pendant's cord hangs truly vertical; the ring and the
    # lamp sit right of centre, black space on the left for the chapter super
    aim = polar(0.06, 136.0)
    c["ring"] = dict(loc=_v(polar(0.74, 226.0), 0.19), aim=_v(aim, 0.19), lens=26, shift_y=-0.05, focus="ring_focus",
                     fstop=4.0, scene="ring", beat="01-07, 06-01 (+ super), 10-08, 11-01: the ring under the lamp")
    po = slot(ODD)
    u = po.normalized()
    t = Vector((-u.y, u.x, 0.0))
    d = (t + u).normalized()                        # 45 degrees between the ring's tangent and outward
    c["shadow"] = dict(loc=_v(po + d * 0.42, 0.13), aim=_v(po - u * 0.018, 0.02), lens=70, focus=f"pawn_{ODD}",
                       fstop=5.6, scene="ring", beat="01-09, 06-02, 11-03: the one wrong shadow")
    lo = LONER_AT
    c["ring_out"] = dict(loc=_v(lo + polar(0.38, 195.0), 0.05), aim=_v(lo * 0.4, 0.03), lens=50, focus="loner",
                         fstop=2.0, scene="ring", extra=("loner",), hide_slots=(GIRL,),
                         beat="04-07: one pawn alone at the edge of the dark, the ring soft behind")
    c["two"] = dict(loc=_v(PAIR_C + polar(0.50, 240.0), 0.10), aim=_v(PAIR_C * 0.92, 0.022), lens=60,
                    focus="two_focus", fstop=4.0, scene="ring", extra=("pair",), hide_slots=(GIRL, OTHER), cards=False,
                    beat="06-03, 06-05, 10-09, 11-04: the two pawns out of the ring (+ amber thread in the comp)")
    c["top"] = dict(loc=(0.0, -0.0004, TOP + 1.02), aim=(0.0, 0.0, TOP), lens=40, focus="ring_focus", fstop=8.0,
                    scene="ring", lamp_seen=False, haze=False, cards=False,
                    beat="05-16, 11-02: the ring straight down, a graphic circle")
    im = INSERT_MID
    c["pair"] = dict(loc=_v(im + polar(0.48, 18.0 + 11.0), 0.11), aim=_v(im, 0.021), lens=85, focus="pair_focus",
                     fstop=5.6, scene="ring", beat="01-08 insert: two pawns close, their lamp shadows")
    chain = dict(loc=(0.0, -0.84, TOP + 0.24), aim=(0.0, CHAIN_Y, TOP + 0.017), lens=52, focus="chain_focus",
                 fstop=4.0, scene="chain")
    c["chain_0"] = dict(chain, lit=(False,) * 4, beat="06-08, 07-05: the four pieces unlit (LIT=0)")
    c["chain_4"] = dict(chain, lit=(True,) * 4, beat="07-09, 07-13: all four lit (LIT=4)")
    c["chain"] = dict(chain, lit=LIT, beat="the chain at the LIT dial")
    for k in range(1, 5):
        c[f"chain_matte_{k}"] = dict(chain, lit=tuple(i == k - 1 for i in range(4)), matte=k, exposure=2.5,
                                     beat=f"matte of piece {k} ({CHAIN_WORDS[k - 1]}): its pool and rim")
    return c


CAMERAS = _cams()

M = {}
G = {}
S = {}


def group(name, obs):
    G.setdefault(name, []).extend(obs if isinstance(obs, (list, tuple)) else [obs])


def empty(name, loc):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    return e


def link_set(name, entries):
    """A light-linking collection: entries are (object, 'INCLUDE' | 'EXCLUDE')."""
    coll = bpy.data.collections.new(name)
    for ob, state in entries:
        coll.objects.link(ob)
        coll.collection_objects[len(coll.collection_objects) - 1].light_linking.link_state = state
    return coll


def spot(name, loc, energy, rgb, size_deg, blend, soft, aim=None):
    li = bpy.data.lights.new(name, "SPOT")
    li.energy, li.color = energy, rgb
    li.spot_size, li.spot_blend = math.radians(size_deg), blend
    li.shadow_soft_size = soft
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if aim is not None:
        ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def materials():
    M.update(
        wood=mt.table_wood("table wood", radius=st.R_TABLE),
        leg=mt.dark_matte("table base", (0.012, 0.011, 0.010), 0.6),
        floor=mt.dark_matte("floor", (0.012, 0.012, 0.013), 0.8),
        outer=mt.painted_metal("shade paint"),
        inner=mt.enamel("shade enamel"),
        socket=mt.dark_matte("socket bakelite", (0.012, 0.012, 0.013), 0.45),
        cord=mt.fabric_cord("cord"),
        bulb=mt.glow("bulb", (0.90, 0.95, 1.0), 26.0),
        cards=mt.card_stack("cards"),
        block=mt.block_paint("block paint"),
        parent=mt.pawn_paint("pawn pewter", PARENT_RGB, 11.0),
        matte=mt.matte_white(),
        matte_piece=mt.matte_emit(),
        matte_off=mt.matte_emit("chain matte other piece", 0.0),
    )
    for i, rgb in enumerate(TONES):
        M[f"pawn{i}"] = mt.pawn_paint(f"pawn tone {i}", rgb, seed=1.7 * i)


def ring():
    pawns = []
    for i in range(N):
        p = slot(i)
        pawns.append(st.pawn(f"pawn_{i}", p, M[f"pawn{i}"], turn_deg=37.0 * i))
    group("ring", pawns)
    S["pawns"] = pawns
    loner = st.pawn("loner", LONER_AT, M[f"pawn{GIRL}"], turn_deg=12.0)
    group("loner", loner)
    pair = [st.pawn("two_girl", PAIR_AT[0], M[f"pawn{GIRL}"], turn_deg=40.0),
            st.pawn("two_other", PAIR_AT[1], M[f"pawn{OTHER}"], turn_deg=200.0)]
    group("pair", pair)
    S["pair"] = pair
    group("focus", [empty("ring_focus", (0.0, 0.0, TOP + 0.025)),
                    empty("two_focus", (PAIR_C.x, PAIR_C.y, TOP + 0.024)),
                    empty("pair_focus", (INSERT_MID.x, INSERT_MID.y, TOP + 0.022)),
                    empty("chain_focus", (0.0, CHAIN_Y, TOP + 0.022))])
    group("cards", st.cards(M["cards"], polar(0.375, 112.0), 112.0 + 64.0))


def chain():
    pieces = []
    tones = (M[f"pawn{GIRL}"], M[f"pawn{OTHER}"], M["parent"])
    for k, x in enumerate(CHAIN_X[:3]):
        pieces.append(st.pawn(f"chain_{k + 1}", (x, CHAIN_Y), tones[k], scale=1.36 if k == 2 else 1.0,
                              turn_deg=60.0 * k))
    pieces.append(st.block("chain_4_block", (CHAIN_X[3], CHAIN_Y), M["block"], turn_deg=4.0))
    group("chain", pieces)
    S["chain"] = pieces
    # LIT=0: a faint cold wash from high behind and a faint cold edge on the pieces only, so the unlit chain still
    # reads as four shapes on a table at the edge of visibility
    fill = sk.area_light("chain_fill", (0.0, 0.25, TOP + 0.95), (1.1, 0.5), 2.2, FILL_RGB, spread_deg=120)
    fill.rotation_euler = (Vector((0.0, -0.05, TOP)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    fill.visible_camera = False
    edge = sk.area_light("chain_edge", (0.0, 0.62, TOP + 0.2), (0.9, 0.12), 0.9, FILL_RGB, spread_deg=90)
    edge.rotation_euler = (Vector((0.0, CHAIN_Y, TOP + 0.03)) - edge.location).to_track_quat("-Z", "Y").to_euler()
    edge.visible_camera = False
    edge.light_linking.receiver_collection = link_set("chain pieces", [(p, "INCLUDE") for p in pieces])
    group("chain_fill", [fill, edge])
    pools, rims = [], []
    for k, (x, p) in enumerate(zip(CHAIN_X, pieces)):
        h = p["height"]
        pool = spot(f"chain_pool_{k + 1}", (x, CHAIN_Y + 0.014, TOP + 0.30), 24.0 + 6.0 * (k == 3), LAMP_RGB,
                    2 * math.degrees(math.atan(POOL_SMALL_R / 0.30)), 0.55, 0.008)
        # from behind and to the side, above: the camera sees an amber band down the right third of each pawn and
        # over its head; the block's right face is hidden from the camera, so its rim comes from behind-left and
        # lights the visible left edge and the top
        if k == 3:
            rim = spot(f"chain_rim_{k + 1}", (x - 0.13, CHAIN_Y + 0.10, TOP + 0.15), 30.0, RIM_RGB, 34.0, 0.3, 0.012,
                       aim=(x, CHAIN_Y, TOP + 0.6 * h))
        else:
            rim = spot(f"chain_rim_{k + 1}", (x + 0.13, CHAIN_Y + 0.10, TOP + 0.12), 30.0, RIM_RGB, 34.0, 0.3, 0.012,
                       aim=(x, CHAIN_Y, TOP + 0.55 * h))
        rim.light_linking.receiver_collection = link_set(f"rim {k + 1}", [(p, "INCLUDE")])
        for li in (pool, rim):
            li["energy0"] = li.data.energy
            li["rgb0"] = tuple(li.data.color)
        pools.append(pool)
        rims.append(rim)
    group("chain_pool", pools)
    group("chain_rim", rims)
    S["pools"], S["rims"] = pools, rims


def pendant(top_ob):
    meshes, bulb, mouth_z, top_z = st.lamp(BULB.z, M["outer"], M["inner"], M["socket"], M["cord"], M["bulb"])
    group("lamp_mesh", meshes)
    S["lamp_mesh"] = meshes
    half = math.degrees(math.atan(POOL_R / H_BULB))
    odd = S["pawns"][ODD]
    # the pendant's light as two identical spots: one lights everything but the table (so every pawn, the odd one
    # too, is shaded and shadowed truly), one lights only the table, where the odd pawn casts no shadow and the
    # ghost casts its wrong-way one instead
    ghost = st.ghost(odd, BULB, Vector((2 * odd.location.x, 2 * odd.location.y, BULB.z)))
    group("ring", ghost)
    no_ghost = link_set("no ghost", [(ghost, "EXCLUDE")])
    a = spot("lamp_spot", BULB, LAMP_W, LAMP_RGB, 2 * half, 0.62, 0.007)
    a.light_linking.receiver_collection = link_set("not the table", [(top_ob, "EXCLUDE")])
    a.light_linking.blocker_collection = no_ghost
    b = spot("lamp_spot_table", BULB, LAMP_W, LAMP_RGB, 2 * half, 0.62, 0.007)
    b.light_linking.receiver_collection = link_set("the table", [(top_ob, "INCLUDE")])
    b.light_linking.blocker_collection = link_set("not the odd pawn", [(odd, "EXCLUDE")])
    inner = bpy.data.lights.new("lamp_inner", "POINT")
    inner.energy, inner.color, inner.shadow_soft_size = 1.1, LAMP_RGB, 0.012
    io = bpy.data.objects.new("lamp_inner", inner)
    bpy.context.scene.collection.objects.link(io)
    io.location = BULB
    io.light_linking.receiver_collection = link_set("shade inside", [(meshes[1], "INCLUDE"), (meshes[3], "INCLUDE")])
    io.light_linking.blocker_collection = no_ghost
    # the lamp's light back off a dark ceiling far above: broad, weak, cold, unseen; keeps the pawns' shadow sides,
    # the shade and the table beyond the pool deep but readable
    bounce = sk.area_light("room_bounce", (0.0, 0.0, TOP + 1.45), (1.8, 1.8), 2.6, FILL_RGB, spread_deg=160)
    for k in ("visible_camera", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        setattr(bounce, k, False)
    bounce.light_linking.blocker_collection = no_ghost
    # a faint cold edge from high behind the lamp for the shade's outside, so it reads as a shape against the dark
    shade_rim = sk.area_light("shade_rim", (0.25, 0.32, TOP + 0.62), (0.2, 0.2), 0.35, FILL_RGB, spread_deg=90)
    shade_rim.rotation_euler = (Vector((0.0, 0.0, mouth_z + 0.05)) - shade_rim.location).to_track_quat("-Z", "Y").to_euler()
    shade_rim.visible_camera = False
    shade_rim.light_linking.receiver_collection = link_set("shade outside", [(meshes[0], "INCLUDE"), (meshes[4], "INCLUDE")])
    group("lamp_light", [a, b, io, bounce, shade_rim])
    hz = sk.haze((1.0, 1.0, 0.56), (0.0, 0.0, TOP + 0.26), 0.028, colour=(0.86, 0.9, 0.95))
    hz.name = "lamp_haze"
    group("haze", hz)
    S["mouth_z"], S["top_z"] = mouth_z, top_z


def build(cast=True):
    """No people in this stage (`cast` is ignored)."""
    materials()
    top, parts = st.table(M["wood"], M["leg"], M["floor"])
    group("table", parts)
    ring()
    pendant(top)
    chain()
    install_hook()


# ---------------------------------------------------------------- per-camera arrangement

def which_camera():
    cam = bpy.context.scene.camera
    if cam is None:
        return None
    n = cam.get("stage_camera")
    if n in CAMERAS:
        return n
    for n, c in CAMERAS.items():
        if (cam.location - Vector(c["loc"])).length < 1e-4:
            return n
    return None


def apply_camera(name):
    cfg = CAMERAS.get(name) or CAMERAS["ring"]
    sc = bpy.context.scene
    ring_scene = cfg["scene"] == "ring"
    show = {"table", "focus"}
    if ring_scene:
        show |= {"ring", "lamp_mesh", "lamp_light"} | set(cfg.get("extra", ()))
        if cfg.get("haze", True):
            show.add("haze")
        if cfg.get("cards", True):
            show.add("cards")
    else:
        show |= {"chain", "chain_fill", "chain_pool", "chain_rim"}
    for gname, obs in G.items():
        for o in obs:
            o.hide_render = gname not in show
    for i in cfg.get("hide_slots", ()):
        S["pawns"][i].hide_render = True
    if sc.camera is not None:
        sc.camera.data.shift_y = cfg.get("shift_y", 0.0)
        sc.camera.data.clip_start = 0.01
    lamp_seen = cfg.get("lamp_seen", True)
    for o in S["lamp_mesh"]:
        o.visible_camera = lamp_seen
    matte = cfg.get("matte")
    if not ring_scene:
        lit = cfg.get("lit", LIT)
        for k, (pool, rim) in enumerate(zip(S["pools"], S["rims"])):
            on = bool(lit[k])
            pool.hide_render = rim.hide_render = not on
            for li in (pool, rim):
                li.data.color = (1.0, 1.0, 1.0) if matte else li["rgb0"]
                li.data.cycles.max_bounces = 0 if matte else 1024
        for o in G["chain_fill"]:
            o.hide_render = bool(matte)
    set_matte(matte)
    sc.cycles.seed = 0
    sc.cycles.use_animated_seed = False
    sc.cycles.sample_clamp_indirect = 4.0
    sc.cycles.blur_glossy = 0.5
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH"),
                 ("denoising_input_passes", "RGB_ALBEDO_NORMAL")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    lit_s = "".join("1" if x else "0" for x in cfg.get("lit", ())) or "-"
    print(f"GAME_TABLE camera {name}: scene {cfg['scene']}, lit {lit_s}, matte {matte}, "
          f"hidden slots {cfg.get('hide_slots', ())}", flush=True)


def set_matte(k):
    """Matte pass for chain piece k: every surface white for camera rays only (direct light of piece k's pool and
    rim, no bounce), and piece k itself white over its whole silhouette; restores the real materials otherwise."""
    if "materials" not in S:
        S["materials"] = {o.name: o.data.materials[0] for o in bpy.data.objects
                          if o.type == "MESH" and len(o.data.materials)}
    for name, m in S["materials"].items():
        bpy.data.objects[name].data.materials[0] = m
    if not k:
        return
    for name in S["materials"]:
        bpy.data.objects[name].data.materials[0] = M["matte"]
    for i, p in enumerate(S["chain"]):
        p.data.materials[0] = M["matte_piece"] if i == k - 1 else M["matte_off"]


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(*args, **kw):
        apply_camera(which_camera())
        return orig(*args, **kw)
    render._orig = orig
    sk.render = render


# ---------------------------------------------------------------- positions for the graphics

def _px(scene, res, p):
    q = world_to_camera_view(scene, scene.camera, Vector(p))
    return [round(q.x * res[0], 2), round((1 - q.y) * res[1], 2)]


def _write(name, data):
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, name), "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def frame_metadata(name, scene, resolution):
    res = tuple(resolution)
    cam_loc = scene.camera.matrix_world.translation
    if name == "two":
        a, b = S["pair"]
        pawns = []
        for ob, other, who in ((a, b, "the girl's pawn (left of the pair's centre line)"),
                               (b, a, "the other player's pawn")):
            c = Vector((ob.location.x, ob.location.y, TOP))
            toward = (Vector((other.location.x, other.location.y, TOP)) - c).normalized()
            pawns.append({
                "object": ob.name, "who": who,
                "base_center_px": _px(scene, res, c),
                "base_edge_facing_other_px": _px(scene, res, c + toward * ob["base_r"]),
                "body_mid_facing_other_px": _px(scene, res, c + toward * 0.0068 + Vector((0, 0, 0.018))),
                "head_center_px": _px(scene, res, c + Vector((0, 0, st.HEAD_C))),
                "base_center_world_m": [round(v, 5) for v in c],
            })
        pawns.sort(key=lambda d: d["base_center_px"][0])
        data = {**sk.plate_optics(name, scene, res), "origin": "top-left pixel edge",
                "note": "frame pixels at the render resolution; scale for 1920x1080. The table between the two "
                        "base edges is clear for the thread.", "pawns": pawns}
        _write("two_positions.json", data)
        return data
    if name.startswith("chain") and "matte" not in name:
        pieces = []
        for k, ob in enumerate(S["chain"]):
            c = Vector((ob.location.x, ob.location.y, TOP))
            front = (Vector((cam_loc.x, cam_loc.y, TOP)) - c).normalized()
            pieces.append({
                "piece": k + 1, "word": CHAIN_WORDS[k], "object": ob.name,
                "base_center_px": _px(scene, res, c),
                "base_front_px": _px(scene, res, c + front * ob["base_r"]),
                "top_px": _px(scene, res, c + Vector((0, 0, ob["height"]))),
                "pool_front_edge_px": _px(scene, res, Vector((c.x, CHAIN_Y + 0.014 - POOL_SMALL_R, TOP))),
                "word_anchor_px": _px(scene, res, Vector((c.x, CHAIN_Y - 0.085, TOP))),
            })
        data = {**sk.plate_optics(name, scene, res), "origin": "top-left pixel edge",
                "note": "word_anchor_px is a point on the clear table 8.5 cm in front of each piece; the four chain "
                        "cameras (chain_0, chain_4, chain, chain_matte_*) share one framing.", "pieces": pieces}
        _write("chain_positions.json", data)
        return data
    return None
