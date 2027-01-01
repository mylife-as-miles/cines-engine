"""One render, many lights: how the four places of his world are photographed.

Every lamp (or every step of a moving light) is a light group of its own. A camera is rendered once; each group is denoised by
itself and kept as scene-linear light. A picture is then a sum of groups with a gain each, so a tube can falter, a corridor can
light up tube by tube, a television can change and a beacon can turn with no second render, and every state matches the others
to the pixel (same camera, same noise, same shadows).

In a camera dict, beside what shoot.py knows:
    shift=(x, y)            lens shift in frame widths (upright walls with the horizon off centre)
    gains={group: gain}     this camera's own picture; a gain is a number or an (r, g, b); what is not named is 1
    states={suffix: {...}}  more pictures beside it, <out>_<suffix>.png and _graded.png, each `gains` with these changes
    before=callable         run before the render (a clock's hands, things to hide)
    deep=True               write the clean depth (and who is where) for a test or a plate too, as every final does
    part=(l, r, b, t)       render only this part of the picture (0 .. 1), black around it: a plate for a moving thing
A stage with a sky of its own marks that world with world["own"] = True and gives it a light group; else the world is black.

Written beside a final_*.png: <name>.layers.npz (half floats, one array a group) for mixing later (hospital_bay_relight.py),
<name>_depth.png (1920x1080, 16-bit grey, millimetres from the camera's plane, 65535 = farther than 65 m) and <name>.camera.json
(lens, shift, metres to the plane in focus). Dials: ONLY=main,dip develops only these pictures; LAYERS=1 keeps the layers of a preview too;
REUSE=1 develops again from the kept layers without rendering.

The lamp colours are chosen for this print: GRADE below is the film's full-colour print turned to his world, tube white with a
little green in it, shade that falls to deep teal, never gold.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

import bpy
import numpy as np

GRADE = ("curves=r='0/0.006 0.25/0.218 0.5/0.490 0.78/0.800 1/0.972':g='0/0.017 0.25/0.252 0.5/0.520 0.78/0.816 1/0.990':"
         "b='0/0.030 0.25/0.262 0.5/0.500 0.78/0.776 1/0.950',"
         "eq=saturation=1.12,format=rgb24,vignette=angle=PI/6,noise=alls=4:allf=u")
TMP = os.environ.get("LAYERS_TMP", "/tmp/claude-0/s/649034347245/scratchpad/hisworld")
BLOOM = ((3.0, 0.05), (11.0, 0.035), (42.0, 0.030), (150.0, 0.018))             # (sigma in 1080p pixels, share): light scattered in a real lens


# ---------------------------------------------------------------- groups
def group(name, *objs):
    vl = bpy.context.view_layer
    if name not in vl.lightgroups:
        vl.lightgroups.add(name=name)
    for o in objs:
        o.lightgroup = name


def groups():
    return [g.name for g in bpy.context.view_layer.lightgroups]


# ---------------------------------------------------------------- the render
def cycles(sc, samples, res, clamp=6.0, transparent=16, noise=None):
    """noise: stop early where the picture is clean, but never before two thirds of the samples: the threshold looks at the sum of the
    lamps, and a weak one that a picture needs must not starve. None: even sampling."""
    c = sc.cycles
    sc.render.engine = "CYCLES"
    c.device, c.samples = "CPU", samples
    c.use_denoising = False
    c.use_adaptive_sampling = bool(noise)
    if noise:
        c.adaptive_threshold, c.adaptive_min_samples = float(noise), max(8, 2 * samples // 3)
    c.use_light_tree = True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 7, 4, 3, 5
    c.volume_bounces, c.transparent_max_bounces = 0, transparent
    c.sample_clamp_indirect = clamp
    c.blur_glossy = 0.5
    c.caustics_reflective = c.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"


def _array(path, res):
    im = bpy.data.images.load(path)
    try:
        im.colorspace_settings.name = "Non-Color"
        w, h = im.size
        px = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(px)
    finally:
        bpy.data.images.remove(im)
    if (w, h) != tuple(res):
        raise RuntimeError(f"layer {path} is {w}x{h}, not {res}")
    return px.reshape(h, w, 4)[::-1, :, :3].copy()


LAST = {}                                                                           # depth of the last render, metres from the camera's plane


def clean_depth(size=(1920, 1080)):
    """The set's own depth for a camera that will move through the picture: one ray through the middle of every pixel, without the lens
    blur (which makes the picture's own depth a coin toss at every soft edge); what one can see through counts as solid. Objects with a
    pass_index over 0 are named in LAST["ids"] the same way."""
    sc, vl = bpy.context.scene, bpy.context.view_layer
    cy, r, cam = sc.cycles, sc.render, sc.camera.data
    names, before, t0 = groups(), sc.compositing_node_group, time.time()
    was = [(o, k, getattr(o, k)) for o, ks in (
        (cy, ("samples", "use_adaptive_sampling", "max_bounces", "diffuse_bounces", "glossy_bounces", "transmission_bounces", "volume_bounces", "pixel_filter_type", "filter_width")),
        (r, ("resolution_x", "resolution_y", "filepath", "use_compositing")), (cam.dof, ("use_dof",)), (vl, ("use_pass_z", "use_pass_object_index", "material_override")), (vl.cycles, ("denoising_store_passes",)), (r, ("use_border",))) for k in ks]
    named = any(o.pass_index for o in bpy.data.objects if o.type in ("MESH", "CURVES"))
    LAST.pop("ids", None)
    flat = bpy.data.materials.new("depth only")
    flat.use_nodes = True
    nt = flat.node_tree
    nt.nodes.clear()
    nt.links.new(nt.nodes.new("ShaderNodeEmission").outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    flat.cycles.emission_sampling = "NONE"
    tmp = tempfile.mkdtemp(prefix="depth_", dir=TMP if os.path.isdir(TMP) else None)
    tree = bpy.data.node_groups.new("clean depth", "CompositorNodeTree")
    try:
        for n in names:
            vl.lightgroups.remove(vl.lightgroups[n])
        vl.material_override, cam.dof.use_dof = flat, False
        vl.use_pass_z, vl.cycles.denoising_store_passes, vl.use_pass_object_index, r.use_border = True, False, named, False
        cy.samples, cy.use_adaptive_sampling = 1, False
        cy.max_bounces = cy.diffuse_bounces = cy.glossy_bounces = cy.transmission_bounces = cy.volume_bounces = 0
        cy.pixel_filter_type, cy.filter_width = "BOX", 0.01
        r.resolution_x, r.resolution_y, r.use_compositing, r.filepath = size[0], size[1], True, os.path.join(tmp, "plate.png")
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl, out, wr = (tree.nodes.new(q) for q in ("CompositorNodeRLayers", "NodeGroupOutput", "CompositorNodeOutputFile"))
        rl.scene = sc
        tree.links.new(rl.outputs["Image"], out.inputs["Image"])
        wr.format.media_type, wr.format.file_format = "IMAGE", "OPEN_EXR"
        wr.format.color_mode, wr.format.color_depth, wr.format.exr_codec = "RGB", "32", "ZIP"
        wr.file_output_items.clear()
        wr.directory, wr.file_name = tmp, "z_"
        socks = {q.name: q for q in rl.outputs}
        want = {"depth": "Depth"}
        if named:
            want["ids"] = next(q for q in ("Object Index", "IndexOB") if q in socks)
        for k, q in want.items():
            item = wr.file_output_items.new("FLOAT", k)
            tree.links.new(socks[q], wr.inputs[item.name])
        sc.compositing_node_group = tree
        bpy.ops.render.render(write_still=True)
        files = [os.path.join(d, f) for d, _, fs in os.walk(tmp) for f in fs if f.endswith(".exr")]
        z = _array(next(f for f in files if "depth" in os.path.basename(f)), size)[..., 0]
        if named:
            LAST["ids"] = np.round(_array(next(f for f in files if "ids" in os.path.basename(f)), size)[..., 0]).astype(np.uint8)
    finally:
        sc.compositing_node_group = before
        bpy.data.node_groups.remove(tree)
        shutil.rmtree(tmp, ignore_errors=True)
        for n in names:
            vl.lightgroups.add(name=n)
        for o, k, v in was:
            setattr(o, k, v)
        bpy.data.materials.remove(flat)
    print(f"DEPTH pass {time.time() - t0:.0f} s", flush=True)
    return z


def write_depth(path, size=(1920, 1080)):
    """The format every place of this film uses (drive_night was first)."""
    d = LAST["depth"]
    h, w = d.shape
    q = np.clip(np.round(np.nan_to_num(d, nan=1e3, posinf=1e3) * 1000.0), 0, 65535).astype("<u2")
    p = os.path.splitext(path)[0] + "_depth.png"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray16le", "-s", f"{w}x{h}", "-i", "-", "-vf", f"scale={size[0]}:{size[1]}:flags=bilinear",
                    "-pix_fmt", "gray16be", p], input=q.tobytes(), check=True)
    print(f"DEPTH {os.path.basename(p)}: {np.percentile(d, 1):.2f} .. {np.percentile(d, 50):.2f} .. {min(np.percentile(d, 95), 9999):.1f} m", flush=True)


def write_ids(path):
    """<name>_ids.png: the pass_index of the thing each pixel shows (1920x1080, 8 bit)."""
    a = LAST.get("ids")
    if a is None:
        return
    h, w = a.shape
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-i", "-", os.path.splitext(path)[0] + "_ids.png"], input=a.tobytes(), check=True)
    print("IDS", {int(k): int((a == k).sum()) for k in np.unique(a)}, flush=True)


def write_camera(path):
    """Lens and shift as Blender has them; focus: metres to the plane in focus, or to what the camera looks at."""
    cam = bpy.context.scene.camera
    fwd = cam.matrix_world.to_quaternion() @ __import__("mathutils").Vector((0, 0, -1))
    dof = cam.data.dof
    z = (dof.focus_object.matrix_world.translation - cam.matrix_world.translation).dot(fwd) if dof.use_dof and dof.focus_object else dof.focus_distance if dof.use_dof else float(np.median(LAST["depth"]))
    with open(os.path.splitext(path)[0] + ".camera.json", "w") as f:
        json.dump(dict(lens=cam.data.lens, fstop=round(dof.aperture_fstop, 3) if dof.use_dof else 64.0, shift=[cam.data.shift_x, cam.data.shift_y], focus=round(float(z), 4), loc=[round(v, 4) for v in cam.matrix_world.translation], looks=[round(v, 5) for v in fwd]), f)


def render_layers(samples, res, skip=(), **kw):
    """{group: (h, w, 3) scene linear}, each group denoised with the shared albedo and normal passes. skip: groups dark in this picture."""
    sc, vl = bpy.context.scene, bpy.context.view_layer
    names = [n for n in groups() if n not in skip]
    LAST.pop("ids", None)
    sc.render.engine = "CYCLES"
    vl.cycles.denoising_store_passes = True
    vl.use_pass_z = True
    tmp = tempfile.mkdtemp(prefix="layers_", dir=TMP if os.path.isdir(TMP) else None)
    tree = bpy.data.node_groups.new("light layers", "CompositorNodeTree")
    before = sc.compositing_node_group
    try:
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = tree.nodes.new("CompositorNodeRLayers")
        rl.scene = sc
        out = tree.nodes.new("NodeGroupOutput")
        tree.links.new(rl.outputs["Image"], out.inputs["Image"])
        wr = tree.nodes.new("CompositorNodeOutputFile")
        wr.format.media_type, wr.format.file_format = "IMAGE", "OPEN_EXR"
        wr.format.color_mode, wr.format.color_depth, wr.format.exr_codec = "RGB", "16", "ZIP"
        wr.file_output_items.clear()
        wr.directory, wr.file_name = tmp, "g_"
        socks = {s.name: s for s in rl.outputs}
        for n in names:
            dn = tree.nodes.new("CompositorNodeDenoise")
            for k, v in (("HDR", True), ("Prefilter", "Accurate"), ("Quality", "High")):
                if k in dn.inputs:
                    dn.inputs[k].default_value = v
            tree.links.new(socks[f"Combined_{n}"], dn.inputs["Image"])
            tree.links.new(socks["Denoising Albedo"], dn.inputs["Albedo"])
            tree.links.new(socks["Denoising Normal"], dn.inputs["Normal"])
            item = wr.file_output_items.new("RGBA", "lg_" + n)
            tree.links.new(dn.outputs[0], wr.inputs[item.name])
        item = wr.file_output_items.new("FLOAT", "zz_depth")
        tree.links.new(socks["Depth"], wr.inputs[item.name])
        sc.compositing_node_group = tree
        sc.render.use_compositing = True
        cycles(sc, samples, res, **kw)
        sc.render.filepath = os.path.join(tmp, "plate.png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        files = [os.path.join(d, f) for d, _, fs in os.walk(tmp) for f in fs if f.endswith(".exr")]
        layers = {}
        LAST["depth"] = _array(next(f for f in files if "zz_depth" in os.path.basename(f)), res)[..., 0]
        for n in names:
            hit = [f for f in files if f"lg_{n}." in os.path.basename(f) or f"lg_{n}0" in os.path.basename(f) or os.path.basename(f).endswith(f"lg_{n}.exr")]
            if len(hit) != 1:
                raise RuntimeError(f"layer {n}: {hit} of {files}")
            layers[n] = np.nan_to_num(np.maximum(_array(hit[0], res), 0.0))
        print(f"LAYERS {len(layers)} groups at {res[0]}x{res[1]}, {samples} samples, {time.time() - t0:.0f} s: "
              + ", ".join(f"{n} {a.mean():.4f}" for n, a in layers.items()), flush=True)
    finally:
        sc.compositing_node_group = before
        bpy.data.node_groups.remove(tree)
        shutil.rmtree(tmp, ignore_errors=True)
    return layers


# ---------------------------------------------------------------- developing
def blur(a, sigma):
    """Gaussian blur of (h, w) or (h, w, c) by FFT, edges reflected."""
    if sigma <= 0:
        return a
    if a.ndim == 3:
        return np.stack([blur(a[..., i], sigma) for i in range(a.shape[2])], 2)
    pad = int(min(3 * sigma, min(a.shape) - 1)) + 1
    b = np.pad(a, pad, mode="reflect").astype(np.float32)
    fy, fx = np.fft.fftfreq(b.shape[0])[:, None], np.fft.rfftfreq(b.shape[1])[None]
    k = np.exp(-2 * (np.pi * sigma) ** 2 * (fy ** 2 + fx ** 2))
    return np.fft.irfft2(np.fft.rfft2(b) * k, s=b.shape)[pad:-pad, pad:-pad].astype(np.float32)


def view(lin, exposure, look="AgX - Base Contrast"):
    """Scene linear to display 0..1 through Blender's own AgX, 16 bit."""
    sc = bpy.context.scene
    h, w, _ = lin.shape
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = lin[::-1]
    im = bpy.data.images.new("develop", w, h, alpha=False, float_buffer=True)
    fd, tmp = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    s = sc.render.image_settings
    old = (s.file_format, s.color_depth, s.color_mode, sc.view_settings.exposure)
    try:
        im.pixels.foreach_set(px.ravel())
        im.update()
        sc.view_settings.view_transform = "AgX"
        looks = [k.identifier for k in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items]
        sc.view_settings.look = look if look in looks else "None"
        sc.view_settings.exposure = exposure
        s.file_format, s.color_mode, s.color_depth = "PNG", "RGB", "16"
        im.save_render(tmp, scene=sc)
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", tmp, "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"], check=True, capture_output=True).stdout
    finally:
        bpy.data.images.remove(im)
        os.unlink(tmp)
        s.file_format, s.color_mode, s.color_depth = old[0], old[2], old[1]
        sc.view_settings.exposure = old[3]
    return np.frombuffer(raw, np.uint16).reshape(h, w, 3).astype(np.float32) / 65535.0


def mix(layers, gains):
    """Sum of the groups; a gain of a group not named is 1."""
    lin = None
    for n, a in layers.items():
        g = np.asarray(gains.get(n, 1.0), np.float32)
        if not np.any(g):
            continue
        lin = a.astype(np.float32) * g if lin is None else lin + a.astype(np.float32) * g
    return lin if lin is not None else np.zeros_like(next(iter(layers.values())), np.float32)


def lens(lin, bloom=BLOOM):
    """Light scattered in the glass: small bright things spread, the sum stays."""
    k = lin.shape[0] / 1080.0
    top = np.minimum(lin, 60.0)
    out = lin - top * sum(w for _, w in bloom)
    for s, w in bloom:
        out = out + w * blur(top, s * k)
    return np.maximum(out, 0.0)


def soften(d, sigma=0.55):
    """A render is sharper than any lens: take the last edge off (pixels at 1080p)."""
    return blur(d, sigma * d.shape[0] / 1080.0)


def write(path, d, seed=7):
    h, w, _ = d.shape
    r = np.random.default_rng(seed).random((h, w, 1), np.float32) - 0.5
    data = np.clip(np.round(d * 255.0 + r), 0, 255).astype(np.uint8).tobytes()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", path], input=data, check=True)


def luma(path, stamp=""):
    """Mean, median, p95, p99 and the black share of an 8-bit picture."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    m, (p50, p95, p99) = float(a.mean()), np.percentile(a, (50, 95, 99))
    print(f"LUMA {os.path.basename(path)} {stamp}mean {m:.1f} median {p50:.0f} p95 {p95:.0f} p99 {p99:.0f} under12 {100 * float((a < 12).mean()):.0f}%", flush=True)
    return m, p50, p95, p99


def finish(path, grade):
    """What shoot.py does to a camera's own picture, for the pictures beside it."""
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--deliver" in a:
        w, h = a[a.index("--deliver") + 1].split("x")
        big = path.replace(".png", ".big.png")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", f"scale={w}:{h}:flags=lanczos,unsharp=5:5:0.35:5:5:0", big], check=True)
        os.replace(big, path)
    if "--nograde" not in a:
        g = path.replace(".png", "_graded.png")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", grade, g], check=True)
        luma(g)


def develop(layers, gains, exposure, path, bloom=BLOOM):
    d = soften(view(lens(mix(layers, gains), bloom), exposure))
    write(path, d)
    return d


def keep(path, layers, **extra):
    np.savez_compressed(path, **{n: np.minimum(a, 6.0e4).astype(np.float16) for n, a in layers.items()})


def kept(path):
    with np.load(path) as z:
        return {n: z[n].astype(np.float32) for n in z.files}


def renderer(cameras, exposure, grade=GRADE, clip=(0.02, 400.0), bloom=BLOOM, **cy):
    """The stage's own render step: give the result to setkit as sk.render in build()."""
    def render(out, samples=24, res=(960, 540), exposure=exposure, world=0.0, noise_threshold=None, **_):
        sc = bpy.context.scene
        name = sc.camera.get("stage_camera") or next(iter(cameras))
        c = cameras[name]
        if sc.world is None or not (sc.world.get("own") or sc.world.name == "dark"):
            w = bpy.data.worlds.get("dark") or bpy.data.worlds.new("dark")
            w.use_nodes = True
            w.node_tree.nodes["Background"].inputs[1].default_value = 0.0
            sc.world = w
        cam = sc.camera.data
        cam.clip_start, cam.clip_end = clip
        cam.shift_x, cam.shift_y = c.get("shift", (0.0, 0.0))
        if c.get("blades"):
            cam.dof.aperture_blades = c["blades"]
        if c.get("before"):
            c["before"](c)
        b = c.get("part")                                                           # only this part of the picture: (left, right, bottom, top), 0 .. 1
        sc.render.use_border, sc.render.use_crop_to_border = bool(b), False
        if b:
            sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = b
        bpy.context.view_layer.update()
        stem = os.path.splitext(os.path.basename(out))[0]
        final = stem.startswith(("final", "color"))
        npz = os.path.join(os.path.dirname(out), stem + ".layers.npz")
        if os.environ.get("REUSE") and os.path.exists(npz):
            layers = kept(npz)
        else:
            layers = render_layers(samples, res, c.get("skip", ()), noise=None if c.get("even") else noise_threshold, **cy)
            if final or os.environ.get("LAYERS"):
                keep(npz, layers)
                if final or c.get("deep"):
                    try:
                        LAST["depth"] = clean_depth()
                    except Exception as e:                                          # the picture is worth more than its depth
                        print("DEPTH stays the picture's own, with its lens blur:", repr(e), flush=True)
                write_depth(out)
                write_camera(out)
                write_ids(out)
        only = [s for s in os.environ.get("ONLY", "").split(",") if s]
        base = c.get("gains", {})
        ex = c.get("exposure", exposure)
        if not only or "main" in only or not os.path.exists(out):
            develop(layers, base, ex, out, bloom)
            g = out.replace(".png", ".luma.png")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out, "-vf", grade, g], check=True)
            luma(g, "(graded) ")
            os.remove(g)
        for suffix, change in c.get("states", {}).items():
            if (only and suffix not in only) or (not final and not os.environ.get("STATES")):
                continue
            p = out.replace(".png", f"_{suffix}.png")
            develop(layers, {**base, **change}, ex, p, bloom)
            finish(p, grade)
    return render
