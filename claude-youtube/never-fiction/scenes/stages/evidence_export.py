"""Hands the evidence table to the moving renderer (gfx/table): every mesh as triangles with its own matrix, and the oak's colour,
roughness and relief baked from the Cycles material, so that both renderers show one table.

    <bpy python> -I scenes/stages/evidence_export.py [--wood 7168x4096] [--no-wood]     # writes out/gfx/cache/table.npz, out/gfx/tex/oak_*.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import evidence_table as E  # noqa: E402
import evidence_mats as mt  # noqa: E402
import setkit as sk  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "..", "out", "gfx"))
AREA = (-.36, -.20, .84, .48)                                   # of the table top, in its own metres: x, y, width, height


def tri(ob):
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles(); n = len(me.loop_triangles)
    lt = np.zeros(n * 3, np.int32); me.loop_triangles.foreach_get("loops", lt); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi)
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); nr = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", nr)
    uv = np.zeros((len(me.loops), 2), np.float32)
    if me.uv_layers: u = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", u); uv = u.reshape(-1, 2)
    v = np.concatenate([co.reshape(-1, 3)[vi[lt]], nr.reshape(-1, 3)[lt], uv[lt]], 1).astype(np.float32); ev.to_mesh_clear()
    q, ix = np.unique(v, axis=0, return_inverse=True); return q, ix.astype(np.int32).ravel()


def main():
    a = sys.argv[1:]; sk.reset(); E.G.clear(); E.materials(); T = E.table(); o = {}
    def keep(name, ob, root=None):
        v, i = tri(ob); m = np.array(ob.matrix_world if root is None else root.matrix_world.inverted() @ ob.matrix_world, np.float64); o[name + ".v"], o[name + ".i"], o[name + ".m"] = v, i, m; o[name + ".mat"] = np.array(ob.data.materials[0].name)
    for s, n in ((1, "half_top"), (-1, "half_bot")): keep(n, E.half(s))
    for n in ("1022pm", "1250am", "105am", "220am", "240am", "335am", "342am"): keep("slip_" + n, E.sheet("slip_" + n, 33, 11.5, E.M["slip_" + n], 40 + len(n) * 7 + int(n[0]), .8, .12, .7))
    for kind, root in (("clock", E.clock(0, 0, 0)), ("phone", E.phone("idle")), ("watch", E.watch(0, 0, 0))):
        bpy.context.view_layer.update()
        for k, ob in enumerate(root.children): keep(f"{kind}/{k}_{ob.name}", ob, root)
    for n in (6, 12): keep(f"page_{n}", E.sheet(f"page_{n}", 210, 297, E.M["card"] if "card" in E.M else E.M["slip_1022pm"], 300 + n, 3.0, .5, 1.6))
    bpy.context.view_layer.update(); v, i = tri(T); v[:, 6:8] = (v[:, :2] - np.array(AREA[:2])) / np.array(AREA[2:]); o["table.v"], o["table.i"], o["table.m"], o["table.mat"] = v, i, np.array(T.matrix_world), np.array("oak")
    o["stand"] = np.array(E.stand_matrix()); os.makedirs(os.path.join(OUT, "cache"), exist_ok=True); np.savez(os.path.join(OUT, "cache", "table.npz"), **o); print("meshes", len([k for k in o if k.endswith(".v")]), flush=True)
    if "--no-wood" in a: return
    w, h = (int(q) for q in (a[a.index("--wood") + 1] if "--wood" in a else "7168x4096").split("x"))
    x, y, W, Hh = AREA; me = bpy.data.meshes.new("bake"); me.from_pydata([(x, y, 0), (x + W, y, 0), (x + W, y + Hh, 0), (x, y + Hh, 0)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(name="uv")
    for l, c in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = c
    ob = bpy.data.objects.new("bake", me); bpy.context.scene.collection.objects.link(ob); ob.location = (0, 0, 2.0); m = mt.oak("oak bake"); me.materials.append(m); nt = m.node_tree
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("OMP_NUM_THREADS", 2))
    for x_ in bpy.context.selected_objects: x_.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    for kind, name, kw in (("DIFFUSE", "oak_colour", dict(pass_filter={"COLOR"})), ("ROUGHNESS", "oak_rough", {}), ("NORMAL", "oak_normal", dict(normal_space="OBJECT"))):
        im = bpy.data.images.new(name, w, h, float_buffer=True); im.colorspace_settings.name = "Non-Color" if kind != "DIFFUSE" else "Linear Rec.709"; n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; nt.nodes.active = n
        bpy.ops.object.bake(type=kind, margin=0, use_clear=True, **kw); p = np.zeros(w * h * 4, np.float32); im.pixels.foreach_get(p); p = p.reshape(h, w, 4)[::-1, :, :3]
        if kind == "DIFFUSE": p = np.where(p <= .0031308, p * 12.92, 1.055 * np.maximum(p, 1e-6) ** (1 / 2.4) - .055)
        np.save(os.path.join(OUT, "cache", name + ".npy"), (np.clip(p, 0, 1) * 255 + .5).astype(np.uint8)); print("baked", name, p.mean((0, 1)), flush=True); nt.nodes.remove(n); bpy.data.images.remove(im)


main()
