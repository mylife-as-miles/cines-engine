"""Stage: Logan Canyon, Utah, at the end of dusk (Ch 02 "The Day She Disappeared", 02.06-02.08; reused 05.02, 08.02).

A two-lane mountain road with a W-beam guardrail runs along a fast dark river under steep limestone walls and
conifers; the last cold light is a narrow strip of sky between the rims and a pale notch over the far ranges. The
allegation is that her phone was thrown into the river here. Nothing shows a throw, a hand or a person: only the
moment after. Rings spread on the black slack water below the bank and a small AMBER glow sinks just under the
surface (the signal going out: the film's one colour, used nowhere else in this stage); a generic dark vehicle (no
make) drives on up the canyon, its tail lamps dull and desaturated, never a red accent, its headlights the only bright
light, washing the rock at the bend ahead.

Cameras (beat ch02; no people in this stage):
  road        the wide, from a crane height (8.5 m) over the wooded far bank: the black river leading up the canyon,
              the rip-rap bank and the guardrail on the far side with a strip of the road deck above it, the rock cut
              and the cliffs, the strip of sky; the vehicle small near the bend, going away, two dull tail lamps (02-24;
              the 02-25 insert crops the rail and the black river below it)
  rail        eye height at the river-side edge of the lane: the W-beam close in the right foreground, the rip-rap
              bank dropping to the river below it, the empty shoulder (02.06)
  water       steep, nearly straight down on the black slack water: rings spreading, the amber glow just under the
              surface at frame point P = (0.50, 0.56) (02-27)
  water_gone  the same framing a moment later: the rings wide and faint, no glow, no phone (02-28, 08-05: a match
              frame for a straight cut)
  away        long lens up the road: the vehicle wholly on the asphalt short of the bend, its rear at a three-quarter,
              two small dull tail lamps spilling on the wet lane, its headlights washing the rock ahead (02-26)
  water_close closer through the black slack water: the generic slab phone lying just under the surface, its glass
              dark, faint rings; the phone at P, about 22 % of the frame's width (02-29, 05-05; the basement phone
              registers to it: final_water_close.corners.json holds its refraction-corrected screen corners)

Dials (environment):
  SEQ=1   adds the camera `water_seq`: the water framing rendered as a 24-frame sequence, camera locked (rings spread,
          the glow sinks and dies along the line of sight through P), into <out dir>/water_seq/0001.png..0024.png, and
          the amber alone on black for every frame into <out dir>/water_seq/matte/0001.png..; <out> gets frame 0001.
          Render it with --res 1280x720 --spp 32 (or SEQ_SPP=32 when it shares a call with 64-sample finals).
          SEQ_RANGE=a-b renders only frames a..b; frames already on disk with their matte are skipped, so a cut-off
          sequence picks up where it stopped. track.json is rewritten for all 24 frames every time.
  CANYON_DEADLINE (epoch seconds; SEQ_DEADLINE for the sequence alone): exit rather than start a camera or a frame
          that would not finish by then, since a call's time limit includes the wait for the render lock.
  WATER_SPP_MULT (default 2): finals of water, water_gone and water_close render at this many times the samples asked
          for (the flat mirror shows denoiser mottling at 64).
The final water still (final_water.png) also writes final_water_matte.png: the amber glow alone on black, raw,
for the edit to composite after the grade (the grade turns amber nearly white).
Light: the dusk sky as the world (a bright band low over the canyon's far end) and `canyon_light`, a broad cold sun from
that end, so ridge tops, tree tips and the rail's crest take a cool rim and the wall bases fall away.

    <bpy python> -I scenes/shoot.py -- canyon_river <cam|a,b|all> out.png [--nocast]
    SEQ=1 <bpy python> -I scenes/shoot.py -- canyon_river water_seq out/stages/canyon_river/water_seq.png --res 1280x720 --spp 32

Files: canyon_river_geo.py (the canyon as numbers: centre line, cross-section, noise, tree slots, sight lines),
canyon_river_set.py (meshes, lights), canyon_river_mats.py (materials, the shared aerial perspective). A hook on
setkit.render builds the dusk sky as the world and sets, per camera, the vehicle, the rings, the phone, the glow, the
sky card the water mirrors, and the air.
"""
import math
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import setkit as sk  # noqa: E402
import canyon_river_geo as g  # noqa: E402

EXPOSURE = -1.1
N_WATER = 1.333
P = (0.50, 0.56)                 # where the glow and the phone sit in the water frames (x, y from the top left)
ASPECT = 720.0 / 1280.0
SEQ_FRAMES = 24


def _w(s, t, z):
    return np.asarray(g.to_world(s, t, z), float)


# ---------------------------------------------------------------- camera geometry (numpy; matches setkit.camera's
# TRACK_TO -Z / UP_Y and a 36 mm sensor fitted to the frame's width)
def _basis(C, A):
    f = np.asarray(A, float) - C
    f /= np.linalg.norm(f)
    r = np.cross(f, (0.0, 0.0, 1.0))
    r /= np.linalg.norm(r)
    return f, r, np.cross(r, f)


def project(C, A, lens, X):
    f, r, u = _basis(np.asarray(C, float), A)
    d = np.asarray(X, float) - C
    z = d @ f
    return np.array([0.5 + (d @ r) / z * lens / 36.0, 0.5 - (d @ u) / z * lens / (36.0 * ASPECT), z])


def aim_through(C, E, lens, at=P, dist=10.0):
    """The aim point that puts world point E at frame point `at` (E straight below the centre, x = 0.5)."""
    C = np.asarray(C, float)
    dE = np.asarray(E, float) - C
    dE /= np.linalg.norm(dE)
    up = np.array([0.0, 0.0, 1.0]) - dE[2] * dE
    up /= np.linalg.norm(up)
    a = math.atan((at[1] - 0.5) * 36.0 * ASPECT / lens)
    f = math.cos(a) * dE + math.sin(a) * up
    return C + f * dist


def surface_point(C, X, n=N_WATER):
    """Where the refracted path from camera C (above the water, z > 0) to an underwater point X crosses z = 0."""
    C, X = np.asarray(C, float), np.asarray(X, float)
    h, d = C[2], -X[2]
    v = X[:2] - C[:2]
    D = np.linalg.norm(v)
    if D < 1e-9:
        return np.array([C[0], C[1], 0.0])
    lo, hi = 0.0, D
    for _ in range(60):
        a = 0.5 * (lo + hi)
        if a / math.hypot(a, h) - n * (D - a) / math.hypot(D - a, d) > 0:
            hi = a
        else:
            lo = a
    p = C[:2] + v / D * a
    return np.array([p[0], p[1], 0.0])


def refract_down(C, S, n=N_WATER):
    """Unit direction of the ray from C refracted into the water at surface point S."""
    i = np.asarray(S, float) - C
    i /= np.linalg.norm(i)
    nn = np.array([0.0, 0.0, 1.0])
    c1 = -(i @ nn)
    k = 1.0 - (1.0 / n) ** 2 * (1.0 - c1 * c1)
    t = (1.0 / n) * i + ((1.0 / n) * c1 - math.sqrt(k)) * nn
    return t / np.linalg.norm(t)


def phone_corners_world(centre, yaw, tilt=(0.0, 0.0), w=0.0750, l=0.1550, top=0.0041):
    """The phone body's four top corners in world space for a pose (rotation XYZ Euler: tilt x, tilt y, yaw)."""
    from mathutils import Euler, Vector
    R = Euler((tilt[0], tilt[1], yaw), "XYZ").to_matrix()
    out = []
    for (x, y) in ((-w / 2, l / 2), (w / 2, l / 2), (w / 2, -l / 2), (-w / 2, -l / 2)):
        out.append(np.asarray(Vector(centre) + R @ Vector((x, y, top)), float))
    return out


# ---------------------------------------------------------------- the water framings
# where the phone went in: slack water a little out from the rip-rap toe, so the frame holds only water
ENTRY_ST = (30.0, 5.6)
E_WATER = _w(*ENTRY_ST, 0.0)
# steep, nearly straight down (14 degrees off the vertical), from down-canyon, 7 m up: about 5 m of water across
C_WATER = _w(ENTRY_ST[0] - 1.75, ENTRY_ST[1] + 0.25, 7.0)
LENS_WATER = 50.0
A_WATER = aim_through(C_WATER, E_WATER, LENS_WATER)
DOWN_WATER = refract_down(C_WATER, E_WATER)     # the line of sight under the surface through P

# the close camera: about 1 m off the water, 22 degrees off the vertical, the phone 0.16 m down
CLOSE_DEPTH = 0.16
LENS_CLOSE = 50.0
CLOSE_TILT = (math.radians(4.0), math.radians(-2.5))
CLOSE_WIDTH = 0.22               # the phone's width in frame, as a fraction of the frame's width


def _close_rig(dist):
    ph = _w(*ENTRY_ST, -CLOSE_DEPTH)
    el = math.radians(68.0)
    dirn = _w(ENTRY_ST[0] - 1.0, ENTRY_ST[1], 0.0) - _w(ENTRY_ST[0], ENTRY_ST[1], 0.0)
    dirn /= np.linalg.norm(dirn)
    C = ph + np.array([dirn[0] * math.cos(el), dirn[1] * math.cos(el), math.sin(el)]) * dist
    S = surface_point(C, ph)
    A = aim_through(C, S, LENS_CLOSE, dist=1.0)
    _, r, _ = _basis(C, A)
    ang = math.radians(14.0)                        # the long side 14 degrees off the frame's horizontal
    rr = np.array([r[0] * math.cos(ang) - r[1] * math.sin(ang), r[0] * math.sin(ang) + r[1] * math.cos(ang)])
    yaw = math.atan2(-rr[0], rr[1])
    pts = [project(C, A, LENS_CLOSE, surface_point(C, q)) for q in phone_corners_world(ph, yaw, CLOSE_TILT)]
    xs = [p[0] for p in pts]
    return C, A, S, ph, yaw, max(xs) - min(xs)


def _solve_close():
    lo, hi = 0.3, 3.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if _close_rig(mid)[5] > CLOSE_WIDTH:
            lo = mid
        else:
            hi = mid
    return _close_rig(0.5 * (lo + hi))


C_CLOSE, A_CLOSE, S_CLOSE, PH_CLOSE, YAW_CLOSE, _WIDTH_CLOSE = _solve_close()
_a, _b = np.linalg.norm(S_CLOSE - C_CLOSE), np.linalg.norm(PH_CLOSE - S_CLOSE)
FOCUS_CLOSE = C_CLOSE + (S_CLOSE - C_CLOSE) / _a * (_a + _b / N_WATER)


def water_state(u):
    """The sequence at u in [0, 1]: the ring train spreading and lengthening, the phone sinking along the line of
    sight through P while its light dies."""
    r1 = 0.22 + 1.05 * u ** 0.85
    depth = 0.07 + 0.45 * u ** 1.15
    return dict(rings=dict(r0=max(0.0, r1 - (0.14 + 0.55 * u)), r1=r1, amp=0.72 - 0.22 * u, lam=0.15 + 0.03 * u),
                phone=dict(depth=depth, yaw=math.radians(-28.0 + 14.0 * u),
                           tilt=(math.radians(18.0 + 10.0 * u), math.radians(-9.0 + 5.0 * u))),
                glow=dict(light=3.2 * (1.0 - u) ** 1.3 + 0.04, screen=0.30 * (1.0 - u) ** 1.3 + 0.01))


STILL_U = 0.4

# ---------------------------------------------------------------- the wide's camera on the far bank, and what it
# needs cleared in front of it. (fix round 1) Raised 8.5 m above the bank (a crane height): from the old eye height
# the rail hid the whole road deck; from here a strip of asphalt with its edge line runs above the rail to the car
C_ROAD = _w(-4.0, -11.5, float(g.height(-4.0, -11.5)) + 8.5)
A_ROAD = _w(105.0, 8.0, 10.0)
LENS_ROAD = 30.0


CAMERAS = {
    "road": dict(loc=tuple(C_ROAD), aim=tuple(A_ROAD), lens=LENS_ROAD, focus=None, fstop=5.6, beat="ch02 02.06 (02-24, 02-25)",
                 vehicle=(104.0, 0.0), beams=(0.35, 0.2), rings="gone", exposure=-1.0),
    # eye height at the river-side edge of the lane, a hand's breadth from the beam, looking down-canyon over it:
    # the rip-rap bank drops to the water below the rail
    "rail": dict(loc=tuple(_w(48.0, 13.05, g.ROAD_Z + 1.65)), aim=tuple(_w(10.0, 2.0, 0.0)), lens=30, focus=None,
                 fstop=5.6, beat="ch02 02.06", vehicle=None, rings="gone", exposure=-0.6),
    "water": dict(loc=tuple(C_WATER), aim=tuple(A_WATER), lens=LENS_WATER, focus="focus_water", fstop=4.0,
                  beat="ch02 02.06 (02-27, hero)", vehicle=None, rings="state", state=STILL_U, exposure=-0.6),
    "water_gone": dict(loc=tuple(C_WATER), aim=tuple(A_WATER), lens=LENS_WATER, focus="focus_water", fstop=4.0,
                       beat="ch02 02.07 (02-28), 08.02 (08-05)", vehicle=None, rings="gone_water", exposure=-0.6),
    # (fix round 1) the vehicle 11 m further back, wholly on the asphalt and clear of the rock (BVH-checked in build),
    # turned 10 degrees into the bend so its rear shows at a three-quarter of about 23 degrees
    "away": dict(loc=tuple(_w(-62.0, 13.75, g.ROAD_Z + 0.70)), aim=tuple(_w(112.0, 18.4, g.ROAD_Z + 5.6)), lens=135,
                 focus="vehicle", fstop=5.6, beat="ch02 02.06 (02-26)", vehicle=(106.0, 10.0), beams=(1.0, 0.25),
                 rings="gone", exposure=-0.75),
    "water_close": dict(loc=tuple(C_CLOSE), aim=tuple(A_CLOSE), lens=LENS_CLOSE, focus="focus_close", fstop=5.6,
                        beat="ch02 02.07 (02-29), 05.02 (05-05)", vehicle=None, rings="close", exposure=0.1),
}
if os.environ.get("SEQ", "0") == "1":
    CAMERAS["water_seq"] = dict(CAMERAS["water"], beat="ch02 02.06 (02-27 sequence)")
# LIGHTTEST=1: a brighter bracket of the land cameras (canyon light twice as strong, half a stop more) and of the
# close camera's caustic (a comparison for previews)
if os.environ.get("LIGHTTEST", "0") == "1":
    for _n in ("road", "rail", "away"):
        CAMERAS[_n + "_b"] = dict(CAMERAS[_n], rim=2.0, exposure=CAMERAS[_n]["exposure"] + 0.5)
    CAMERAS["water_close_b"] = dict(CAMERAS["water_close"], caustic=4.0)

# (fix round 1) water_gone settles: its rings are lower than the still's (amp 0.50 weighted 0.35 at the front and 0.9
# 1.2 m behind it, so about 0.18-0.45 against the still's 0.63) and the outer ones fade (`lead`)
RINGS = {"gone": dict(r0=1.0, r1=2.3, amp=0.30, lam=0.21),
         "gone_water": dict(r0=0.75, r1=2.05, amp=0.50, lam=0.20, lead=(0.35, 0.9)),
         "close": dict(r0=0.20, r1=1.10, amp=0.35, lam=0.075)}
# the close shot's rings come from where the phone went in, upstream of where it now lies: arcs cross the frame
CLOSE_RING_ST = (ENTRY_ST[0] - 0.35, ENTRY_ST[1] - 0.45)
SKY = dict(strength=16.0)


def which_camera():
    cam = bpy.context.scene.camera
    if cam is None:
        return None
    if "stage_camera" in cam.keys():
        return cam["stage_camera"]
    for n, c in CAMERAS.items():
        if (cam.location - __import__("mathutils").Vector(c["loc"])).length < 1e-3:
            return n
    return None


def sky_world(strength, azimuth=35.0):
    """Dusk after the sun: a pale cold band low over the canyon's far end, deepening to blue overhead; no warmth."""
    w = bpy.data.worlds.new("dusk")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    bg.name = "sky_bg"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position, cr.elements[0].color = 0.0, (0.24, 0.33, 0.50, 1)
    cr.elements[1].position, cr.elements[1].color = 1.0, (0.015, 0.026, 0.065, 1)
    e = cr.elements.new(0.12)
    e.color = (0.12, 0.18, 0.32, 1)
    e = cr.elements.new(0.40)
    e.color = (0.045, 0.075, 0.16, 1)
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    # brighter toward the canyon's far end (up the road), where the light went
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    nt.links.new(tc.outputs["Generated"], dot.inputs[0])
    dot.inputs[1].default_value = (math.sin(math.radians(azimuth)), math.cos(math.radians(azimuth)), 0.0)
    # (fix round 1) a bright band low over the far end, the rest of the low sky darker: the light has a direction
    band = nt.nodes.new("ShaderNodeMapRange")
    band.inputs["From Min"].default_value, band.inputs["From Max"].default_value = 0.2, 1.0
    band.inputs["To Min"].default_value, band.inputs["To Max"].default_value = 0.0, 1.0
    nt.links.new(dot.outputs["Value"], band.inputs["Value"])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    nt.links.new(band.outputs["Result"], pw.inputs[0])
    pw.inputs[1].default_value = 3.0
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 1.0
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.6, 3.6
    nt.links.new(pw.outputs[0], mr.inputs["Value"])
    low = nt.nodes.new("ShaderNodeMapRange")
    low.inputs["From Min"].default_value, low.inputs["From Max"].default_value = 0.0, 0.5
    low.inputs["To Min"].default_value, low.inputs["To Max"].default_value = 1.0, 0.0
    nt.links.new(sep.outputs["Z"], low.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    fl = [i for i in mix.inputs if i.type == "VALUE"]
    nt.links.new(low.outputs["Result"], fl[0])
    fl[1].default_value = 1.0
    nt.links.new(mr.outputs["Result"], fl[2])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.name = "sky_strength"
    nt.links.new([o for o in mix.outputs if o.type == "VALUE"][0], mul.inputs[0])
    mul.inputs[1].default_value = strength
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(mul.outputs[0], bg.inputs["Strength"])
    return w


# ---------------------------------------------------------------- per-camera state
def _set_rings(r, centre_st=None):
    import canyon_river_mats as mt
    nt = mt.M["water_nodes"]
    nt.nodes["ring_r0"].outputs[0].default_value = r["r0"]
    nt.nodes["ring_r1"].outputs[0].default_value = r["r1"]
    nt.nodes["ring_amp"].outputs[0].default_value = r["amp"]
    nt.nodes["ring_lambda"].outputs[0].default_value = r["lam"]
    lf, lb = r.get("lead", (1.0, 0.35))
    nt.nodes["ring_lead_f"].outputs[0].default_value = lf
    nt.nodes["ring_lead_b"].outputs[0].default_value = lb
    if centre_st is not None:
        nt.nodes["ring_cv"].outputs[0].default_value = centre_st[0]
        nt.nodes["ring_cu"].outputs[0].default_value = centre_st[1]


def _set_glow(light, screen):
    import canyon_river_mats as mt
    import canyon_river_set as st
    st.OBJ["phone_light"].data.energy = light
    mt.M["phone_screen"].node_tree.nodes["screen_strength"].outputs[0].default_value = screen
    st.OBJ["phone_light"].hide_render = light <= 0.0
    st.OBJ["phone_halo"].hide_render = light <= 0.0


def _place_phone(centre, yaw, tilt, visible=True):
    import canyon_river_set as st
    root = st.OBJ["phone"]
    root.location = tuple(float(v) for v in centre)
    root.rotation_euler = (tilt[0], tilt[1], yaw)
    for o in root.children:
        if o.type == "MESH":
            o.hide_render = not visible
    halo = st.OBJ["phone_halo"]
    halo.location = tuple(float(v) for v in centre)
    halo.rotation_euler = (0.0, 0.0, -g.heading(ENTRY_ST[0]))


def apply_water_state(u):
    s = water_state(u)
    _set_rings(s["rings"], ENTRY_ST)
    ph = s["phone"]
    centre = E_WATER + DOWN_WATER * (ph["depth"] / -DOWN_WATER[2])
    _place_phone(centre, ph["yaw"], ph["tilt"])
    _set_glow(s["glow"]["light"], s["glow"]["screen"])
    return s


def _card_frame(cam_loc, aim, lens, L):
    """The sky card's placement for a camera looking down at the water: centred on the mirror ray of the frame's
    centre, L metres beyond the surface, facing back along it. Returns the card's frame and two helpers: `ray`
    (frame point -> surface point and mirrored direction) and `local` (where a mirrored ray meets the card)."""
    C = np.asarray(cam_loc, float)
    f, r, u = _basis(C, aim)

    def ray(ix, iy):
        d = f + (ix - 0.5) * 36.0 / lens * r + (0.5 - iy) * 36.0 * ASPECT / lens * u
        d /= np.linalg.norm(d)
        S = C + d * (-C[2] / d[2])
        return S, np.array([d[0], d[1], -d[2]])
    S0, r0 = ray(0.5, 0.5)
    Q = S0 + r0 * L
    nrm = -r0
    yv = np.array([0.0, 0.0, 1.0]) - nrm[2] * nrm
    if np.linalg.norm(yv) < 1e-6:
        yv = np.array([0.0, 1.0, 0.0]) - nrm[1] * nrm
    yv /= np.linalg.norm(yv)
    xv = np.cross(yv, nrm)

    def hit(S1, r1):
        tq = ((Q - S1) @ nrm) / (r1 @ nrm)
        h = S1 + r1 * tq - Q
        return np.array([h @ xv, h @ yv])

    def local(ix, iy):
        return hit(*ray(ix, iy))
    return dict(Q=Q, nrm=nrm, xv=xv, yv=yv, ray=ray, local=local, hit=hit)


def _glass_mirror_local(cf, cam_loc, centre, yaw, tilt):
    """Where on the card the phone's glass mirrors it, for the ray through the glass's centre (refracted in, reflected
    off the tilted glass, refracted out)."""
    from mathutils import Euler, Vector
    C = np.asarray(cam_loc, float)
    S = surface_point(C, centre)
    t = refract_down(C, S)
    ng = np.asarray(Euler((tilt[0], tilt[1], yaw), "XYZ").to_matrix() @ Vector((0, 0, 1)), float)
    rr = t - 2.0 * (t @ ng) * ng
    S2 = np.asarray(centre, float) + rr * (-centre[2] / rr[2])
    oh = rr[:2] * N_WATER
    o = np.array([oh[0], oh[1], math.sqrt(max(0.0, 1.0 - oh @ oh))])
    return cf["hit"](S2, o)


def _place_card(cam_loc, aim, lens, near=(0.56, 0.47), far=(1.05, -0.10), L=30.0, strength=24.0, near_local=None,
                far_local=None, jag_len=4.0, jag=0.12, soft=0.06, lin=0.0, floor=0.2):
    """Put the sky card where the water mirrors it for this camera: the strip's near rim passes through frame point
    `near`, its far rim through `far` (x, y from the top left; either may lie outside the frame), or through card
    points given directly. `jag_len` is the tree line's noise length along the rims, in card metres."""
    import canyon_river_mats as mt
    import canyon_river_set as st
    from mathutils import Matrix
    cf = _card_frame(cam_loc, aim, lens, L)
    xv, yv, nrm, Q = cf["xv"], cf["yv"], cf["nrm"], cf["Q"]
    card = st.OBJ["sky_card"]
    card.matrix_world = Matrix(((xv[0], yv[0], nrm[0], Q[0]), (xv[1], yv[1], nrm[1], Q[1]),
                                (xv[2], yv[2], nrm[2], Q[2]), (0, 0, 0, 1)))
    card.hide_render = False
    a = near_local if near_local is not None else cf["local"](*near)
    b = far_local if far_local is not None else cf["local"](*far)
    w = b - a
    dvec = w / max(w @ w, 1e-9)
    pvec = np.array([-w[1], w[0]]) / max(np.linalg.norm(w), 1e-9) / jag_len
    nodes = mt.M["sky_card"].node_tree.nodes
    for k, v in (("card_ax", a[0]), ("card_ay", a[1]), ("card_dx", dvec[0]), ("card_dy", dvec[1]),
                 ("card_px", pvec[0]), ("card_py", pvec[1]), ("card_strength", strength), ("card_jag", jag),
                 ("card_soft", soft), ("card_lin", lin), ("card_floor", floor)):
        nodes[k].outputs[0].default_value = float(v)
    return cf


WATER_CAMS = ("water", "water_gone", "water_close", "water_seq") + (("water_close_b",) if "water_close_b" in CAMERAS else ())
LAND_PREFIX = ("treec_", "treek_", "tree_frame", "rock_", "delin_")
LAND_NAMES = ("terrain", "far_ridges", "road", "shoulder_river", "shoulder_cut", "guardrail", "rail_posts",
              "rail_blocks", "rail_bolts", "canyon_light")
# the water stills' mirror: one soft gradient across the frame, dark at the lower left, bright at the upper right,
# so the surface is smooth and the ring crests catch sky all round P (the left half about a fifth of the right)
WATER_CARD = dict(near=(0.22, 0.80), far=(1.0, 0.12), lin=1.0, floor=0.08, strength=24.0)


def _land(visible):
    """The water cameras see only the surface and what lies just under it (the black water hides the bed, the sky
    card stands in for the canyon in the mirror): leave the land out of those renders."""
    for ob in bpy.context.scene.objects:
        if ob.name in LAND_NAMES or ob.name.startswith(LAND_PREFIX):
            ob.hide_render = not visible


def apply_camera(name):
    import canyon_river_mats as mt
    import canyon_river_set as st
    cfg = CAMERAS.get(name, {})
    # the vehicle
    s = cfg.get("vehicle")
    root = st.OBJ["vehicle"]
    hide = s is None
    for o in [root] + list(root.children):
        o.hide_render = hide
    an = mt.M["asphalt"].node_tree.nodes
    an["wet_amt"].outputs[0].default_value = 0.0
    if not hide:
        sv, yaw = s if isinstance(s, tuple) else (s, 0.0)
        st.place_vehicle(sv, yaw_deg=yaw)
        # the lane behind it is wetter: its tail lamps lie on the road
        an["wet_s0"].outputs[0].default_value = sv - 70.0
        an["wet_s1"].outputs[0].default_value = sv + 1.5
        an["wet_amt"].outputs[0].default_value = 1.0
    st.OBJ["beam_haze"].hide_render = hide
    if not hide:
        st.set_beams(*cfg.get("beams", (1.0, 1.0)))
    st.OBJ["sky_card"].hide_render = True
    st.OBJ["water_key"].hide_render = True
    for k in ("motes", "deep_floor", "caustic_spot"):
        st.OBJ[k].hide_render = True
    _land(name not in WATER_CAMS)
    st.OBJ["canyon_light"].data.energy = st.RIM["strength"] * cfg.get("rim", 1.0)
    st.aim_canyon_light(cfg.get("rim_az", st.RIM["azimuth"]), cfg.get("rim_el", st.RIM["elevation"]))
    nt = mt.M["water_nodes"]
    nt.nodes["flow_amp"].outputs[0].default_value = 1.0
    nt.nodes["chop_amp"].outputs[0].default_value = 0.35 if name not in WATER_CAMS else 0.0
    nt.nodes["absorb"].inputs["Density"].default_value = 3.2
    nt.nodes["scatter"].inputs["Density"].default_value = 0.0
    rings = cfg.get("rings", "gone")
    if rings == "state":
        apply_water_state(cfg.get("state", STILL_U))
        _place_card(cfg["loc"], cfg["aim"], cfg["lens"], **WATER_CARD)
    elif rings == "gone_water":
        _set_rings(RINGS["gone_water"], ENTRY_ST)
        _place_phone(E_WATER + DOWN_WATER * 1.4, 0.0, (0.0, 0.0), visible=False)
        _set_glow(0.0, 0.0)
        _place_card(cfg["loc"], cfg["aim"], cfg["lens"], **WATER_CARD)
    elif rings == "close":
        _set_rings(RINGS["close"], CLOSE_RING_ST)
        _place_phone(PH_CLOSE, YAW_CLOSE, CLOSE_TILT)
        _set_glow(0.0, 0.0)
        # (fix round 1) thinner, cold water with a faint scatter: depth falls off into blue-grey toward the black
        # floor far below; motes between the lens and the phone; a faint caustic net from a cool spot
        nt.nodes["absorb"].inputs["Density"].default_value = 0.45
        nt.nodes["scatter"].inputs["Density"].default_value = 0.35
        for k in ("motes", "deep_floor", "caustic_spot"):
            st.OBJ[k].hide_render = False
        st.OBJ["caustic_spot"].data.energy = cfg.get("caustic", 1.5)
        cf = _card_frame(cfg["loc"], cfg["aim"], cfg["lens"], 6.0)
        g0 = _glass_mirror_local(cf, cfg["loc"], PH_CLOSE, YAW_CLOSE, CLOSE_TILT)
        dvec = cf["local"](0.20, 0.10) - cf["local"](0.50, 0.56)
        dn = dvec / np.linalg.norm(dvec)
        width = 2.2 * np.linalg.norm(dvec)
        # the glass's centre sits on the dark side of the near rim: only its upper-left corner catches the strip, so
        # the glass reads black with a sheen across one end
        a = g0 + dn * 0.10 * width
        _place_card(cfg["loc"], cfg["aim"], cfg["lens"], L=6.0, strength=14.0, near_local=a,
                    far_local=a + dn * width, jag_len=2.5, jag=0.05, soft=0.10)
        # at a metre the current's fine ripple would swamp the rings: the slack water is calmer here
        nt.nodes["flow_amp"].outputs[0].default_value = 0.3
        key = st.OBJ["water_key"]
        f, r, u = _basis(np.asarray(cfg["loc"], float), cfg["aim"])
        fh = np.array([f[0], f[1], 0.0]) / max(np.linalg.norm(f[:2]), 1e-9)
        kp = PH_CLOSE + np.array([0, 0, 2.0]) - r * 1.6 - fh * 0.4
        key.location = tuple(kp)
        key.rotation_euler = (0, 0, 0)
        dirv = PH_CLOSE - kp
        key.rotation_euler = __import__("mathutils").Vector(dirv).to_track_quat("-Z", "Y").to_euler()
        key.hide_render = False
    else:
        _set_rings(RINGS[rings], ENTRY_ST)
        _place_phone(E_WATER + DOWN_WATER * 1.4, 0.0, (0.0, 0.0), visible=False)
        _set_glow(0.0, 0.0)
    # the air: the long lens looks through more of it; (fix round 1) a third thinner there, so the far wall separates
    if name in ("away", "away_b"):
        mt.set_fog(distance=820.0, maximum=0.36, colour=(0.20, 0.27, 0.40))
    else:
        mt.set_fog(distance=520.0, maximum=0.55, colour=(0.20, 0.27, 0.40))
    print(f"CANYON camera {name}: vehicle {s}, rings {rings}", flush=True)


# ---------------------------------------------------------------- rendering
def _cycles(sc, samples, res, exposure, noise_threshold):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = min(noise_threshold, 0.02)
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.volume_bounces = 0
    if hasattr(sc.cycles, "volume_step_rate"):
        sc.cycles.volume_step_rate = 4.0
    sc.cycles.sample_clamp_indirect = 3.0
    sc.cycles.blur_glossy = 0.5
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.transmission_bounces = 8
    sc.cycles.transparent_max_bounces = 12
    sc.cycles.seed = 7
    sc.cycles.use_animated_seed = False
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH"),
                 ("denoising_input_passes", "RGB_ALBEDO_NORMAL")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    looks = [l.identifier for l in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items]
    sc.view_settings.look = "AgX - Base Contrast" if "AgX - Base Contrast" in looks else "None"
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = "PNG"


def _still(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {sc.render.resolution_x}x{sc.render.resolution_y} {sc.cycles.samples} samples: "
          f"{time.time() - t0:.1f} s -> {path}", flush=True)


def _matte(path):
    """The amber alone: no sky, no sky card, no key, no air; only the phone's display and its light."""
    import canyon_river_mats as mt
    import canyon_river_set as st
    sc = bpy.context.scene
    world = sc.world
    black = bpy.data.worlds.get("matte_black") or bpy.data.worlds.new("matte_black")
    black.use_nodes = True
    black.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
    card, key = st.OBJ["sky_card"], st.OBJ["water_key"]
    was = (card.hide_render, key.hide_render)
    fog = mt.fog_group().nodes["fog_col"].inputs["Strength"]
    fog_was = fog.default_value
    spp = sc.cycles.samples
    try:
        sc.world = black
        card.hide_render, key.hide_render = True, True
        fog.default_value = 0.0
        sc.cycles.samples = max(12, spp // 2)
        _still(path)
    finally:
        sc.cycles.samples = spp
        sc.world = world
        card.hide_render, key.hide_render = was
        fog.default_value = fog_was


def render(out, samples=64, res=(1920, 1080), exposure=-0.2, world=0.0, noise_threshold=0.03):
    """setkit.render with the dusk sky as the world and this stage's per-camera state; the water frames also write
    the amber matte, and water_seq renders the whole sequence."""
    name = which_camera()
    apply_camera(name)
    sc = bpy.context.scene
    import canyon_river_set as st
    sc.world = sky_world(SKY["strength"] * (0.12 if name in WATER_CAMS else 1.0),
                         CAMERAS.get(name, {}).get("rim_az", st.RIM["azimuth"]))
    sc.world.cycles_visibility.scatter = False
    cam = sc.camera
    if cam is not None:
        cam.data.clip_start = 0.05
    _cycles(sc, samples, res, exposure, noise_threshold)
    stem = os.path.splitext(os.path.basename(out))[0]
    if name == "water_seq":
        d = os.path.join(os.path.dirname(out), "water_seq")
        os.makedirs(os.path.join(d, "matte"), exist_ok=True)
        sc.render.use_persistent_data = True
        sc.cycles.samples = int(os.environ.get("SEQ_SPP", samples))
        t0 = time.time()
        track = []
        # SEQ_RANGE=a-b renders only frames a..b (1-based); frames already on disk with their matte are kept, so a
        # sequence can be rendered over several shorter calls (each call still writes the whole track)
        lo, hi = 1, SEQ_FRAMES
        if os.environ.get("SEQ_RANGE"):
            lo, hi = (int(v) for v in os.environ["SEQ_RANGE"].split("-"))
        # SEQ_DEADLINE (epoch seconds): start no frame that would not finish by then (the call's time limit includes
        # the wait for the render lock); the next call picks up where this one stopped
        deadline = float(os.environ.get("SEQ_DEADLINE", os.environ.get("CANYON_DEADLINE", "inf")))
        per_frame, measured = float(os.environ.get("SEQ_FRAME_EST", "150")), 0.0
        for i in range(SEQ_FRAMES):
            s = apply_water_state(i / (SEQ_FRAMES - 1))
            bpy.context.view_layer.update()
            import canyon_river_set as st
            ctr = np.asarray(st.OBJ["phone"].matrix_world.translation, float)
            cam_c = np.asarray(sc.camera.matrix_world.translation, float)
            px, _ = _project_px(sc, surface_point(cam_c, ctr), res)
            track.append(dict(frame=i + 1, u=round(i / (SEQ_FRAMES - 1), 4), phone_centre_px=px,
                              depth_m=round(-float(ctr[2]), 4), ring_front_m=round(s["rings"]["r1"], 4),
                              light_w=round(s["glow"]["light"], 4)))
            fp, mp = os.path.join(d, f"{i + 1:04d}.png"), os.path.join(d, "matte", f"{i + 1:04d}.png")
            if not (lo <= i + 1 <= hi) or (os.path.exists(fp) and os.path.exists(mp)):
                continue
            if time.time() + 1.15 * per_frame + 20.0 > deadline:
                print(f"CANYON seq: stopping before frame {i + 1} (deadline)", flush=True)
                lo = hi = 0
                continue
            print(f"CANYON seq frame {i + 1}: depth {s['phone']['depth']:.3f} r1 {s['rings']['r1']:.2f} "
                  f"light {s['glow']['light']:.2f}", flush=True)
            tf = time.time()
            _still(fp)
            if os.environ.get("SEQ_MATTE", "1") == "1":
                _matte(mp)
            measured = max(measured, time.time() - tf)
            per_frame = measured
        import json
        with open(os.path.join(d, "track.json"), "w") as fh:
            json.dump(dict(frame_point_P=[P[0] * res[0], P[1] * res[1]], resolution=list(res), frames=track), fh,
                      indent=1)
        if os.path.exists(os.path.join(d, "0001.png")):
            shutil.copyfile(os.path.join(d, "0001.png"), out)
        apply_water_state(0.0)
        print(f"CANYON sequence: {SEQ_FRAMES} frames in {time.time() - t0:.0f} s", flush=True)
        return
    # (fix round 1) the water stills' flat mirror shows the denoiser's mottling at 64 samples: finals of the water
    # stills render at WATER_SPP_MULT (default 2) times the samples asked for
    final = stem == "final" or stem.startswith("final_")
    if final and name in ("water", "water_gone", "water_close"):
        sc.cycles.samples = int(samples * float(os.environ.get("WATER_SPP_MULT", "2")))
    # CANYON_DEADLINE (epoch seconds): leave rather than start a frame that would be cut off by the call's time limit
    # (which includes the wait for the render lock); a later call renders the cameras that are missing
    est = {"road": 300.0, "rail": 300.0, "away": 360.0, "water": 260.0}.get(name, 200.0) * \
        (sc.cycles.samples / 64.0) * (res[0] * res[1] / (1280.0 * 720.0))
    if time.time() + est > float(os.environ.get("CANYON_DEADLINE", "inf")):
        print(f"CANYON {name}: not started, it would not finish before the deadline", flush=True)
        sys.exit(3)
    _still(out)
    if name == "water" and (stem == "final" or stem.startswith("final_")):
        _matte(os.path.join(os.path.dirname(out), f"{stem}_matte.png"))


# ---------------------------------------------------------------- corner pins for the edit
def _project_px(scene, X, res):
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    p = world_to_camera_view(scene, scene.camera, Vector(tuple(float(v) for v in X)))
    return [round(p.x * res[0], 3), round((1 - p.y) * res[1], 3)], p.z


def frame_metadata(name, scene, res):
    """For the water frames: where P falls and the phone display's corners as the camera sees them through a flat
    water surface (refraction-corrected; the rings' small distortion is not included)."""
    if name not in ("water", "water_gone", "water_close", "water_seq"):
        return None
    import canyon_river_set as st
    out = sk.plate_optics(name, scene, res)
    out["frame_point_P"] = [round(P[0] * res[0], 3), round(P[1] * res[1], 3)]
    scr = st.OBJ["screen_phone"]
    if not scr.hide_render:
        bpy.context.view_layer.update()
        C = np.asarray(scene.camera.matrix_world.translation, float)
        ev = scr.evaluated_get(bpy.context.evaluated_depsgraph_get())
        xs = sorted({v.co.x for v in ev.data.vertices})
        ys = sorted({v.co.y for v in ev.data.vertices})
        from mathutils import Vector
        corners, depth = {}, {}
        for label, x, y in (("top_left", xs[0], ys[1]), ("top_right", xs[1], ys[1]),
                            ("bottom_right", xs[1], ys[0]), ("bottom_left", xs[0], ys[0])):
            Xw = np.asarray(ev.matrix_world @ Vector((x, y, 0.0)), float)
            S = surface_point(C, Xw) if Xw[2] < 0 else Xw
            corners[label], _ = _project_px(scene, S, res)
            depth[label] = round(float(-Xw[2]), 4)
        centre = np.asarray(ev.matrix_world.translation, float)
        cpx, _ = _project_px(scene, surface_point(C, centre) if centre[2] < 0 else centre, res)
        out.update({"screen": scr.name, "corners": corners, "screen_centre_px": cpx, "depth_under_surface_m": depth,
                    "refraction": "flat surface, n = 1.333", "composite_after_grade": name != "water_close"})
    if name in ("water", "water_seq"):
        out["matte"] = "final_water_matte.png (amber alone on black, raw)"
    return out


def build(cast=True):
    """No people in this stage: `cast` is ignored."""
    import canyon_river_set as st  # noqa: F811
    st.build(clear_views=[(C_ROAD, A_ROAD, LENS_ROAD, 46.0)], extra_trees=())
    # focus targets (they must exist before shoot.py makes the camera): the water's entry point, and the close
    # phone's image, which under water sits nearer than the phone itself
    for nm, loc in (("focus_water", E_WATER), ("focus_close", FOCUS_CLOSE)):
        ob = bpy.data.objects.new(nm, None)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = tuple(float(v) for v in loc)
    st.close_extras(PH_CLOSE, C_CLOSE)
    _check_vehicle("away")
    sk.render = render


def _check_vehicle(cam):
    """The away vehicle must stand wholly on the asphalt, clear of the rock, and in plain sight: a BVH overlap test of
    its body against the terrain, and rays from the camera to points just inside its body's bounding box."""
    import canyon_river_set as st
    from mathutils import Vector
    cfg = CAMERAS[cam]
    sv, yaw = cfg["vehicle"]
    st.place_vehicle(sv, yaw_deg=yaw)
    bpy.context.view_layer.update()
    hits = st.vehicle_clear_of(["terrain"])
    body = st.OBJ["veh_body"]
    dg = bpy.context.evaluated_depsgraph_get()
    C = Vector(cfg["loc"])
    bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
    ctr = sum(bb, Vector()) / 8.0
    blocked = []
    for c in bb:
        q = ctr + (c - ctr) * 0.85
        d = q - C
        ok, loc, nrm, idx, ob, _ = bpy.context.scene.ray_cast(dg, C, d.normalized(), distance=d.length)
        if ok and not (ob.name.startswith("veh_") or ob.name == "beam_haze"):
            blocked.append(ob.name)
    print(f"CANYON vehicle check ({cam}, s {sv}, yaw +{yaw}): overlaps {hits or 'none'}; "
          f"sight lines to its body blocked by {blocked or 'nothing'}", flush=True)
