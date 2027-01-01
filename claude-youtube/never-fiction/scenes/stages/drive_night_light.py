"""Light, air and development for drive_night (and, in parts, for shared_hall and plain_room).

Every light belongs to a light group. A view is rendered once, each group is denoised on its own, then the groups are mixed
in linear light with their own strengths, a little halation is added and the sum goes through AgX: so the balance can be
set after the render, and a far window can flicker, or a garland twinkle, from the same plate.

    LAYERS_DIR=<dir> keeps the groups of each view as <stage>_<camera>.npz for remixing.
"""
import os
import shutil
import subprocess
import tempfile
import time

import bpy
import numpy as np


# ---------------------------------------------------------------- groups
def group(name, *objs):
    vl = bpy.context.view_layer
    if name not in vl.lightgroups:
        vl.lightgroups.add(name=name)
    for o in objs:
        o.lightgroup = name


def groups():
    return [x.name for x in bpy.context.view_layer.lightgroups]


# ---------------------------------------------------------------- rendering
def settings(spp, res, noise=0.02, bounces=7, clamp=4.0, seed=7):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device, c.samples, c.seed = "CPU", spp, seed
    c.use_adaptive_sampling, c.adaptive_threshold, c.adaptive_min_samples = True, noise, max(8, spp // 3)
    c.use_denoising = False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.volume_bounces, c.transparent_max_bounces = bounces, 3, 4, 4, 0, 24
    c.sample_clamp_indirect, c.sample_clamp_direct = clamp, 0.0
    c.caustics_reflective = c.caustics_refractive = False
    c.use_light_tree = True
    c.blur_glossy = 0.6
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.use_persistent_data = False
    sc.render.film_transparent = False


def _exr(path, res):
    img = bpy.data.images.load(path)
    try:
        img.colorspace_settings.name = "Non-Color"
        w, h = img.size
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
    finally:
        bpy.data.images.remove(img)
    if (w, h) != tuple(res):
        raise RuntimeError(f"{path} is {w}x{h}, not {res}")
    return px.reshape(h, w, 4)[::-1, :, :3].copy()


def layers(res, keep=None):
    """Render the scene as it stands: {group: float32 (h, w, 3), scene linear, denoised}."""
    sc, vl = bpy.context.scene, bpy.context.view_layer
    names = groups()
    vl.cycles.denoising_store_passes = True
    tmp = tempfile.mkdtemp(prefix="layers_")
    tree = bpy.data.node_groups.new("light layers", "CompositorNodeTree")
    try:
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = tree.nodes.new("CompositorNodeRLayers")
        rl.scene = sc
        out = tree.nodes.new("NodeGroupOutput")
        tree.links.new(rl.outputs["Image"], out.inputs["Image"])
        wr = tree.nodes.new("CompositorNodeOutputFile")
        wr.format.media_type, wr.format.file_format, wr.format.color_mode, wr.format.color_depth, wr.format.exr_codec = "IMAGE", "OPEN_EXR", "RGB", "16", "ZIP"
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
            item = wr.file_output_items.new("RGBA", n)
            tree.links.new(dn.outputs[0], wr.inputs[item.name])
        sc.compositing_node_group = tree
        sc.render.use_compositing = True
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.join(tmp, "plate.png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        files = [os.path.join(d, f) for d, _, fs in os.walk(tmp) for f in fs if f.endswith(".exr")]
        L = {}
        for n in names:
            hit = [f for f in files if n in os.path.basename(f) and not any(m != n and n in m and m in os.path.basename(f) for m in names)]
            if len(hit) != 1:
                raise RuntimeError(f"layer {n}: {hit} of {files}")
            L[n] = np.nan_to_num(np.maximum(_exr(hit[0], res), 0.0))
        print(f"LAYERS {res[0]}x{res[1]} in {time.time() - t0:.0f} s: " + ", ".join(f"{n} {a.mean():.4f}" for n, a in L.items()), flush=True)
    finally:
        sc.compositing_node_group = None
        bpy.data.node_groups.remove(tree)
        shutil.rmtree(tmp, ignore_errors=True)
    where = os.environ.get("LAYERS_DIR")
    if where and keep:
        os.makedirs(where, exist_ok=True)
        np.savez(os.path.join(where, keep + ".npz"), **{n: np.minimum(a, 6e4).astype(np.float16) for n, a in L.items()})
    return L


# ---------------------------------------------------------------- developing
def blur(a, sigma):
    """Gaussian blur by FFT, edges mirrored."""
    if sigma <= 0:
        return a
    if a.ndim == 3:
        return np.stack([blur(a[..., i], sigma) for i in range(a.shape[2])], 2)
    pad = int(min(3 * sigma, min(a.shape) - 1)) + 1
    b = np.pad(a, pad, mode="reflect").astype(np.float32)
    fy, fx = np.fft.fftfreq(b.shape[0])[:, None], np.fft.rfftfreq(b.shape[1])[None]
    out = np.fft.irfft2(np.fft.rfft2(b) * np.exp(-2 * (np.pi * sigma) ** 2 * (fy ** 2 + fx ** 2)), s=b.shape)
    return np.maximum(out[pad:-pad, pad:-pad], 0).astype(np.float32)


def bloom(a, terms):
    k = a.shape[0] / 1080.0
    return sum(w * blur(a, s * k) for s, w in terms)


def view(linear, exposure=0.0, look="AgX - Base Contrast"):
    """Scene linear to display through Blender's own AgX."""
    sc = bpy.context.scene
    h, w, _ = linear.shape
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = linear[::-1]
    img = bpy.data.images.new("develop", w, h, alpha=False, float_buffer=True)
    fd, tmp = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    s = sc.render.image_settings
    try:
        img.pixels.foreach_set(px.ravel())
        img.update()
        sc.view_settings.view_transform = "AgX"
        looks = [q.identifier for q in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items]
        sc.view_settings.look = look if look in looks else "None"
        sc.view_settings.exposure = exposure
        s.file_format, s.color_mode, s.color_depth = "PNG", "RGB", "16"
        img.save_render(tmp, scene=sc)
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", tmp, "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"], check=True, capture_output=True).stdout
    finally:
        bpy.data.images.remove(img)
        os.unlink(tmp)
        s.color_depth = "8"
        sc.view_settings.exposure = 0.0
    return np.frombuffer(raw, np.uint16).reshape(h, w, 3).astype(np.float32) / 65535.0


def write_png(path, d, seed=7):
    h, w, _ = d.shape
    q = d * 255.0 + (np.random.default_rng(seed).random((h, w, 1), np.float32) - 0.5)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", path],
                   input=np.clip(np.round(q), 0, 255).astype(np.uint8).tobytes(), check=True)


def develop(L, gains, path, exposure=0.0, halo=((3, 0.045), (11, 0.040), (38, 0.030), (120, 0.018)), sat=1.0, lift=None, look="AgX - Base Contrast"):
    """Mix the groups (a number or an rgb each), let the bright things bleed, view, write."""
    lin = None
    for n, a in L.items():
        k = gains.get(n, 1.0)
        if np.any(np.asarray(k)):
            q = a.astype(np.float32) * np.asarray(k, np.float32)
            lin = q if lin is None else lin + q
    if halo:
        c = np.minimum(lin, 40.0)
        lin = lin * (1 - sum(w for _, w in halo)) + bloom(c, halo)
    if sat != 1.0:
        y = (lin @ np.array((0.2126, 0.7152, 0.0722), np.float32))[..., None]
        lin = np.maximum(y + (lin - y) * sat, 0)
    if lift is not None:
        lin = lin + np.asarray(lift, np.float32)
    d = view(lin, exposure, look)
    write_png(path, d)
    lum = np.clip(d, 0, 1) * 255 @ np.array((0.2126, 0.7152, 0.0722), np.float32)
    print(f"DEVELOP {os.path.basename(path)}: luma mean {lum.mean():.1f} median {np.median(lum):.0f} p90 {np.percentile(lum, 90):.0f} p99 {np.percentile(lum, 99):.0f}", flush=True)
    return d


# ---------------------------------------------------------------- the night
def night_world(ambient=(0.10, 0.22, 0.42), k=0.10, look=1.0, stars=1.0, name="night"):
    """A clear winter night over a town that is not there: deep teal low down, near black above, thin high cloud, stars.
    What the eye (and a wet road) sees is the sky; what the set is lit by is its plain colour."""
    w = bpy.data.worlds.new(name)
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    from drive_night_nodes import Mat, S
    T = Mat.__new__(Mat)
    T.nt, T._c, T.m = nt, {}, w
    tc = T.n("ShaderNodeTexCoord")
    D = S(T, tc.outputs["Generated"])
    x, y, z = T.sep(D)
    e = z.max(0.0)
    col = T.stops(e.ramp(0.0, 0.75, 0, 1, False), (0.0, (0.0265, 0.0600, 0.0830)), (0.10, (0.0175, 0.0455, 0.0720)), (0.34, (0.0078, 0.0225, 0.0420)), (1.0, (0.0022, 0.0066, 0.0160)))
    q = T.comb(x / (e + 0.16), y / (e + 0.16), 0.0)
    cl = T.noise(T.stretch(T.warp(q, 0.5, 0.7), (0.55, 1.5, 1.0)), 0.75, 5, 0.58).ramp(0.46, 0.80) * e.ramp(0.02, 0.20)
    col = T.mix(cl * 0.62, col, (0.0300, 0.0520, 0.0660))
    d, c = T.vor(D, 170.0, ("Distance", "Color"))
    r, gg, b = T.sep(c, rgb=True)
    st = d.ramp(0.035, 0.085, 1.0, 0.0) * r.ramp(0.80, 1.0, 0.0, 1.0, False) ** 2.0 * e.ramp(0.05, 0.40) * cl.inv() * (0.55 * stars)
    col = T.vec("ADD", col, T.times(T.mix(gg, (0.75, 0.86, 1.0), (1.0, 0.93, 0.86)), st))
    lp = T.n("ShaderNodeLightPath")
    seen = S(T, lp.outputs["Is Camera Ray"]).max(S(T, lp.outputs["Is Glossy Ray"]))
    flat = T.times(ambient, z.ramp(-0.1, 1.0, 0.55, 1.10, False) * k)
    bg = T.n("ShaderNodeBackground")
    T.put(bg.inputs["Color"], T.mix(seen, flat, T.times(col, look)))
    out = T.n("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    w.cycles.sampling_method = "MANUAL"
    w.cycles.sample_map_resolution = 256
    return w


def fog(lo, hi, density, colour=(0.75, 0.86, 1.0), aniso=0.55):
    """Cold air you can just see: one box of it round the street."""
    from drive_night_geo import mesh, obj
    from drive_night_nodes import Mat
    T = Mat("air")
    T.nt.nodes.remove(T.b)
    v = T.n("ShaderNodeVolumeScatter")
    v.inputs["Color"].default_value = (*colour, 1)
    v.inputs["Density"].default_value = density
    v.inputs["Anisotropy"].default_value = aniso
    T.nt.links.new(v.outputs[0], T.out.inputs["Volume"])
    (a, b, c), (d, e, f) = lo, hi
    V = [(a, b, c), (d, b, c), (d, e, c), (a, e, c), (a, b, f), (d, b, f), (d, e, f), (a, e, f)]
    o = obj("air", mesh("air", V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mats=T.m))
    o.visible_shadow = False
    return o
