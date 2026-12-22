"""One render, several states. The scene is rendered once with every lamp in its own light group (light_layers.py); each state
of a camera is then the same layers mixed another way, so the states register to the pixel. Used by basement_room and safe_room.

    LAYERS_DIR=<dir>   keeps the layers there (<name>_<width>_<hash>.npz, 16-bit floats). shoot.py builds each camera of a
                       queue entry in a fresh process: with this set, only the first state of a picture is rendered."""
import glob
import hashlib
import os
import time

import bpy  # first
import numpy as np

import light_layers as ll


def mark(here, files):
    """A hash of the code that builds a picture, so that layers are never taken over from an older set."""
    h = hashlib.sha1()
    for f in files:
        h.update(open(os.path.join(here, f), "rb").read())
    return h.hexdigest()[:12]


def groups(table):
    """Put everything that shines in its light group: name -> objects. A group whose objects are all off is left out."""
    vl = bpy.context.view_layer
    for g in list(vl.lightgroups):
        vl.lightgroups.remove(g)
    for o in bpy.data.objects:
        o.lightgroup = ""
    for name, obs in table.items():
        ll.group(name, *obs)
    vl.update()


def _render(out, samples, res, exposure, noise_threshold, bounces):
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new("world")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = "CPU", samples, True, noise_threshold
    cy.use_denoising = False                                              # (the layers are denoised one by one)
    cy.max_bounces, cy.volume_bounces, cy.blur_glossy = bounces, 0, 0.5
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform, sc.view_settings.exposure = "AgX", exposure
    sc.render.image_settings.file_format, sc.render.filepath = "PNG", out
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {res[0]}x{res[1]} {samples} samples: {time.time() - t0:.1f} s", flush=True)


def layers(name, code, samples, res, exposure, noise_threshold=0.03, bounces=6):
    """The light layers of the picture `name` as the scene stands now; `code`: its mark()."""
    where = os.environ.get("LAYERS_DIR")
    kept = where and os.path.join(where, f"{name}_{res[0]}_{hashlib.sha1(repr((code, samples, tuple(res), noise_threshold)).encode()).hexdigest()[:12]}.npz")
    if kept and os.path.exists(kept):
        with np.load(kept) as z:
            out = {n: z[n].astype(np.float32) for n in z.files}
        print(f"LAYERS of {os.path.basename(kept)}: no render", flush=True)
        return out
    out = ll.render_layers(_render, samples, res, exposure, noise_threshold, bounces)
    out = {n: np.minimum(a, 6e4).astype(np.float16).astype(np.float32) for n, a in out.items()}                # as they are kept, so that all states match
    if kept:
        os.makedirs(where, exist_ok=True)
        for old in glob.glob(os.path.join(where, f"{name}_{res[0]}_*.npz")):
            os.remove(old)
        with open(kept + ".part", "wb") as f:
            np.savez(f, **{n: a.astype(np.float16) for n, a in out.items()})
        os.replace(kept + ".part", kept)
    return out


def mix(lay, gains, air=((9, 0.06), (34, 0.06), (110, 0.05))):
    """Scene-linear picture: the layers times their gains (a number or a colour), with the lens's glow in damp air."""
    lin = np.zeros_like(next(iter(lay.values())), np.float32)
    for n, g in gains.items():
        if n in lay and np.any(np.asarray(g)):
            lin += lay[n] * np.asarray(g, np.float32)
    return lin * (1 - sum(w for _, w in air)) + ll.bloom(lin, air)


def report(path, d, what=""):
    lum = (np.clip(d, 0, 1) * 255.0) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    print(f"LAYERS developed {os.path.basename(path)}{what}: raw luma mean {lum.mean():.1f}, p90 {np.percentile(lum, 90):.0f}, p99 {np.percentile(lum, 99):.0f}", flush=True)
