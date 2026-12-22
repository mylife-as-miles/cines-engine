"""Stage: a mother's night table (v2-02-04 and 02-05, one take): "She remembered the time, too. Nine forty-four. Eight minutes later,
she said, her daughter's phone shut off. At ten thirty-seven, she said, data was used on that line."

Seen from the bed, close and low, as by someone who cannot sleep: an old clock radio with teal figures, a phone lying face down on
scarred wood, a used glass standing on a closed book, folded reading glasses, the foot of a weak lamp; behind them a dark red wall
and a window with the night in it, very soft. Nobody, and nothing arranged. The clock's figures are the only ones; no brand, no
title, no letter. The signal's orange is only the light that leaks out from under the phone: the text arrives, the screen is
never seen.

One camera and one render for every state (light_layers.py): the lamp, the window, the figures and the signal are light layers, so
the pictures match to the pixel and the edit can melt one into another while it pushes in (12 % of room on every side):
  clock_944          the lamp on, 9:44
  clock_944_signal   the same, the orange under the phone
  clock_952_signal   the lamp on, 9:52, the orange still there
  clock_952          the lamp on, 9:52, the orange gone
  clock_1037         the lamp off: only the figures 10:37 and the window's blue

    python3 tools/room_queue.py add --env LAYERS_DIR=<layers> 2 night_table clock_944,clock_944_signal,clock_952_signal,clock_952,clock_1037
        out/stages/night_table/color.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080

The set is in night_table_set.py. With LAYERS_DIR the first state renders and the others are mixed from its layers. A change in MIX
or the ramps costs no render. The three times share most of their bars, so every bar lies in one layer named after the times it is
lit at, and a time is the sum of its layers.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import light_layers as ll  # noqa: E402
import night_table_set as st  # noqa: E402

EXPOSURE = -1.5
_view = dict(loc=(-0.004, -0.604, 0.140), aim=(0.006, 0.0, 0.0555), lens=50, focus="fx_clock", fstop=2.8)
CAMERAS = {
    "clock_944": dict(_view, time="944", lamp=True, signal=False),
    "clock_944_signal": dict(_view, time="944", lamp=True, signal=True),
    "clock_952_signal": dict(_view, time="952", lamp=True, signal=True),
    "clock_952": dict(_view, time="952", lamp=True, signal=False),
    "clock_1037": dict(_view, time="1037", lamp=False, signal=False),
}


def g(colour, gain):
    return tuple(c * gain for c in colour)


# light layer -> gain. A weak lamp in pale gold; the night in blue; the figures' own teal on what stands before them
GOLD, NIGHT, TEAL = (1.25, 0.90, 0.52), (0.14, 0.42, 1.25), (0.04, 0.80, 0.80)
MIX = {
    True: dict(lamp=g(GOLD, 1.0), wall=g(GOLD, 1.0), shade=g((1.2, 0.80, 0.42), 1.0), window=g(NIGHT, 1.0), sky=g(NIGHT, 0.30), room=g(NIGHT, 0.4), digits=g(TEAL, 1.0)),
    False: dict(window=g(NIGHT, 2.4), sky=g(NIGHT, 0.55), room=g(NIGHT, 1.4), digits=g(TEAL, 1.7)),
}
FIGURES = {True: 2.3, False: 2.5}                # the lit bars, by the lamp
SIGNAL = dict(signal=1.0, leak=3.0)
# the figures and the signal are laid over the picture in display space: AgX would wash both to white (strength -> colour)
TEAL_RAMP = ((0.0, (0.0, 0.0, 0.0)), (0.12, (0.006, 0.075, 0.082)), (0.35, (0.022, 0.235, 0.245)), (0.62, (0.060, 0.490, 0.490)),
             (0.82, (0.140, 0.720, 0.700)), (0.93, (0.270, 0.850, 0.815)), (1.0, (0.47, 0.940, 0.900)))
TEAL_UNDER = (0.90, 0.35, 0.35)
SIGNAL_RAMP = ((0.0, (0.0, 0.0, 0.0)), (0.12, (0.135, 0.044, 0.009)), (0.35, (0.430, 0.158, 0.026)), (0.62, (0.790, 0.325, 0.052)),
               (0.82, (0.980, 0.425, 0.075)), (0.93, (1.0, 0.480, 0.100)), (1.0, (1.0, 0.545, 0.145)))
SIGNAL_UNDER = (0.20, 0.62, 0.86)
BLOOM = ((3, 0.30), (11, 0.15), (38, 0.085), (120, 0.045))        # the glow a light keeps round itself in a dark room (px at 1080)
SOURCES = [os.path.join(HERE, f) for f in ("night_table_set.py", "girl_room_quilt.py", "girl_room_mats.py", "girl_room_set.py", "light_layers.py")]


# ---------------------------------------------------------------- the picture from its layers
def lay(display, light, ramp, under):
    """Light of one colour over a display-space picture: what lies there gives way by `under`, the ramp's colour for the light's
    strength is screened on."""
    a = 1.0 - np.exp(-np.maximum(light, 0.0))
    xs = [t for t, _ in ramp]
    col = np.stack([np.interp(a, xs, [c[i] for _, c in ramp]) for i in range(3)], axis=2).astype(np.float32)
    return 1.0 - (1.0 - display * (1.0 - a[..., None] * np.array(under, np.float32))) * (1.0 - col)


def develop(layers, cfg, path, exposure=EXPOSURE):
    """Write the raw PNG of one state."""
    lin = sum(layers[n] * np.asarray(k, np.float32) for n, k in MIX[cfg["lamp"]].items() if n in layers)
    cold = ((9, 0.08), (40, 0.06), (150, 0.045))
    lin = lin + ll.bloom(lin, cold) - lin * sum(w for _, w in cold)
    d = ll.view(lin, exposure)

    def strength(gains):
        s = sum(layers[n].mean(axis=2) * k for n, k in gains.items()) * 2.0 ** exposure
        return s + ll.bloom(np.minimum(s, 3.0), BLOOM)
    if cfg["signal"]:
        d = lay(d, strength(SIGNAL), SIGNAL_RAMP, SIGNAL_UNDER)
    d = lay(d, strength({n: FIGURES[cfg["lamp"]] for n in st.groups_of(cfg["time"])}), TEAL_RAMP, TEAL_UNDER)
    ll.write_png(path, d)
    lum = (np.clip(d, 0, 1) * 255.0) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    print(f"NIGHTTABLE developed {os.path.basename(path)}: raw luma mean {lum.mean():.1f}, p90 {np.percentile(lum, 90):.0f}, p99 {np.percentile(lum, 99):.0f}", flush=True)
    return d


# ---------------------------------------------------------------- the render
def which_camera():
    return bpy.context.scene.camera.get("stage_camera") or "clock_944"


def _render(out, samples=64, res=(1920, 1080), exposure=EXPOSURE, world=0.0, noise_threshold=0.03):
    """setkit.render with this stage's sampling; the layers are denoised one by one by light_layers."""
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new("world")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = world
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device, cy.samples, cy.seed = "CPU", samples, 11
    cy.use_adaptive_sampling, cy.adaptive_threshold, cy.use_denoising = True, noise_threshold, False
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 10, 3, 4
    cy.transmission_bounces, cy.transparent_max_bounces, cy.volume_bounces = 10, 12, 0
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.sample_clamp_indirect, cy.blur_glossy = 3.0, 0.4
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform, sc.view_settings.exposure = "AgX", exposure
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = out
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {res[0]}x{res[1]} {samples} samples: {time.time() - t0:.1f} s", flush=True)


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(out, samples=64, res=(1920, 1080), exposure=EXPOSURE, noise_threshold=None, **kw):
        noise = (0.015 if res[0] >= 1280 else 0.03) if noise_threshold is None else noise_threshold
        bpy.context.scene.camera.data.clip_start = 0.02
        layers = ll.plate(f"night_table_{res[0]}", SOURCES, lambda: ll.render_layers(_render, samples, res, exposure=exposure, noise_threshold=noise),
                          samples, tuple(res), noise, sorted(_view.items()))
        develop(layers, CAMERAS[which_camera()], out, exposure)
    render._orig = orig
    sk.render = render


def build(cast=True):
    t0 = time.time()
    layers = st.build()
    vl = bpy.context.view_layer
    for k in list(vl.lightgroups):
        vl.lightgroups.remove(k)
    for n, obs in layers.items():
        ll.group(n, *obs)
    vl.update()
    e = bpy.data.objects.new("fx_clock", None)
    bpy.context.scene.collection.objects.link(e)
    e.location = bpy.data.objects["clock"].matrix_world @ Vector((0.0, 0.0095, st.CLOCK["h"] * 0.5))       # the middle of the figures' pane
    install_hook()
    print(f"NIGHTTABLE build {time.time() - t0:.1f} s, layers {ll.groups()}, nobody in it ({cast})", flush=True)


def _box(name, scene, res):
    """The box round an object in the frame (px)."""
    o = bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    p = [world_to_camera_view(scene, scene.camera, o.matrix_world @ Vector(c)) for c in o.bound_box]
    xs, ys = [v.x * res[0] for v in p], [(1 - v.y) * res[1] for v in p]
    return [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)]


def frame_metadata(name, scene, resolution):
    p = world_to_camera_view(scene, scene.camera, bpy.data.objects["fx_clock"].location)
    return {**sk.plate_optics(name, scene, resolution), "hold_px": [round(p.x * resolution[0], 1), round((1 - p.y) * resolution[1], 1)], "hold_m": round(p.z, 4),
            "clock_box_px": _box("clock_body", scene, resolution), "pane_box_px": _box("clock_pane", scene, resolution), "phone_box_px": _box("phone_case", scene, resolution),
            "time": CAMERAS[name]["time"], "use": "push in on hold_px; the five states are one render, so they can be melted into each other"}
