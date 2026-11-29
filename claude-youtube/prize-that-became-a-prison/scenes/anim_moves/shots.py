"""The eight real-camera-move shots: each one's stage, the dressing it adds, and its move.

    M1 visiting_room/empty     8 s  truck right with a slight push past the glass divider
    M2 home/dining_gene        7 s  lateral drift along the foot-end wall, the near chair back and table edge crossing
    M3 home/chair_gene         5 s  very slow push on Gene in his chair (a hold)
    M4 void_stage/chair       10 s  slow push toward the empty chair (a hold)
    M5 void_stage/pool         8 s  crane and tilt down the cone of light through drifting dust to the letter
    M6 prison_exterior/gate   10 s  crane down to the gate in the rain
    M7 void_stage/cell_dawn    5 s  push in on Dawn on her bunk
    M8 void_stage/bags         5 s  slow push with a slight arc on the two bags (a hold)

A shot is a dict: stage, cam, seconds, cast, env (set before the stage is imported), extras(mod, spec) (dressing,
run in the stage step with the stage module loaded), move(clock, spec) -> dict(locs, aims, lens, fstop, focus),
keep(p) (which scene points the speed prediction counts: the lit island in a void), samples.
"""
import json
import math
import os

import bpy  # noqa: F401
from mathutils import Vector

import moves as MV
import common as C

# every move's parameters; MOVE_<id>='{"b": [..]}' in the environment overrides any of them (tuning only)
P = {
    "M1": dict(a=(-0.92, -1.64, 1.26), b=(-0.36, -1.16, 1.27), aim_a=(-0.42, 0.5, 1.15), aim_b=(-0.34, 0.5, 1.15),
               lens=38.0, fstop=2.8),
    "M2": dict(a=(1.15, -1.92, 1.45), b=(2.15, -1.97, 1.45), aim_a=(3.9, 0.5, 0.62), aim_b=(4.82, 0.433, 0.62),
               lens=32.0, fstop=4.0),
    "M3": dict(push=0.42, aim_rise=0.11),
    "M4": dict(push=0.70, aim_drop=0.10),
    "M5": dict(a=(0.0, -4.675, 1.79), aim_a=(0.0, 0.054, 1.094), b=(0.0, -3.925, 1.41), aim_b=(0.0, 0.016, 0.156),
               lens=50.0, fstop=4.0),
    "M6": dict(a=(-24.0, 0.0, 8.0), b=(-24.0, 0.0, 1.45), aim_a=(0.0, 0.0, 8.0), aim_b=(0.0, 0.0, 1.45),
               lens=35.0, fstop=5.6),
    "M7": dict(push=1.15),
    "M8": dict(arc=4.5, push=0.34),
}
for _k in P:
    if os.environ.get(f"MOVE_{_k}"):
        P[_k].update(json.loads(os.environ[f"MOVE_{_k}"]))


def _path(clock, a, b, aim_a, aim_b):
    """A straight move from a to b with the aim sliding from aim_a to aim_b, both on the shot's cruise curve."""
    locs, aims = [], []
    for f in clock.frames:
        k = clock.progress(f)
        locs.append(MV.lerp(a, b, k))
        aims.append(MV.lerp(aim_a, aim_b, k))
    return locs, aims


# ====================================================================== M1 visiting room, the empty booth

def m1_extras(mod, spec):
    pass


def m1_move(clock, spec):
    import visiting_room_set as st
    p = P["M1"]
    locs, aims = _path(clock, p["a"], p["b"], p["aim_a"], p["aim_b"])
    bx = st.BX[2]
    fx = Vector((bx + 0.5 - st.BAF_T / 2 - 0.06, -st.PHONE_Y + 0.02, st.PHONE_Z + 0.2))    # the near phone
    return dict(locs=locs, aims=aims, lens=p["lens"], fstop=p["fstop"], focus=MV.focus_on(locs, fx))


# ====================================================================== M2 / M3 home with Gene

HOME_ENV = {"HOME_ONLY": "dining_gene,chair_gene"}


def home_extras(mod, spec):
    sc = bpy.context.scene
    # what the stage's own final render path (home._render) sets for a frame 1280 wide or more
    sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    sc.cycles.denoising_prefilter = "ACCURATE"


def m2_move(clock, spec):
    # along the foot-end wall (+X), 0.45 m from it: a truck right with a push, the near chairs on the left crossing
    p = P["M2"]
    locs, aims = _path(clock, p["a"], p["b"], p["aim_a"], p["aim_b"])
    fx = Vector((4.1, -0.03, 1.15))
    return dict(locs=locs, aims=aims, lens=p["lens"], fstop=p["fstop"], focus=MV.focus_on(locs, fx))


def m3_move(clock, spec):
    loc, aim = Vector(spec["loc"]), Vector(spec["aim"])
    d = (aim - loc).normalized()
    b = loc + d * P["M3"]["push"]
    # the aim rises a little as the lens closes in, so his head never meets the top edge
    locs, aims = _path(clock, tuple(loc), tuple(b), tuple(aim), tuple(aim + Vector((0, 0, P["M3"]["aim_rise"]))))
    fx = bpy.data.objects["fx_gene"].location.copy() if "fx_gene" in bpy.data.objects else Vector((4.1, -0.03, 1.27))
    return dict(locs=locs, aims=aims, lens=spec.get("lens", 29), fstop=spec.get("fstop", 2.8),
                focus=MV.focus_on(locs, fx))


# ====================================================================== void stage

def void_keep(centre, r=2.2):
    c = Vector(centre)
    return lambda p: (Vector((p.x, p.y)) - c.xy).length < r


def m4_move(clock, spec):
    loc, aim = Vector(spec["loc"]), Vector(spec["aim"])
    d = (aim - loc).normalized()
    b = loc + d * P["M4"]["push"]
    # the aim sinks a little as the lens closes in, so the chair's feet stay in the frame
    locs, aims = _path(clock, tuple(loc), tuple(b), tuple(aim), tuple(aim - Vector((0, 0, P["M4"]["aim_drop"]))))
    fx = bpy.data.objects["fx_chair"].location.copy()
    return dict(locs=locs, aims=aims, lens=spec.get("lens", 29), fstop=spec.get("fstop", 2.8),
                focus=MV.focus_on(locs, fx))


# ---------------------------------------------------------------------- M5: the pool, its cone, dust, the letter

POOL_HAZE = 0.020            # the cone's haze (the stage's 0.010 for Dawn's frames, where it must stay a ghost)
LETTER_AT = (0.04, -0.32, 14.0)


def letter(x, y, turn):
    """Dawn's handwritten letter, unfolded, lying in the pool: a trifolded sheet (tim_desk_paper) in the desk's
    letter paper, with rows of handwriting too small and soft to read (no legible text in 3D)."""
    import tim_desk_paper as tp
    import tim_desk_mats as tm
    tp.TOP = 0.0
    tp.SUPPORT.clear()
    w, h = 0.216, 0.279
    m = tm.folded_letter("dawn letter", w, h)
    # under the top spot on a black floor the desk's paper (albedo ~0.65) burns to a white card: the same paper,
    # handled and a little grey, at about twice the floor's albedo (it still reads as the palest thing in the pool)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    src = b.inputs["Base Color"].links[0].from_socket
    dim = m.node_tree.nodes.new("ShaderNodeMix")
    dim.data_type = "RGBA"
    dim.blend_type = "MULTIPLY"
    dim.inputs["Factor"].default_value = 1.0
    m.node_tree.links.new(src, dim.inputs[6])
    dim.inputs[7].default_value = (0.26, 0.26, 0.27, 1.0)
    m.node_tree.links.new(dim.outputs[2], b.inputs["Base Color"])
    handwriting(m, w, h)
    ny = 3 * round(h / 0.004 / 3)
    shape = tp.trifold_shape(w, h, 17, up=(7.0, 9.5))     # opened out of its three folds: the panels still rise
    ob = tp.place_flat("dawn_letter", tp.grid_bm(w, h, round(w / 0.004), ny), tp.frame(x, y, turn), m, 0.00022,
                       shape=shape, stiff=6, support=False)
    return ob


def handwriting(m, w, h, pitch=0.0095, top=0.028, margin=0.024, ink=(0.05, 0.055, 0.075)):
    """Rows of a hand's writing as a soft ink texture: each row a thin wavering band of 'words' (a noise along x
    thresholded into dashes), row lengths varied, a margin, a gap at the head. Nothing in it is a letterform."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    base = b.inputs["Base Color"].links[0].from_socket
    N = nt.nodes.new
    L = nt.links.new
    tc = N("ShaderNodeTexCoord")
    sep = N("ShaderNodeSeparateXYZ")
    L(tc.outputs["Object"], sep.inputs[0])

    def math_(op, a, bb=None, clamp=False):
        n = N("ShaderNodeMath")
        n.operation = op
        n.use_clamp = clamp
        for i, v in enumerate((a, bb)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]

    x, y = sep.outputs["X"], sep.outputs["Y"]
    # a little waver in the baseline
    wav = N("ShaderNodeTexNoise")
    wav.inputs["Scale"].default_value = 40.0
    L(tc.outputs["Object"], wav.inputs["Vector"])
    yw = math_("ADD", y, math_("MULTIPLY", math_("SUBTRACT", wav.outputs["Fac"], 0.5), 0.0016))
    rows = math_("DIVIDE", math_("SUBTRACT", h / 2 - top, yw), pitch)
    row_i = math_("FLOOR", rows)
    ph = math_("FRACT", rows)
    band = math_("SUBTRACT", 1.0, math_("DIVIDE", math_("ABSOLUTE", math_("SUBTRACT", ph, 0.55)), 0.24), clamp=True)
    # words: a 1D noise along the row (seeded by the row) thresholded
    cx = N("ShaderNodeCombineXYZ")
    L(math_("MULTIPLY", x, 1.0), cx.inputs[0])
    L(math_("MULTIPLY", row_i, 3.17), cx.inputs[1])
    words = N("ShaderNodeTexNoise")
    words.inputs["Scale"].default_value = 26.0
    words.inputs["Detail"].default_value = 1.0
    L(cx.outputs[0], words.inputs["Vector"])
    wmask = math_("GREATER_THAN", words.outputs["Fac"], 0.40)
    # strokes inside the words: fine vertical-ish hatching
    strokes = N("ShaderNodeTexWave")
    strokes.wave_type = "BANDS"
    strokes.inputs["Scale"].default_value = 150.0
    strokes.inputs["Distortion"].default_value = 9.0
    strokes.inputs["Detail"].default_value = 2.0
    L(tc.outputs["Object"], strokes.inputs["Vector"])
    smask = math_("GREATER_THAN", strokes.outputs["Fac"], 0.22)
    # each row ends somewhere in the right third; the last rows of the page are left blank
    end_n = N("ShaderNodeTexWhiteNoise")
    end_n.noise_dimensions = "1D"
    L(row_i, end_n.inputs["W"])
    row_end = math_("ADD", w * 0.18, math_("MULTIPLY", end_n.outputs["Value"], w * 0.28))
    inside = math_("MULTIPLY", math_("GREATER_THAN", x, -w / 2 + margin), math_("LESS_THAN", x, row_end))
    inside = math_("MULTIPLY", inside, math_("GREATER_THAN", rows, 0.0))
    inside = math_("MULTIPLY", inside, math_("LESS_THAN", rows, 22.0))
    ink_f = math_("MULTIPLY", math_("MULTIPLY", band, wmask), math_("MULTIPLY", smask, inside))
    ink_f = math_("MULTIPLY", ink_f, 0.9)
    mix = N("ShaderNodeMix")
    mix.data_type = "RGBA"
    L(ink_f, mix.inputs["Factor"])
    L(base, mix.inputs[6])
    mix.inputs[7].default_value = (*ink, 1.0)
    L(mix.outputs[2], b.inputs["Base Color"])


def pool_haze(lamp, aim):
    """The cone's haze with structure: a denser frustum round the beam, its density broken by a still,
    medium-scale noise (0.25-1.9 x) so the light shows rolling shapes that move against each other as the camera
    cranes (the stage's large, soft noise read as a flat cone the 2.5D move could not be seen to cross)."""
    import void_stage_set as vs
    old = bpy.data.objects.get("haze_dawn")
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    ob = vs.haze_cone("haze_pool", lamp, aim, 1.95, 0.12, POOL_HAZE, drift=0.0)
    m = ob.active_material
    nt = m.node_tree
    pv = next(n for n in nt.nodes if n.type == "PRINCIPLED_VOLUME")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    big = nt.nodes.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 0.9
    big.inputs["Detail"].default_value = 2.0
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 3.2
    fine.inputs["Detail"].default_value = 3.0
    fine.inputs["Roughness"].default_value = 0.6
    for n in (big, fine):
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    r1 = nt.nodes.new("ShaderNodeMapRange")
    r1.inputs["From Min"].default_value, r1.inputs["From Max"].default_value = 0.30, 0.70
    r1.inputs["To Min"].default_value, r1.inputs["To Max"].default_value = 0.3, 1.7
    nt.links.new(big.outputs["Fac"], r1.inputs["Value"])
    r2 = nt.nodes.new("ShaderNodeMapRange")
    r2.inputs["From Min"].default_value, r2.inputs["From Max"].default_value = 0.32, 0.68
    r2.inputs["To Min"].default_value, r2.inputs["To Max"].default_value = 0.4, 1.55
    nt.links.new(fine.outputs["Fac"], r2.inputs["Value"])
    nt.links.new(r1.outputs["Result"], mul.inputs[0])
    nt.links.new(r2.outputs["Result"], mul.inputs[1])
    dens = nt.nodes.new("ShaderNodeMath")
    dens.operation = "MULTIPLY"
    dens.inputs[1].default_value = POOL_HAZE
    nt.links.new(mul.outputs[0], dens.inputs[0])
    nt.links.new(dens.outputs[0], pv.inputs["Density"])
    return ob


def cone_dust(name, lamp, aim, r_floor, count, seed, z_lo=0.03, z_hi=None, radius=(0.0005, 0.0016), sway=0.05,
              drift=(0.004, 0.002, -0.007), z_clear=0.0):
    """Dust motes inside a spotlight's cone (thinning just inside its edge), where the beam lights them. Below
    `z_clear` they thin out: there the camera sees them against the lit floor, and a mote lit from above shows its
    dark side to a lens beside it (a dark speck that reads as dirt on the lens)."""
    lamp, aim = Vector(lamp), Vector(aim)
    ax = (aim - lamp).normalized()
    reach = (aim - lamp).length
    z_hi = z_hi if z_hi is not None else lamp.z - 0.4

    def inside(p):
        s = (p - lamp).dot(ax)
        if s <= 0.2:
            return 0.0
        r = (p - lamp - ax * s).length
        edge = r_floor * s / reach
        return (1.0 - C.smooth((r - edge + 0.12) / 0.18)) * C.smooth((p.z - z_clear) / 0.35)
    lo = (aim.x - r_floor - 0.3, aim.y - r_floor - 0.3, z_lo)
    hi = (aim.x + r_floor + 0.3, aim.y + r_floor + 0.3, z_hi)
    return C.dust(name, lo, hi, count, seed=seed, radius=radius, density_fn=inside, sway=sway, drift=drift)


def m5_extras(mod, spec):
    import void_stage as vs_mod
    cfg = vs_mod.SPOTS["dawn"]
    D = vs_mod.AT["dawn"]
    lamp = (D[0], D[1] - cfg["fwd"], cfg["h"])
    aim = (D[0], D[1], 0.0)
    pool_haze(lamp, aim)
    d = cone_dust("pool_dust", lamp, aim, cfg["pool"] + 0.15, 6500, seed=505, radius=(0.0006, 0.0019), z_clear=0.75)
    d.cycles.use_motion_blur = False
    x, y, turn = LETTER_AT
    letter(D[0] + x, D[1] + y, turn)


def m5_move(clock, spec):
    # from beside the beam's upper half, craning down and tilting to look into the pool where the letter lies
    p = P["M5"]
    a, b, aim_a, aim_b = p["a"], p["b"], p["aim_a"], p["aim_b"]
    locs, aims = [], []
    for f in clock.frames:
        k = clock.progress(f)
        locs.append(MV.lerp(a, b, k))
        aims.append(MV.lerp(aim_a, aim_b, k))
    # focus: on the beam's axis at the height the camera looks at
    focus = [(Vector(aims[i]) - Vector(locs[i])).length for i in range(len(locs))]
    return dict(locs=locs, aims=aims, lens=p["lens"], fstop=p["fstop"], focus=focus)


def m7_move(clock, spec):
    loc, aim = Vector(spec["loc"]), Vector(spec["aim"])
    d = (aim - loc).normalized()
    b = loc + d * P["M7"]["push"]
    locs, aims = _path(clock, tuple(loc), tuple(b), tuple(aim), tuple(aim))
    fx = bpy.data.objects["fx_bunk"].location.copy()
    return dict(locs=locs, aims=aims, lens=spec.get("lens", 29), fstop=spec.get("fstop", 4.0),
                focus=MV.focus_on(locs, fx))


def m8_move(clock, spec):
    import void_stage as vs_mod
    G = vs_mod.AT["bags"]
    piv = Vector((G[0], G[1] - 0.02, 0.33))
    loc = Vector(spec["loc"])
    r0 = (loc - piv).xy.length
    a0 = math.atan2((loc - piv).y, (loc - piv).x)
    locs, aims = [], []
    for f in clock.frames:
        k = clock.progress(f)
        ang = a0 + math.radians(P["M8"]["arc"]) * k
        r = r0 - P["M8"]["push"] * k
        locs.append((piv.x + r * math.cos(ang), piv.y + r * math.sin(ang), loc.z))
        aims.append(tuple(Vector(spec["aim"])))
    fx = bpy.data.objects["fx_bags"].location.copy()
    return dict(locs=locs, aims=aims, lens=spec.get("lens", 50), fstop=spec.get("fstop", 4.0),
                focus=MV.focus_on(locs, fx))


# ====================================================================== M6 prison gate in the rain

def m6_extras(mod, spec):
    """Replace the stage's still rain (placed for the still camera) with rain that falls through the whole move."""
    import prison_exterior_set as st
    import prison_exterior_mats as mt
    import rain
    for n in ("rain_gate", "rain_wall", "rain_tower"):
        ob = bpy.data.objects.get(n)
        if ob is not None:
            bpy.data.objects.remove(ob, do_unlink=True)
    clock = MV.Clock(SHOTS["M6"]["seconds"])
    mv = m6_move(clock, spec)
    cams = [(mv["locs"][i], mv["aims"][i]) for i in range(0, clock.n, 13)]
    cfg = dict(mod.RAIN["gate"])
    cfg["cover"] *= 1.25         # side by side with the stage's still rain at the plate position, ours read sparser
    rain.build(st, mt, cams, mv["lens"], cfg, mod.FALL, seed=5)


def m6_move(clock, spec):
    p = P["M6"]
    locs, aims = _path(clock, p["a"], p["b"], p["aim_a"], p["aim_b"])
    return dict(locs=locs, aims=aims, lens=p["lens"], fstop=p["fstop"], focus=None)


def m6u_move(clock, spec):
    """The crane UP for 07-01 (optional): M6's rain falls, so M6 cannot be played backwards. The same set and rain,
    the camera rising from the plate position at M6's speed for 6 s (the lower 60 % of M6's path, reversed)."""
    p = P["M6"]
    k = (SHOTS["M6U"]["seconds"]) / SHOTS["M6"]["seconds"]
    top = MV.lerp(p["b"], p["a"], k)
    top_aim = MV.lerp(p["aim_b"], p["aim_a"], k)
    locs, aims = _path(clock, p["b"], top, p["aim_b"], top_aim)
    return dict(locs=locs, aims=aims, lens=p["lens"], fstop=p["fstop"], focus=None)


# ====================================================================== the list

VOID = dict(stage="void_stage")
SHOTS = {
    "M1": dict(stage="visiting_room", cam="empty", seconds=8.0, cast=False, env={"VISIT_ONLY": "empty"},
               extras=m1_extras, move=m1_move),
    "M2": dict(stage="home", cam="dining_gene", seconds=7.0, cast=True, env=HOME_ENV, extras=home_extras,
               move=m2_move, noise_threshold=0.012),
    "M3": dict(stage="home", cam="chair_gene", seconds=5.0, cast=True, env=HOME_ENV, extras=home_extras,
               move=m3_move, noise_threshold=0.012),
    "M4": dict(VOID, cam="chair", seconds=10.0, cast=False, env={"VOID_CAMS": "chair"}, move=m4_move,
               keep=lambda: void_keep((20.0, 0.0), 1.3)),
    "M5": dict(VOID, cam="pool", seconds=8.0, cast=False, env={"VOID_CAMS": "pool"}, extras=m5_extras,
               move=m5_move, keep=lambda: void_keep((0.0, 0.0), 1.5)),
    "M6": dict(stage="prison_exterior", cam="gate", seconds=10.0, cast=False, extras=m6_extras, move=m6_move,
               noise_threshold=0.012, keep=lambda: (lambda p: p.length < 300.0)),     # not the sky dome
    "M6U": dict(stage="prison_exterior", cam="gate", seconds=6.0, cast=False, extras=m6_extras, move=m6u_move,
                noise_threshold=0.012, keep=lambda: (lambda p: p.length < 300.0), cache_from="M6", optional=True),
    "M7": dict(VOID, cam="cell_dawn", seconds=5.0, cast=True, env={"VOID_CAMS": "cell_dawn"}, move=m7_move,
               keep=lambda: void_keep((40.0, 0.0), 3.5)),
    "M8": dict(VOID, cam="bags", seconds=5.0, cast=False, env={"VOID_CAMS": "bags"}, move=m8_move,
               keep=lambda: void_keep((-40.0, 0.0), 1.4)),
}
