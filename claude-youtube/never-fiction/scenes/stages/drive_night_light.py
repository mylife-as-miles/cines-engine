"""Light, air and development for drive_night (and, in parts, for shared_hall and plain_room).

Every light belongs to a light group. A view is rendered once, each group is denoised on its own, then the groups are mixed
in linear light with their own strengths, a little halation is added and the sum goes through AgX: so the balance can be
set after the render, and a far window can flicker, or a garland twinkle, from the same plate.

    LAYERS_DIR=<dir> keeps the groups of each view as <stage>_<camera>.npz for remixing.
"""
import math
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


def leash(gb=4.0):
    """This process may not grow past gb: on a shared machine it is this job that stops, never a neighbour's."""
    import resource
    b = int(gb * 1024 ** 3)
    resource.setrlimit(resource.RLIMIT_DATA, (b, b))


def give_back():
    """Hand freed memory back to the machine: what Cycles lets go stays counted as ours otherwise, and the next render adds to it."""
    import ctypes
    try:
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except OSError:
        pass


def rss():
    """Memory in use now and the most so far, in GB."""
    d = dict(x.split(":", 1) for x in open("/proc/self/status").read().splitlines() if ":" in x)
    return tuple(int(d[k].split()[0]) / 1048576 for k in ("VmRSS", "VmHWM"))


def weigh(top=14):
    """What the scene is made of: triangles per family of objects, each shared mesh once, and how often it is used."""
    fam, seen = {}, {}
    for o in bpy.context.scene.objects:
        if o.type not in ("MESH", "CURVE") or o.hide_render:
            continue
        d = o.data
        seen.setdefault(d.name, [o.name.split(".")[0], o, 0])[2] += 1
    for name, (k, o, n) in seen.items():
        if o.type == "MESH":
            t = len(o.data.loops) - 2 * len(o.data.polygons)
            for m in o.modifiers:
                if m.type == "SUBSURF" and m.show_render:
                    t = len(o.data.loops) * 2 * 4 ** max(m.render_levels - 1, 0)
        else:
            t = sum(len(sp.points) + len(sp.bezier_points) for sp in o.data.splines) * 2 * max(o.data.resolution_u, 1) * (4 * max(o.data.bevel_resolution, 1))
        a = fam.setdefault(k, [0, 0, 0])
        a[0] += t
        a[1] += 1
        a[2] += n
    tot = sum(a[0] for a in fam.values())
    print(f"WEIGHT {tot / 1e6:.2f} M triangles in {len(seen)} meshes; memory now {rss()[0]:.2f} GB, peak {rss()[1]:.2f} GB", flush=True)
    for k, (t, m, n) in sorted(fam.items(), key=lambda q: -q[1][0])[:top]:
        print(f"   {t / 1e6:6.2f} M  {k}  ({m} meshes, {n} objects)", flush=True)


def groups():
    return [x.name for x in bpy.context.view_layer.lightgroups]


def use(names):
    """Render these groups and no others (an object keeps its group's name, so nothing is lost)."""
    vl = bpy.context.view_layer
    for lg in list(vl.lightgroups):
        vl.lightgroups.remove(lg)
    for n in names:
        vl.lightgroups.add(name=n)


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


def layers(res, keep=None, box=None):
    """Render the scene as it stands: {group: float32 (h, w, 3), scene linear, denoised}. box: only this part of the picture
    (x0, y0, x1, y1 from its top left, 0..1), the rest stays black; it is kept with the layers, for over()."""
    sc, vl = bpy.context.scene, bpy.context.view_layer
    r = sc.render
    r.use_border, r.use_crop_to_border = bool(box), False
    if box:
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box[0], box[2], 1 - box[3], 1 - box[1]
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
        np.savez(os.path.join(where, keep + ".npz"), **{n: np.minimum(a, 6e4).astype(np.float16) for n, a in L.items()}, **(dict(BOX=np.array(box, np.float32)) if box else {}))
    r.use_border = False
    give_back()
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
    print(f"DEVELOP {os.path.basename(path)}: luma mean {lum.mean():.1f} median {np.median(lum):.0f} p90 {np.percentile(lum, 90):.0f} p99 {np.percentile(lum, 99):.0f}, under 12: {(lum < 12).mean() * 100:.0f} %; peak memory {rss()[1]:.2f} GB", flush=True)
    return d


# ---------------------------------------------------------------- skies
SKIES = {
    # low, middle, high: what one sees from the horizon up; cloud: the paler cloud; cover: how much of it; flat: the light the
    # set gets from it (its colour and strength); warm: a glow at the horizon round `sun` (azimuth in degrees from north)
    "night": dict(low=(0.0300, 0.0520, 0.0690), mid=(0.0205, 0.0400, 0.0570), high=(0.0100, 0.0215, 0.0340), cloud=(0.0420, 0.0640, 0.0790), cover=0.75, flat=(0.10, 0.20, 0.34), k=0.16),
    "evening": dict(low=(0.0640, 0.1150, 0.1700), mid=(0.0330, 0.0750, 0.1330), high=(0.0130, 0.0340, 0.0700), cloud=(0.0700, 0.1000, 0.1330), cover=0.45, flat=(0.10, 0.22, 0.42), k=0.30),
    "grey": dict(low=(0.60, 0.65, 0.70), mid=(0.52, 0.58, 0.65), high=(0.40, 0.47, 0.56), cloud=(0.74, 0.77, 0.80), cover=0.80, flat=(0.66, 0.78, 0.92), k=1.0),
    "morning": dict(low=(0.62, 0.60, 0.58), mid=(0.34, 0.47, 0.62), high=(0.13, 0.25, 0.44), cloud=(0.74, 0.70, 0.68), cover=0.30, flat=(0.30, 0.46, 0.74), k=0.62, warm=(1.30, 0.66, 0.30), sun=128.0),
}


def sky_world(kind):
    """A sky as the eye and a wet road see it, and a plain even light of its colour for everything else."""
    k = SKIES[kind]
    w = bpy.data.worlds.get("sky " + kind)
    if w is not None:
        return w
    w = bpy.data.worlds.new("sky " + kind)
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
    col = T.stops(e.ramp(0.0, 0.75, 0, 1, False), (0.0, k["low"]), (0.16, tuple((a + b) / 2 for a, b in zip(k["low"], k["mid"]))), (0.42, k["mid"]), (1.0, k["high"]))
    q = T.comb(x / (e + 0.14), y / (e + 0.14), 0.0)
    n = T.noise(T.stretch(T.warp(q, 0.55, 0.7), (0.50, 1.25, 1.0)), 0.80, 6, 0.58)
    cl = n.ramp(0.72 - 0.42 * k["cover"], 0.98 - 0.30 * k["cover"]) * e.ramp(0.0, 0.10, 0.35, 1.0)
    col = T.mix(cl * 0.80, col, k["cloud"])
    col = T.times(col, T.noise(T.stretch(q, (1.1, 2.6, 1.0)), 1.0, 4, 0.55).ramp(0.25, 0.75, 0.86, 1.12))
    if "warm" in k:
        a = math.radians(k["sun"])
        s = (x * math.sin(a) + y * math.cos(a)).max(0.0)
        col = T.mix((s ** 5.0) * e.ramp(0.0, 0.42, 0.85, 0.0), col, k["warm"])
    lp = T.n("ShaderNodeLightPath")
    seen = S(T, lp.outputs["Is Camera Ray"]).max(S(T, lp.outputs["Is Glossy Ray"]))
    flat = T.times(k["flat"], z.ramp(-0.1, 1.0, 0.50, 1.12, False) * k["k"])
    bg = T.n("ShaderNodeBackground")
    T.put(bg.inputs["Color"], T.mix(seen, flat, col))
    out = T.n("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    w.cycles.sampling_method = "MANUAL"
    w.cycles.sample_map_resolution = 256
    w.lightgroup = "sky"
    return w


def no_sky():
    w = bpy.data.worlds.get("no sky") or bpy.data.worlds.new("no sky")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.0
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
