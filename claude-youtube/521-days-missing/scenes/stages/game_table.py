"""Stage: the game table (Ch 06 "The Stranger in Among Us", Ch 07 "The Person Who Listened", Ch 11 "What the Game
Did"; also cut into chapters 01, 04, 05 and 10 by the shot plan).

FULL COLOUR (22 Dec 2026): an oiled walnut table, ten pawns in clear lacquer colours (the girl's cobalt blue, the other
player's sea-green), one pale-gold lamp from above, blue night in every shadow and along one edge. The words "cold" and
"grey" below are history. The signal's orange is nowhere on this table but in `two_thread`: the line between two players.

An abstract picture of "a game built around hidden information", copied from no real game: a round walnut table
in the dark under one low industrial pendant (spun steel shade, pale enamel inside, a frosted globe, a
fabric cord rising into the dark), and ten plain turned pawns (a sphere on a tapered body, 5 cm tall, lacquered in
ten clear colours) standing in a ring in the lamp's pool. A squared deck of plain face-down cards and two
dealt cards wait at the edge of the light (nothing printed on them). One pawn (the red one, slot 4) is the
same as the others, but its shadow falls the other way, toward the centre: the hidden role. No people, ever.

The chain (the people who passed the warning on) is the same table with the ring cleared and the pendant off: four
pieces in a line left to right, well apart (the girl: a small cobalt pawn; the other player: a small sea-green pawn; the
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
  ring_out     04-07 'she reportedly believed the police were no longer looking': one pawn (the girl's cobalt pawn,
               out of its slot) alone just outside the pool at the edge of the dark, the ring soft in the light
               behind; low, 50 mm f/2, three-quarter, never square-on
  shadow       01-09, 06-02, 11-03: close on the hidden-role pawn, its shadow falling toward the centre while its
               neighbours' (soft, before and behind it) fall outward
  two          06-03, 06-05, 10-09, 11-04 (+ table_thread): the girl's and the other player's pawns a little way out
               of the ring (their two slots empty behind them), close together, the table clear between them for the
               amber thread; writes two_positions.json (base positions in frame pixels)
  two_thread   the same picture as `two` (camera, lights, seed) plus the thread: a glowing filament on the table from the foot
               of the one pawn to the foot of the other, with the light it throws; the edit wipes from `two` to it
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
RING_R = 0.18                     # ring radius (pawn centres): from the ring camera no two pawns touch
N = 10
ODD = 4                           # the hidden role's slot
H_BULB = 0.27                     # bulb centre above the table top
BULB = Vector((0.0, 0.0, TOP + H_BULB))
POOL_R = 0.46                     # where the pendant's cone is cut off on the table: at the table's rim, so the
#                                   soft falloff runs out exactly at the edge and the rim reads against the black
LAMP_RGB = (1.0, 0.80, 0.54)       # the pendant: pale gold (never the signal's orange)
FILL_RGB = (0.26, 0.44, 1.0)      # the night the room stands in: blue, in every shadow
BOUNCE_RGB = (1.0, 0.84, 0.64)    # the lamp's light coming back off the walnut onto the shaded faces
SIGNAL = (1.0, 0.30, 0.03)        # the film's reserved orange: the chain's rims only (and the thread the graphics draw)
RIM_RGB = SIGNAL
KICK_RGB = (0.24, 0.46, 1.0)      # the blue edge
LAMP_W = 10.0                     # the pendant's spot (W): a third of the grey set's 30, now that the walnut and the
#                                   lacquer send the light back
LAMP_BLEND = 0.72

# ten pawns in clear lacquer colours, by slot (linear RGB); slot 6 is the girl's pawn (cobalt), slot 7 the other player's
# (sea-green). No orange: that is the signal's. The yellow leans to lemon so the gold lamp cannot turn it orange.
TONES = [
    (0.62, 0.74, 0.050),     # 0 lemon yellow: a graded hue of about 55 degrees under the gold lamp, 26 off the signal's
    (0.200, 0.050, 0.500),   # 1 violet
    (0.80, 0.78, 0.72),      # 2 white
    (0.060, 0.330, 0.050),   # 3 leaf green
    (0.470, 0.007, 0.042),   # 4 crimson: the hidden role (it leans to blue, away from the signal)
    (0.030, 0.440, 0.560),   # 5 turquoise
    (0.015, 0.090, 0.700),   # 6 cobalt blue: the girl
    (0.030, 0.400, 0.215),   # 7 sea-green: the other player
    (0.640, 0.110, 0.300),   # 8 rose
    (0.78, 0.74, 0.64),      # 9 ivory
]
THREAD_RGB = (1.0, 0.30, 0.03)      # the signal's orange, kept for the thread alone
PARENT_RGB = (0.030, 0.230, 0.260)  # deep teal: the parent's own colour through the film
SLOT_DEG = [36.0 * i for i in range(N)]


def polar(r, deg, z=0.0):
    a = math.radians(deg)
    return Vector((r * math.cos(a), r * math.sin(a), z))


def slot(i, z=0.0):
    return polar(RING_R, SLOT_DEG[i], z)


GIRL, OTHER = 6, 7
LONER_AT = polar(0.405, 213.0)                     # out of the pool's light, 5.5 cm from the table's rim
PAIR_C = polar(0.255, 236.0)                       # the two, a little way out of the ring by their own slots
_t = Vector((-math.sin(math.radians(236.0)), math.cos(math.radians(236.0)), 0.0))
PAIR_AT = (PAIR_C - 0.047 * _t, PAIR_C + 0.047 * _t)   # girl first (toward slot 6's side), then the other player
PAIR_LEAN = 5.0                                    # degrees each tips toward the other: "turned toward each other"
INSERT = (0, 1)                                    # the pair insert's two neighbours
INSERT_MID = (slot(0) + slot(1)) / 2
JOINT_Y = -0.15                                    # plank joints at -0.15 + k * 0.22: none within 3 cm of the
#                                                    two's thread or under the chain's words
CARDS_AT, CARDS_TURN = polar(0.325, 276.0), 276.0 + 64.0

CHAIN_Y = -0.02
CHAIN_X = (-0.195, -0.065, 0.065, 0.195)
CHAIN_WORDS = ("GIRL", "OTHER PLAYER", "PARENT", "FBI")
POOL_SMALL_R = 0.056
BLOCK_TURN = -20.0                                 # the block's front square to the camera, its left face nearly
#                                                    edge-on, so its amber is an edge, not a lit face
CHAIN_ORBIT = 14.0                                 # the chain camera swung left of square-on: the row recedes
CHAIN_CAM = Vector((0.0, CHAIN_Y, 0.0)) + polar(0.82, 270.0 - CHAIN_ORBIT)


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


# camera tunables (checked by projection before rendering)
RING_AZ, RING_D, RING_EL, RING_LENS = 216.0, 0.76, 21.0, 27.0
RING_AIM_Z, RING_SHIFT_X, RING_SHIFT_Y = 0.17, -0.135, 0.0
SHADOW_ALPHA, SHADOW_EL, SHADOW_D = 26.0, 30.0, 0.75
SHADOW_AIM_IN, SHADOW_AIM_T = 0.08, 0.0
PAIR_CAM_AZ, PAIR_D, PAIR_H = 86.0, 0.44, 0.15
CHAIN_AIM_X = 0.0


def _orbit_cam(centre, az_deg, dist, elev_deg):
    """A camera position at a horizontal distance and an elevation angle from a centre (x, y, z)."""
    c = Vector(centre)
    p = c + polar(dist, az_deg)
    p.z = c.z + dist * math.tan(math.radians(elev_deg))
    return tuple(round(v, 5) for v in p)


def _cams():
    c = {}
    # ring: three-quarter view from about 21 degrees up, the camera level with the pendant's mouth so the bulb glows
    # under the shade; aimed on the cord's vertical (so the cord hangs truly vertical), the view shifted left so the
    # ring and lamp sit right of centre with black space on the left for the chapter super
    c["ring"] = dict(loc=_orbit_cam((0.0, 0.0, TOP), RING_AZ, RING_D, RING_EL), aim=(0.0, 0.0, TOP + RING_AIM_Z),
                     lens=RING_LENS, shift_x=RING_SHIFT_X, shift_y=RING_SHIFT_Y, focus="ring_focus", fstop=5.6,
                     scene="ring", lights=("cord_light", "table_sheen"),
                     beat="01-07, 06-01 (+ super), 10-08, 11-01: the ring under the lamp")
    # shadow: from outside the ring, 30 degrees round from the odd pawn's radius and 28 degrees down, so the odd
    # pawn, a neighbour either side and the hot pool centre are in frame: the neighbours' shadows fan out toward
    # the camera, the odd one's lies on its lit side, toward the light
    po = slot(ODD)
    u = po.normalized()
    t = Vector((-u.y, u.x, 0.0))
    d = (u * math.cos(math.radians(SHADOW_ALPHA)) + t * math.sin(math.radians(SHADOW_ALPHA))).normalized()
    aim = po - u * SHADOW_AIM_IN + t * SHADOW_AIM_T
    loc = aim + d * SHADOW_D * math.cos(math.radians(SHADOW_EL))
    c["shadow"] = dict(loc=_v(loc, SHADOW_D * math.sin(math.radians(SHADOW_EL)) + 0.02), aim=_v(aim, 0.02),
                       lens=55, focus="shadow_focus", fstop=8.0, scene="ring", lights=("shadow_light",), exposure=EXPOSURE + 0.15,
                       lamp=dict(watts=17.0, blend=1.0), night=8.0,
                       edge=(math.degrees(math.atan2(loc.y, loc.x)) + 128.0, 0.62, 0.22, 5.0),
                       beat="01-09, 06-02, 11-03: the one wrong shadow")
    lo = LONER_AT
    c["ring_out"] = dict(loc=_v(lo + polar(0.38, 195.0), 0.05), aim=_v(lo * 0.4, 0.062), lens=50, focus="loner",
                         fstop=2.0, scene="ring", extra=("loner",), hide_slots=(GIRL,),
                         beat="04-07: one pawn alone at the edge of the dark, the ring soft behind")
    c["two"] = dict(loc=_v(PAIR_C + polar(0.50, 240.0), 0.10), aim=_v(PAIR_C * 0.92, 0.022), lens=60,
                    focus="two_focus", fstop=4.0, scene="ring", extra=("pair", "room_back"), hide_slots=(GIRL, OTHER),
                    lights=("two_light",), edge=(140.0, 0.62, 0.24, 8.0), exposure=EXPOSURE + 0.65,
                    beat="06-03, 06-05, 10-09, 11-04: the two pawns out of the ring (+ amber thread in the comp)")
    c["two_thread"] = dict(c["two"], extra=c["two"]["extra"] + ("thread",), beat="`two` with the thread lying on the table")
    c["top"] = dict(loc=(0.0, -0.0004, TOP + 0.95), aim=(0.0, 0.0, TOP), lens=40, focus="ring_focus", fstop=8.0,
                    scene="ring", lamp_seen=False, haze=False, edge=(128.0, 0.62, 0.26, 11.0),
                    lamp=dict(gloss=0.5), exposure=EXPOSURE + 0.25,
                    beat="05-16, 11-02: the ring straight down, a graphic circle")
    im = INSERT_MID
    # pair: from the side, nearly along the two neighbours' chord, so they stand close in frame, lit from the side
    # by the lamp off to the right, their shadows running long to the left across the table
    c["pair"] = dict(loc=_v(im + polar(PAIR_D, PAIR_CAM_AZ), PAIR_H), aim=_v(im, 0.021), lens=70,
                     focus="pair_focus", fstop=11.0, scene="ring", lights=("pair_light",),
                     paint={0: 6, 1: 7, 6: 0, 7: 1}, edge=(-28.0, 0.66, 0.20, 9.0),
                     beat="01-08 insert: two pawns close, their lamp shadows")
    chain = dict(loc=(round(CHAIN_CAM.x, 5), round(CHAIN_CAM.y, 5), TOP + 0.23),
                 aim=(CHAIN_AIM_X, CHAIN_Y, TOP + 0.017), lens=52, focus="chain_focus", fstop=4.0, scene="chain")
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
        wood=mt.table_wood("table wood", radius=st.R_TABLE, joint_y=JOINT_Y,
                           clear=((PAIR_AT[0].x, PAIR_AT[0].y), (PAIR_AT[1].x, PAIR_AT[1].y), 0.03)),
        leg=mt.dark_matte("table base", (0.045, 0.018, 0.010), 0.5),
        floor=mt.dark_matte("floor", (0.050, 0.070, 0.210), 0.8),
        wall=mt.night_plaster("room wall"),
        thread=mt.filament("signal thread", THREAD_RGB, 6.5, 1.4),
        outer=mt.painted_metal("shade paint"),
        inner=mt.enamel("shade enamel"),
        socket=mt.dark_matte("socket bakelite", (0.020, 0.012, 0.010), 0.45),
        cord=mt.fabric_cord("cord"),
        bulb=mt.glow("bulb", (1.0, 0.80, 0.52), 9.0),
        cards=mt.card_stack("cards"),
        block=mt.block_paint("block paint"),
        parent=mt.pawn_paint("pawn pewter", PARENT_RGB, 11.0, scale=1.36),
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
    pair = [st.pawn("two_girl", PAIR_AT[0], M[f"pawn{GIRL}"], turn_deg=40.0, lean_deg=PAIR_LEAN, lean_to=PAIR_AT[1]),
            st.pawn("two_other", PAIR_AT[1], M[f"pawn{OTHER}"], turn_deg=200.0, lean_deg=PAIR_LEAN,
                    lean_to=PAIR_AT[0])]
    group("pair", pair)
    S["pair"] = pair
    po = slot(ODD)
    sh = CAMERAS["shadow"]
    away = (Vector(sh["aim"]) - Vector(sh["loc"]))
    away.z = 0.0
    sf = po + away.normalized() * 0.022                 # between the near and far neighbours in depth
    group("focus", [empty("ring_focus", (0.0, 0.0, TOP + 0.025)),
                    empty("two_focus", (PAIR_C.x, PAIR_C.y, TOP + 0.024)),
                    empty("pair_focus", (INSERT_MID.x, INSERT_MID.y, TOP + 0.022)),
                    empty("shadow_focus", (sf.x, sf.y, TOP + 0.022)),
                    empty("chain_focus", (0.0, CHAIN_Y, TOP + 0.022))])
    group("cards", st.cards(M["cards"], CARDS_AT, CARDS_TURN))
    # two and pair: the lamp is behind these subjects (the cameras look in toward it), so each pair gets a weak
    # blue kicker from behind, above and to one side, and a soft warm return off the lit walnut from its camera's side,
    # on those pawns only: their colour then reads on the shaded faces too
    group("two_light", subject_lights("two", PAIR_C, CAMERAS["two"]["loc"], pair, kick_w=2.2, fill_w=2.0))
    group("pair_light", subject_lights("pair", INSERT_MID, CAMERAS["pair"]["loc"], [pawns[i] for i in INSERT],
                                       kick_w=1.6, fill_w=0.8))
    # shadow: the near pawns stand between the lens and the lamp: the same return off the wood opens their near faces
    group("shadow_light", subject_lights("shadow", po, CAMERAS["shadow"]["loc"], pawns, kick_w=0.0, fill_w=1.6))


def subject_lights(name, centre, cam_loc, receivers, kick_w=1.8, fill_w=0.8):
    cam = Vector(cam_loc)
    toward = cam - Vector((centre.x, centre.y, cam.z))
    toward.z = 0.0
    toward.normalize()
    side = Vector((-toward.y, toward.x, 0.0))
    c = Vector((centre.x, centre.y, TOP))
    kick_at = c - toward * 0.16 + side * 0.09 + Vector((0, 0, 0.13))
    kick = sk.area_light(f"{name}_kicker", kick_at, (0.05, 0.05), kick_w, KICK_RGB, spread_deg=120)
    kick.rotation_euler = (c + Vector((0, 0, 0.03)) - kick_at).to_track_quat("-Z", "Y").to_euler()
    fill_at = c + toward * 0.34 + Vector((0, 0, 0.30))
    fill = sk.area_light(f"{name}_fill", fill_at, (0.25, 0.25), fill_w, BOUNCE_RGB, spread_deg=150)
    fill.rotation_euler = (c + Vector((0, 0, 0.025)) - fill_at).to_track_quat("-Z", "Y").to_euler()
    for li in (kick, fill):
        li.visible_camera = False
        li.light_linking.receiver_collection = link_set(f"{li.name} on", [(p, "INCLUDE") for p in receivers])
    return [kick, fill]


def _chain_rim(k, p, toward_cam):
    """Piece k's amber edge light: a small spot behind the piece, a little left of straight behind (about 145
    degrees round from the camera), 4 cm above its top, aimed at its left silhouette edge; linked to the piece alone
    so the table never turns amber. The block's comes from behind its left face, raking it at 16 degrees and only
    1.5 cm above its top, with that face turned almost edge-on to the camera, so the thin left side and the back
    edges light and the front and top stay dark."""
    h = p["height"]
    c = Vector((p.location.x, p.location.y, TOP))
    if k == 3:
        a = math.radians(BLOCK_TURN)
        xl, yl = Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))
        g = math.radians(16.0)
        d = (-xl * math.sin(g) + yl * math.cos(g)).normalized()
        at = c + d * 0.24 + Vector((0, 0, h + 0.015))
        aim = c - xl * 0.012 + yl * 0.004 + Vector((0, 0, 0.6 * h))
        return spot(f"chain_rim_{k + 1}", at, 165.0, RIM_RGB, 16.0, 0.35, 0.006, aim=aim)
    ang = math.atan2(toward_cam.y, toward_cam.x) - math.radians(145.0)
    d = Vector((math.cos(ang), math.sin(ang), 0.0))
    at = c + d * 0.16 + Vector((0, 0, h + 0.04))
    side = Vector((toward_cam.y, -toward_cam.x, 0.0))          # the camera's left, seen from the piece
    aim = c + side * 0.4 * p["base_r"] + Vector((0, 0, 0.55 * h))
    return spot(f"chain_rim_{k + 1}", at, 36.0, RIM_RGB, 26.0 if k < 2 else 30.0, 0.35, 0.006, aim=aim)


def chain():
    pieces = []
    tones = (M[f"pawn{GIRL}"], M[f"pawn{OTHER}"], M["parent"])
    for k, x in enumerate(CHAIN_X[:3]):
        pieces.append(st.pawn(f"chain_{k + 1}", (x, CHAIN_Y), tones[k], scale=1.36 if k == 2 else 1.0,
                              turn_deg=60.0 * k))
    pieces.append(st.block("chain_4_block", (CHAIN_X[3], CHAIN_Y), M["block"], turn_deg=BLOCK_TURN))
    group("chain", pieces)
    S["chain"] = pieces
    on_pieces = lambda name: link_set(name, [(p, "INCLUDE") for p in pieces])  # noqa: E731
    # LIT=0 (and under the lit state too, so the plates register): a faint cold wash from high behind, a cold edge
    # from behind on the pieces only, and a faint cold fill from the camera's side on the pieces only, so the unlit
    # chain reads as four shapes with cool edges and dim faces, not four holes
    fill = sk.area_light("chain_fill", (0.0, 0.25, TOP + 0.95), (1.1, 0.5), 3.0, FILL_RGB, spread_deg=120)
    fill.rotation_euler = (Vector((0.0, -0.05, TOP)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    fill.visible_camera = False
    edge = sk.area_light("chain_edge", (0.0, 0.62, TOP + 0.2), (0.9, 0.12), 1.9, FILL_RGB, spread_deg=90)
    edge.rotation_euler = (Vector((0.0, CHAIN_Y, TOP + 0.03)) - edge.location).to_track_quat("-Z", "Y").to_euler()
    edge.visible_camera = False
    edge.light_linking.receiver_collection = on_pieces("chain pieces")
    face_at = Vector((CHAIN_CAM.x * 0.6, -0.55, TOP + 0.42))
    face = sk.area_light("chain_face", face_at, (0.5, 0.3), 1.1, KICK_RGB, spread_deg=120)
    face.rotation_euler = (Vector((0.0, CHAIN_Y, TOP + 0.03)) - face_at).to_track_quat("-Z", "Y").to_euler()
    face.visible_camera = False
    face.light_linking.receiver_collection = on_pieces("chain pieces face")
    group("chain_fill", [fill, edge, face])
    pools, rims = [], []
    cam = Vector((CHAIN_CAM.x, CHAIN_CAM.y, 0.0))
    for k, (x, p) in enumerate(zip(CHAIN_X, pieces)):
        pool = spot(f"chain_pool_{k + 1}", (x, CHAIN_Y + 0.014, TOP + 0.30), 24.0 + 6.0 * (k == 3), LAMP_RGB,
                    2 * math.degrees(math.atan(POOL_SMALL_R / 0.30)), 0.55, 0.008)
        toward = (cam - Vector((x, CHAIN_Y, 0.0))).normalized()
        rim = _chain_rim(k, p, toward)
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
    a = spot("lamp_spot", BULB, LAMP_W, LAMP_RGB, 2 * half, LAMP_BLEND, 0.007)
    a.light_linking.receiver_collection = link_set("not the table", [(top_ob, "EXCLUDE")])
    a.light_linking.blocker_collection = no_ghost
    b = spot("lamp_spot_table", BULB, LAMP_W, LAMP_RGB, 2 * half, LAMP_BLEND, 0.007)
    b.light_linking.receiver_collection = link_set("the table", [(top_ob, "INCLUDE")])
    b.light_linking.blocker_collection = link_set("not the odd pawn", [(odd, "EXCLUDE")])
    # its twin for the table's gloss alone, so that a camera can have the lamp's reflection in the oiled top softer than
    # its light (`lamp=dict(gloss=...)`: the camera straight above looks into it); off otherwise
    g = spot("lamp_gloss_table", BULB, LAMP_W, LAMP_RGB, 2 * half, LAMP_BLEND, 0.007)
    g.visible_diffuse = False
    g.light_linking.receiver_collection = b.light_linking.receiver_collection
    g.light_linking.blocker_collection = b.light_linking.blocker_collection
    S["lamp_spots"] = (a, b, g)
    inner = bpy.data.lights.new("lamp_inner", "POINT")
    inner.energy, inner.color, inner.shadow_soft_size = 1.1, LAMP_RGB, 0.012
    io = bpy.data.objects.new("lamp_inner", inner)
    bpy.context.scene.collection.objects.link(io)
    io.location = BULB
    io.light_linking.receiver_collection = link_set("shade inside", [(meshes[1], "INCLUDE"), (meshes[3], "INCLUDE")])
    io.light_linking.blocker_collection = no_ghost
    # the night round the table: broad, weak, blue, unseen, from above; it fills every shadow of the lamp with blue and keeps
    # the pawns' shadow sides, the shade and the table beyond the pool deep but readable
    bounce = sk.area_light("room_bounce", (0.0, 0.0, TOP + 1.45), (1.8, 1.8), 11.0, FILL_RGB, spread_deg=160)
    for k in ("visible_camera", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        setattr(bounce, k, False)
    bounce.light_linking.blocker_collection = no_ghost
    bounce["energy0"] = bounce.data.energy
    S["night"] = bounce
    # a faint cold edge from high behind the lamp for the shade's outside, so it reads as a shape against the dark
    shade_rim = sk.area_light("shade_rim", (0.25, 0.32, TOP + 0.62), (0.2, 0.2), 0.35, FILL_RGB, spread_deg=90)
    shade_rim.rotation_euler = (Vector((0.0, 0.0, mouth_z + 0.05)) - shade_rim.location).to_track_quat("-Z", "Y").to_euler()
    shade_rim.visible_camera = False
    shade_rim.light_linking.receiver_collection = link_set("shade outside", [(meshes[0], "INCLUDE"), (meshes[4], "INCLUDE")])
    # the blue edge: a tall window's worth of night low at one side of the table, set per camera (its `edge`: azimuth,
    # distance, height above the top, watts), so each pawn carries a blue rim against its lamp-lit side and the oiled
    # walnut beyond the pool shines blue
    edge = sk.area_light("blue_edge", (0.0, 0.7, TOP + 0.25), (0.50, 0.22), 8.0, KICK_RGB, spread_deg=130)
    edge.visible_camera = False
    edge.visible_volume_scatter = False
    edge.light_linking.blocker_collection = no_ghost
    S["edge"] = edge
    group("lamp_light", [a, b, g, io, bounce, shade_rim, edge])
    # the cord: a faint cold strip light from the side and behind it (125 degrees round from the ring camera), on
    # the cord and the socket only, so a thin lit line rises out of the shade into the dark instead of the shade
    # floating. (Its diffuse and glossy ray visibility must stay on: those flags switch off what a light lights.)
    rc = Vector(CAMERAS["ring"]["loc"])
    a = math.atan2(rc.y, rc.x) + math.radians(125.0)
    cl_at = Vector((math.cos(a), math.sin(a), 0.0)) * 0.30 + Vector((0.0, 0.0, top_z + 0.10))
    cl = sk.area_light("cord_side", cl_at, (0.06, 0.25), 2.5, FILL_RGB, spread_deg=60)
    cl.rotation_euler = (Vector((0.0, 0.0, top_z + 0.07)) - cl_at).to_track_quat("-Z", "Y").to_euler()
    for k in ("visible_camera", "visible_volume_scatter"):
        setattr(cl, k, False)
    cl.light_linking.receiver_collection = link_set("cord", [(meshes[4], "INCLUDE"), (meshes[2], "INCLUDE")])
    group("cord_light", cl)
    hz = sk.haze((1.0, 1.0, 0.56), (0.0, 0.0, TOP + 0.26), 0.028, colour=(0.80, 0.86, 1.0))
    hz.name = "lamp_haze"
    group("haze", hz)
    S["mouth_z"], S["top_z"] = mouth_z, top_z


def room_back():
    """`two` only: the room behind the table, a plaster wall 2.9 m from the lens washed by the night from two sides (deep
    blue on the girl's side, teal on the other player's), far out of focus. Two lights of its own, on the wall alone."""
    cam, aim = Vector(CAMERAS["two"]["loc"]), Vector(CAMERAS["two"]["aim"])
    d = Vector((aim.x - cam.x, aim.y - cam.y, 0.0)).normalized()
    right = Vector((d.y, -d.x, 0.0))
    at = Vector((cam.x, cam.y, 0.0)) + d * 2.9
    me = bpy.data.meshes.new("room_wall")
    lo, hi = at - right * 2.6, at + right * 2.6
    me.from_pydata([lo, hi, hi + Vector((0, 0, 2.7)), lo + Vector((0, 0, 2.7))], [], [(0, 1, 2, 3)])
    wall = bpy.data.objects.new("room_wall", me)
    bpy.context.scene.collection.objects.link(wall)
    me.materials.append(M["wall"])
    lights = []
    for name, x, z, rgb, watts in (("room_wash_blue", -0.27, 0.80, FILL_RGB, 140.0),
                                   ("room_wash_teal", 0.66, 0.82, (0.28, 0.86, 1.0), 74.0)):
        t = at + right * x + Vector((0, 0, z))
        li = spot(name, t - d * 1.25 + right * math.copysign(0.35, x) + Vector((0, 0, 1.05)), watts, rgb, 66.0, 1.0, 0.10, aim=t)
        li.visible_camera = li.visible_volume_scatter = False
        li.light_linking.receiver_collection = link_set(f"{name} on", [(wall, "INCLUDE")])
        lights.append(li)
    group("room_back", [wall] + lights)


THREAD_D = 0.0020            # the filament's thickness (m)
THREAD_W = 0.12              # what it gives the table and the two feet, all its small lamps together (W)
THREAD_LIGHT = (1.0, 0.42, 0.07)     # their colour: a touch yellower than the thread, or its pool on the red walnut turns red


def thread_path(n=72):
    """The thread's centre line: it leaves the girl's foot a little toward the lens, sags in one relaxed curve on the table and
    comes to the other player's foot at a flatter angle. Both ends run 0.6 mm into the lacquered foot, so they touch it."""
    a, b = (Vector((p.x, p.y, 0.0)) for p in PAIR_AT)
    ab = (b - a).normalized()
    lens = Vector(CAMERAS["two"]["loc"]) - (a + b) / 2
    near = (Vector((lens.x, lens.y, 0.0)) - ab * lens.xy.dot(ab.xy)).normalized()          # across the pair, toward the lens
    r = S["pair"][0]["base_r"] - 0.0006
    u, v = math.radians(62.0), math.radians(44.0)
    da, db = ab * math.cos(u) + near * math.sin(u), -ab * math.cos(v) + near * math.sin(v)
    p0, p3 = a + da * r, b + db * r
    L = (p3 - p0).length
    p1, p2 = p0 + da * L * 0.47, p3 + db * L * 0.45
    out = []
    for i in range(n):
        t = i / (n - 1)
        q = p0 * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + p3 * t ** 3
        out.append(Vector((q.x, q.y, TOP + THREAD_D / 2)))
    return out


def thread():
    """`two_thread` only: the glowing filament, and a row of small unseen lamps just over it that throw its light on the wood
    and, as a sheen, on the lower sides of the two pawns."""
    pts = thread_path()
    cu = bpy.data.curves.new("signal_thread", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", THREAD_D / 2, 6, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts):
        q.co = (*p, 1.0)
    sp.use_smooth = True
    ob = bpy.data.objects.new("signal_thread", cu)
    bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(M["thread"])
    ob.visible_diffuse = ob.visible_shadow = ob.visible_volume_scatter = False
    lights, n = [], 13
    for i in range(n):
        p = pts[round((0.09 + 0.82 * i / (n - 1)) * (len(pts) - 1))]
        li = bpy.data.lights.new(f"thread_light_{i}", "POINT")
        li.energy, li.color, li.shadow_soft_size = THREAD_W / n, THREAD_LIGHT, 0.006
        lo = bpy.data.objects.new(li.name, li)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = (p.x, p.y, TOP + 0.014)
        lo.visible_camera = lo.visible_glossy = lo.visible_volume_scatter = False      # what mirrors is the thread itself
        lights.append(lo)
    group("thread", [ob] + lights)


def table_sheen(top_ob):
    """Ring camera only: a faint cold strip light low behind the table's far rim, in the mirror direction of the
    camera, so the satin wood's sheen brightens toward the far edge and the table ends in a clean curved line
    against the black instead of fading out like a floor. On the table top only, unseen."""
    rc = Vector(CAMERAS["ring"]["loc"])
    far = -Vector((rc.x, rc.y, 0.0)).normalized() * st.R_TABLE
    f = Vector((far.x, far.y, TOP))
    v = rc - f
    m = Vector((-v.x, -v.y, v.z)).normalized()
    at = f + m * 0.6
    li = sk.area_light("table_sheen", at, (0.9, 0.12), 0.35, FILL_RGB, spread_deg=60)
    li.rotation_euler = (f - at).to_track_quat("-Z", "Y").to_euler()
    for k in ("visible_camera", "visible_volume_scatter"):
        setattr(li, k, False)
    li.light_linking.receiver_collection = link_set("table top sheen", [(top_ob, "INCLUDE")])
    group("table_sheen", li)


def build(cast=True):
    """No people in this stage (`cast` is ignored)."""
    materials()
    top, parts = st.table(M["wood"], M["leg"], M["floor"])
    group("table", parts)
    ring()
    pendant(top)
    room_back()
    table_sheen(top)
    thread()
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
        show |= {"ring", "lamp_mesh", "lamp_light"} | set(cfg.get("extra", ())) | set(cfg.get("lights", ()))
        if cfg.get("haze", True):
            show.add("haze")
        if cfg.get("cards", False):
            show.add("cards")
    else:
        show |= {"chain", "chain_fill", "chain_pool", "chain_rim"}
    for gname, obs in G.items():
        for o in obs:
            o.hide_render = gname not in show
    for i in cfg.get("hide_slots", ()):
        S["pawns"][i].hide_render = True
    if sc.camera is not None:
        sc.camera.data.shift_x = cfg.get("shift_x", 0.0)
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
    if ring_scene:
        paint = cfg.get("paint", {})        # `pair` stands for the two players: its two slots wear their colours
        for i, p in enumerate(S["pawns"]):
            p.data.materials[0] = M[f"pawn{paint.get(i, i)}"]
        az, dist, height, watts = cfg.get("edge", (130.0, 0.64, 0.24, 8.0))
        e = S["edge"]
        e.location = polar(dist, az, TOP + height)
        e.rotation_euler = (Vector((0.0, 0.0, TOP + 0.02)) - e.location).to_track_quat("-Z", "Y").to_euler()
        e.data.energy = watts
        # the lamp: its power, how softly its pool runs out, and how much of its reflection the oiled top keeps
        lc = cfg.get("lamp", {})
        a, b, g = S["lamp_spots"]
        gloss = lc.get("gloss", 1.0)
        for li in (a, b, g):
            li.data.energy = lc.get("watts", LAMP_W)
            li.data.spot_blend = lc.get("blend", LAMP_BLEND)
        g.data.energy *= gloss
        g.hide_render = gloss >= 1.0
        b.visible_glossy = gloss >= 1.0
        S["night"].data.energy = cfg.get("night", S["night"]["energy0"])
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
    rim, no bounce), and piece k itself white over its whole silhouette (every material slot, bevels included);
    the pieces cast no shadow in the matte, so the pool and the piece are one union with no dark seam at the
    contact edge. Restores the real materials and shadows otherwise."""
    if "materials" not in S:
        S["materials"] = {o.name: [s.material for s in o.material_slots] for o in bpy.data.objects
                          if o.type == "MESH" and len(o.material_slots)}
    for name, mats in S["materials"].items():
        ob = bpy.data.objects[name]
        for slot_, m in zip(ob.material_slots, mats):
            slot_.material = m
    for p in S["chain"]:
        p.visible_shadow = True
    if not k:
        return
    for name in S["materials"]:
        for slot_ in bpy.data.objects[name].material_slots:
            slot_.material = M["matte"]
    for i, p in enumerate(S["chain"]):
        for slot_ in p.material_slots:
            slot_.material = M["matte_piece"] if i == k - 1 else M["matte_off"]
        p.visible_shadow = False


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
    bpy.context.view_layer.update()
    cam_loc = scene.camera.matrix_world.translation
    if name in ("two", "two_thread"):
        a, b = S["pair"]
        pawns = []
        for ob, other, who in ((a, b, "the girl's pawn"), (b, a, "the other player's pawn")):
            c = Vector((ob.location.x, ob.location.y, TOP))
            toward = (Vector((other.location.x, other.location.y, TOP)) - c).normalized()
            mw = ob.matrix_world
            pawns.append({
                "object": ob.name, "who": who,
                "base_center_px": _px(scene, res, c),
                "base_edge_facing_other_px": _px(scene, res, c + toward * ob["base_r"]),
                "body_mid_facing_other_px": _px(scene, res, mw @ Vector((0, 0, 0.018)) + toward * 0.0068),
                "head_center_px": _px(scene, res, mw @ Vector((0, 0, ob["head_c"]))),
                "base_center_world_m": [round(v, 5) for v in c],
                "lean_deg_toward_other": PAIR_LEAN,
            })
        pawns.sort(key=lambda d: d["base_center_px"][0])
        data = {**sk.plate_optics(name, scene, res), "origin": "top-left pixel edge",
                "note": "frame pixels at the render resolution; scale for 1920x1080. The table between the two "
                        "base edges is clear for the thread.", "pawns": pawns}
        if name == "two_thread":
            data["note"] = "frame pixels at the delivered size; thread_px runs along the thread from the left foot to the right one"
            data["thread_px"] = [_px(scene, res, p) for p in thread_path(25)]
        else:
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
                "pool_front_edge_px": _px(scene, res, Vector((c.x, CHAIN_Y + 0.014, TOP)) + front * POOL_SMALL_R),
                "word_anchor_px": _px(scene, res, c + front * 0.085),
            })
        data = {**sk.plate_optics(name, scene, res), "origin": "top-left pixel edge",
                "note": "word_anchor_px is a point on the clear table 8.5 cm in front of each piece, toward the "
                        "camera; the four chain cameras (chain_0, chain_4, chain, chain_matte_*) share one framing.",
                "pieces": pieces}
        _write("chain_positions.json", data)
        return data
    return None
