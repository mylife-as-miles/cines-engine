"""Stage: the map table (Ch 03 03.05-03.06, Ch 08 08.04-08.06, Ch 09 09.06-09.07, Ch 12 12.05: the distance between
Utah and Oregon as a physical thing).

IN COLOUR since 22 Dec 2026: a printed relief map (map_table_print.py) on cream paper, a dark walnut table, brass pins,
a red-and-white string, teal walls, one pale-gold lamp, blue night. Where "cold" stands below it means the plain string.

A dark, worn walnut table in a dark room, lit by one pale-gold task lamp. The lamp stands at its own mark for each
camera (a cheat between cuts, as on any table-top shoot; map_table_set.LAMP_MARKS): for the sheet, low at the
table's north-east corner, raking the sheet from there; for string_low, at the table's south edge to the left of
the lens, raking the thread from the side. On a cork board (a 1-2 cm margin) in the middle of the table lies a
matt paper map sheet (page_map, 1.2 x 0.8 m, folded accordion-wise in six 20 cm panels and once across, its
north-west corner curling up); it is printed with the real relief, rivers, lakes and
state lines between the two places (public-domain data), with no names, roads or marks. Two brass map pins with round
10 mm heads stand in it at the brief's sheet fractions, (0.62, 0.62) for Salt Lake
City, Utah (lower right) and (0.18, 0.30) for eastern Oregon (upper left), each leaning a few degrees toward
the other. A taut cotton thread 0.92 mm across (three plies, one red) is tied to each shaft with one tight turn and a half
hitch, its cut ends lying 1-1.5 cm on the paper, and runs straight between them, casting a fine shadow on the
paper. A spool of the same thread, two spare tacks and a pencil (its butt on the wood, its point resting on the
paper's margin) lie east of the sheet in the lamp's spill. In the west wall a window with a slatted blind and the
cold night behind it (out of string_low's frame); a weak cold light in the room's far corner keeps the far walls
and the table's far edge a readable dark blue-green, with a warm lamp glow on the far wall. No people, no words, no marks anywhere. `cast` is ignored.

Dial (environment):
  STRING=cold (default) | amber
      cold: red-and-white twisted cotton.
      amber: the taut span alone (not the turns, hitches or cut ends) takes an emissive core of the film's AMBER
      (1.0, 0.30, 0.03: the signal's reserved orange), and a thin amber line light just under the span draws a faint warm line on the paper beneath
      it. Nothing else changes, so a cold and an amber frame of one camera register to the pixel (same camera, lens,
      seed).

Cameras (beat):
  string_low  03-12 HERO, 03-15, 08-10 (cold); 08-13 HERO, 09-12, 09-13, 12-09 (amber): 60 mm, f/6.3, 5.5 cm above
              the paper, 28 cm behind the Utah pin along the thread's line and 13 cm to its south, so it looks about
              25 degrees across the thread: the Utah head crisp in the lower right (0.74, 0.62), the thread crossing
              the frame diagonally up to the left and softening evenly, the Oregon pin a soft round disc near
              (0.27, 0.37) against the dark wood beyond the paper's far edge, which crosses the upper third; above
              it the dark room for the day counter. Focus on the span 1.2 cm out from the Utah shaft. Follows the
              STRING dial.
              Not the brief's 85 mm f/2 at 3 cm: at that distance f/2 holds about 1.5 mm in focus and the thread runs
              down the lens axis into a soft cone that reads as a beam (round-1 review); the review's own swing
              (16 cm off, 22 cm back, 60-65 mm) puts the Oregon pin outside the frame, so the swing is 13 cm off and
              28 cm back; and focusing a third of the way along the span would leave the Utah head soft at any
              stop from f/5.6 to f/8, so the focus sits just past the Utah knot. The thread's cut ends are trimmed to 5 mm
              tags, not 10-15 mm tails lying on the paper: from this height any end reaching the paper stood beside
              the shaft as a second leg.
  string_low_cold / string_low_amber
              the same camera with the dial pinned, so both variants come from one call with identical framing.
  sheet       the whole sheet from above, 20 degrees off vertical from the south, 62 mm, the sheet turned a few
              degrees in the frame: tacks, thread and its shadow, the lamp's raking pool falling off toward the
              south-west, the wood, spool, spare tacks and pencil in its spill to the east. Returns the sheet's corners
              for the map graphic.

    <bpy python> -I scenes/shoot.py -- map_table string_low_cold,string_low_amber,sheet \
        out/stages/map_table/final.png --res 1280x720 --spp 64 --nocast
    (writes final_string_low_cold.png, final_string_low_amber.png and final_sheet.png)

Every final frame (final_*.png, color_*.png) writes beside it, at the delivered size:
  final_<x>.corners.json  page_map's corners (top-left = the map's north-west), the pins and the span's ends in
                          pixels, and a homography from sheet coordinates (u right, v down, 0..1) to pixels (good where
                          the corners themselves are out of frame or behind the low camera);
  final_<x>.mask.png      page_map's visible coverage (pins, thread and fibres cut out of it), raw;
  final_<x>_matte.png     STRING=amber, final_* only (color_* needs none: the full-colour grade keeps the orange): the amber alone on black, recoloured to the film's amber in display
                          space ((255, 160, 40) x its intensity), for the edit to composite after the grade.
For STRING=amber the final's _graded.png already has that matte laid over it after shoot.py's grade (which on its
own turns amber toward beige): map_table_amber.composite, run from frame_metadata. The raw frame is untouched.

Built in map_table_set.py (geometry, lights), map_table_mats.py (materials) and map_table_amber.py (the amber after
the grade).
"""
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402

import setkit as sk  # noqa: E402
import map_table_set as st  # noqa: E402
import map_table_amber as amb  # noqa: E402

STRING = os.environ.get("STRING", "cold").strip().lower()
if STRING not in ("cold", "amber"):
    raise ValueError(f"STRING must be cold or amber, not {STRING!r}")

EXPOSURE = -1.5


def _view(loc, aim, p, lens, aspect=16 / 9):
    """Where p lands in a frame (x right, y down, 0..1) for a camera at loc tracking aim (setkit.camera: TRACK_TO
    -Z, up Y, a 36 mm wide sensor)."""
    f = (aim - loc).normalized()
    r = f.cross(Vector((0.0, 0.0, 1.0))).normalized()
    u = r.cross(f)
    d = p - loc
    z = d.dot(f)
    k = lens / 36.0
    return Vector((0.5 + k * d.dot(r) / z, 0.5 - k * aspect * d.dot(u) / z)), z


def _aim_at(loc, p, target, lens):
    """The aim point (1 m out) that puts p at the frame position `target`: Newton on yaw and pitch."""
    d = p - loc
    yaw, pit = math.atan2(d.y, d.x), math.atan2(d.z, math.hypot(d.x, d.y))

    def err(yw, pt):
        aim = loc + Vector((math.cos(pt) * math.cos(yw), math.cos(pt) * math.sin(yw), math.sin(pt)))
        q, _ = _view(loc, aim, p, lens)
        return Vector((q.x - target[0], q.y - target[1])), aim

    for _ in range(40):
        e, aim = err(yaw, pit)
        if max(abs(e.x), abs(e.y)) < 1e-7:
            break
        h = 1e-6
        ey, _ = err(yaw + h, pit)
        ep, _ = err(yaw, pit + h)
        j = ((ey - e) / h, (ep - e) / h)
        det = j[0].x * j[1].y - j[1].x * j[0].y
        yaw -= (e.x * j[1].y - j[1].x * e.y) / det
        pit -= (j[0].x * e.y - e.x * j[0].y) / det
    return aim


LOW_LENS = 60.0


def _string_low(back=0.28, off=0.13, height=0.055, at=(0.74, 0.62)):
    """5.5 cm above the paper, `back` behind the Utah pin along the thread's line and `off` to its south (the lens's
    side), so the camera looks about 25 degrees across the thread rather than down it: the Utah head lands at `at`
    in the frame (lower right), the thread crosses the frame diagonally up to the left, and the Oregon pin sits
    near (0.27, 0.37) against the dark wood beyond the paper's far edge (solved by projection, _aim_at)."""
    ax = st.pin_axes()
    bu, au = ax["utah"]
    bo, _ = ax["oregon"]
    g = bo - bu
    g.z = 0.0
    g.normalize()
    side = Vector((-g.y, g.x, 0.0))            # south of the thread, the lens's side
    head = st.shaft_at(bu, au, st.HEAD_H)
    loc = head - g * back + side * off
    loc.z = st.PAPER_TOP + height
    aim = _aim_at(loc, head, at, LOW_LENS)
    return tuple(round(c, 5) for c in loc), tuple(round(c, 5) for c in aim)


_LOW = _string_low()
_LOWCAM = dict(loc=_LOW[0], aim=_LOW[1], lens=LOW_LENS, focus="fx_string_low", fstop=6.3, exposure=-1.4)
CAMERAS = {
    "string_low": dict(**_LOWCAM, beat="03-12, 03-15, 08-10 (cold); 08-13, 09-12, 09-13, 12-09 (amber)"),
    # the same camera with the dial pinned, so both variants render in one call with one seed
    "string_low_cold": dict(**_LOWCAM, beat="03-12 HERO, 03-15, 08-10", lamp="string_low", string="cold"),
    "string_low_amber": dict(**_LOWCAM, beat="08-13 HERO, 09-12, 09-13, 12-09", lamp="string_low", string="amber"),
    "sheet": dict(loc=(-0.04, -1.0, st.TOP + 2.7), aim=(-0.042, -0.012, st.TOP), lens=62, focus="fx_sheet", fstop=8.0,
                  exposure=-2.0, beat="the whole sheet for the map graphic (corners returned)"),
}

LAST = {}


# ---------------------------------------------------------------- render hook

def which_camera():
    cam = bpy.context.scene.camera
    if cam is None:
        return None
    if cam.get("stage_camera") in CAMERAS:
        return cam["stage_camera"]
    for n, c in CAMERAS.items():
        if (cam.location - Vector(c["loc"])).length < 1e-4:
            return n
    return None


def _settings():
    sc = bpy.context.scene
    sc.cycles.sample_clamp_indirect = 6.0
    sc.cycles.blur_glossy = 0.5
    sc.cycles.max_bounces = 8
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    if sc.camera is not None:
        sc.camera.data.clip_start = 0.01


def _matte(orig, path, samples, res, **kw):
    """The amber alone on black: only the thread's glow and its line light; every other light, the haze and the
    window's night off (the geometry stays, so the pins and the paper occlude and receive as in the frame)."""
    off = [st.OBJ[k] for k in ("lamp_spot", "lamp_glow", "bounce", "rim", "room_glow", "window_light", "haze", "night", "lamp_bulb")]
    was = [o.hide_render for o in off]
    try:
        for o in off:
            o.hide_render = True
        orig(path, max(16, samples // 2), res, **kw)
    finally:
        for o, h in zip(off, was):
            o.hide_render = h


def string_state(name):
    """The dial for a camera: pinned by the camera (string_low_cold / string_low_amber), else STRING."""
    return CAMERAS.get(name, {}).get("string", STRING)


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(path, samples=64, res=(1920, 1080), **kw):
        name = which_camera()
        mark = CAMERAS.get(name, {}).get("lamp", name if name in st.LAMP_MARKS else "sheet")
        if st.OBJ.get("lamp_mark") != mark:
            st.lamp(mark)
        state = string_state(name)
        if st.OBJ.get("string_state") != state:
            st.set_string(state)
        _settings()
        LAST.clear()
        stem = os.path.splitext(os.path.basename(path))[0]
        final = stem in ("final", "color") or stem.startswith(("final_", "color_")) or os.environ.get("MAPTABLE_EXTRAS") == "1"
        # the amber matte belongs to the old cold grade; in full colour the string's own orange comes through the grade
        matte = state == "amber" and not stem.startswith("color")
        print(f"MAPTABLE camera {name}: lamp mark {mark}, STRING={state}, final extras {final}", flush=True)
        if final:
            try:
                sk.render_object_mask(orig, path, st.OBJ["page_map"], samples, res, **kw)
                LAST["mask_path"] = os.path.splitext(path)[0] + ".mask.png"
                LAST["mask"] = os.path.basename(LAST["mask_path"])
            except Exception as exc:                                     # the frame matters more than the mask
                print(f"MAPTABLE warning: page_map mask failed ({exc!r})", flush=True)
                if not os.path.exists(path):
                    orig(path, samples, res, **kw)
            if matte:
                mp = os.path.join(os.path.dirname(path), f"{stem}_matte.png")
                _matte(orig, mp, samples, res, **kw)
                try:
                    peak, ref = amb.recolour_matte(mp)
                    LAST.update(matte=os.path.basename(mp), matte_path=mp, graded_path=path.replace(".png", "_graded.png"),
                                matte_peak=peak, matte_ref=ref)
                except Exception as exc:
                    print(f"MAPTABLE warning: matte recolour failed ({exc!r})", flush=True)
                    LAST["matte"] = os.path.basename(mp)
        else:
            orig(path, samples, res, **kw)
    render._orig = orig
    sk.render = render


# ---------------------------------------------------------------- corners for the graphics

def fit_mask(path, size):
    """shoot.py --deliver enlarges the picture after the render: bring the mask written beside it to the same size with
    the same filter (Lanczos, unsharpened), so that the two still lie on each other."""
    tmp = path + ".tmp.png"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf",
                    f"scale={size[0]}:{size[1]}:flags=lanczos,format=gray", tmp], check=True)
    os.replace(tmp, path)


def _px(scene, p, res):
    q = world_to_camera_view(scene, scene.camera, Vector(p))
    inside = q.z > 0 and 0 <= q.x <= 1 and 0 <= q.y <= 1
    return [round(q.x * res[0], 3), round((1 - q.y) * res[1], 3)], round(q.z, 6), inside


def _homography(scene, res):
    """3x3 H mapping sheet coordinates (u from the left edge, v from the top edge, 0..1, on the plane where the
    paper lies flat) to top-left-origin pixels: [px, py, w] = H @ [u, v, 1]. Exact for a pinhole camera fitted to
    the sensor width, which is how setkit.camera sets every camera."""
    dg = bpy.context.evaluated_depsgraph_get()
    cam = scene.camera.evaluated_get(dg)
    inv = cam.matrix_world.inverted()
    r = inv.to_3x3()
    o = st.sheet_to_world(-st.SHEET_W / 2, st.SHEET_H / 2)
    ex = st.sheet_to_world(st.SHEET_W / 2, st.SHEET_H / 2) - o
    ey = st.sheet_to_world(-st.SHEET_W / 2, -st.SHEET_H / 2) - o
    A, B, C = inv @ o, r @ ex, r @ ey
    W, H = res
    k = cam.data.lens / cam.data.sensor_width
    a = W / H
    rows = [[W * k * v.x - 0.5 * W * v.z for v in (B, C, A)],
            [-H * k * a * v.y - 0.5 * H * v.z for v in (B, C, A)],
            [-v.z for v in (B, C, A)]]
    n = rows[2][2]
    return [[round(x / n, 9) for x in row] for row in rows]


def frame_metadata(name, scene, resolution):
    if name not in CAMERAS:
        return None
    meta = sk.plate_optics(name, scene, resolution)
    hw, hh = st.SHEET_W / 2, st.SHEET_H / 2
    corners, depth, inside, lifted = {}, {}, {}, {}
    for label, lx, ly in (("top_left", -hw, hh), ("top_right", hw, hh), ("bottom_right", hw, -hh),
                          ("bottom_left", -hw, -hh)):
        corners[label], depth[label], inside[label] = _px(scene, st.sheet_to_world(lx, ly), resolution)
        lifted[label] = round(st.paper_lift(lx, ly), 5)
    pins = {}
    ax = st.pin_axes()
    for k, uv in st.PINS.items():
        base, axis = ax[k]
        p_paper, _, in_p = _px(scene, base, resolution)
        p_head, _, in_h = _px(scene, st.shaft_at(base, axis, st.HEAD_H), resolution)
        pins[k] = {"sheet_uv": list(uv), "paper_px": p_paper, "head_px": p_head, "in_frame": in_p and in_h}
    a, b = st.OBJ["span"]
    span = {"utah_end_px": _px(scene, a, resolution)[0], "oregon_end_px": _px(scene, b, resolution)[0],
            "height_above_paper_m": st.STRING_H}
    H = _homography(scene, resolution)
    # check the homography against Blender's own projection at the Utah pin's foot
    u, v = st.PINS["utah"]
    w = [sum(H[i][j] * x for j, x in enumerate((u, v, 1.0))) for i in range(3)]
    err = math.hypot(w[0] / w[2] - pins["utah"]["paper_px"][0], w[1] / w[2] - pins["utah"]["paper_px"][1])
    out = {**meta, "screen": "page_map", "string_state": string_state(name),
           "corners": corners, "depth_m": depth, "in_frame": inside,
           "corner_lift_m": lifted,
           "sheet_size_m": [st.SHEET_W, st.SHEET_H],
           "homography_sheet_uv_to_px": H, "homography_check_px": round(err, 4),
           "pins": pins, "span": span,
           "notes": ("Corners are the sheet's plane where it lies flat (top-left = the map's north-west). The paper "
                     "stands off that plane by up to 3.5 mm along its folds and 9 mm at the curled north-west corner "
                     "(corner_lift_m); composite before the grade, multiplied into the paper's shading.")}
    if LAST.get("mask"):
        fit_mask(LAST["mask_path"], resolution)
        out["mask"] = LAST["mask"]
    if LAST.get("matte"):
        out["amber_matte"] = LAST["matte"]
        out["amber_matte_note"] = ("the amber alone on black, recoloured to the film's amber (255, 160, 40) x its "
                                   "intensity: composite after the grade (map_table_amber.composite)")
        out["amber_matte_peak_rgb"] = LAST.get("matte_peak")
        # shoot.py has written the graded frame by now: lay the amber over it, as the edit would after the grade
        gp = LAST.get("graded_path")
        if gp and os.path.exists(gp) and LAST.get("matte_path"):
            try:
                out["amber_composited_into_graded"] = True
                out["amber_core_graded_rgb"] = amb.composite(gp, LAST["matte_path"])
            except Exception as exc:
                out["amber_composited_into_graded"] = False
                print(f"MAPTABLE warning: amber composite failed ({exc!r})", flush=True)
    out["composite_before_grade"] = True
    return out


# ---------------------------------------------------------------- build

def _empty(name, loc):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    return e


def build(cast=True):
    """No people in this stage: `cast` is ignored."""
    st.build(STRING)
    # focus: on the span 1.2 cm out from the Utah shaft, so the Utah head and its knot are crisp at f/6.3 and the
    # thread softens evenly toward Oregon (a third of the way along, as asked, would leave the Utah head soft)
    a, b = st.OBJ["span"]
    _empty("fx_string_low", tuple(a + (b - a).normalized() * 0.012))
    _empty("fx_sheet", tuple(st.sheet_to_world(0.0, 0.0)))
    install_hook()
    print(f"MAPTABLE built: STRING={STRING}; string_low at {CAMERAS['string_low']['loc']} -> "
          f"{CAMERAS['string_low']['aim']}", flush=True)
