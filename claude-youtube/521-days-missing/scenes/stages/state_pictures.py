"""One render, several pictures that match to the pixel: shared by night_seat.py and patrol_dusk.py.

Every light of the set sits in a light group (light_layers.py); the set is rendered once and each picture is the same render with
other gains. The camera's own picture goes to the path shoot.py asked for; the pictures beside it (`<path>_<state>.png`) get
the same enlargement and the same grade here, because shoot.py only finishes its own path.

    shoot(out, samples, res, exposure, world, states, main, keep=, clip=)

`states` = {suffix: {group: gain or (r, g, b)}}, `main` = the gains of the camera's own picture, `world(world)` fills the sky.
Dials: LAYERS_DIR keeps the light layers of a render (light_layers.py); ONLY=main,red renders only those pictures.
"""
import os
import subprocess
import sys

import bpy

import light_layers as LL


def _options():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def finish(path):
    """What shoot.py does with a camera's own picture (--deliver, then the grade), for a picture beside it."""
    a = _options()
    if "--deliver" in a:
        w, h = a[a.index("--deliver") + 1].split("x")
        big = path.replace(".png", ".big.png")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf",
                        f"scale={w}:{h}:flags=lanczos,unsharp=5:5:0.35:5:5:0", big], check=True)
        os.replace(big, path)
    grade = getattr(sys.modules.get("__main__"), "GRADE", None)
    if grade and "--nograde" not in a:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", grade, path.replace(".png", "_graded.png")], check=True)


def cycles(sc, samples, res, clamp=4.0, transparent=16):
    """Even sampling: an adaptive threshold would look at the sum of all the lamps, and starve the one that a picture needs."""
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = False                       # each layer is denoised by itself afterwards
    sc.cycles.use_light_tree = True
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 4
    sc.cycles.volume_bounces = 0
    sc.cycles.transparent_max_bounces = transparent
    sc.cycles.sample_clamp_indirect = clamp
    sc.cycles.blur_glossy = 0.6
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.render.image_settings.file_format = "PNG"


def shoot(out, samples, res, exposure, world, states, main, keep=None, sky_group="sky", clip=(0.02, 40000.0), **develop):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    world(w)
    LL.group(sky_group)
    w.lightgroup = sky_group
    sc.world = w
    sc.camera.data.clip_start, sc.camera.data.clip_end = clip

    def once(path):
        cycles(sc, samples, res)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)

    layers = LL.render_layers(once, keep=keep)
    mix(out, layers, exposure, states, main, **develop)


def mix(out, layers, exposure, states, main, **develop):
    only = [s for s in os.environ.get("ONLY", "").split(",") if s]
    if not only or "main" in only:
        LL.develop(layers, main, exposure, out, **develop)
    for suffix, gains in states.items():
        if only and suffix not in only:
            continue
        path = out.replace(".png", f"_{suffix}.png")
        own = dict(develop, signal=gains["signal"]) if "signal" in gains else develop          # a state may lay another signal, or none
        LL.develop(layers, {k: v for k, v in gains.items() if k != "signal"}, exposure, path, **own)
        finish(path)
