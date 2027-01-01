"""Working pictures of one dressed person, in a plain place with one light. Start it through the shared queue:

    $BPY -I look.py -- <file.blend> <out prefix> --views back,back+38,back-80 --frames full,bust [--light day|window|lamp|ward]
                       [--res 640x960] [--spp 24] [--tone standard|agx] [--exposure 0]

A view is how far the camera stands from straight behind: + toward the person's right, - toward their left. People marked
"behind" in cast_spec.json are refused nearer than 100 degrees to their front. Frames: full, knee (head to knee), legs,
bust (head to belt), belted (head to below the belt), collar, hem, hand_l, hand_r. Writes <prefix>_<view>_<frame>.png.
"""
import argparse
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402  (first)
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

from assemble import dressed  # noqa: E402
from cloth_body import garment_of  # noqa: E402

SPEC = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"]


def settings(res, spp, tone, exposure):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = "CPU", spp, True, 0.03
    c.use_denoising, c.max_bounces, c.transparent_max_bounces = True, 6, 24
    c.caustics_reflective = c.caustics_refractive = False
    sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("OMP_NUM_THREADS", 2))
    sc.render.resolution_x, sc.render.resolution_y = res
    v = sc.view_settings
    v.view_transform = "AgX" if tone == "agx" else "Standard"
    v.look = "AgX - Base Contrast" if tone == "agx" else "None"
    v.exposure = exposure
    sc.render.image_settings.file_format = "PNG"


def paint(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.2
    return m


def plane(name, size, loc, rot, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name, o.scale = name, (*size, 1)
    o.data.materials.append(m)
    return o


DIM = [1.0]


def area(name, loc, aim, size, energy, colour, spread=180):
    energy *= DIM[0]                                                # --dim: light clothes burn out in the full lamp
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color, d.spread = "RECTANGLE", *size, energy, colour, math.radians(spread)
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def world(rgb, strength):
    w = bpy.data.worlds.new("world")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*rgb, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = strength
    bpy.context.scene.world = w
    return w


def place(light):
    """Somewhere plain to stand, with one light."""
    if light == "day":                                             # an overcast day out of doors, to compare with the photographs
        w = world((0.80, 0.90, 1.0), 1.0)
        nt = w.node_tree
        tc, sp, r = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sp.inputs[0])
        nt.links.new(sp.outputs["Z"], r.inputs[0])
        e = r.color_ramp.elements
        e[0].position, e[0].color = 0.02, (0.05, 0.065, 0.06, 1)     # the dark of the trees round about
        e[1].position, e[1].color = 0.75, (1.05, 1.12, 1.20, 1)
        m = e.new(0.28)
        m.color = (0.30, 0.34, 0.35, 1)
        nt.links.new(r.outputs[0], nt.nodes["Background"].inputs[0])
        nt.nodes["Background"].inputs[1].default_value = 0.30
        plane("ground", (60, 60), (0, 0, 0), (0, 0, 0), paint("ground", (0.085, 0.088, 0.082), 0.8))
        area("sky", (1.3, 3.2, 3.5), (0, 0, 1.05), (1.3, 1.3), 260, (1.0, 0.955, 0.89))      # one light, high, behind her and to her left; little comes back
    elif light == "window":                                        # a room by day: one tall window on the person's left
        world((0.55, 0.62, 0.72), 0.03)
        plane("floor", (8, 8), (0, 0, 0), (0, 0, 0), paint("boards", (0.16, 0.105, 0.066), 0.45))
        plane("wall", (8, 3.2), (0, -1.9, 1.6), (math.radians(90), 0, 0), paint("plaster", (0.42, 0.39, 0.34)))
        plane("side", (8, 3.2), (-2.6, 1.0, 1.6), (math.radians(90), 0, math.radians(90)), paint("plaster2", (0.42, 0.39, 0.34)))
        area("window", (2.5, 0.4, 1.75), (0, 0, 1.15), (1.5, 1.9), 190, (0.86, 0.93, 1.0))
    elif light == "ward":                                          # a hospital bay at night: one cold tube above, a little behind
        world((0.30, 0.48, 0.55), 0.06)
        plane("floor", (8, 8), (0, 0, 0), (0, 0, 0), paint("lino", (0.20, 0.25, 0.27), 0.35))
        plane("curtain", (8, 3.2), (0, -1.7, 1.6), (math.radians(90), 0, 0), paint("curtain", (0.10, 0.25, 0.27)))
        area("tube", (-0.5, 1.3, 2.6), (0, -0.1, 0.9), (1.2, 0.3), 62, (0.80, 0.97, 1.0))
    else:                                                          # a street at night, one lamp above and ahead
        world((0.10, 0.16, 0.30), 0.05)
        plane("street", (30, 30), (0, 0, 0), (0, 0, 0), paint("asphalt", (0.045, 0.045, 0.05), 0.55))
        area("lamp", (1.1, 1.3, 4.2), (0, 0, 1.0), (0.5, 0.5), 560, (1.0, 0.72, 0.42))


def bounds(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for o in objs:
        if o.type != "MESH" or o.hide_render:
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        P = np.empty(3 * len(me.vertices), np.float32)
        me.vertices.foreach_get("co", P)
        P = P.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
        if len(P):
            lo, hi = np.minimum(lo, P.min(0)), np.maximum(hi, P.max(0))
        e.to_mesh_clear()
    return lo, hi


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("blend")
    ap.add_argument("out")
    ap.add_argument("--views", default="back")
    ap.add_argument("--frames", default="full")
    ap.add_argument("--light", default="day")
    ap.add_argument("--dim", type=float, default=1.0, help="share of the lamp, 0.5 for light clothes")
    ap.add_argument("--res", default="640x960")
    ap.add_argument("--spp", type=int, default=24)
    ap.add_argument("--tone", default="standard")
    ap.add_argument("--exposure", type=float, default=0.0)
    ap.add_argument("--lens", type=float, default=85)
    ap.add_argument("--block", default="", help="a plain board to lean on: x0,y0,z0,x1,y1,z1 in metres, their own axes")
    ap.add_argument("--over", type=float, default=0.02, help="how far above its target the camera stands, as a share of its distance")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.open_mainfile(filepath=a.blend)
    sc = bpy.context.scene
    holder = next(o for o in bpy.data.objects if o.name.startswith("Cast "))
    cid = holder.name.split()[1].split(".")[0]
    people = [o for o in holder.children_recursive]
    ours = {o.name[len(cid) + 1:].split("_")[0].split(".")[0] for o in people if o.type == "MESH" and o.name.startswith(f"{cid}_")}
    dressed(cid, ours, [g for o in people if o.type == "MESH" and (g := garment_of(o))])      # nobody is ever shown without clothes
    import whole
    whole.stop_if_not(holder)
    lo, hi = bounds([o for o in people if o.type == "MESH"])
    size, tall = hi[2] - lo[2], SPEC[cid]["record"]["height"] / 100 * 1.03
    seat = SPEC[cid]["poses"].get(holder.get("pose", ""), {}).get("props", {})
    rig = next(o for o in people if o.type == "ARMATURE")
    bone = lambda n: np.array(rig.matrix_world @ rig.pose.bones[n].head)      # noqa: E731
    DIM[0] = a.dim
    place(a.light)
    for n, (p, q) in seat.items():                                 # what they sit on and lean on, as plain blocks
        p, q = np.array(p) + [0, 0, 0 if "desk" in n or "table" in n else -0.30], np.array(q)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(p + q) / 2)
        bpy.context.object.scale = q - p
        bpy.context.object.data.materials.append(paint(n, (0.42, 0.45, 0.47)))
    if a.block:
        b = np.array([float(v) for v in a.block.split(",")]).reshape(2, 3)
        bpy.ops.mesh.primitive_cube_add(size=1, location=b.mean(0))
        bpy.context.object.scale = b[1] - b[0]
        bpy.context.object.data.materials.append(paint("board", (0.42, 0.36, 0.29)))
    w, h = (int(v) for v in a.res.split("x"))
    settings((w, h), a.spp, a.tone, a.exposure)
    if max(w, h) <= 640:                                           # a small look does with small pictures on the skin, and half the memory
        sc.render.use_simplify, sc.cycles.texture_limit_render = True, "1024"
        sc.render.use_persistent_data = False
    c = (bone("pelvis") + bone("neck_01")) / 2
    down = lambda m: hi[2] - (1 - m) * tall                        # noqa: E731   measured from the top of the head
    frames = {                                                     # middle height, height seen
        "full": ((lo[2] + hi[2]) / 2, 1.13 * size), "knee": (down(0.655), 0.80 * tall), "legs": (lo[2] + 0.24 * tall, 0.56 * tall),
        "bust": (down(0.805), 0.46 * tall), "belted": (down(0.742), 0.556 * tall), "collar": (down(0.865), 0.27 * tall), "waist": (down(0.630), 0.38 * tall), "head": (down(0.915), 0.21 * tall), "nape": (down(0.835), 0.17 * tall), "hem": (lo[2] + 0.13 * tall, 0.32 * tall)}
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens, cam.data.sensor_width, cam.data.sensor_height, cam.data.sensor_fit = a.lens, 36, 24, "VERTICAL" if h > w else "HORIZONTAL"
    for v in a.views.split(","):
        turn = float(v.replace("back", "") or 0)
        if SPEC[cid].get("behind") and abs(turn) > 80:
            raise SystemExit(f"{cid} is only ever seen from behind: {v} is refused")
        for f in a.frames.split(","):
            if f.startswith("hand"):
                p = (bone(f) + bone(f"middle_02_{f[-1]}")) / 2
                target, seen = Vector(p), 0.24
            else:
                mid, seen = frames[f]
                target = Vector((c[0], c[1], mid))
            fov = 2 * math.atan((24 if h > w else 24) / 2 / a.lens) if h > w else 2 * math.atan(36 * h / w / 2 / a.lens)
            d = seen / 2 / math.tan(fov / 2)
            t = math.radians(turn)
            cam.location = target + Vector((-math.sin(t) * d, math.cos(t) * d, a.over * d))
            cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = f"{a.out}_{v.replace('+', 'p').replace('-', 'm')}_{f}.png"
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"LOOK {sc.render.filepath} {time.time() - t0:.0f} s", flush=True)
