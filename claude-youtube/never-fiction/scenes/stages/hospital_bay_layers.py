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
    near=(("curtain",), ("chair a", "chair b"))     things that stand near, in sets (how a name begins, or a person): what each of them
                            hides is rendered too, in a strip along its outline as wide as the camera's move will uncover. All strips
                            together are the second picture of the place, see below
    air=dict(...)           damp air: the glow a street lamp leaves in it, one more group called "air", see air()
A stage with a sky of its own marks that world with world["own"] = True and gives it a light group; else the world is black.

Written beside a final_*.png: <name>.layers.npz (half floats, one array a group) for mixing later (hospital_bay_relight.py),
<name>_depth.png (1920x1080, 16-bit grey, millimetres from the camera's plane, 65535 = farther than 65 m) and <name>.camera.json
(lens, shift, metres to the plane in focus). With `near`: <name>.back0.png, <name>.back0_depth.png and <name>.back0.layers.npz, the same picture
with the surface behind the near thing instead of the thing itself, wherever a moving camera will look past it; its light and its shadow stay.
Dials: ONLY=main,dip develops only these pictures; LAYERS=1 keeps the layers of a preview too; DEEP=1 gives a preview all that a final gets;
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
         "eq=saturation=1.12,format=rgb24,vignette=angle=PI/9,noise=alls=10:allf=u")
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
    if (w, h) != tuple(res) and not bpy.context.scene.render.use_crop_to_border:
        raise RuntimeError(f"layer {path} is {w}x{h}, not {res}")
    return px.reshape(h, w, 4)[::-1, :, :3].copy()


LIVE = None                                                                         # a function that renders in the place of renderer(), when all is set
LIMIT = {}                                                                          # group: no thing in this lamp gets brighter than this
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


def write_depth(path, size=(1920, 1080), d=None):
    """The format every place of this film uses (drive_night was first)."""
    d = LAST["depth"] if d is None else d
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


def in_focus():
    """Metres to the plane in focus, or to what the camera looks at; and the way it looks."""
    cam = bpy.context.scene.camera
    fwd = cam.matrix_world.to_quaternion() @ __import__("mathutils").Vector((0, 0, -1))
    dof = cam.data.dof
    return float((dof.focus_object.matrix_world.translation - cam.matrix_world.translation).dot(fwd) if dof.use_dof and dof.focus_object else dof.focus_distance if dof.use_dof else np.median(LAST["depth"])), fwd


def write_camera(path, **more):
    """Lens and shift as Blender has them, and the plane in focus. more: the exposure and the gains this picture was developed with."""
    cam, (z, fwd) = bpy.context.scene.camera, in_focus()
    dof = cam.data.dof
    with open(os.path.splitext(path)[0] + ".camera.json", "w") as f:
        json.dump(dict(lens=cam.data.lens, fstop=round(dof.aperture_fstop, 3) if dof.use_dof else 64.0, shift=[cam.data.shift_x, cam.data.shift_y], focus=round(float(z), 4), loc=[round(v, 4) for v in cam.matrix_world.translation], looks=[round(v, 5) for v in fwd], **more), f)


def calm(v, top):
    """A small lamp a centimetre from the skin would burn a white hole: nothing it lights is brighter than the glass it stands for."""
    return (v / (1 + v @ np.array([0.2126, 0.7152, 0.0722], v.dtype) / top)[..., None]).astype(v.dtype)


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
    for n, top in LIMIT.items():
        if n in layers:
            layers[n] = calm(layers[n], top)
    return layers


def air(a, z, res, steps=14):
    """What damp air throws back of each lamp on its way to the eye: one scattering, worked out along every line of sight, so there is no
    noise in it. a: density (share scattered in a metre), lamps {name: (x, y, z, watts)} that shine straight down like a flat panel,
    colour, haze (the light of the damp itself), reach (metres after which the sky begins). z: metres from the camera's plane."""
    cam = bpy.context.scene.camera
    m, d = np.array(cam.matrix_world, np.float32), cam.data
    O, (R, U, B) = m[:3, 3], m[:3, :3].T
    w, h = res
    k = 36.0 / d.lens
    u, v = np.meshgrid((np.arange(w) + 0.5) / w - 0.5 + d.shift_x, (0.5 - (np.arange(h) + 0.5) / h) * h / w + d.shift_y)
    W = (u[..., None] * k * R + v[..., None] * k * U - B).astype(np.float32)
    n = np.linalg.norm(W, axis=-1)
    W /= n[..., None]
    T = np.minimum(np.nan_to_num(z, nan=1e4, posinf=1e4), a["reach"]) * n
    s, g = a["density"], a.get("forward", 0.55)
    out = np.zeros((h, w), np.float32)
    for P in a["lamps"].values():
        D = np.array(P[:3], np.float32) - O
        t0 = W @ D
        q = np.sqrt(np.maximum((D @ D) - t0 ** 2, 1e-3))                            # how close the line of sight passes the lamp
        a0, a1 = np.arctan2(-t0, q), np.arctan2(T - t0, q)
        for i in range(steps):
            th = a0 + (a1 - a0) * (i + 0.5) / steps
            t, r = t0 + q * np.tan(th), q / np.cos(th)
            down = (D[2] - t * W[..., 2]) / r                                       # the lamp's axis points to the ground
            turn = (t - t0) / r                                                     # the light's way against ours
            ph = (1 - g * g) / (4 * np.pi * (1 + g * g + 2 * g * turn) ** 1.5)
            x = np.clip((down - 0.02) / 0.30, 0, 1)
            out += P[3] / np.pi * np.maximum(down, 0) * x * x * (3 - 2 * x) * ph * np.exp(-s * (t + r)) * (a1 - a0) / (steps * q)
    damp = np.where(z < a["reach"], 1 - np.exp(-1.6 * s * T), 0.0)[..., None] * np.array(a["haze"], np.float32)
    lay = (s * out)[..., None] * np.array(a["colour"], np.float32) + damp
    print(f"AIR {len(a['lamps'])} lamps, mean {lay.mean():.4f}, p95 {np.percentile(lay, 95):.3f}, most {lay.max():.2f}", flush=True)
    return {"air": lay.astype(np.float32)}


# ---------------------------------------------------------------- what the near things hide
ARC, PUSH = 3.4, 0.10                                                               # the most a camera of this film circles (degrees) and goes in


def one_of(o, names):
    """Is this thing, or what it hangs on, one of these?"""
    while o is not None:
        if o.name.startswith(tuple(names)) or o.get("only") in names:
            return True
        o = o.parent
    return False


def wider(m, r):
    """A mask grown by r pixels, as a square."""
    r = int(r)
    for ax in (0, 1):
        c = np.cumsum(np.pad(m.astype(np.int32), [(r + 1, r) if a == ax else (0, 0) for a in (0, 1)]), axis=ax)
        m = (np.take(c, np.arange(2 * r + 1, c.shape[ax]), ax) - np.take(c, np.arange(0, c.shape[ax] - 2 * r - 1), ax)) > 0
    return m


def strip(mask, z, lens, Z):
    """The part of a near thing behind which a moved camera looks: along its outline, where something farther begins, as wide as the two shift apart."""
    w = 1.0 / np.maximum(z, 0.05)
    par = (lens / 36.0 * mask.shape[1] * np.sin(np.radians(ARC / 2)) + 0.5 * np.hypot(*mask.shape) * PUSH / 2) * Z
    steps, rim = [np.zeros(1)], np.zeros_like(mask)                                 # rim: what lies farther, right beside it
    for q in (np.s_[:, :-1], np.s_[:, 1:]), (np.s_[:-1], np.s_[1:]):
        for i, o in (q, q[::-1]):
            d = (w[i] - w[o]) * par
            e = mask[i] & ~mask[o] & (d > 1.0)
            rim[o] |= e
            steps.append(d[e])
    if not rim.any():
        return rim, 0
    steps = np.concatenate(steps[1:])
    r = int(np.ceil(np.percentile(steps, 98))) + 8
    return mask & wider(rim, r), r


def small(m, res):
    """A map at the size of the picture, as the mean of what lies in each pixel."""
    h, w = m.shape
    f = h // res[1] if h % res[1] == 0 and w % res[0] == 0 else 0
    if f:
        return m.reshape(res[1], f, res[0], f).mean((1, 3)).astype(np.float32)
    y, x = ((np.arange(n * 4) + 0.5) * s / (n * 4) for n, s in ((res[1], h), (res[0], w)))
    return m[y.astype(int)][:, x.astype(int)].reshape(res[1], 4, res[0], 4).mean((1, 3)).astype(np.float32)


def behind(c, layers, samples, res, **kw):
    """The same picture with what the near things hide: {group: light}, where it holds (0 .. 1), its depth; or None."""
    sc = bpy.context.scene
    r, z, ids, (Z, _) = sc.render, LAST["depth"].copy(), LAST["ids"].copy(), in_focus()
    back, hold, deep = {n: np.zeros_like(a) for n, a in layers.items()}, np.zeros((res[1], res[0]), np.float32), z.copy()
    for k, names in enumerate(c["near"], 1):
        m, reach = strip(ids == k, z, sc.camera.data.lens, Z)
        if m.mean() < 5e-4:
            print(f"BEHIND {names}: nothing to see", flush=True)
            continue
        m2 = wider(m, 5)
        y, x = np.nonzero(m2.any(1))[0], np.nonzero(m2.any(0))[0]
        h, w = m.shape
        box = (max(0, x[0] - 16) / w, min(w, x[-1] + 17) / w, max(0, h - y[-1] - 17) / h, min(h, h - y[0] + 16) / h)
        mine = [o for o in bpy.data.objects if o.visible_camera and o.type in ("MESH", "CURVES", "CURVE") and one_of(o, names)]
        try:
            for o in mine:
                o.visible_camera = False
            r.use_border, r.use_crop_to_border = True, False
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box
            part = render_layers(samples, res, c.get("skip", ()), **kw)
            r.use_border = False
            zk = clean_depth()
        finally:
            for o in mine:
                o.visible_camera = True
            r.use_border = False
        t = np.minimum(1.0, 1.6 * small(m2, res))
        for n in back:
            back[n] = back[n] * (1 - t[..., None]) + part[n] * t[..., None]
        hold = np.maximum(hold * (1 - t), t)
        deep = np.where(m, zk, deep)
        print(f"BEHIND {', '.join(names)}: {len(mine)} things, {100 * m.mean():.1f} % of the picture, {reach} pixels wide, box {[round(float(v), 3) for v in box]}", flush=True)
    return (back, hold, deep) if hold.any() else None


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
    if grade and "--nograde" not in a:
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
        if LIVE:                                                                     # hospital_bay_living.py: only the people, over a picture that is there
            return LIVE(out, samples, res)
        stem = os.path.splitext(os.path.basename(out))[0]
        final = stem.startswith(("final", "color"))
        deep = final or c.get("deep") or os.environ.get("DEEP")
        npz = os.path.join(os.path.dirname(out), stem + ".layers.npz")
        b0, back = npz.replace(".layers.npz", ".back0.layers.npz"), None
        if os.environ.get("REUSE") and os.path.exists(npz):
            layers = kept(npz)
            f = os.path.join(os.path.dirname(out), stem + ".camera.json")
            if os.path.exists(f):                                                    # developed again: the clip must know with what
                d = json.load(open(f))
                d.update(exposure=c.get("exposure", exposure), gains={n: [float(q) for q in np.atleast_1d(v)] for n, v in c.get("gains", {}).items()})
                json.dump(d, open(f, "w"))
            if os.path.exists(b0):
                back = kept(b0)
                back = (back, back.pop("_hold"), None)
        else:
            if c.get("near"):
                for o in bpy.data.objects:
                    if o.type in ("MESH", "CURVES", "CURVE"):
                        o.pass_index = next((k for k, names in enumerate(c["near"], 1) if one_of(o, names)), 0)
            layers = render_layers(samples, res, c.get("skip", ()), noise=None if c.get("even") else noise_threshold, **cy)
            damp = air(c["air"], LAST["depth"], res) if c.get("air") else {}
            if deep or os.environ.get("LAYERS"):
                keep(npz, {**layers, **damp})
                if deep:
                    try:
                        LAST["depth"] = clean_depth()
                    except Exception as e:                                          # the picture is worth more than its depth
                        print("DEPTH stays the picture's own, with its lens blur:", repr(e), flush=True)
                write_depth(out)
                write_camera(out, exposure=c.get("exposure", exposure), gains={n: [float(q) for q in np.atleast_1d(v)] for n, v in c.get("gains", {}).items()})
                if c.get("deep"):
                    write_ids(out)
                if deep and c.get("near") and LAST.get("ids") is not None:
                    shot = dict(LAST)
                    try:
                        back = behind(c, layers, samples, res, noise=None if c.get("even") else noise_threshold, **cy)
                    except Exception as e:
                        print("BEHIND failed, the picture is whole:", repr(e), flush=True)
                    LAST.clear()
                    LAST.update(shot)
                    if back:
                        if damp:
                            back[0].update(air(c["air"], small(np.minimum(back[2], 1e4), res), res))
                        keep(b0, {**back[0], "_hold": back[1]})
                        write_depth(b0.replace(".layers.npz", ".png"), d=back[2])
                if c.get("near"):
                    for o in bpy.data.objects:
                        if o.type in ("MESH", "CURVES", "CURVE"):
                            o.pass_index = 0
            layers.update(damp)
        only = [s for s in os.environ.get("ONLY", "").split(",") if s]
        base = c.get("gains", {})
        ex = c.get("exposure", exposure)
        if not only or "main" in only or not os.path.exists(out):
            develop(layers, base, ex, out, bloom)
            g = out.replace(".png", ".luma.png")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out, "-vf", grade, g], check=True)
            luma(g, "(graded) ")
            os.remove(g)
            if back:
                t, p = back[1][..., None], b0.replace(".layers.npz", ".png")
                develop({n: a * (1 - t) + back[0][n] * t for n, a in layers.items()}, base, ex, p, bloom)
                finish(p, None)
        for suffix, change in c.get("states", {}).items():
            if (only and suffix not in only) or (not final and not os.environ.get("STATES")):
                continue
            p = out.replace(".png", f"_{suffix}.png")
            develop(layers, {**base, **change}, ex, p, bloom)
            finish(p, grade)
    return render
