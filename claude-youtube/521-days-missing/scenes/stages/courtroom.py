"""Stage: the courtroom (Ch 10 'What the Court Record Says'; the wide is also cut into Ch 03 and Ch 08). An initial
appearance in US federal court, told by an empty room: a generic federal district courtroom on a weekday, nobody in
it, the overhead lights off but for the cans over the bench and a washer along its wall, a warm late sun (12 degrees up,
20 in the wide) through tall steel-framed windows on the right wall printing their 3 x 4 grid across the well, the defence table, the bench fascia
and the boarding behind the judge's empty chair. Bare trees and a low roofline stand outside against an evening sky.

No people in this stage, ever (`cast` is ignored). No seal, no flag, no emblem field, no name, no number, and no text
but the cast letters of `wide_word`: the bench wall is plain boarding. In colour since 22 Dec 2026
(courtroom_set.py): mahogany, honey oak, cream, burgundy, green leather, brass; gold sun, blue shade. Nothing here wears
the signal's orange.

Rebuilt from the last film's courtroom stage (read-only there): its dock, three-judge bench, facing counsel desks and
blank emblem field are gone; the single judge's bench, witness box, jury box, counsel tables facing the bench, the
lectern and the closed bar gates make it read as a US court; it is re-lit by window light.

Cameras (beat):
  wide   ch10 (10-03, 10-13), ch03 (03-10), ch08 (08-16): the empty courtroom from the public benches, on a diagonal: the
         closed bar, the well with the counsel tables, the bench and its empty chair under a broad plain mahogany wall,
         the witness and jury boxes, a tall window and its bare tree on the right
  wide_word   the same picture (build, lights, seed) with the day and the charge in cast cream letters on that wall
  bench  ch10 (10-05 + legal step, and the fallback for 10-04): the judge's bench and its empty chair, from low in the
         well's left: the cap running away to the right, the chair on the right third, its back inside a pane of sun
         on the boarding (the window's mullion and transom shadows round it), a carafe and the microphone beside it
  table  ch10 (10-11): the empty defence table (microphone, a closed blank folder and a pen, a glass of water) in
         the window grid, the pulled-out chair's back edge at the frame's left with a blue rim, the bench soft beyond

    <bpy python> -I scenes/shoot.py -- courtroom wide,bench,table out/stages/courtroom/final.png --res 1280x720 --spp 64

Set in courtroom_set.py, materials in courtroom_mats.py. A wrapper on setkit.render applies each camera's light trims
(three weak fills, each serving one camera) and haze (two layers: thinner above 3.5 m); a render_pre handler tightens
Cycles' adaptive threshold and gives the wide's final WIDE_FINAL_SPP samples. The seed is fixed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import courtroom_set as st  # noqa: E402
import words  # noqa: E402

EXPOSURE = -1.5
HAZE = 0.0055       # below HAZE_SPLIT: enough for the sun's shafts to show through the room
HAZE_HIGH = 0.0030  # above it (the ceiling zone, where only the cans' cones cross): thinner, so the back wall and the
HAZE_SPLIT = 3.5    # ceiling stay clean of blotchy volume grain
WIDE_FINAL_SPP = 112   # the wide's final takes more samples (its haze and dark back wall mottle at 64)

FOCUS = {
    "fx_well": (-0.6, 1.4, 1.0),
    "fx_chair": (st.JUDGE[0], st.JUDGE[1] - 0.2, 1.45),
    "fx_table": (-1.85, 0.05, st.TABLE_Z + 0.06),
}

CAMERAS = {
    # the empty courtroom from the public benches, left of the aisle: over the last rows and the closed bar to the counsel
    # tables, the bench with its empty chair, the witness and jury boxes, one tall window whole on the right. The upper left
    # half of the frame is the plain mahogany over the bench: room for the words of wide_word (the film's old framing, from
    # the gallery's back corner at 26 mm, had no such surface)
    "wide": dict(loc=(-4.4, -7.4, 1.5), aim=(1.12, 5.0, 2.28), lens=46, focus="fx_well", fstop=8.0, beat="ch10",
                 exposure=-0.65, sun=20.0),
    # the judge's bench and the empty chair, low: from the well's left, below the cap, looking up across the centre
    # section; the tall chair rises over the cap with the sun on it, the plain boarding behind
    "bench": dict(loc=(-3.0, 1.9, 1.1), aim=(-0.76, 5.9, 1.78), lens=45, focus="fx_chair", fstop=4.0, beat="ch10"),
    # the empty defence table and its pulled-out chair, from the aisle just behind the bar, the bench soft beyond
    # (the lectern stands off the line to the judge's chair)
    "table": dict(loc=(-0.1, -3.25, 1.2), aim=(-1.8, 4.6, 1.15), lens=50, focus="fx_table", fstop=1.8, beat="ch10"),
}

# the same picture with the day and the charge in cast letters on that wall; the edit wipes from the one to the other
CAMERAS["wide_word"] = dict(CAMERAS["wide"], words=True)

# per-camera light trims (multipliers on named lights; a downlight's lens dims with its light)
TRIMS = {
    "wide": {"rim_chair": 0.0},
    "bench": {"rim_chair": 0.0, "rim_gallery": 0.0, "left_bounce": 0.0, "gallery_back": 0.0},
    "table": {"rim_gallery": 0.0, "left_bounce": 0.0, "gallery_back": 0.0},
}
TRIMS["wide_word"] = TRIMS["wide"]
HAZE_TRIM = {"bench": 0.7, "table": 0.8}

_STATE = {"base": {}, "words": []}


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


def apply_camera(name):
    sc = bpy.context.scene
    cam = sc.camera
    if cam is not None:
        cam.data.clip_start, cam.data.clip_end = 0.05, 200.0
    sc.cycles.sample_clamp_indirect = 6.0
    sc.cycles.blur_glossy = 0.5
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    for k, v in (("denoising_prefilter", "ACCURATE"), ("denoising_quality", "HIGH")):
        try:
            setattr(sc.cycles, k, v)
        except (AttributeError, TypeError):
            pass
    trims = TRIMS.get(name, {})
    for hn, dens in (("haze", HAZE), ("haze_high", HAZE_HIGH)):
        hz = bpy.data.objects.get(hn)
        if hz is not None and hz.active_material is not None:
            for node in hz.active_material.node_tree.nodes:
                if node.type == "PRINCIPLED_VOLUME":
                    node.inputs["Density"].default_value = dens * HAZE_TRIM.get(name, 1.0)
    _STATE["camera"] = name
    words.show(_STATE["words"], bool(CAMERAS.get(name, {}).get("words")))
    st.aim_sun(CAMERAS.get(name, {}).get("sun"))
    for n, ob in st.LIGHTS.items():
        base = _STATE["base"].setdefault(n, ob.data.energy)
        ob.data.energy = base * trims.get(n, 1.0)
    for n, m in st.LENS.items():                      # a lit downlight's lens follows its light
        for node in m.node_tree.nodes:
            if node.type == "EMISSION":
                key = (m.name, node.name)
                v = _STATE["base"].setdefault(key, node.inputs["Strength"].default_value)
                node.inputs["Strength"].default_value = v * trims.get(n, 1.0)
    print(f"COURT camera {name or '?'}: beat {CAMERAS.get(name, {}).get('beat', '?')}, {len(trims)} trims", flush=True)


def _render_pre(scene, *_):
    """setkit.render sets its own adaptive threshold after the camera hook: tighten it here, at render start, so the
    dark walls get their samples (less denoiser mottle)."""
    if scene.cycles.samples >= 64:                    # a 24-sample frame keeps the threshold it was asked for
        scene.cycles.adaptive_threshold = min(scene.cycles.adaptive_threshold, 0.015)
    if _STATE.get("camera") in ("wide", "wide_word") and scene.render.resolution_x >= 1280 and scene.cycles.samples >= 64:
        scene.cycles.samples = max(scene.cycles.samples, WIDE_FINAL_SPP)
    scene.cycles.sample_clamp_indirect = 8.0
    scene.cycles.volume_bounces = 0
    print(f"COURT render: adaptive threshold {scene.cycles.adaptive_threshold}, clamp indirect "
          f"{scene.cycles.sample_clamp_indirect}, {scene.cycles.samples} spp", flush=True)


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(*args, **kw):
        apply_camera(which_camera())
        return orig(*args, **kw)
    render._orig = orig
    sk.render = render
    hs = bpy.app.handlers.render_pre
    for f in [f for f in hs if getattr(f, "__name__", "") == "_render_pre"]:
        hs.remove(f)
    hs.append(_render_pre)


# ---------------------------------------------------------------- build
def build(cast=True):
    """The set (no people: `cast` is ignored)."""
    st.M.clear()
    st.mt.M.clear()
    st.LIGHTS.clear()
    st.LENS.clear()
    st.CEILING.clear()
    _STATE["base"].clear()
    st.materials()
    st.shell()
    st.back_wall()
    _STATE["words"] = st.words_on_wall()
    st.dais()
    st.bench()
    chair, mic = st.judge_chair_and_mic()
    st.witness_box(chair, mic)
    st.jury_box(chair)
    st.tables(chair, mic)
    st.bar()
    st.gallery()
    st.dressing(chair)
    st.fills()
    st.brass_lamps()
    st.dust()
    for n, p in FOCUS.items():
        e = bpy.data.objects.new(n, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = p
    sk.haze((2 * st.XW - 0.05, st.Y1 - st.Y0 - 0.05, HAZE_SPLIT - 0.03), (0, (st.Y0 + st.Y1) / 2, HAZE_SPLIT / 2), HAZE,
            colour=(0.96, 0.93, 0.90))
    hi = sk.haze((2 * st.XW - 0.05, st.Y1 - st.Y0 - 0.05, st.H - HAZE_SPLIT - 0.05),
                 (0, (st.Y0 + st.Y1) / 2, (HAZE_SPLIT + st.H) / 2), HAZE_HIGH, colour=(0.96, 0.93, 0.90))
    hi.name = "haze_high"
    install_hook()
