"""romania_table_layers: one render, every lamp by itself, for the home places (romania_table, her_kitchen, suitcase_hall, friend_room).

Each lamp, flame and sky is a light group. A camera is rendered once; every group is denoised by itself and kept as scene-linear light in
<picture>.layers.npz (half floats). A picture is the sum of the groups, each with a gain, so the balance of gold and blue is found at a desk
in a second instead of in another render, a candle can flicker and a telephone can light up with no new render, and all states match to the
pixel. (The way of hospital_bay_layers.py, in this lane's own copy.)

In a camera dict, beside what shoot.py knows: `gains` {group: number or (r, g, b)}; `states` {suffix: {group: gain}}: more pictures, <out>_<suffix>.png.

Outside Blender, with the graphics Python:

    <gfx python> -I romania_table_layers.py <x.layers.npz> <out.png> [exposure] [lamp=1.3 window=2,2,2.4 ...]

develops a kept render with other gains, grades it as shoot.py does and prints its luma. Blender's AgX is worked out here in numpy from its
own table, so both ways give the same picture.
"""
import glob
import json
import math
import os
import subprocess
import sys

import numpy as np

OCIO = glob.glob("/root/venv-bpy/lib/python3*/site-packages/bpy/*/datafiles/colormanagement/luts/AgX_Base_sRGB.cube")
HALO = ((2.2, 0.040), (8.0, 0.034), (30.0, 0.034), (110.0, 0.026))               # (sigma in pixels at 1080 lines, share): light scattered in a lens
GRADE = ("curves=r='0/0.010 0.25/0.232 0.5/0.518 0.78/0.822 1/0.995':g='0/0.014 0.25/0.236 0.5/0.505 0.78/0.795 1/0.980':"
         "b='0/0.032 0.25/0.250 0.5/0.492 0.78/0.755 1/0.945',"
         "eq=saturation=1.16,format=rgb24,vignette=angle=PI/5.6,noise=alls=4:allf=u")     # shoot.py's print, for the desk


# ---------------------------------------------------------------- developing (numpy only)
_LUT = None


def _table():
    global _LUT
    if _LUT is None:
        rows, n = [], 0
        for ln in open(OCIO[0]):
            if ln.startswith("LUT_3D_SIZE"):
                n = int(ln.split()[1])
            elif ln[:1] in "0123456789-." and ln.strip():
                rows.append(ln)
        a = np.array(" ".join(rows).split(), np.float32).reshape(n, n, n, 3)      # index b, g, r
        _LUT = a
    return _LUT


def agx(lin, exposure=0.0):
    """Scene linear Rec.709 to display sRGB 0..1 as Blender's AgX, Base Contrast."""
    xyz = np.array([[0.4123907993, 0.3575843394, 0.1804807884], [0.2126390059, 0.7151686788, 0.0721923154], [0.0193308187, 0.1191947798, 0.9505321522]])
    egamut = np.array([[0.7053968501, 0.1640413283, 0.0810177487], [0.2801307241, 0.8202066415, -0.1003373656], [-0.1037815116, -0.0729072570, 1.2657465190]])
    m = (np.linalg.inv(egamut) @ xyz).astype(np.float32)
    x = np.maximum(lin.astype(np.float32) * 2.0 ** exposure @ m.T, 1e-10)
    t = np.clip((np.log2(x) + 12.47393) / 25.0, 0, 1)
    L = _table()
    n = L.shape[0]
    q = t * (n - 1)
    i = np.minimum(q.astype(np.int32), n - 2)
    f = q - i
    r, g, b = i[..., 0], i[..., 1], i[..., 2]
    fr, fg, fb = f[..., 0:1], f[..., 1:2], f[..., 2:3]
    out = 0.0
    for db in (0, 1):
        for dg in (0, 1):
            for dr in (0, 1):
                w = (fr if dr else 1 - fr) * (fg if dg else 1 - fg) * (fb if db else 1 - fb)
                out = out + w * L[b + db, g + dg, r + dr]
    y = np.maximum(out, 0.0) ** 2.4
    return np.where(y <= 0.0031308, 12.92 * y, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - 0.055).astype(np.float32)


def blur(a, s):
    """Gaussian blur of (h, w, 3) by FFT, edges reflected."""
    if s <= 0.05:
        return a
    p = int(min(3 * s, min(a.shape[:2]) - 1)) + 1
    b = np.pad(a, ((p, p), (p, p), (0, 0)), mode="reflect").astype(np.float32)
    fy, fx = np.fft.fftfreq(b.shape[0])[:, None, None], np.fft.rfftfreq(b.shape[1])[None, :, None]
    g = np.exp(-2 * (np.pi * s) ** 2 * (fy ** 2 + fx ** 2))
    return np.fft.irfft2(np.fft.rfft2(b, axes=(0, 1)) * g, s=b.shape[:2], axes=(0, 1))[p:-p, p:-p].astype(np.float32)


def mix(layers, gains):
    out = 0.0
    for n, a in layers.items():
        out = out + a.astype(np.float32) * np.asarray(gains.get(n, 1.0), np.float32)
    return out


def develop(layers, gains, exposure, path, halo=HALO):
    lin = mix(layers, gains)
    s = lin.shape[0] / 1080.0
    top = np.minimum(lin, 40.0)
    for r, w in halo:
        lin = lin + w * (blur(top, r * s) - top)
    d = blur(agx(np.maximum(lin, 0.0), exposure), 0.50 * s)                       # a render is sharper than any lens
    h, w, _ = d.shape
    q = np.random.default_rng(7).random((h, w, 1), np.float32) - 0.5
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", path],
                   input=np.clip(np.round(d * 255.0 + q), 0, 255).astype(np.uint8).tobytes(), check=True)


def luma(path, stamp=""):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    y = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    p = np.percentile(y, (10, 50, 90, 99))
    print(f"LUMA {os.path.basename(path)} {stamp}mean {y.mean():.1f} p10 {p[0]:.0f} p50 {p[1]:.0f} p90 {p[2]:.0f} p99 {p[3]:.0f} under12 {100 * float((y < 12).mean()):.0f}%", flush=True)
    return float(y.mean()), p


def graded(path, grade=None):
    g = path.replace(".png", "_graded.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", grade or GRADE, g], check=True)
    return g


def kept(path):
    with np.load(path) as z:
        return {n: z[n].astype(np.float32) for n in z.files}


# ---------------------------------------------------------------- in Blender
def group(name, *objs):
    import bpy
    vl = bpy.context.view_layer
    if name not in vl.lightgroups:
        vl.lightgroups.add(name=name)
    for o in objs:
        if o is not None:
            o.lightgroup = name


def group_all(rules, rest="room"):
    """Put every lamp and every glowing thing into its group: rules [(name begins with, group)], all else that shines into `rest`."""
    import bpy
    for o in bpy.data.objects:
        if o.type == "LIGHT" or (o.type == "MESH" and any(m and m.use_nodes and any(n.type == "EMISSION" or (n.type == "BSDF_PRINCIPLED" and (n.inputs["Emission Strength"].is_linked or n.inputs["Emission Strength"].default_value > 0)) for n in m.node_tree.nodes) for m in o.data.materials)):
            group(next((g for p, g in rules if o.name.startswith(p)), rest), o)


def _array(path, res):
    import bpy
    im = bpy.data.images.load(path)
    try:
        im.colorspace_settings.name = "Non-Color"
        w, h = im.size
        px = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(px)
    finally:
        bpy.data.images.remove(im)
    if (w, h) != tuple(res):
        raise RuntimeError(f"{path} is {w}x{h}, not {res}")
    return px.reshape(h, w, 4)[::-1, :, :3].copy()


def render_layers(samples, res, tmp):
    """{group: (h, w, 3) scene linear}, each denoised with the shared albedo and normal passes. The stage's own Cycles settings stay."""
    import time

    import bpy
    sc, vl = bpy.context.scene, bpy.context.view_layer
    names = [g.name for g in vl.lightgroups]
    sc.render.engine = "CYCLES"
    vl.cycles.denoising_store_passes = True
    c = sc.cycles
    c.device, c.samples = "CPU", samples
    c.use_adaptive_sampling = c.use_denoising = False              # a threshold looks at the sum and starves the lamp a state needs
    c.use_light_tree = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    before = sc.compositing_node_group
    tree = bpy.data.node_groups.new("light layers", "CompositorNodeTree")
    try:
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl, out, wr = tree.nodes.new("CompositorNodeRLayers"), tree.nodes.new("NodeGroupOutput"), tree.nodes.new("CompositorNodeOutputFile")
        rl.scene = sc
        tree.links.new(rl.outputs["Image"], out.inputs["Image"])
        wr.format.media_type, wr.format.file_format = "IMAGE", "OPEN_EXR"
        wr.format.color_mode, wr.format.color_depth, wr.format.exr_codec = "RGB", "16", "ZIP"
        wr.file_output_items.clear()
        wr.directory, wr.file_name = tmp, "g_"
        sock = {s.name: s for s in rl.outputs}
        for n in names:
            dn = tree.nodes.new("CompositorNodeDenoise")
            for q, v in (("HDR", True), ("Prefilter", "Accurate"), ("Quality", "High")):
                if q in dn.inputs:
                    dn.inputs[q].default_value = v
            tree.links.new(sock[f"Combined_{n}"], dn.inputs["Image"])
            tree.links.new(sock["Denoising Albedo"], dn.inputs["Albedo"])
            tree.links.new(sock["Denoising Normal"], dn.inputs["Normal"])
            item = wr.file_output_items.new("RGBA", "lg_" + n)
            tree.links.new(dn.outputs[0], wr.inputs[item.name])
        sc.compositing_node_group = tree
        sc.render.use_compositing = True
        sc.render.filepath = os.path.join(tmp, "plate.png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        files = [os.path.join(d, f) for d, _, fs in os.walk(tmp) for f in fs if f.endswith(".exr")]
        L = {}
        for n in names:
            hit = [f for f in files if f"lg_{n}." in os.path.basename(f) or f"lg_{n}0" in os.path.basename(f) or os.path.basename(f).endswith(f"lg_{n}.exr")]
            if len(hit) != 1:
                raise RuntimeError(f"layer {n}: {hit} of {files}")
            L[n] = np.nan_to_num(np.maximum(_array(hit[0], res), 0.0))
        print(f"LAYERS {len(L)} at {res[0]}x{res[1]}, {samples} samples, {time.time() - t0:.0f} s: " + ", ".join(f"{n} {a.mean():.4f}" for n, a in L.items()), flush=True)
    finally:
        sc.compositing_node_group = before
        bpy.data.node_groups.remove(tree)
    return L


def install(cameras, grade=None, exposure=0.0):
    """Make this the way setkit renders. If a layer goes wrong the plain render is made instead: a picture is never lost."""
    import shutil
    import tempfile
    import traceback

    import bpy
    import setkit as sk
    plain = sk.render

    def render(path, samples=24, res=(960, 540), exposure=exposure, **kw):
        sc = bpy.context.scene
        c = cameras[sc.camera.get("stage_camera") or next(iter(cameras))]
        w = sc.world
        if w is None or not w.get("own"):
            w = bpy.data.worlds.get("no sky") or bpy.data.worlds.new("no sky")
            w.use_nodes = True
            w.node_tree.nodes["Background"].inputs[1].default_value = 0.0
            sc.world = w
        tmp = tempfile.mkdtemp(prefix="home_layers_", dir=os.environ.get("LAYERS_TMP", "/tmp/claude-0/s/649034347245/scratchpad/home_places"))
        try:
            L = render_layers(samples, res, tmp)
            np.savez_compressed(path.replace(".png", ".layers.npz"), **{n: np.minimum(a, 6.0e4).astype(np.float16) for n, a in L.items()})
            base = c.get("gains", {})
            develop(L, base, exposure, path)
            for s, more in c.get("states", {}).items():
                p = path.replace(".png", f"_{s}.png")
                develop(L, {**base, **more}, exposure, p)
                graded(p, grade)
        except Exception:
            print("BROKEN layers: the plain render follows", flush=True)
            traceback.print_exc(file=sys.stdout)
            plain(path, samples, res, exposure=exposure, **kw)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        g = graded(path, grade)
        luma(g)
    sk.render = render


if __name__ == "__main__":
    src, dst = sys.argv[1:3]
    ex = float(sys.argv[3]) if len(sys.argv) > 3 and "=" not in sys.argv[3] else 0.0
    gn = {a.split("=")[0]: ([float(q) for q in a.split("=")[1].split(",")] if "," in a else float(a.split("=")[1])) for a in sys.argv[3:] if "=" in a}
    Z = kept(src)
    print("groups:", ", ".join(f"{n} {a.mean():.4f}" for n, a in Z.items()))
    develop(Z, gn, ex, dst)
    luma(graded(dst))
