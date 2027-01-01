"""Mist that climbs on her windows, out of two renders: the glass quite clear, and the glass all breath. Between them lies only
how thick the breath is at each point of the glass, and that is known exactly: the maps of the glass's own material (where it
takes hold first, height above the rubber, drops, old tracks) are drawn once, without light, and worked out anew for every
picture. So the edge of the mist creeps as it does in the material, and a drop can run through it.

    In Blender (makes clear, full and the maps, in LAYERS_DIR):
        BREATH=1 heavy <bpy python> -I scenes/shoot.py -- drive_night glass_mist_grows <proof.png> --res 1280x720 --spp 24 ...
    With the graphics Python (a still, or the clip):
        heavy <gfx python> scenes/stages/drive_night_breath.py <layers dir> glass out.mp4 --seconds 4.5 --tail 1 [--from 0.16 --to 0.62]
        ... --still 3.0 out.png
"""
import math
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CLEAR, FULL = -1.0, 5.0                                                                    # the dial her_mist for the two renders


# ---------------------------------------------------------------- in Blender
def box_of(objs, margin=0.02):
    """The part of the picture these objects lie in: x0, y0, x1, y1 from the top left."""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view as see
    sc = bpy.context.scene
    P = np.array([see(sc, sc.camera, o.matrix_world @ v.co)[:] for o in objs for v in o.data.vertices])
    P = P[P[:, 2] > 0]
    x0, x1, y0, y1 = P[:, 0].min() - margin, P[:, 0].max() + margin, 1 - P[:, 1].max() - margin, 1 - P[:, 1].min() + margin
    return tuple(float(min(max(v, 0.0), 1.0)) for v in (x0, y0, x1, y1))


def maps(path, her, res=(3840, 2160)):
    """The glass's own maps as the camera sees them, one ray for every sample: base, low, tracks, drops, y, z (0 where there is
    no glass of hers). Everything else of the car is black, the street is away."""
    import bpy
    from drive_night_depth import _plain
    from drive_night_light import _exr, give_back
    sc, vl = bpy.context.scene, bpy.context.view_layer
    r, cy, cam = sc.render, sc.cycles, sc.camera.data
    glass = set(her.glass)
    mine = {s.material for o in glass for s in o.material_slots if s.material}
    body = set(her.parts) | glass
    was = [(o, o.hide_render) for o in bpy.data.objects]
    keep = [(o, k, getattr(o, k)) for o, ks in ((cy, ("samples", "use_adaptive_sampling", "max_bounces", "transparent_max_bounces", "pixel_filter_type", "filter_width")), (cam.dof, ("use_dof",)), (sc, ("world",)),
                                                (r, ("resolution_x", "resolution_y", "use_compositing", "use_border", "filepath", "film_transparent")), (r.image_settings, ("file_format", "color_mode", "color_depth")), (vl.cycles, ("denoising_store_passes",))) for k in ks]
    groups = [q.name for q in vl.lightgroups]
    undo, tmp = [], tempfile.mkdtemp(prefix="breath_")
    try:
        for o in bpy.data.objects:
            if o.type != "CAMERA" and o not in body and o.type != "EMPTY":
                o.hide_render = True
        for q in groups:
            vl.lightgroups.remove(vl.lightgroups[q])
        for m in {s.material for o in body for s in o.material_slots if s.material} - mine:
            undo += _plain(m, ("",))                                                        # "" is in every name: all of it solid and black
        sc.world = bpy.data.worlds.get("no light") or bpy.data.worlds.new("no light")
        sc.world.use_nodes = True
        sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.0
        cam.dof.use_dof = False
        cy.samples, cy.use_adaptive_sampling, cy.max_bounces, cy.transparent_max_bounces = 1, False, 0, 8
        cy.pixel_filter_type, cy.filter_width = "BOX", 0.01
        vl.cycles.denoising_store_passes = False
        r.resolution_x, r.resolution_y, r.use_compositing, r.use_border, r.film_transparent = res[0], res[1], False, False, False
        r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = "OPEN_EXR", "RGB", "32"
        out = {}
        for i in range(2):
            new = []
            for m in mine:
                nt = m.node_tree
                N = nt.nodes
                o = next(n for n in N if n.type == "OUTPUT_MATERIAL")
                e, c = N.new("ShaderNodeEmission"), N.new("ShaderNodeCombineColor")
                first = o.inputs["Surface"].links[0].from_socket
                a = N.new("ShaderNodeMath")
                a.operation = "MULTIPLY_ADD"
                src = (N["breath base"].outputs[0], 0.25, 0.5) if i == 0 else (N["breath xyz"].outputs["Y"], 0.5, 1.0)
                nt.links.new(src[0], a.inputs[0])
                a.inputs[1].default_value, a.inputs[2].default_value = src[1:]
                socks = (a.outputs[0], N["breath low"].outputs[0], N["breath tracks"].outputs[0]) if i == 0 else (N["breath drops"].outputs[0], a.outputs[0], N["breath xyz"].outputs["Z"])
                for s, q in zip(c.inputs, socks):
                    nt.links.new(q, s)
                nt.links.new(c.outputs[0], e.inputs["Color"])
                nt.links.new(e.outputs[0], o.inputs["Surface"])
                new.append((nt, o, first, (e, c, a)))
            r.filepath = os.path.join(tmp, f"m{i}.exr")
            bpy.ops.render.render(write_still=True)
            out[i] = _exr(r.filepath, res)
            for nt, o, first, nodes in new:
                nt.links.new(first, o.inputs["Surface"])
                for n in nodes:
                    nt.nodes.remove(n)
    finally:
        for f in undo:
            f()
        for o, h in was:
            o.hide_render = h
        for o, k, v in keep:
            setattr(o, k, v)
        for q in groups:
            vl.lightgroups.add(name=q)
        give_back()
    a, b = out[0], out[1]
    on = b[..., 2] > 0.3
    f16 = lambda q: np.where(on, q, 0).astype(np.float16)
    np.savez_compressed(path, base=f16((a[..., 0] - 0.5) * 4), low=f16(a[..., 1]), tracks=f16(a[..., 2]), drops=f16(b[..., 0]), y=((b[..., 1] - 1.0) * 2 * on).astype(np.float32), z=(b[..., 2] * on).astype(np.float32))
    print(f"BREATH maps {path}: glass on {on.mean() * 100:.0f} % of the picture", flush=True)


# ---------------------------------------------------------------- in numbers
def ramp(x, a, b, c=0.0, d=1.0):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return c + (d - c) * t * t * (3 - 2 * t)


class Breath:
    """The glass material's own sum, as in drive_night_mats.car_glass: how much of each point is breath at a given dial."""

    def __init__(self, f):
        z = np.load(f)
        self.M = {k: z[k].astype(np.float32) for k in z.files}
        self.on = self.M["z"] > 0.3
        self.k1 = self.thick(FULL)

    def thick(self, m0, runs=()):
        M = self.M
        low = M["low"]
        m = ramp(M["base"] + m0 * 1.55, 0.0, 0.80)
        k = m * (low * 0.50 + 0.22 + m0 * 0.14)
        wet = ramp(low, 0.45, 0.95) * m
        k = k * (1 - M["tracks"] * ramp(wet, 0.0, 0.6) * 0.75) * (1 - ramp(M["drops"] * wet, 0.25, 0.6) * 0.45)
        bead = None
        for y0, z0, head, size in runs:
            yy = y0 + 0.0045 * np.sin(M["z"] * 47 + y0 * 90) + 0.0022 * np.sin(M["z"] * 121 + 1.3)
            d = np.abs(M["y"] - yy)
            trail = ramp(d, 0.55 * size, 1.10 * size, 1.0, 0.0) * ((M["z"] > head) & (M["z"] < z0))
            q = np.sqrt((M["y"] - yy) ** 2 + ((M["z"] - head) * (1.0 - 0.35 * (M["z"] > head))) ** 2)
            b = ramp(q, 0.75 * size, 1.30 * size, 1.0, 0.0)
            k = k * (1 - trail * 0.90) * (1 - b)
            # light in the drop: it gathers what is behind it along its lower rim, and holds one small point of the lamp
            up = np.clip((M["z"] - head) / size, -1, 1)
            g = b * (0.10 + 0.55 * np.clip(-up, 0, 1) ** 2) + np.exp(-(((M["y"] - yy + 0.35 * size) / (0.28 * size)) ** 2 + ((M["z"] - head - 0.40 * size) / (0.28 * size)) ** 2)) * 1.6
            bead = g if bead is None else np.maximum(bead, g)
        return np.clip(k, 0, 1), bead


def down(a, size):
    import cv2
    return cv2.resize(a.astype(np.float32), size, interpolation=cv2.INTER_AREA)


def falls(t, start, top, stops):
    """A drop's way down: it waits, runs, sticks, runs again. stops: (seconds after start, metres fallen)."""
    u = t - start
    if u <= 0:
        return None
    T = [0.0] + [q[0] for q in stops]
    Z = [0.0] + [q[1] for q in stops]
    i = max(j for j in range(len(T)) if T[j] <= u)
    if i == len(T) - 1:
        return top - Z[-1]
    k = (u - T[i]) / (T[i + 1] - T[i])
    return top - (Z[i] + (Z[i + 1] - Z[i]) * k * k * (3 - 2 * k))


RUNS = ((-0.22, 1.300, 0.95, ((0.25, 0.006), (0.60, 0.085), (1.10, 0.095), (1.55, 0.215), (2.30, 0.235), (2.70, 0.330)), 0.0042),
        (0.17, 1.270, 2.50, ((0.30, 0.008), (0.80, 0.110), (1.30, 0.118), (1.80, 0.235)), 0.0036))


def main(a):
    import cv2
    import drive_night_move as mv
    o = lambda k, d: a[a.index(k) + 1] if k in a else d
    where, n, out = a[0], a[1], os.path.abspath(a[2])
    T, fps, lo, hi = float(o("--seconds", 4.5)), float(o("--fps", 24)), float(o("--from", 0.16)), float(o("--to", 0.62))
    W, H = (int(v) for v in o("--deliver", "1920x1080").split("x"))
    mix = dict(near_wall=2.7, near_car=0.98, near_glass=0.25, near_floor=0.45, tail=0.10, gold=1.6)
    mix.update({q.split(":")[0]: float(q.split(":")[1]) for q in o("--mix", "").split(",") if ":" in q})
    L0 = {k: v for k, v in np.load(os.path.join(where, f"breath_{n}_clear.npz")).items() if k != "BOX"}
    Z1 = np.load(os.path.join(where, f"breath_{n}_full.npz"))
    B = Breath(os.path.join(where, f"breath_{n}_maps.npz"))
    h, w = next(iter(L0.values())).shape[:2]
    big = lambda q: cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC) if (w, h) != (W, H) else q
    still = np.maximum(big(sum(v.astype(np.float32) * mix.get(k, 1.0) for k, v in L0.items() if k != "gold")), 0)
    veil = big(sum((Z1[k].astype(np.float32) - L0[k]) * mix.get(k, 1.0) for k in L0 if k != "gold" and k in Z1.files))
    gold = np.maximum(big(Z1["gold"].astype(np.float32) * mix["gold"]), 0)
    on = down(B.on, (W, H))[..., None]
    k1 = np.maximum(down(B.k1[0], (W, H)), 1e-3)[..., None]
    lampc = np.array((0.74, 0.87, 1.0), np.float32) * float(o("--spark", 0.9))

    def frame(t):
        u = min(max((t - 0.15) / (T - 0.5), 0.0), 1.0)
        m0 = lo + (hi - lo) * (u * u * (3 - 2 * u) * 0.6 + u * 0.4)
        runs = [(y, z0, head, s) for y, z0, st, stops, s in RUNS for head in (falls(t, st * T / 4.5, z0, stops),) if head is not None]
        k, bead = B.thick(m0, runs)
        k = down(k, (W, H))[..., None] / k1 * on
        kg = np.maximum(k, 0.62 * down(B.thick(hi)[0], (W, H))[..., None] / k1 * on) if gold.any() else 0      # the gold stays while the mist comes
        f = still + veil * k + gold * kg
        if bead is not None:
            f = f + down(bead, (W, H))[..., None] * lampc * on
        f = np.maximum(f, 0)
        c = np.minimum(f, 40.0)
        kk = H / 1080.0
        return f * (1 - sum(q for _, q in mv.HALO)) + sum(q * mv.blur(c, max(s * kk, 0.3)) for s, q in mv.HALO)

    tmp = tempfile.mkdtemp(prefix="breathclip_")
    lut = mv.cube(os.path.join(tmp, "agx.cube"))
    enc = lambda x: (np.clip((np.log2(np.maximum(x, 2.0 ** mv.LO)) - mv.LO) / (mv.HI - mv.LO), 0, 1) * 65535 + 0.5).astype(np.uint16)
    vf = f"lut3d=file={lut}:interp=tetrahedral" + (",unsharp=5:5:0.35:5:5:0" if W > w else "") + ("" if "--nograde" in a else "," + mv.grade())
    src = ["-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-r", f"{fps:g}", "-i", "-"]
    if "--still" in a:
        t, png = float(o("--still", 0)), a[a.index("--still") + 2]
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *src, "-vf", vf, "-frames:v", "1", "-pix_fmt", "rgb24", png], input=enc(frame(t)).tobytes(), check=True)
        print("BREATH still", png)
        return
    N = int(round((T + float(o("--tail", 0))) * fps))
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", *src, "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(enc(frame(i / fps)).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg failed")
    print(f"BREATH {out}: {N} pictures, {N / fps:g} s")


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    main(sys.argv[1:])
