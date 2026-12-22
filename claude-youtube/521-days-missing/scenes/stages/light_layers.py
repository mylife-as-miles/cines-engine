"""Light layers: render a set once with every light in its own light group, then mix the lights and lay the signal's
amber afterwards. Shared by relay_void.py and girl_room.py.

Why. The film's grade cuts saturation to 55 % and AgX already bleaches a bright amber, so an amber emitter rendered in
the ordinary way ends up beige whatever its colour. Here the amber lights are one or more Cycles light groups of their
own: everything else goes through AgX as usual, and the amber groups are laid over it in display space, in a hue deep
enough that the graded frame still reads amber (see AMBER_RAMP). Light being additive, a paired state (phone on / off,
pool lit / dark) is the same render with other gains, so pairs register to the pixel and cost one render.

    layers = render_layers(spp, res)            # {group: float32 (h, w, 3), scene linear, each group denoised}
    develop(layers, gains, exposure, path, signal={"phone": 1.0}, glow=...)

    group(name, *objects)                       # put lights / emitters in a light group (created on demand)

Every light must be in a group: what is in none is not in the picture (render_layers prints the sum check).
Dial: LAYERS_DIR=<dir> keeps the layers of each render as <stage>_<camera>.npz there, and `redevelop` in a scratch script
can mix them again with no render. Without it nothing but the PNG is written.
"""
import glob
import hashlib
import os
import shutil
import subprocess
import tempfile
import time

import bpy  # noqa: F401
import numpy as np

# display-space orange by intensity (0..1): dim spill is a deep ember, a lit display the signal's saturated orange (linear 1.0, 0.30,
# 0.03), its hottest core a little paler. Chosen by running colours through the film's grade (22 Dec, the colour grade: saturation
# over one, so the ramp keeps some blue where it kept none before): graded, 0.62 is about (226, 84, 5) and 0.93 (255, 137, 16)
AMBER_RAMP = ((0.0, (0.0, 0.0, 0.0)), (0.12, (0.130, 0.046, 0.010)), (0.35, (0.420, 0.168, 0.030)), (0.62, (0.780, 0.355, 0.065)),
              (0.82, (0.970, 0.465, 0.095)), (0.93, (1.0, 0.535, 0.140)), (1.0, (1.0, 0.640, 0.240)))


PLATES = {}


def group(name, *objs):
    """Put objects (lights, emitting meshes) in the light group `name`."""
    vl = bpy.context.view_layer
    if name not in vl.lightgroups:
        vl.lightgroups.add(name=name)
    for o in objs:
        o.lightgroup = name


def groups():
    return [g.name for g in bpy.context.view_layer.lightgroups]


def _exr_to_array(path, res):
    img = bpy.data.images.load(path)
    try:
        img.colorspace_settings.name = "Non-Color"
        w, h = img.size
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
    finally:
        bpy.data.images.remove(img)
    if (w, h) != tuple(res):
        raise RuntimeError(f"layer {path} is {w}x{h}, not {res}")
    return px.reshape(h, w, 4)[::-1, :, :3].copy()


def render_layers(render, *args, denoise=True, keep=None, **kw):
    """Render through `render(path, *args, **kw)` (a setkit-like render) and return every light group as an array. Each
    group is denoised on its own with the shared albedo and normal passes."""
    sc = bpy.context.scene
    vl = bpy.context.view_layer
    names = groups()
    sc.render.engine = "CYCLES"
    vl.cycles.denoising_store_passes = True
    tmp = tempfile.mkdtemp(prefix="layers_", dir=os.environ.get("LAYERS_TMP") or None)
    tree = bpy.data.node_groups.new("light layers", "CompositorNodeTree")
    previous = sc.compositing_node_group
    try:
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = tree.nodes.new("CompositorNodeRLayers")
        rl.scene = sc
        out = tree.nodes.new("NodeGroupOutput")
        tree.links.new(rl.outputs["Image"], out.inputs["Image"])
        wr = tree.nodes.new("CompositorNodeOutputFile")
        wr.format.media_type = "IMAGE"
        wr.format.file_format = "OPEN_EXR"
        wr.format.color_mode = "RGB"
        wr.format.color_depth = "16"
        wr.format.exr_codec = "ZIP"
        wr.file_output_items.clear()
        wr.directory, wr.file_name = tmp, "g_"
        sockets = {s.name: s for s in rl.outputs}
        missing = [n for n in names if f"Combined_{n}" not in sockets]
        if missing:
            raise RuntimeError(f"no pass for light groups {missing}; passes: {sorted(sockets)}")
        for n in names:
            src = sockets[f"Combined_{n}"]
            if denoise:
                dn = tree.nodes.new("CompositorNodeDenoise")
                for k, v in (("HDR", True), ("Prefilter", "Accurate"), ("Quality", "High")):
                    if k in dn.inputs:
                        dn.inputs[k].default_value = v
                tree.links.new(src, dn.inputs["Image"])
                tree.links.new(sockets["Denoising Albedo"], dn.inputs["Albedo"])
                tree.links.new(sockets["Denoising Normal"], dn.inputs["Normal"])
                src = dn.outputs[0]
            item = wr.file_output_items.new("RGBA", n)
            tree.links.new(src, wr.inputs[item.name])
        sc.compositing_node_group = tree
        sc.render.use_compositing = True
        plate = os.path.join(tmp, "plate.png")
        t0 = time.time()
        # the main image is not used: its own denoise pass would only cost time
        render(plate, *args, **kw)
        res = (sc.render.resolution_x, sc.render.resolution_y)
        files = [os.path.join(d, f) for d, _, fs in os.walk(tmp) for f in fs if f.endswith(".exr")]
        layers = {}
        for n in names:
            hit = [f for f in files if n in os.path.basename(f)
                   and not any(m != n and n in m and m in os.path.basename(f) for m in names)]
            if len(hit) != 1:
                raise RuntimeError(f"layer {n}: files {hit} of {files}")
            layers[n] = np.nan_to_num(np.maximum(_exr_to_array(hit[0], res), 0.0))
        print(f"LAYERS {len(layers)} groups at {res[0]}x{res[1]} in {time.time() - t0:.0f} s: "
              + ", ".join(f"{n} {a.mean():.4f}" for n, a in layers.items()), flush=True)
    finally:
        sc.compositing_node_group = previous
        bpy.data.node_groups.remove(tree)
        shutil.rmtree(tmp, ignore_errors=True)
    where = os.environ.get("LAYERS_DIR")
    if where and keep:
        os.makedirs(where, exist_ok=True)
        np.savez(os.path.join(where, keep + ".npz"), **{n: a.astype(np.float16) for n, a in layers.items()})
    return layers


def plate(stem, sources, render, *what):
    """The layers of one view that several states share: from this process, from LAYERS_DIR if the same files with the same numbers
    (`what`) were rendered before (each state runs as a process of its own), or from `render()` now, kept for the next state."""
    h = hashlib.sha1(repr(what).encode())
    for f in sources:
        with open(f, "rb") as s:
            h.update(s.read())
    mark = f"{stem}_{h.hexdigest()[:10]}"
    if mark in PLATES:
        return PLATES[mark]
    PLATES.clear()
    where = os.environ.get("LAYERS_DIR")
    path = os.path.join(where, mark + ".npz") if where else None
    if path and os.path.exists(path):
        print(f"LAYERS of {mark}: kept, no render", flush=True)
        with np.load(path) as z:
            PLATES[mark] = {n: z[n].astype(np.float32) for n in z.files}
        return PLATES[mark]
    layers = {n: np.minimum(a, 6.0e4).astype(np.float16) for n, a in render().items()}
    if path:
        os.makedirs(where, exist_ok=True)
        for old in glob.glob(os.path.join(where, stem + "_??????????.npz")):               # of an earlier build: of no use now
            os.remove(old)
        with open(path + ".part", "wb") as f:
            np.savez_compressed(f, **layers)
        os.replace(path + ".part", path)
    PLATES[mark] = {n: a.astype(np.float32) for n, a in layers.items()}
    return PLATES[mark]


# ---------------------------------------------------------------- developing

def blur(a, sigma):
    """Gaussian blur of a (h, w) or (h, w, c) array by FFT, edges reflected."""
    if sigma <= 0:
        return a
    if a.ndim == 3:
        return np.stack([blur(a[..., i], sigma) for i in range(a.shape[2])], axis=2)
    pad = int(min(3 * sigma, min(a.shape) - 1)) + 1
    b = np.pad(a, pad, mode="reflect").astype(np.float32)
    fy = np.fft.fftfreq(b.shape[0])[:, None]
    fx = np.fft.rfftfreq(b.shape[1])[None, :]
    k = np.exp(-2 * (np.pi * sigma) ** 2 * (fy ** 2 + fx ** 2))
    out = np.fft.irfft2(np.fft.rfft2(b) * k, s=b.shape)
    return out[pad:-pad, pad:-pad].astype(np.float32)


def bloom(a, terms):
    """`terms` = ((sigma in 1080p pixels, weight), ...): the sum of the blurred copies, sigma scaled to the frame."""
    k = a.shape[0] / 1080.0
    out = np.zeros_like(a)
    for sigma, w in terms:
        out += w * blur(a, sigma * k)
    return out


def view(linear, exposure, look="AgX - Base Contrast"):
    """Scene linear -> display 0..1 through Blender's own AgX (16 bit)."""
    sc = bpy.context.scene
    h, w, _ = linear.shape
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = linear[::-1]
    img = bpy.data.images.new("develop", w, h, alpha=False, float_buffer=True)
    fd, tmp = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    s = sc.render.image_settings
    before = (s.file_format, s.color_depth, s.color_mode, sc.view_settings.exposure)
    try:
        img.pixels.foreach_set(px.ravel())
        img.update()
        sc.view_settings.view_transform = "AgX"
        looks = [lk.identifier for lk in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items]
        sc.view_settings.look = look if look in looks else "None"
        sc.view_settings.exposure = exposure
        s.file_format, s.color_mode, s.color_depth = "PNG", "RGB", "16"
        img.save_render(tmp, scene=sc)
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", tmp, "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"],
                             check=True, capture_output=True).stdout
    finally:
        bpy.data.images.remove(img)
        os.unlink(tmp)
        s.file_format, s.color_mode, s.color_depth = before[0], before[2], before[1]
        sc.view_settings.exposure = before[3]
    return np.frombuffer(raw, np.uint16).reshape(h, w, 3).astype(np.float32) / 65535.0


def amber(intensity):
    """Display-space amber for a 0..1 intensity array."""
    xs = [t for t, _ in AMBER_RAMP]
    return np.stack([np.interp(intensity, xs, [c[i] for _, c in AMBER_RAMP]) for i in range(3)], axis=2).astype(np.float32)


def lay_signal(display, light, tint=(0.10, 0.30, 0.72)):
    """Lay the signal's light over a display-space image: first the cold light under it gives way (blue most), then the
    amber is screened on. `light` is scene linear after exposure and gain."""
    a = 1.0 - np.exp(-np.maximum(light, 0.0))
    col = amber(a)
    under = display * (1.0 - a[..., None] * np.array(tint, np.float32))
    return 1.0 - (1.0 - under) * (1.0 - col)


def write_png(path, display, seed=7):
    """8-bit PNG with half a level of dither, so the dark gradients do not band."""
    h, w, _ = display.shape
    rng = np.random.default_rng(seed)
    d = display * 255.0 + (rng.random((h, w, 1), np.float32) - 0.5)
    data = np.clip(np.round(d), 0, 255).astype(np.uint8).tobytes()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i",
                    "-", path], input=data, check=True)


def dark_glass(layers, matte, amount):
    """A copy of the layers in which the cold light is taken down by `amount` inside a lit panel's outline (`matte`: the name
    of its own layer): haze in front of a black display lifts it to grey, and an unlit phone then reads as a plain slab."""
    m = np.clip(layers[matte].max(axis=2, keepdims=True) / 0.2, 0.0, 1.0)
    return {k: (v if k in (matte, "spill") else v * (1.0 - amount * m)) for k, v in layers.items()}


def develop(layers, gains, exposure, path, signal=None, cold_bloom=((14, 0.05), (60, 0.04)),
            glow=((5, 0.30), (18, 0.16), (60, 0.10), (170, 0.06)), tint=(0.10, 0.30, 0.72), world=None):
    """Mix the layers (`gains`: group -> factor or (r, g, b); a group not named is off), view them through AgX, lay the
    `signal` groups (group -> gain) over them as amber with their glow, and write the raw PNG."""
    first = next(iter(layers.values()))
    lin = np.zeros_like(first, dtype=np.float32)
    for n, g in gains.items():
        if n in layers and np.any(np.asarray(g)):
            lin += layers[n].astype(np.float32) * np.asarray(g, np.float32)
    if world is not None:
        lin += np.asarray(world, np.float32)
    if cold_bloom:
        lin = lin + bloom(lin, cold_bloom) - lin * sum(w for _, w in cold_bloom)
    d = view(lin, exposure)
    if signal:
        s = np.zeros(first.shape[:2], np.float32)
        for n, g in signal.items():
            if g:
                s += layers[n][..., 0].astype(np.float32) * g
        s *= 2.0 ** exposure
        # the glow is of the light as the eye takes it (a core clipped at 3), so a hot emitter does not flood the frame
        s = s + bloom(np.minimum(s, 3.0), glow)
        d = lay_signal(d, s, tint)
    write_png(path, d)
    lum = (np.clip(d, 0, 1) * 255.0) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    print(f"LAYERS developed {os.path.basename(path)}: raw luma mean {lum.mean():.1f}, p90 {np.percentile(lum, 90):.0f}, "
          f"p99 {np.percentile(lum, 99):.0f}", flush=True)
    return d
