"""What tools/dolly.py of the earlier film needs to move a real camera through a finished picture, written from the same build
as the picture itself, so that nobody has to build the set again:

    <dir>/<name>.depth.npz    w = 1 / metres along the camera's axis (half precision), 3840 x 2160, one ray in the middle of every sample
    <dir>/<name>.depth.json   lens, focus, f-number, the camera's matrix

The way it is done (plain surfaces, no lamps, looked-through glass) is that of 521-days-missing/scenes/depth.py, shortened.
"""
import json
import os
import shutil
import tempfile
import time

import bpy
import numpy as np

import setkit as sk
from drive_night_light import give_back


def _only_volume(o):
    m = o.active_material
    if o.type != "MESH" or m is None or m.node_tree is None:
        return False
    n = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    return bool(n and n.inputs["Volume"].is_linked and not n.inputs["Surface"].is_linked)


def _clear(nt):
    """How much of the light goes straight through this surface; None: it is no glass."""
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if out is None or not out.inputs["Surface"].is_linked:
        return None

    def share(s):
        if not s.is_linked:
            return 0.0
        n = s.links[0].from_node
        if n.type == "BSDF_TRANSPARENT":
            return 1.0
        if n.type == "ADD_SHADER":
            return max(share(n.inputs[0]), share(n.inputs[1]))
        if n.type == "MIX_SHADER":
            f = 0.2 if n.inputs[0].is_linked else n.inputs[0].default_value
            return (1 - f) * share(n.inputs[1]) + f * share(n.inputs[2])
        return 0.0
    return share(out.inputs["Surface"]) or None


def _plain(m, solid):
    nt = m.node_tree
    if nt is None:
        return []
    k = _clear(nt)
    if k is None and any(n.type in ("BSDF_TRANSPARENT",) for n in nt.nodes):
        return []
    look = k is not None and k > 0.5 and not any(q in m.name for q in solid)
    undo = []
    for o in [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.inputs["Surface"].is_linked]:
        was, e = o.inputs["Surface"].links[0].from_socket, nt.nodes.new("ShaderNodeBsdfTransparent" if look else "ShaderNodeBsdfDiffuse")
        e.inputs["Color"].default_value = (1, 1, 1, 1) if look else (0, 0, 0, 1)            # black, and nothing that glows: five million glowing triangles take ten minutes to sort
        nt.links.new(e.outputs[0], o.inputs["Surface"])
        undo.append(lambda was=was, o=o, e=e, nt=nt: (nt.links.new(was, o.inputs["Surface"]), nt.nodes.remove(e)))
    return undo


def ground(w, M, cam, r):
    """A ray that finds nothing below the horizon has slipped through a joint in the ground: it takes the depth around it, or a
    camera that moves would tear a hole there."""
    h, n = w.shape
    k = cam.sensor_width / cam.lens                                                          # the picture's width, one metre away
    u, v = ((np.arange(n) + 0.5) / n - 0.5 + cam.shift_x) * k, ((0.5 - (np.arange(h) + 0.5) / h) * h / n + cam.shift_y) * k
    down = (M[2][0] * u[None, :] + M[2][1] * v[:, None] - M[2][2]) < -0.004
    bad = (w <= 0) & down
    if not bad.any():
        return w
    row = np.arange(h)[:, None]
    a = np.maximum.accumulate(np.where(bad, -1, row), 0)
    b = np.minimum.accumulate(np.where(bad, h, row)[::-1], 0)[::-1]
    col = np.arange(n)[None, :]
    wa, wb = np.where(a >= 0, w[np.maximum(a, 0), col], 0), np.where(b < h, w[np.minimum(b, h - 1), col], 0)
    fill = np.where((wa > 0) & (wb > 0), (wa + wb) / 2, np.maximum(wa, wb))
    print(f"DEPTH: {bad.mean() * 100:.2f} % of the picture lay in joints of the ground, filled", flush=True)
    return np.where(bad, fill, w)


def save(where, name, stage, res=(3840, 2160), solid=(), hide=(), more=None):
    """Depth of the picture the scene's camera takes now. solid: materials that count as solid though one can see through them
    a little (misted glass); hide: names of objects that are not there (fog, a dark card); more: what else to put beside it."""
    sc, vl = bpy.context.scene, bpy.context.view_layer
    cy, r, cam = sc.cycles, sc.render, sc.camera.data
    if r.engine != "CYCLES":
        raise RuntimeError("depth: call drive_night_light.settings() first, this is a Cycles picture")
    t0 = time.time()
    optics = sk.plate_optics(name, sc, res)
    optics.update(blur=bool(cam.dof.use_dof), shift_y=round(cam.shift_y, 5))
    M = sc.camera.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world
    undo = [f for m in bpy.data.materials for f in _plain(m, solid)]
    gone = [o for o in bpy.data.objects if o.visible_camera and (_only_volume(o) or any(q in o.name for q in hide))]
    lamps = [(l, l.energy) for l in bpy.data.lights]
    keep = [(o, k, getattr(o, k)) for o, ks in (
        (cy, ("samples", "use_adaptive_sampling", "max_bounces", "diffuse_bounces", "glossy_bounces", "transmission_bounces", "volume_bounces", "pixel_filter_type", "filter_width")),
        (r, ("resolution_x", "resolution_y", "filepath", "use_compositing", "use_border", "use_crop_to_border", "use_persistent_data")), (cam.dof, ("use_dof",)), (vl, ("use_pass_z",)), (vl.cycles, ("denoising_store_passes",))) for k in ks]
    groups = [q.name for q in vl.lightgroups]
    tmp = tempfile.mkdtemp(prefix="depth_")
    tree = bpy.data.node_groups.new("depth", "CompositorNodeTree")
    try:
        for o in gone:
            o.visible_camera = False
        for l, _ in lamps:
            l.energy = 0
        for q in groups:
            vl.lightgroups.remove(vl.lightgroups[q])
        cam.dof.use_dof = False
        vl.use_pass_z, vl.cycles.denoising_store_passes = True, False
        cy.samples, cy.use_adaptive_sampling = 1, False
        cy.max_bounces = cy.diffuse_bounces = cy.glossy_bounces = cy.transmission_bounces = cy.volume_bounces = 0
        cy.pixel_filter_type, cy.filter_width = "BOX", 0.01
        r.resolution_x, r.resolution_y, r.use_compositing, r.filepath = res[0], res[1], True, os.path.join(tmp, "plate.png")
        r.use_persistent_data = True                                                         # the set is read in once, not four times
        r.use_border = r.use_crop_to_border = True                                           # in four quarters: a whole one at this size takes a gigabyte
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl, out, wr = tree.nodes.new("CompositorNodeRLayers"), tree.nodes.new("NodeGroupOutput"), tree.nodes.new("CompositorNodeOutputFile")
        rl.scene = sc
        tree.links.new(rl.outputs["Image"], out.inputs["Image"])
        wr.format.media_type, wr.format.file_format, wr.format.color_mode, wr.format.color_depth, wr.format.exr_codec = "IMAGE", "OPEN_EXR", "RGB", "32", "ZIP"
        wr.file_output_items.clear()
        wr.directory, wr.file_name = tmp, "z_"
        it = wr.file_output_items.new("RGBA", "depth")
        tree.links.new({s.name: s for s in rl.outputs}["Depth"], wr.inputs[it.name])
        sc.compositing_node_group = tree
        give_back()
        w, h = res[0] // 2, res[1] // 2
        z = np.zeros((res[1], res[0]), np.float32)
        for i in range(4):
            x, y = i % 2, i // 2
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x / 2, (x + 1) / 2, (1 - y) / 2, (2 - y) / 2
            for d, _, fs in os.walk(tmp):
                for q in fs:
                    os.unlink(os.path.join(d, q))
            bpy.ops.render.render(write_still=True)
            f = next(os.path.join(d, q) for d, _, fs in os.walk(tmp) for q in fs if q.endswith(".exr"))
            img = bpy.data.images.load(f, check_existing=False)
            img.colorspace_settings.name = "Non-Color"
            if tuple(img.size) != (w, h):
                raise RuntimeError(f"depth: a quarter came out as {tuple(img.size)}, not {(w, h)}")
            px = np.empty(w * h * 4, np.float32)
            img.pixels.foreach_get(px)
            bpy.data.images.remove(img)
            give_back()
            z[y * h:(y + 1) * h, x * w:(x + 1) * w] = px.reshape(h, w, 4)[::-1, :, 0]
    finally:
        sc.compositing_node_group = None
        bpy.data.node_groups.remove(tree)
        shutil.rmtree(tmp, ignore_errors=True)
        for q in groups:
            vl.lightgroups.add(name=q)
        for o, k, v in keep:
            setattr(o, k, v)
        for l, e in lamps:
            l.energy = e
        for o in gone:
            o.visible_camera = True
        for f in undo:
            f()
    far = ~np.isfinite(z) | (z > 5e4) | (z <= 0)
    w = ground(np.where(far, 0, 1 / np.where(far, 1, z)).astype(np.float32), M, cam, r)
    np.savez_compressed(os.path.join(where, name + ".depth.npz"), w=w.astype(np.float16))
    json.dump({"stage": stage, "camera": name, **optics, "matrix_world": [list(q) for q in M], **(more or {})}, open(os.path.join(where, name + ".depth.json"), "w"), indent=1)
    q = z[~far]
    print(f"DEPTH {name}: {q.min():.2f} .. {np.median(q):.2f} .. {np.percentile(q, 98):.1f} m, sky {far.mean() * 100:.0f} %, {time.time() - t0:.0f} s", flush=True)
